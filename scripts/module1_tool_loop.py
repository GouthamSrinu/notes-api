"""Module 1, step 2: a hand-built tool-calling loop.

Run from the notes-api project root with the venv active:
    python -m scripts.module1_tool_loop
"""

import json
from datetime import datetime, timezone

import openai
from openai import OpenAI

from app.core.config import get_settings

settings = get_settings()

client = OpenAI(
    base_url=settings.nvidia_base_url,
    api_key=settings.nvidia_api_key,
)


def get_current_time() -> str:
    return datetime.now(timezone.utc).isoformat()


# This schema is the model's *only* window into what get_current_time does --
# it never sees the Python source below, just this name/description/parameters.
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time in UTC.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    }
]

messages = [
    {"role": "system", "content": "When you receive a tool result, answer the user's question in a natural sentence using that data -- never just repeat the raw tool output."},
    {"role": "user", "content": "What time is it right now, in IST?"}]

# The actual loop: keep calling the model as long as it keeps asking for
# tools. max_iterations exists because a confused model (smaller models
# especially) can otherwise re-request the same tool forever -- this cap is
# what turns "might loop infinitely" into "gives up gracefully".
max_iterations = 25
for iteration in range(max_iterations):
    try:
        response = client.chat.completions.create(
            model="z-ai/glm-5.2",
            messages=messages,
            tools=tools,
        )
    except openai.RateLimitError as e:
        # The parsed error body is minimal ({'status': 429, 'title': ...}) --
        # the actual limit/reset details (if NVIDIA sends any) live in the
        # raw response headers instead.
        print("Rate limited. Response headers:")
        print(dict(e.response.headers))
        raise
    message = response.choices[0].message

    if not message.tool_calls:
        print(message.content)
        break

    messages.append(message)
    for tool_call in message.tool_calls:
        if tool_call.function.name == "get_current_time":
            result = json.dumps({"current_time_utc": get_current_time()})
        else:
            result = json.dumps({"error": f"Unknown tool: {tool_call.function.name}"})

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            }
        )
else:
    print(f"Gave up after {max_iterations} iterations -- model kept requesting tools.")
