# Architecture: How the Triage Agent Works

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Triage Agent System                     │
└─────────────────────────────────────────────────────────────┘

┌──────────────┐
│ tickets.json │  ← Input: 15 support tickets
└──────┬───────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│                    triage_agent.py                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  For each ticket:                                     │  │
│  │  1. Load ticket data                                  │  │
│  │  2. Send to multi-turn loop                          │  │
│  │  3. Execute tools as requested                       │  │
│  │  4. Collect final response                           │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│              Google Gemini API (LLM)                         │
│  • Reads ticket & system prompt                             │
│  • Decides which tools to call                              │
│  • Processes tool results                                   │
│  • Generates final reply                                    │
└─────────────────────────────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│                      tools.py                                │
│  ┌────────────────────────────────────────────────────┐    │
│  │ • lookup_order_status(order_id)                    │    │
│  │ • lookup_customer(email)                           │    │
│  │ • classify_ticket_category(text)                   │    │
│  │ • check_refund_eligibility(order_id)               │    │
│  └────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
       │
       ▼
┌──────────────────┐
│ triage_results.  │  ← Output: Category + Draft Reply for each
│    json          │
└──────────────────┘
```

---

## 🔄 Multi-Turn Loop Flow

### Example: Refund Request Ticket

**Ticket T002:**
> Subject: "Request refund for cancelled order"  
> Body: "I cancelled my laptop stand order B200 and want to know when I'll get my money back."  
> Order ID: B200

**Processing Flow:**

```
┌─────────────────────────────────────────────────────────────┐
│ ROUND 1: Initial Analysis                                   │
└─────────────────────────────────────────────────────────────┘

Agent receives ticket
  ↓
Agent thinks: "I need to classify this ticket first"
  ↓
Tool Call: classify_ticket_category(text="Request refund for cancelled order...")
  ↓
Result: {"category": "billing", "confidence": "high"}
  ↓
Continue to Round 2...

┌─────────────────────────────────────────────────────────────┐
│ ROUND 2: Gather Order Details                               │
└─────────────────────────────────────────────────────────────┘

Agent thinks: "I need order details to help with refund"
  ↓
Tool Call: lookup_order_status(order_id="B200")
  ↓
Result: {"found": True, "status": "cancelled", "item": "Laptop stand"}
  ↓
Continue to Round 3...

┌─────────────────────────────────────────────────────────────┐
│ ROUND 3: Check Refund Eligibility                           │
└─────────────────────────────────────────────────────────────┘

Agent thinks: "System prompt says ALWAYS check refund eligibility"
  ↓
Tool Call: check_refund_eligibility(order_id="B200")
  ↓
Result: {"eligible": False, "reason": "Order already cancelled, refund will be processed automatically"}
  ↓
Continue to Round 4...

┌─────────────────────────────────────────────────────────────┐
│ ROUND 4: Generate Final Response                            │
└─────────────────────────────────────────────────────────────┘

Agent thinks: "I have all the information I need"
  ↓
No tool calls this round
  ↓
Returns final text:
  "Category: billing
   Draft Reply: Thank you for contacting us about order B200. 
   Your cancellation was processed successfully, and your refund 
   will be automatically processed within 5-7 business days..."
  ↓
DONE! (4 rounds total)
```

---

## 🧩 Component Responsibilities

### 1. **triage_agent.py** (Orchestrator)

**Job:** Manage the conversation loop

```python
while round < MAX_ROUNDS:
    # Send request to Gemini
    response = gemini.create(...)
    
    # Check if done
    if no_tool_calls_in_response:
        return final_answer
    
    # Execute tools
    for tool_call in response.tool_calls:
        result = run_tool(tool_call)
        log(tool_call, result)
    
    # Send results back
    round += 1
```

**Responsibilities:**
- Load tickets from JSON
- Call Gemini API
- Execute requested tools
- Log everything
- Detect when agent is done
- Enforce safety cap

---

### 2. **tools.py** (Tool Library)

**Job:** Provide functions the agent can call

**Tool Structure:**
```python
# 1. The actual Python function
def lookup_order_status(order_id: str) -> dict:
    # ... implementation
    return {"found": True, "status": "shipped", ...}

# 2. The schema (tells AI about the function)
{
    "name": "lookup_order_status",
    "description": "Look up the current shipping status...",
    "parameters": {...}
}

