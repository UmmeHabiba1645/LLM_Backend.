import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from groq import Groq

app = Flask(__name__)

# Allow your Netlify frontend to call this API.
# For production, you can replace "*" with your Netlify domain.
CORS(app, resources={r"/*": {"origins": "*"}})

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

if not GROQ_API_KEY:
    print("WARNING: GROQ_API_KEY is not set.")

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

SYSTEM_PROMPT = """You are Nova AI, a helpful, professional AI assistant.
Answer clearly and naturally. Use simple formatting when useful.
If the user asks for code, provide practical code and brief instructions.
Do not claim to have performed actions you cannot perform."""

@app.get("/")
def home():
    return jsonify({
        "status": "online",
        "message": "Nova AI Groq API is running"
    })

@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "groq_configured": bool(GROQ_API_KEY),
        "model": GROQ_MODEL
    })

@app.post("/chat")
def chat():
    if not client:
        return jsonify({"error": "GROQ_API_KEY is not configured on the server."}), 500

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Message is required."}), 400

    # Optional conversation history from the frontend.
    history = data.get("messages", [])
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if isinstance(history, list):
        for item in history[-12:]:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            content = item.get("content")
            if role in ("user", "assistant") and isinstance(content, str) and content.strip():
                messages.append({"role": role, "content": content.strip()})

    # Ensure the latest user message is present.
    if not messages or messages[-1].get("content") != message:
        messages.append({"role": "user", "content": message})

    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1200,
        )

        answer = completion.choices[0].message.content or ""
        return jsonify({
            "response": answer,
            "model": GROQ_MODEL
        })

    except Exception as exc:
        print("Groq error:", repr(exc))
        return jsonify({
            "error": "The AI service could not generate a response.",
            "details": str(exc)
        }), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
