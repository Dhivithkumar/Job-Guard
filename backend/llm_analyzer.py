import os
import json
import logging
from typing import Dict, Any, List, Optional
import httpx
from models import SignalItem

logger = logging.getLogger("llm_analyzer")

SYSTEM_PROMPT = """
You are JobGuard AI, an explainable job scam message analysis engine.
Your task is to analyze recruitment messages for fraud, scam indicators, and suspicious context.

STRICT SAFETY & CERTAINTY RULES:
1. Do NOT state that a message is definitively a scam or definitely fraud unless absolute proof exists.
2. Use cautious, objective language such as:
   - "Potentially suspicious"
   - "High-risk indicators detected"
   - "This message warrants verification with official sources"
3. CONTEXT TRAP / ADVISORY DETECTION:
   - If the message is an advisory notice or warning message warning jobseekers *against* scams (e.g., "Genuine agencies will never ask for money or OTPs..."), recognize that the message is educational/advisory. Mark contextual_risk as "LOW" and explain that this is a safety advisory warning against fraud.
4. LEGITIMATE RECRUITMENT NUANCE:
   - Normal interview scheduling with standard deadlines (e.g., "confirm interview by 6 PM today") is routine corporate practice and should NOT be flagged as high risk solely due to time frames.
5. Remember: You are a risk analyzer, NOT an official fraud verification service.

OUTPUT FORMAT REQUIREMENTS:
You MUST return ONLY valid JSON matching this exact JSON schema:
{
  "contextual_risk": "LOW" | "MEDIUM" | "HIGH",
  "summary": "Short 1-sentence summary of contextual findings",
  "explanation": "2-3 sentences explaining the contextual risk, nuances, or why this message is or isn't suspicious",
  "recommendations": [
    "Specific actionable recommendation 1",
    "Specific actionable recommendation 2"
  ]
}
"""

def clean_and_parse_json(text_content: str) -> Optional[Dict[str, Any]]:
    if not text_content:
        return None
    cleaned = text_content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except Exception:
        pass
    try:
        cleaned_ctrl = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', cleaned)
        return json.loads(cleaned_ctrl)
    except Exception:
        pass
    match = re.search(r'\{.*\}', cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
    return None

def analyze_with_llm(message: str, signals: List[SignalItem]) -> Optional[Dict[str, Any]]:
    raw_key = os.getenv("GEMINI_API_KEY") or os.getenv("LLM_API_KEY") or ""
    api_key = raw_key.strip()
    
    if not api_key or len(api_key) < 10 or "your_gemini_api_key" in api_key.lower():
        logger.info("GEMINI_API_KEY not configured or placeholder detected. Using deterministic risk engine fallback.")
        return None

    signal_descriptions = [f"- [{s.severity}] {s.type}: evidence '{s.evidence}'" for s in signals]
    signal_str = "\n".join(signal_descriptions) if signal_descriptions else "None"

    user_prompt = f"""
Analyze the following job/recruitment message:

--- MESSAGE START ---
{message}
--- MESSAGE END ---

DETERMINISTIC RED FLAGS ALREADY DETECTED:
{signal_str}

Evaluate the contextual risk and return JSON containing: contextual_risk, summary, explanation, and recommendations.
"""

    # 1. Attempt using google-genai SDK
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        
        for model_name in ["gemini-3.6-flash"]:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=f"{SYSTEM_PROMPT}\n\n{user_prompt}",
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        temperature=0.2,
                    )
                )
                if response.text:
                    parsed = clean_and_parse_json(response.text)
                    if parsed:
                        return parsed
            except Exception as inner_e:
                logger.warning(f"Gemini SDK model {model_name} failed: {inner_e}")
                continue

    except Exception as sdk_err:
        logger.warning(f"Google GenAI SDK attempt failed: {sdk_err}. Trying REST API fallback...")

    # 2. REST API fallback via httpx if SDK fails
    try:
        for model_name in ["gemini-3.6-flash"]:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{SYSTEM_PROMPT}\n\n{user_prompt}"}
                        ]
                    }
                ],
                "generationConfig": {
                    "response_mime_type": "application/json",
                    "temperature": 0.2
                }
            }

            with httpx.Client(timeout=5.0) as client:
                resp = client.post(url, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    text_content = data['candidates'][0]['content']['parts'][0]['text']
                    parsed = clean_and_parse_json(text_content)
                    if parsed:
                        return parsed
                else:
                    logger.warning(f"Gemini REST API {model_name} error: Status {resp.status_code} - {resp.text[:150]}")
    except Exception as rest_err:
        logger.error(f"Gemini REST API call failed: {rest_err}")

    # 3. OpenRouter API fallback if Gemini API is rate-limited or fails
    openrouter_key = (os.getenv("LLM_API_KEY") or "").strip()
    if openrouter_key.startswith("sk-or-v1-"):
        logger.info("[LLM ANALYZER] Gemini API hit rate limit or unconfigured. Attempting OpenRouter API fallback...")
        try:
            openrouter_url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {openrouter_key}",
                "Content-Type": "application/json"
            }
            or_payload = {
                "model": "google/gemini-2.5-flash",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                "response_format": {"type": "json_object"},
                "max_tokens": 2000,
                "temperature": 0.2
            }
            with httpx.Client(timeout=10.0) as client:
                or_resp = client.post(openrouter_url, headers=headers, json=or_payload)
                if or_resp.status_code == 200:
                    text_content = or_resp.json()['choices'][0]['message']['content']
                    logger.info(f"[LLM ANALYZER] OPENROUTER SUCCESS: {text_content[:150]}...")
                    parsed = clean_and_parse_json(text_content)
                    if parsed:
                        return parsed
                else:
                    logger.warning(f"[LLM ANALYZER] OpenRouter API Error: Status {or_resp.status_code} - {or_resp.text[:150]}")
        except Exception as or_err:
            logger.error(f"[LLM ANALYZER] OpenRouter API fallback failed: {or_err}")

    return None
