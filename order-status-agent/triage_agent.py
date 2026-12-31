"""Support ticket triage agent with multi-turn tool calling."""

import json
import os
from typing import List, Dict

from dotenv import load_dotenv
from google import genai

from tools import TOOL_FUNCTIONS, TOOL_SCHEMAS

DEFAULT_MODEL = "gemini-3.5-flash"
MAX_ROUNDS = 5  # Safety cap to prevent infinite loops

SYSTEM_INSTRUCTION = """You are a customer support triage agent for an e-commerce company.

Your responsibilities:
1. Read the support ticket carefully (subject, body, customer email, order ID if provided)
2. Gather all necessary context using the available tools:
   - classify_ticket_category: Categorize the ticket (billing, shipping, bug, other)
   - lookup_order_status: Get order details when an order ID is mentioned
   - lookup_customer: Get customer information and their order history
   - check_refund_eligibility: ALWAYS check this before responding to any refund/return request
3. After gathering sufficient context, draft a helpful, professional reply
4. Include the ticket category in your response

Important guidelines:
- Always check order status AND refund eligibility before responding to refund requests
- Be concise but empathetic
- If you don't have enough information, say so clearly
- For technical issues (bugs), acknowledge the problem and mention escalation to technical team
- For billing issues, verify order details before providing information

Format your final response as:
Category: [category]
Draft Reply: [your reply to the customer]
"""


def run_tool(name: str, arguments: dict) -> dict:
    """Execute the requested tool function."""
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return {"error": f"Unknown tool: {name}"}
    try:
        result = function(**arguments)
        return result
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def triage_ticket(client, ticket: dict, model: str = DEFAULT_MODEL) -> dict:
    """Process a single ticket through the triage agent with multi-turn tool calling."""
    
    # Build the ticket prompt
    ticket_text = f"""
Support Ticket #{ticket['id']}
Subject: {ticket['subject']}
Body: {ticket['body']}
Customer Email: {ticket['customer_email']}
Order ID: {ticket.get('order_id', 'Not provided')}

Please triage this ticket, gather necessary context using tools, and draft a reply.
"""
    
    next_input = ticket_text
    previous_id = None
    tools_called = []
    round_number = 0
    
    print(f"\n{'='*60}")
    print(f"Processing Ticket {ticket['id']}: {ticket['subject']}")
    print(f"{'='*60}")
    
    while round_number < MAX_ROUNDS:
        round_number += 1
        print(f"\n--- Round {round_number} ---")
        
        request = {
            "model": model,
            "input": next_input,
            "tools": TOOL_SCHEMAS,
            "system_instruction": SYSTEM_INSTRUCTION,
        }
        if previous_id:
            request["previous_interaction_id"] = previous_id
        
        response = client.interactions.create(**request)
        
        # Check for tool calls
        calls = [step for step in response.steps or [] if step.type == "function_call"]
        
        if not calls:
            # No more tool calls - this is the final response
            final_text = response.output_text
            print(f"\n--- Final Response ---")
            print(final_text)
            
            # Extract category from response
            category = "other"  # default
            if "Category:" in final_text:
                try:
                    category_line = [line for line in final_text.split('\n') if 'Category:' in line][0]
                    category = category_line.split('Category:')[1].strip().lower()
                except:
                    pass
            
            return {
                "ticket_id": ticket['id'],
                "subject": ticket['subject'],
                "category": category,
                "tools_called": tools_called,
                "rounds": round_number,
                "draft_reply": final_text
            }
        
        # Execute all tool calls in this round
        next_input = []
        for call in calls:
            result = run_tool(call.name, call.arguments)
            tools_called.append({
                "round": round_number,
                "tool": call.name,
                "arguments": call.arguments,
                "result": result
            })
            
            print(f"\n[Tool Call] {call.name}({call.arguments})")
            print(f"[Result] {result}")
            
            next_input.append({
                "type": "function_result",
                "name": call.name,
                "call_id": call.id,
                "result": [{"type": "text", "text": json.dumps(result)}],
            })
        
        previous_id = response.id
    
    # Hit the safety cap
    print(f"\n⚠️  WARNING: Hit safety cap of {MAX_ROUNDS} rounds for ticket {ticket['id']}")
    return {
        "ticket_id": ticket['id'],
        "subject": ticket['subject'],
        "category": "error",
        "tools_called": tools_called,
        "rounds": MAX_ROUNDS,
        "draft_reply": "ERROR: Agent hit maximum rounds without completing triage.",
        "error": "safety_cap_reached"
    }


def process_all_tickets(tickets_file: str = "tickets.json") -> List[dict]:
    """Process all tickets from the JSON file."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")
    
    # Load tickets
    with open(tickets_file, 'r') as f:
        tickets = json.load(f)
    
    client = genai.Client(api_key=api_key)
    model = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
    
    results = []
    
    print(f"\n🎫 Processing {len(tickets)} support tickets...\n")
    
    for ticket in tickets:
        try:
            result = triage_ticket(client, ticket, model)
            results.append(result)
        except Exception as e:
            print(f"\n❌ Error processing ticket {ticket['id']}: {e}")
            results.append({
                "ticket_id": ticket['id'],
                "subject": ticket['subject'],
                "category": "error",
                "tools_called": [],
                "rounds": 0,
                "draft_reply": f"ERROR: {str(e)}",
                "error": str(e)
            })
    
    return results


def print_summary(results: List[dict]):
    """Print a summary of all processed tickets."""
    print(f"\n\n{'='*80}")
    print("TRIAGE SUMMARY")
    print(f"{'='*80}\n")
    
    # Category breakdown
    categories = {}
    for result in results:
        cat = result['category']
        categories[cat] = categories.get(cat, 0) + 1
    
    print("Categories:")
    for cat, count in sorted(categories.items()):
        print(f"  {cat}: {count}")
    
    print(f"\nMulti-tool tickets (required 2+ tools):")
    multi_tool = [r for r in results if len(r['tools_called']) >= 2]
    for result in multi_tool:
        tools = [t['tool'] for t in result['tools_called']]
        print(f"  {result['ticket_id']}: {', '.join(tools)}")
    
    print(f"\nSafety cap warnings:")
    warnings = [r for r in results if r.get('error') == 'safety_cap_reached']
    if warnings:
        for result in warnings:
            print(f"  {result['ticket_id']}: {result['subject']}")
    else:
        print("  None")
    
    print(f"\n{'='*80}\n")


def main():
    """Main entry point."""
    results = process_all_tickets()
    print_summary(results)
    
    # Save results to file
    with open('triage_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print("✅ Results saved to triage_results.json")


if __name__ == "__main__":
    main()
