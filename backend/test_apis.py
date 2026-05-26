"""Quick test for Gemini, OpenAI, and OpenRouter API connectivity."""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

# === Test Gemini ===
print("=" * 50)
print("TESTING GEMINI API")
print("=" * 50)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

if not GEMINI_API_KEY or not GEMINI_API_KEY.strip():
    print("SKIP - No GEMINI_API_KEY set")
else:
    print(f"Key: {GEMINI_API_KEY[:8]}...{GEMINI_API_KEY[-4:]}")
    print(f"Model: {GEMINI_MODEL}")
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{"role": "user", "parts": [{"text": "Say hello in one word."}]}],
            "generationConfig": {"temperature": 0.1},
        }
        resp = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=30)
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            text = resp.json().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
            print(f"Response: {text.strip()}")
            print("RESULT: SUCCESS")
        else:
            print(f"Error: {resp.text[:300]}")
            print("RESULT: FAILED")
    except Exception as e:
        print(f"Error: {e}")
        print("RESULT: FAILED")

# === Test OpenAI ===
print("\n" + "=" * 50)
print("TESTING OPENAI API")
print("=" * 50)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY or not OPENAI_API_KEY.strip():
    print("SKIP - No OPENAI_API_KEY set")
else:
    print(f"Key: {OPENAI_API_KEY[:8]}...{OPENAI_API_KEY[-4:]}")
    print(f"Model: {OPENAI_MODEL}")
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}", "Content-Type": "application/json"},
            json={"model": OPENAI_MODEL, "messages": [{"role": "user", "content": "Say hello in one word."}], "temperature": 0.1},
            timeout=30,
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            text = resp.json().get("choices", [{}])[0].get("message", {}).get("content", "")
            print(f"Response: {text.strip()}")
            print("RESULT: SUCCESS")
        else:
            print(f"Error: {resp.text[:300]}")
            print("RESULT: FAILED")
    except Exception as e:
        print(f"Error: {e}")
        print("RESULT: FAILED")

# === Test OpenRouter ===
print("\n" + "=" * 50)
print("TESTING OPENROUTER API")
print("=" * 50)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

if not OPENROUTER_API_KEY or not OPENROUTER_API_KEY.strip():
    print("SKIP - No OPENROUTER_API_KEY set")
else:
    print(f"Key: {OPENROUTER_API_KEY[:8]}...{OPENROUTER_API_KEY[-4:]}")
    model = "meta-llama/llama-3.3-70b-instruct:free"
    print(f"Model: {model}")
    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENROUTER_API_KEY}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": "Say hello in one word."}], "temperature": 0.1},
            timeout=30,
        )
        print(f"Status: {resp.status_code}")
        if resp.status_code == 200:
            text = resp.json().get("choices", [{}])[0].get("message", {}).get("content", "")
            print(f"Response: {text.strip()}")
            print("RESULT: SUCCESS")
        else:
            print(f"Error: {resp.text[:300]}")
            print("RESULT: FAILED")
    except Exception as e:
        print(f"Error: {e}")
        print("RESULT: FAILED")

print("\n" + "=" * 50)
print("DONE")
print("=" * 50)
