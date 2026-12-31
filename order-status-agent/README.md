# Order Status & Support Triage Agent

A support ticket triage system using Google Gemini's function calling API with multi-turn tool execution.

## Week 1: Basic Tool Calling

With function calling, you describe your functions to the model, and it can reply with a structured request like "run `lookup_order_status` with `order_id="A123"`" instead of guessing an answer.

## Week 2: Multi-Turn Triage Agent

An intelligent triage agent that:
1. Reads support tickets from `tickets.json`
2. Classifies each ticket (billing, shipping, bug, other)
3. Calls multiple tools to gather context (order status, customer info, refund eligibility)
4. Drafts a professional reply based on gathered information

### Multi-Turn Loop

The agent keeps calling tools until it has enough information:
- Round 1: Classify the ticket
- Round 2: Look up order details
- Round 3: Check refund eligibility
- Round 4: Draft final reply

The loop has a safety cap of 5 rounds to prevent infinite loops.

## Toolset

| Tool | Purpose |
|------|---------|
| `lookup_order_status(order_id)` | Get current order status and details |
| `lookup_customer(email)` | Get customer info and order history |
| `classify_ticket_category(text)` | Categorize ticket (billing, shipping, bug, other) |
| `check_refund_eligibility(order_id)` | Check if order qualifies for refund |

## Setup

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey), then:

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file with your key:
```
GEMINI_API_KEY=your_key_here
```

## Run

**Week 1 - Simple tool calling:**
```bash
python main.py "What's the status of order A123?"
python main.py "Where is order Z999?"
python main.py "Who is maya@example.com, and what is the status of their orders?"
```

**Week 2 - Triage all tickets:**
```bash
python triage_agent.py
```

This processes all 15 tickets in `tickets.json` and saves results to `triage_results.json`.

## Files

- `tools.py`: Tool functions and their schemas (4 tools)
- `main.py`: Simple tool-calling demo (Week 1)
- `triage_agent.py`: Multi-turn triage agent (Week 2)
- `tickets.json`: 15 sample support tickets
- `triage_results.json`: Output from triage agent (generated)

## How Multi-Turn Works

The triage agent loop:

```python
while rounds < MAX_ROUNDS:
    response = call_gemini_api()
    
    if no_tool_calls:
        return final_answer  # Done!
    
    # Execute all requested tools
    for tool_call in response.tool_calls:
        result = execute_tool(tool_call)
        log_tool_call(tool_call, result)
    
    # Send results back and continue
    rounds += 1
```

This allows the agent to chain multiple tools together to gather all needed context before replying.
