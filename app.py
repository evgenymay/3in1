from flask import Flask, request, jsonify
import requests

app = Flask(__name__)


def call_openai(query: str, api_key: str):
    if not api_key:
        return {"ok": False, "text": "Missing API key"}
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": query}],
            },
            timeout=60,
        )
        if resp.status_code != 200:
            return {"ok": False, "text": f"HTTP {resp.status_code}: {resp.text[:300]}"}
        data = resp.json()
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return {"ok": True, "text": text or "Empty response"}
    except Exception as e:
        return {"ok": False, "text": str(e)}


def call_claude(query: str, api_key: str):
    if not api_key:
        return {"ok": False, "text": "Missing API key"}
    try:
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json={
                "model": "claude-3-5-haiku-latest",
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": query}],
            },
            timeout=60,
        )
        if resp.status_code != 200:
            return {"ok": False, "text": f"HTTP {resp.status_code}: {resp.text[:300]}"}
        data = resp.json()
        text = ""
        content = data.get("content", [])
        if content and isinstance(content, list):
            text = content[0].get("text", "")
        return {"ok": True, "text": text or "Empty response"}
    except Exception as e:
        return {"ok": False, "text": str(e)}


def call_deepseek(query: str, api_key: str):
    if not api_key:
        return {"ok": False, "text": "Missing API key"}
    try:
        resp = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": query}],
            },
            timeout=60,
        )
        if resp.status_code != 200:
            return {"ok": False, "text": f"HTTP {resp.status_code}: {resp.text[:300]}"}
        data = resp.json()
        text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return {"ok": True, "text": text or "Empty response"}
    except Exception as e:
        return {"ok": False, "text": str(e)}


@app.route("/ask", methods=["POST"])
def ask():
    body = request.get_json(silent=True) or {}
    query = (body.get("query") or "").strip()
    api_keys = body.get("apiKeys") or {}

    if not query:
        return jsonify({
            "gpt": {"ok": False, "text": "Missing query"},
            "claude": {"ok": False, "text": "Missing query"},
            "deepseek": {"ok": False, "text": "Missing query"},
        }), 400

    result = {
        "gpt": call_openai(query, api_keys.get("gpt", "")),
        "claude": call_claude(query, api_keys.get("claude", "")),
        "deepseek": call_deepseek(query, api_keys.get("deepseek", "")),
    }
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
