"""Order status lookup using Gemini function calling."""

import json
import os
import sys

from dotenv import load_dotenv
from google import genai

from tools import TOOL_FUNCTIONS, TOOL_SCHEMAS

DEFAULT_MODEL = "gemini-2.0-flash-exp"
DEFAULT_QUESTION = "What's the status of order A123?"
MAX_ROUNDS = 5

SYSTEM_INSTRUCTION = (
    "You are an order support assistant. Use the tools for any order or customer "
    "question. Report only what the tools return. If a tool says something was not "
    "found, say so plainly and do not guess."
)


def run_tool(name: str, arguments: dict) -> dict:
    """Execute the requested tool function."""
    function = TOOL_FUNCTIONS.get(name)
    if function is None:
        return {"error": f"Unknown tool: {name}"}
    try:
        return function(**arguments)
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def ask(client, question: str, model: str = DEFAULT_MODEL) -> str:
    next_input = question
    previous_id = None

    for round_number in range(1, MAX_ROUNDS + 1):
        request = {
            "model": model,
            "input": next_input,
            "tools": TOOL_SCHEMAS,
            "system_instruction": SYSTEM_INSTRUCTION,
        }
        if previous_id:
            request["previous_interaction_id"] = previous_id
        response = client.interactions.create(**request)

        print(f"\n--- Raw response {round_number} ---")
        print(response.model_dump_json(indent=2, exclude_none=True))

        calls = [step for step in response.steps or [] if step.type == "function_call"]
        if not calls:
            return response.output_text

        next_input = []
        for call in calls:
            result = run_tool(call.name, call.arguments)
            print(f"\n[tool call]   {call.name}({call.arguments})")
            print(f"[tool result] {result}")
            next_input.append(
                {
                    "type": "function_result",
                    "name": call.name,
                    "call_id": call.id,
                    "result": [{"type": "text", "text": json.dumps(result)}],
                }
            )
        previous_id = response.id
        print("\n[Sending tool result back to model...]")

    raise RuntimeError(f"No final answer after {MAX_ROUNDS} rounds")


def main() -> None:
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        sys.exit("GEMINI_API_KEY is missing. Copy .env.example to .env and add your key.")

    question = " ".join(sys.argv[1:]) or DEFAULT_QUESTION
    client = genai.Client(api_key=api_key)
    answer = ask(client, question, os.getenv("GEMINI_MODEL") or DEFAULT_MODEL)
    print(f"\n=== Final answer ===\n{answer}")


if __name__ == "__main__":
    main()
