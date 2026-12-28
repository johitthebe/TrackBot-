# Order Status Agent

An order lookup system using Google Gemini's function calling API.

## How it works

With function calling, you describe your functions to the model, and it can reply with a structured request like "run `lookup_order_status` with `order_id="A123"`" instead of guessing an answer.

The script flow:
1. Send the question and tool schemas to the model
2. Model replies with a `function_call` step containing tool name and arguments
3. Script runs the matching Python function
4. Script sends the output back as a `function_result`
5. Model writes a final answer based on that result

Steps 2-4 repeat if the model needs another tool.

## Setup

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey), then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your key:
```
GEMINI_API_KEY=your_key_here
```

## Run

```bash
python main.py
python main.py "Where is order Z999?"
python main.py "Who is maya@example.com, and what is the status of their orders?"
```

Raw API responses are printed to show the function calling flow.

## Files

- `tools.py`: order data, tool functions and their schemas
- `main.py`: main loop connecting the model to the tools
