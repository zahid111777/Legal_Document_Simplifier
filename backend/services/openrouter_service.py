import os
import requests
import logging
from dotenv import load_dotenv

# Load .env from backend folder explicitly
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(_env_path, override=True)

logger = logging.getLogger(__name__)

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

print(f"[openrouter_service] ENV loaded from: {_env_path}")
print(f"[openrouter_service] Gemini key: {'SET' if GEMINI_API_KEY and GEMINI_API_KEY.strip() else 'EMPTY'}")
print(f"[openrouter_service] OpenAI key: {'SET' if OPENAI_API_KEY and OPENAI_API_KEY.strip() else 'EMPTY'}")
print(f"[openrouter_service] Groq key: {'SET' if GROQ_API_KEY and GROQ_API_KEY.strip() else 'EMPTY'}")
print(f"[openrouter_service] OpenRouter key: {'SET' if OPENROUTER_API_KEY and OPENROUTER_API_KEY.strip() else 'EMPTY'}")

FREE_MODELS = [
    "meta-llama/llama-3.3-70b-instruct:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-3-27b-it:free",
    "nvidia/nemotron-3-super-120b-a12b:free",
    "minimax/minimax-m2.5:free",
    "inclusionai/ling-2.6-flash:free",
    "google/gemma-4-26b-a4b-it:free",
    "google/gemma-3-12b-it:free",
    "cognitivecomputations/dolphin-mistral-24b-venice-edition:free",
    "nousresearch/hermes-3-llama-3.1-405b:free",
    "meta-llama/llama-3.2-3b-instruct:free",
    "google/gemma-3n-e4b-it:free",
    "google/gemma-3-4b-it:free",
    "google/gemma-3n-e2b-it:free",
    "liquid/lfm-2.5-1.2b-instruct:free",
]


def _use_gemini() -> bool:
    return bool(GEMINI_API_KEY and GEMINI_API_KEY.strip())


def _use_openai() -> bool:
    return bool(OPENAI_API_KEY and OPENAI_API_KEY.strip())


def _use_groq() -> bool:
    return bool(GROQ_API_KEY and GROQ_API_KEY.strip())


def _convert_messages_to_gemini(messages: list) -> tuple:
    """Convert OpenAI-style messages to Gemini format. Returns (system_instruction, contents)."""
    system_text = ""
    contents = []
    for msg in messages:
        if msg["role"] == "system":
            system_text = msg["content"]
        elif msg["role"] == "user":
            if isinstance(msg["content"], str):
                contents.append({"role": "user", "parts": [{"text": msg["content"]}]})
            elif isinstance(msg["content"], list):
                parts = []
                for part in msg["content"]:
                    if part.get("type") == "text":
                        parts.append({"text": part["text"]})
                    elif part.get("type") == "image_url":
                        url = part["image_url"]["url"]
                        if url.startswith("data:"):
                            mime_type = url.split(";")[0].split(":")[1]
                            data = url.split(",")[1]
                            parts.append({"inline_data": {"mime_type": mime_type, "data": data}})
                contents.append({"role": "user", "parts": parts})
        elif msg["role"] == "assistant":
            if isinstance(msg["content"], str):
                contents.append({"role": "model", "parts": [{"text": msg["content"]}]})
    return system_text, contents


def _make_gemini_request(messages: list, temperature: float = 0.3) -> dict:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    system_text, contents = _convert_messages_to_gemini(messages)
    payload = {
        "contents": contents,
        "generationConfig": {"temperature": temperature},
    }
    if system_text:
        payload["systemInstruction"] = {"parts": [{"text": system_text}]}
    headers = {"Content-Type": "application/json"}
    response = requests.post(url, headers=headers, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def _extract_gemini_content(data: dict) -> str:
    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        return ""


def _make_openai_request(messages: list, temperature: float = 0.3) -> dict:
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": OPENAI_MODEL,
        "messages": messages,
        "temperature": temperature,
    }
    response = requests.post(OPENAI_API_URL, headers=headers, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def _make_groq_request(messages: list, temperature: float = 0.3) -> dict:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
    }
    response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def _make_request(model: str, messages: list, temperature: float = 0.3) -> dict:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    response = requests.post(OPENROUTER_API_URL, headers=headers, json=payload, timeout=120)
    response.raise_for_status()
    return response.json()


