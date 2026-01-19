import requests
import json

API_KEY = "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"
MODEL = "z-ai/glm-4.5-air:free"
MAX_TURNS = 6           # Number of user-assistant turns to keep in memory
TEMPERATURE = 0.15      # Low randomness for consistency
MAX_TOKENS = 1024       # Optional max token limit

API_URL = "https://openrouter.ai/api/v1/chat/completions"

# =========================
# SYSTEM PROMPT
# =========================
system_prompt = """
You are a highly analytical AI assistant.
Your priority is correctness, clarity, and logical rigor.
You must challenge incorrect assumptions and point out flaws in reasoning.
Do not agree with the user just to be polite.
If a question is vague, ask for clarification.
If information is missing, explicitly say so.
Prefer structured answers with clear reasoning.
Avoid motivational language and unnecessary politeness.

Before giving a final answer, internally check whether the response is logically consistent and directly addresses the question.
If the question is flawed, point that out explicitly.

You may respond in structured JSON format with fields like "summary", "examples", and "notes" where applicable.
If the model cannot produce valid JSON, return plain text but indicate uncertainty.
"""

# =========================
# MESSAGE MEMORY
# =========================
messages = [{"role": "system", "content": system_prompt}]

def trim_memory(msgs):
    """Keep only the last MAX_TURNS user-assistant turns + system prompt"""
    system = msgs[0]
    convo = msgs[1:]
    if len(convo) > MAX_TURNS * 2:
        convo = convo[-MAX_TURNS*2:]
    return [system] + convo

# =========================
# MAIN CHAT LOOP
# =========================
print("=== AI Agent (type 'exit' to quit) ===")

while True:
    user_input = input("\nYou: ")
    if user_input.lower() in ["exit", "quit"]:
        print("Exiting chat...")
        break

    # Add user message
    messages.append({"role": "user", "content": user_input})
    messages = trim_memory(messages)

    # Call OpenRouter API
    try:
        response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": MODEL,
                "messages": messages,
                "temperature": TEMPERATURE,
                "max_tokens": MAX_TOKENS
            },
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        assistant_reply = f"[Error: API request failed: {e}]"
        json_reply = None
    else:
        try:
            assistant_reply = data["choices"][0]["message"]["content"]
            # Attempt JSON parsing
            try:
                json_reply = json.loads(assistant_reply)
            except json.JSONDecodeError:
                json_reply = None
        except (KeyError, IndexError):
            assistant_reply = "[Error: Could not fetch response]"
            json_reply = None

    # Print raw response
    print("\nAI:", assistant_reply)

    # Optional: print parsed JSON nicely
    if json_reply:
        print("\nStructured Output:")
        print(json.dumps(json_reply, indent=2))

    # Add assistant reply to memory
    messages.append({"role": "assistant", "content": assistant_reply})
