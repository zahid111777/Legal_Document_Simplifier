import json
import logging
from sqlalchemy.orm import Session
from models.document import Document
from models.analysis import AnalysisResult
from services.openrouter_service import call_openrouter

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = """You are a legal document analyst. Read the following contract and write a simple, clear summary in plain English using bullet points. Avoid all legal jargon. Write as if explaining to someone with no legal knowledge. Each bullet point should cover one key aspect of the document. Keep it concise — maximum 10 bullet points."""

RISKS_PROMPT = """You are a legal risk analyst. Analyze the following contract and identify every clause that could be unfair, risky, or harmful to the signing party. For each risky clause, return a JSON array with objects containing:
- "clause": the exact quoted text from the document
- "explanation": why this clause is risky, explained in simple language
- "severity": "LOW" or "MEDIUM" or "HIGH"

Look specifically for: auto-renewal traps, liability waivers, intellectual property grabs, non-compete clauses, arbitration clauses, penalty clauses, one-sided termination rights, data usage permissions, and hidden fees.

If no risky clauses are found, return an empty array: []

Return ONLY valid JSON. No explanation text outside the JSON."""

OBLIGATIONS_PROMPT = """You are a legal document analyst. Extract all obligations, responsibilities, and restrictions for each party mentioned in this contract. Return a JSON array with objects containing:
- "party": the name or role of the party (e.g., "Tenant", "Landlord", "Employee", "Company")
- "obligations": an array of strings, each describing one obligation in plain English

Return ONLY valid JSON. No explanation text outside the JSON."""

DATES_PROMPT = """You are a legal document analyst. Extract all dates, deadlines, notice periods, renewal windows, and time-sensitive clauses from this document. Return a JSON array with objects containing:
- "event": what the date or deadline is for
- "date_or_timeframe": the specific date or time period mentioned
- "consequence_if_missed": what happens if this deadline is missed (if stated, otherwise "Not specified")

If no dates or deadlines are found, return an empty array: []

Return ONLY valid JSON. No explanation text outside the JSON."""

QUESTIONS_PROMPT = """You are a legal advisor helping someone review a contract before signing. Based on this document, generate exactly 5 important questions the signing party should ask before agreeing. Focus on:
- Ambiguities or vague language
- Missing terms or protections
- Potential disputes
- Unclear financial obligations
- Exit conditions

Return a JSON array of 5 strings, each being one question.

Return ONLY valid JSON. No explanation text outside the JSON."""


def _truncate_text(text: str, max_words: int = 6000) -> str:
    words = text.split()
    if len(words) > max_words:
        return " ".join(words[:max_words]) + "\n\n[Note: Analysis covers the first portion of your document due to length.]"
    return text


def _parse_json_response(raw: str) -> list:
    """Try to parse JSON from the response, handling cases where the model wraps it in markdown."""
    cleaned = raw.strip()

    # Remove markdown code fences if present
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to find JSON array in the text
        start = cleaned.find("[")
        end = cleaned.rfind("]")
        if start != -1 and end != -1:
            try:
                return json.loads(cleaned[start:end + 1])
            except json.JSONDecodeError:
                pass
        return []


def save_result(db: Session, document_id: int, pass_type: str, result_data: str):
    result = AnalysisResult(
        document_id=document_id,
        pass_type=pass_type,
        result_json=result_data
    )
    db.add(result)
    db.commit()


def calculate_risk_score(risks_json: list) -> int:
    score = 0
    for clause in risks_json:
        severity = clause.get("severity", "LOW").upper()
        if severity == "HIGH":
            score += 20
        elif severity == "MEDIUM":
            score += 10
        elif severity == "LOW":
            score += 5
    return min(score, 100)


def run_full_analysis(document_id: int, extracted_text: str, db: Session) -> int:
    text = _truncate_text(extracted_text)

    # Pass 1 — Summary
    logger.info(f"Document {document_id}: Running summary pass")
    summary = call_openrouter(SUMMARY_PROMPT, text)
    save_result(db, document_id, "summary", summary)

    # Pass 2 — Risks
    logger.info(f"Document {document_id}: Running risks pass")
    risks_raw = call_openrouter(RISKS_PROMPT, text)
    risks_json = _parse_json_response(risks_raw)
    save_result(db, document_id, "risks", json.dumps(risks_json))

    # Pass 3 — Obligations
    logger.info(f"Document {document_id}: Running obligations pass")
    obligations_raw = call_openrouter(OBLIGATIONS_PROMPT, text)
    obligations_json = _parse_json_response(obligations_raw)
    save_result(db, document_id, "obligations", json.dumps(obligations_json))

    # Pass 4 — Dates
    logger.info(f"Document {document_id}: Running dates pass")
    dates_raw = call_openrouter(DATES_PROMPT, text)
    dates_json = _parse_json_response(dates_raw)
    save_result(db, document_id, "dates", json.dumps(dates_json))

    # Pass 5 — Questions
    logger.info(f"Document {document_id}: Running questions pass")
    questions_raw = call_openrouter(QUESTIONS_PROMPT, text)
    questions_json = _parse_json_response(questions_raw)
    save_result(db, document_id, "questions", json.dumps(questions_json))

    # Calculate risk score
    risk_score = calculate_risk_score(risks_json)

    # Update document
    doc = db.query(Document).filter(Document.id == document_id).first()
    if doc:
        doc.risk_score = risk_score
        doc.is_analyzed = True
        db.commit()

    logger.info(f"Document {document_id}: Analysis complete. Risk score: {risk_score}")
    return risk_score
