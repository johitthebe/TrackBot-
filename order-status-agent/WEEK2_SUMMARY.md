# Week 2: Multi-Turn Triage Agent - Summary

## 🎯 What You Built

A support ticket triage agent that processes tickets through multiple rounds of tool calling to gather context before responding.

## 📋 Files Created/Modified

### New Files:
- **`tickets.json`**: 15 sample support tickets covering billing, shipping, bugs, and general inquiries
- **`triage_agent.py`**: Main triage agent with multi-turn loop
- **`test_single_ticket.py`**: Test script for single ticket processing
- **`WEEK2_SUMMARY.md`**: This file

### Modified Files:
- **`tools.py`**: Added 2 new tools (`classify_ticket_category`, `check_refund_eligibility`)
- **`README.md`**: Updated with Week 2 documentation

## 🛠️ New Tools Added

### 1. classify_ticket_category(text: str)
**Purpose:** Categorize support tickets  
**Returns:** `{"category": "billing"|"shipping"|"bug"|"other", "confidence": "high"|"low"}`  
**Method:** Simple keyword matching

### 2. check_refund_eligibility(order_id: str)
**Purpose:** Determine if an order qualifies for refund  
**Returns:** `{"eligible": True|False, "reason": "...", "order_id": "...", "status": "..."}`  
**Logic:**
- Delivered/Shipped → Eligible
- Processing/Delayed → Can cancel
- Cancelled → Already processed

## 🔄 Multi-Turn Loop Explanation

**Key Difference from Week 1:**

| Week 1 | Week 2 |
|--------|--------|
| Single question → One tool call → Answer | Ticket → Multiple tool calls → Final reply |
| Max 1-2 rounds | Up to 5 rounds (safety cap) |
| One tool decision | Agent chains tools strategically |

**The Loop:**

```
Ticket arrives
  ↓
Round 1: Agent decides to classify
  → Calls classify_ticket_category
  ↓
Round 2: Agent needs order details
  → Calls lookup_order_status
  ↓
Round 3: Agent checks refund eligibility
  → Calls check_refund_eligibility
  ↓
Round 4: Agent has all info
  → Returns final draft reply (no tool calls)
  ↓
Done!
```

## 🎓 Key Concepts Learned

### 1. **Multi-Turn Execution**
The agent doesn't stop after one tool call. It keeps going until it has enough information.

### 2. **Safety Cap**
`MAX_ROUNDS = 5` prevents infinite loops if the agent gets confused.

### 3. **Tool Chaining**
The agent strategically calls tools in sequence based on what it learns.

### 4. **Context Persistence**
Using `previous_interaction_id` maintains conversation history across rounds.

### 5. **Logging**
Every tool call is logged with:
- Round number
- Tool name
- Arguments
- Result

This is critical for debugging agent behavior.

## ✅ Week 2 Requirements Completed

- [x] Created `tickets.json` with 15 diverse tickets
- [x] Added `classify_ticket_category()` tool
- [x] Added `check_refund_eligibility()` tool
- [x] Wrote comprehensive system prompt for triage agent role
- [x] Built multi-turn loop (keeps calling tools until done)
- [x] Added safety cap (MAX_ROUNDS = 5) with warning
- [x] Process all tickets and print results
- [x] Log every tool call with arguments and results
- [x] Updated README with Week 2 documentation

## 📊 Expected Results

When you run `python triage_agent.py`, you should see:

**Category Distribution:**
- Billing: ~4-5 tickets
- Shipping: ~4-5 tickets
- Bug: ~2-3 tickets
- Other: ~2-3 tickets

**Multi-Tool Tickets:**
Several tickets should require 2+ tool calls, especially:
- Refund requests (classify + lookup_order + check_refund)
- Complex shipping issues (classify + lookup_order + lookup_customer)

**Safety Cap Warnings:**
Should be 0 (none) for well-formed tickets.

## 🧪 Testing

**Test single ticket:**
```bash
python test_single_ticket.py
```

**Process all tickets:**
```bash
python triage_agent.py
```

**Check results:**
```bash
cat triage_results.json  # or open in VS Code
```

## 🔍 How to Verify Each Requirement

### "At least one ticket requires 2+ tools"
Look in `triage_results.json` for tickets where `tools_called` has length >= 2.

Example: T002 (refund request) should call:
1. classify_ticket_category
2. lookup_order_status
3. check_refund_eligibility

### "Safety cap verified"
Create a deliberately confusing ticket:
```json
{
  "id": "CONFUSE",
  "subject": "Help help help",
  "body": "I don't know what I want",
  "customer_email": "confused@example.com",
  "order_id": null
}
```

Add it to tickets.json and run again. Should hit safety cap and log warning.

### "Fix wrong classification"
If any ticket is miscategorized:
1. Identify which ticket
2. Add keywords to `classify_ticket_category()` function
3. OR adjust system prompt to guide better
4. Re-run and verify fix

## 🚀 Stretch Goal: Add escalate_to_human

```python
def escalate_to_human(reason: str) -> dict:
    return {
        "escalated": True,
        "reason": reason,
        "message": "Ticket escalated to human support agent"
    }
```

Add schema and see when agent chooses to escalate!

## 📈 What's Next

**Week 3 will likely add:**
- Persistent conversation memory
- More complex reasoning
- Integration with real databases
- Production-ready error handling

---

**You've built a real AI agent workflow!** This is the foundation of:
- Customer support automation
- Help desk triage
- Email classification systems
- Automated ticket routing

Great work! 🎉
