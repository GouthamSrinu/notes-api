"""Module 1, step 1: the raw API call every chat app/agent is built on.

Run from the notes-api project root with the venv active:
    python -m scripts.module1_raw_call
"""

from openai import OpenAI

from app.core.config import get_settings

settings = get_settings()

# The OpenAI SDK doesn't know or care that "base_url" points at our own
# LiteLLM proxy instead of api.openai.com -- it only needs the URL shape to
# match, which LiteLLM guarantees.
client = OpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
)

response = client.chat.completions.create(
    model="qwen2.5-agent",
    messages=[
        {"role": "user", "content": "In one sentence, what is a tool-calling loop?"},
    ],
)

print(response.choices[0].message.content)
