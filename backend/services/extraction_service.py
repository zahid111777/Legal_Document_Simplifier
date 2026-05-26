import os
import base64
import pdfplumber
from docx import Document as DocxDocument
import requests
import logging
from dotenv import load_dotenv

# Load .env from backend folder explicitly
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(_env_path)

logger = logging.getLogger(__name__)

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_VISION_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_VISION_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Vision-capable free models for OCR (confirmed to support image input)
VISION_MODELS = [
    "google/gemma-3-12b-it:free",
    "google/gemma-3-27b-it:free",
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
    "google/gemma-3-4b-it:free",
]


def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")

    # If text is too short, assume scanned PDF
    if len(text.strip()) < 50:
        logger.info("PDF text too short, scanned PDF detected — vision OCR not supported for PDFs")

    return text.strip()


def extract_text_from_docx(file_path: str) -> str:
    try:
        doc = DocxDocument(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        return ""


def extract_text_from_txt(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        logger.error(f"TXT extraction error: {e}")
        return ""


def extract_text_from_image(file_path: str) -> str:
    """Use OpenAI or OpenRouter vision model to extract text from an image — no local OCR needed."""
    try:
        with open(file_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")

        ext = os.path.splitext(file_path)[1].lower()
        mime_map = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
        mime_type = mime_map.get(ext, "image/png")

        system_prompt = (
            "You are an OCR assistant. Extract ALL text from this image exactly as it appears. "
            "Return ONLY the extracted text, nothing else. Preserve the original formatting, "
            "line breaks, and structure as much as possible."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": [
                {"type": "text", "text": "Extract all text from this image. Return only the raw text content."},
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{image_data}"}}
            ]}
        ]

        # Try Gemini first if key is available
        if GEMINI_API_KEY and GEMINI_API_KEY.strip():
            try:
                logger.info(f"OCR - Trying Gemini model: {GEMINI_MODEL}")
                gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
                # Convert messages to Gemini format
                gemini_parts = []
                for part in messages[1]["content"]:
                    if part.get("type") == "text":
                        gemini_parts.append({"text": part["text"]})
                    elif part.get("type") == "image_url":
                        url = part["image_url"]["url"]
                        if url.startswith("data:"):
                            img_mime = url.split(";")[0].split(":")[1]
                            img_data = url.split(",")[1]
                            gemini_parts.append({"inline_data": {"mime_type": img_mime, "data": img_data}})
                gemini_payload = {
                    "contents": [{"role": "user", "parts": gemini_parts}],
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "generationConfig": {"temperature": 0.1},
                }
                response = requests.post(
                    gemini_url,
                    headers={"Content-Type": "application/json"},
                    json=gemini_payload,
                    timeout=60,
                )
                response.raise_for_status()
                content = response.json().get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                if content and len(content.strip()) > 10:
                    logger.info(f"OCR - Success with Gemini model: {GEMINI_MODEL}")
                    return content.strip()
            except Exception as e:
                logger.warning(f"OCR - Gemini model {GEMINI_MODEL} failed: {e}, falling back to OpenAI/OpenRouter")

        # Try OpenAI if key is available
        if OPENAI_API_KEY and OPENAI_API_KEY.strip():
            try:
                logger.info(f"OCR - Trying OpenAI model: {OPENAI_VISION_MODEL}")
                openai_headers = {
                    "Authorization": f"Bearer {OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                }
                response = requests.post(
                    OPENAI_API_URL,
                    headers=openai_headers,
                    json={"model": OPENAI_VISION_MODEL, "messages": messages, "temperature": 0.1},
                    timeout=60,
                )
                response.raise_for_status()
                content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
                if content and len(content.strip()) > 10:
                    logger.info(f"OCR - Success with OpenAI model: {OPENAI_VISION_MODEL}")
                    return content.strip()
            except Exception as e:
                logger.warning(f"OCR - OpenAI model {OPENAI_VISION_MODEL} failed: {e}, falling back to Groq/OpenRouter")

        # Try Groq if key is available
        if GROQ_API_KEY and GROQ_API_KEY.strip():
            try:
                logger.info(f"OCR - Trying Groq model: {GROQ_VISION_MODEL}")
                groq_headers = {
                    "Authorization": f"Bearer {GROQ_API_KEY}",
                    "Content-Type": "application/json",
                }
                response = requests.post(
                    GROQ_API_URL,
                    headers=groq_headers,
                    json={"model": GROQ_VISION_MODEL, "messages": messages, "temperature": 0.1},
                    timeout=60,
                )
                response.raise_for_status()
                content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
                if content and len(content.strip()) > 10:
                    logger.info(f"OCR - Success with Groq model: {GROQ_VISION_MODEL}")
                    return content.strip()
            except Exception as e:
                logger.warning(f"OCR - Groq model {GROQ_VISION_MODEL} failed: {e}, falling back to OpenRouter")

        # Fallback to OpenRouter vision models
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        }

        for model in VISION_MODELS:
            try:
                logger.info(f"OCR - Trying vision model: {model}")
                response = requests.post(
                    OPENROUTER_API_URL,
                    headers=headers,
                    json={"model": model, "messages": messages, "temperature": 0.1},
                    timeout=60,
                )
                response.raise_for_status()
                content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
                if content and len(content.strip()) > 10:
                    logger.info(f"OCR - Success with model: {model}")
                    return content.strip()
            except Exception as e:
                logger.warning(f"OCR - Model {model} failed: {e}")
                continue

        logger.error("All vision models failed for OCR")
        return ""

    except Exception as e:
        logger.error(f"Image OCR error: {e}")
        return ""


def extract_text(file_path: str, file_type: str) -> str:
    if file_type == "pdf":
        return extract_text_from_pdf(file_path)
    elif file_type == "docx":
        return extract_text_from_docx(file_path)
    elif file_type == "txt":
        return extract_text_from_txt(file_path)
    elif file_type == "image":
        return extract_text_from_image(file_path)
    else:
        return ""


def get_file_type(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        return "pdf"
    elif ext == ".docx":
        return "docx"
    elif ext == ".txt":
        return "txt"
    elif ext in [".png", ".jpg", ".jpeg"]:
        return "image"
    else:
        return ""


ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
