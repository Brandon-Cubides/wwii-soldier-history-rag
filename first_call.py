"""
Your first Claude API call.
Run with: python3 first_call.py
"""

import anthropic

client = anthropic.Anthropic()  # automatically reads ANTHROPIC_API_KEY from your environment

response = client.messages.create(
    model="claude-sonnet-5",   # good balance of quality and cost for this project
    max_tokens=300,
    messages=[
        {
            "role": "user",
            "content": "In three sentences, explain why the printing press mattered for how historians study the centuries after 1450."
        }
    ]
)

print(response.content[0].text)
