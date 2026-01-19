from flask import Flask, render_template, request, session, jsonify
import requests
import os

app = Flask(__name__)
app.secret_key = "a18d137f14e4937114613e42731da021dc5dbf39e22e7cddec36863277bc77fe"  # Needed for sessions

# =========================
# Configuration
# =========================
API_KEY = os.environ.get("OPENROUTER_API_KEY")  # OR directly put your key here (not recommended)
MODEL = "z-ai/glm-4.5-air:free"
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_TURNS = 6
TEMPERATURE = 0.15
MAX_TOKENS = 1024

SYSTEM_PROMPT = """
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
"""

# =========================
# Helper functions
# =========================
def get_memory():
    if "messages" not in session:
        session["messages"] = [{"role": "system", "content": SYSTEM_PROMPT}]
    return session["messages"]

def trim_memory(msgs):
    system = msgs[0]
    convo = msgs[1:]
    if len(convo) > MAX_TURNS * 2:
        convo = convo[-MAX_TURNS*2:]
    return [system] + convo

# =========================
# Routes
# =========================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message", "")
    if not user_input:
        return jsonify({"error": "No message provided"}), 400

    messages = get_memory()
    messages.append({"role": "user", "content": user_input})
    messages = trim_memory(messages)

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
        assistant_reply = data["choices"][0]["message"]["content"]
    except Exception as e:
        assistant_reply = f"[Error: {e}]"

    # Update session memory
    messages.append({"role": "assistant", "content": assistant_reply})
    session["messages"] = messages

    return jsonify({"reply": assistant_reply})

if __name__ == "__main__":
    app.run(debug=True)
