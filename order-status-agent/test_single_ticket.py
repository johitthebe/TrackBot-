"""Test the triage agent with a single ticket."""

import json
import os
from dotenv import load_dotenv
from google import genai
from triage_agent import triage_ticket

load_dotenv()

# Test ticket that requires multiple tools
test_ticket = {
    "id": "TEST001",
    "subject": "Request refund for delivered order",
    "body": "I want to return my wireless mouse (order A123). It arrived yesterday but it's too small for my hand.",
    "customer_email": "maya@example.com",
    "order_id": "A123"
}

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

print("Testing triage agent with a refund request ticket...")
print("This should call multiple tools: classify, lookup_order_status, check_refund_eligibility\n")

result = triage_ticket(client, test_ticket)

print("\n" + "="*60)
print("RESULT SUMMARY")
print("="*60)
print(f"Category: {result['category']}")
print(f"Tools called: {len(result['tools_called'])}")
for tool_call in result['tools_called']:
    print(f"  Round {tool_call['round']}: {tool_call['tool']}")
print(f"Rounds needed: {result['rounds']}")
print("\nDraft Reply:")
print(result['draft_reply'])