# 3. Registration
TOOL_FUNCTIONS = {
    "lookup_order_status": lookup_order_status
}
```

**Responsibilities:**
- Define tool functions
- Define tool schemas
- Handle errors gracefully
- Return structured data

---

### 3. **Google Gemini API** (The Brain)

**Job:** Decide which tools to call and when

**Input:**
- Ticket text
- System instruction (agent's role)
- Tool schemas (what tools exist)
- Previous tool results (from earlier rounds)

**Output:**
- Tool calls to make (name + arguments)
- OR final text response (when done)

**The API does NOT:**
- Execute tools (you do that)
- Have access to your data (you provide it via tools)
- Remember previous tickets (each is independent)

---

### 4. **tickets.json** (Test Data)

**Job:** Provide realistic test cases

**Ticket Types:**
- **Simple:** Only need 1 tool
- **Complex:** Need 2-3 tools chained
- **Edge cases:** Missing order ID, invalid email, etc.

---

## 📊 Data Flow Diagram

```
Ticket Data
    ↓
[triage_agent.py]
    ↓
Sends: Ticket + System Prompt + Tool Schemas
    ↓
    ↓ ──────────────────────────────────────────┐
    ↓                                            │
[Gemini API]                                     │
    ↓                                            │
Decides: "Call classify_ticket_category"        │
    ↓                                            │
Returns: Tool call request                       │
    ↓                                            │
[triage_agent.py]                                │
    ↓                                            │
Executes: classify_ticket_category()            │
    ↓                                            │
Gets result from [tools.py]                      │
    ↓                                            │
Sends: Tool result back ─────────────────────────┘
    ↓
[Gemini API]
    ↓
Decides: "Call lookup_order_status"
    ↓
(Repeat loop until no more tool calls)
    ↓
[Gemini API]
    ↓
Returns: Final draft reply (no tool calls)
    ↓
[triage_agent.py]
    ↓
Saves to triage_results.json
```

---

## 🎯 Why Multi-Turn Matters

### Single-Turn (Week 1):
```
Question → Tool Call → Answer
```
**Limitation:** Can only use ONE tool

### Multi-Turn (Week 2):
```
Ticket → Tool 1 → Tool 2 → Tool 3 → Answer
```
**Advantage:** Agent can CHAIN tools to gather complete context

**Real-World Example:**

**Customer:** "I want a refund for my order"

**Single-turn agent:**
- Can only call ONE tool
- Has to guess which tool is most important
- Might not have enough info to give good answer

**Multi-turn agent:**
1. Classify ticket → "billing"
2. Look up order → "Order A123, delivered"
3. Check refund eligibility → "Eligible, 30-day window"
4. Draft comprehensive reply with all facts

---

## 🛡️ Safety Mechanisms

### 1. Safety Cap (MAX_ROUNDS = 5)

**Without safety cap:**
```
Agent gets confused
  → Calls tool
  → Doesn't understand result
  → Calls same tool again
  → Still confused
  → Calls again...
  → INFINITE LOOP! 💥
```

**With safety cap:**
```
Round 1, 2, 3, 4, 5...
  → Hit MAX_ROUNDS
  → Log warning
  → Return error
  → ✅ System stays stable
```

### 2. Error Handling

**Tool execution errors:**
```python
try:
    result = function(**arguments)
except Exception as exc:
    return {"error": str(exc)}
```

**API errors:**
```python
try:
    response = client.interactions.create(...)
except Exception as e:
    log_error(e)
    return fallback_response
```

---

## 🔍 Debugging Tips

### How to debug agent behavior:

1. **Check tool call logs**
   - Which tools were called?
   - What arguments were passed?
   - What did they return?

2. **Check round count**
   - Only 1-2 rounds? Agent might be stopping too early
   - Hitting 5 rounds? Agent is confused

3. **Check system prompt**
   - Is it clear what tools to use?
   - Does it explain when to call each tool?

4. **Check tool descriptions**
   - Are they specific enough?
   - Do they clearly state what parameters are needed?

### Common Issues:

**Agent stops too early:**
- System prompt isn't explicit enough
- Add: "ALWAYS check X before responding about Y"

**Agent loops unnecessarily:**
- Tool descriptions are vague
- Refine descriptions to be more specific

**Wrong tool called:**
- Tool name is misleading
- Description doesn't match what tool actually does

---

This architecture powers real AI agents in production! 🚀