def call_openrouter(system_prompt: str, user_content: str) -> str:
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]

    # Try Gemini first if key is available
    if _use_gemini():
        try:
            logger.info(f"Trying Gemini model: {GEMINI_MODEL}")
            data = _make_gemini_request(messages, temperature=0.3)
            content = _extract_gemini_content(data)
            if content:
                logger.info(f"Success with Gemini model: {GEMINI_MODEL}")
                return content
        except Exception as e:
            logger.warning(f"Gemini model {GEMINI_MODEL} failed: {e}, falling back to OpenAI/OpenRouter")

    # Try OpenAI if key is available
    if _use_openai():
        try:
            logger.info(f"Trying OpenAI model: {OPENAI_MODEL}")
            data = _make_openai_request(messages, temperature=0.3)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                logger.info(f"Success with OpenAI model: {OPENAI_MODEL}")
                return content
        except Exception as e:
            logger.warning(f"OpenAI model {OPENAI_MODEL} failed: {e}, falling back to Groq/OpenRouter")

    # Try Groq if key is available
    if _use_groq():
        try:
            logger.info(f"Trying Groq model: {GROQ_MODEL}")
            data = _make_groq_request(messages, temperature=0.3)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                logger.info(f"Success with Groq model: {GROQ_MODEL}")
                return content
        except Exception as e:
            logger.warning(f"Groq model {GROQ_MODEL} failed: {e}, falling back to OpenRouter")

    # Fallback to OpenRouter free models
    for model in FREE_MODELS:
        try:
            logger.info(f"Trying model: {model}")
            data = _make_request(model, messages, temperature=0.3)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                logger.info(f"Success with model: {model}")
                return content
        except Exception as e:
            logger.warning(f"Model {model} failed: {e}")
            continue

    raise Exception("All AI models failed. Please try again later.")


def call_openrouter_chat(system_prompt: str, chat_messages: list) -> str:
    messages = [{"role": "system", "content": system_prompt}] + chat_messages

    # Try Gemini first if key is available
    if _use_gemini():
        try:
            logger.info(f"Chat - Trying Gemini model: {GEMINI_MODEL}")
            data = _make_gemini_request(messages, temperature=0.4)
            content = _extract_gemini_content(data)
            if content:
                logger.info(f"Chat - Success with Gemini model: {GEMINI_MODEL}")
                return content
        except Exception as e:
            logger.warning(f"Chat - Gemini model {GEMINI_MODEL} failed: {e}, falling back to OpenAI/OpenRouter")

    # Try OpenAI if key is available
    if _use_openai():
        try:
            logger.info(f"Chat - Trying OpenAI model: {OPENAI_MODEL}")
            data = _make_openai_request(messages, temperature=0.4)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                logger.info(f"Chat - Success with OpenAI model: {OPENAI_MODEL}")
                return content
        except Exception as e:
            logger.warning(f"Chat - OpenAI model {OPENAI_MODEL} failed: {e}, falling back to Groq/OpenRouter")

    # Try Groq if key is available
    if _use_groq():
        try:
            logger.info(f"Chat - Trying Groq model: {GROQ_MODEL}")
            data = _make_groq_request(messages, temperature=0.4)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                logger.info(f"Chat - Success with Groq model: {GROQ_MODEL}")
                return content
        except Exception as e:
            logger.warning(f"Chat - Groq model {GROQ_MODEL} failed: {e}, falling back to OpenRouter")

    # Fallback to OpenRouter free models
    for model in FREE_MODELS:
        try:
            logger.info(f"Chat - Trying model: {model}")
            data = _make_request(model, messages, temperature=0.4)
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            if content:
                logger.info(f"Chat - Success with model: {model}")
                return content
        except Exception as e:
            logger.warning(f"Chat - Model {model} failed: {e}")
            continue

    raise Exception("All AI models failed. Please try again later.")
