import os
import json
import logging
import requests
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("NoticeDeskLLM")

# Supported active Gemini models in order of priority
GEMINI_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-3.8-flash",
    "gemini-pro-latest"
]


def call_llm_for_analysis(
    notice_text: str,
    retrieved_contexts: List[Dict[str, Any]],
    language: str = "en"
) -> Optional[Dict[str, Any]]:
    """
    Calls a real LLM API (Gemini via REST / SDK or OpenAI) with grounded RAG context.
    Returns structured JSON matching the NoticeAnalysisResponse schema, or None if no API key is configured.
    """
    gemini_key = os.environ.get("GEMINI_API_KEY")
    openai_key = os.environ.get("OPENAI_API_KEY")

    if not gemini_key and not openai_key:
        logger.info("No GEMINI_API_KEY or OPENAI_API_KEY found in environment. Operating in offline rule-engine mode.")
        return None

    # Format the grounding context
    context_str = ""
    for idx, doc in enumerate(retrieved_contexts, 1):
        context_str += f"\n--- STATUTORY SOURCE {idx} ---\n"
        context_str += f"Source Act/Rules: {doc.get('source')}\n"
        context_str += f"Section/Rule: {doc.get('section')}\n"
        context_str += f"Official Form: {doc.get('form', 'N/A')}\n"
        context_str += f"Statutory Response Deadline: {doc.get('deadline_days', 'N/A')} days\n"
        context_str += f"Official Gazette URL: {doc.get('url')}\n"
        context_str += f"Legal Summary: {doc.get('summary')}\n"

    system_prompt = (
        "You are NoticeDesk, an expert Indian GST legal intelligence engine for small business owners.\n"
        "Your task is to analyze the user's GST notice and return a grounded, structured legal breakdown.\n\n"
        "CRITICAL LEGAL INVARIANTS:\n"
        "1. GROUNDING INVARIANT: Every section, rule, and deadline MUST be grounded in the provided SOURCE context.\n"
        "   - Rule 88C intimates GSTR-1 vs GSTR-3B liability mismatch in Form GST DRC-01B.\n"
        "   - Rule 88D intimates GSTR-2B vs GSTR-3B ITC mismatch in Form GST DRC-01C.\n"
        "   - Rule 142B intimates Section 79 recovery in Form GST DRC-01D if earlier intimations are unaddressed.\n"
        "   - If the user query is outside GST (e.g. personal Income Tax, TDS salary, passport, municipal property tax), set 'escalate_to_ca': true.\n"
        "   - If a specific calendar date or deadline is stated in the user notice, extract it for 'statutory_deadline.date'.\n"
        "2. OUTPUT FORMAT: Return ONLY valid JSON with keys:\n"
        "   - verdict: 1-line clear verdict in the requested language\n"
        "   - notice_type: Formal name of the notice (e.g. Form GST DRC-01C, Form GST ASMT-10)\n"
        "   - statutory_deadline: { date: 'YYYY-MM-DD' or null, days_remaining: integer, urgency: 'high'|'medium'|'low' }\n"
        "   - plain_summary: 2-3 sentence explanation in plain language a shopkeeper understands\n"
        "   - action_checklist: array of strings (ordered action steps)\n"
        "   - required_documents: array of strings (commercial & accounting proofs needed)\n"
        "   - draft_reply: formal, courteous legal reply letter ready to submit to the GST officer\n"
        "   - citations: array of { act: string, section_or_rule: string, url: string, quoted_passage: string }\n"
        "   - confidence_score: float between 0.0 and 1.0\n"
        "   - escalate_to_ca: boolean\n"
        "   - escalation_reason: string or null\n"
        "   - language: requested language code ('en', 'ta', or 'hi')\n"
        f"Target language: {language} ('ta' = Tamil, 'hi' = Hindi, 'en' = English)."
    )

    user_prompt = f"VERIFIED CBIC SOURCES:\n{context_str}\n\nUSER'S GST NOTICE:\n{notice_text}"

    # Try Gemini API via REST (robust, fast, avoids SDK version deprecation issues)
    if gemini_key:
        for model_name in GEMINI_MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_key}"
            headers = {"Content-Type": "application/json"}
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{system_prompt}\n\n{user_prompt}"}
                        ]
                    }
                ],
                "generationConfig": {
                    "responseMimeType": "application/json"
                }
            }

            try:
                response = requests.post(url, headers=headers, json=payload, timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        text_content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                        parsed = json.loads(text_content)
                        logger.info(f"Successfully generated grounded response using {model_name}")
                        return parsed
                elif response.status_code == 429:
                    logger.warning(f"Rate limit hit on {model_name}, trying fallback candidate...")
                    continue
                else:
                    logger.warning(f"Model {model_name} returned status {response.status_code}: {response.text[:120]}")
            except Exception as e:
                logger.error(f"Error calling {model_name}: {e}")
                continue

    # Try OpenAI API if key is present
    if openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            parsed = json.loads(response.choices[0].message.content)
            logger.info("Successfully analyzed notice via live OpenAI API")
            return parsed
        except Exception as e:
            logger.error(f"OpenAI API invocation error: {e}")

    return None
