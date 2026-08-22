import re
import os
import json
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("claim_extractor")

def extract_message_claims_deterministic(message: str) -> Dict[str, str]:
    """
    Extracts structured claims from recruitment message using regex and rule-based heuristics.
    Guarantees baseline claim extraction even if AI APIs fail or rate limit.
    """
    cleaned = message.strip()
    
    # 1. Organization extraction
    org_match = re.search(r'\b(?:at|for|from|with)\s+([A-Z][A-Za-z0-9\s]{2,25}(?:Corp|Inc|Ltd|Services|Agency|Recruitment|Government|Ministry|Dept|Bank|SBI|TCS|Infosys)?)\b', cleaned)
    gov_match = re.search(r'\b(Government(?:\s+Recruitment)?|\bSBI\b|\bRailway\b|\bSSC\b|\bUPSC\b)\b', cleaned, re.IGNORECASE)
    
    if gov_match:
        org_claim = gov_match.group(0).strip()
    elif org_match:
        org_claim = org_match.group(1).strip()
    else:
        org_claim = "No explicit information found"

    # 2. Recruitment drive / Job Title extraction
    rec_match = re.search(r'\b([A-Z][A-Za-z0-9\s]{3,35}(?:Recruitment|Drive|Officer|Developer|Executive|Manager|Position|Role|20\d\d))\b', cleaned)
    if rec_match:
        rec_claim = rec_match.group(0).strip()
    elif "government recruitment" in cleaned.lower():
        m = re.search(r'government\s+recruitment(?:\s+\d{4})?', cleaned, re.IGNORECASE)
        rec_claim = m.group(0).strip() if m else "Government Recruitment"
    else:
        rec_claim = "No explicit information found"

    # 3. Selection status claim extraction
    sel_match = re.search(r'\b((?:selected|approved|hired|confirmed)\s+(?:without\s+(?:an?\s+)?interview|directly|instantly))\b', cleaned, re.IGNORECASE)
    app_match = re.search(r'\b(application\s+has\s+been\s+approved|you\s+have\s+been\s+selected)\b', cleaned, re.IGNORECASE)
    
    if sel_match:
        sel_claim = sel_match.group(0).strip()
    elif app_match:
        if "without an interview" in cleaned.lower() or "no interview" in cleaned.lower():
            sel_claim = f"{app_match.group(0).strip()} (without interview)"
        else:
            sel_claim = app_match.group(0).strip()
    elif "selected" in cleaned.lower():
        sel_claim = "Claimed selection/approval"
    else:
        sel_claim = "No explicit information found"

    # 4. Payment claim extraction
    pay_match = re.search(r'(?:paying|pay|fee\s+of|amount\s+of)\s*(?:₹|rs\.?|inr|\$)\s*(\d+(?:,\d+)*)', cleaned, re.IGNORECASE)
    curr_match = re.search(r'(?:₹|rs\.?|inr|\$)\s*(\d+(?:,\d+)*)', cleaned, re.IGNORECASE)
    
    if pay_match:
        fee_str = pay_match.group(1)
        if "registration" in cleaned.lower():
            pay_claim = f"₹{fee_str} for final registration fee"
        else:
            pay_claim = f"₹{fee_str} payment requested"
    elif curr_match:
        fee_str = curr_match.group(1)
        if "registration" in cleaned.lower():
            pay_claim = f"₹{fee_str} final registration fee"
        else:
            pay_claim = f"₹{fee_str} fee requested"
    elif "payment" in cleaned.lower() or "fee" in cleaned.lower():
        pay_claim = "Upfront fee/payment requested"
    else:
        pay_claim = "No explicit information found"

    # 5. Contact info extraction (ISOLATE FROM URL!)
    email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', cleaned)
    phone_match = re.search(r'\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b', cleaned)
    
    contacts = []
    if email_match:
        contacts.append(email_match.group(0))
    if phone_match:
        contacts.append(phone_match.group(0))
        
    contact_claim = ", ".join(contacts) if contacts else "No explicit contact information found"

    return {
        "organization": org_claim,
        "recruitment": rec_claim,
        "selection_claim": sel_claim,
        "payment": pay_claim,
        "contact": contact_claim
    }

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

def extract_message_claims(message: str) -> Dict[str, str]:
    deterministic = extract_message_claims_deterministic(message)
    
    api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("LLM_API_KEY") or "").strip()
    if not api_key or len(api_key) < 10 or "your_gemini_api_key" in api_key.lower():
        return deterministic

    prompt = f"""
Extract claims made in this job/recruitment message:

MESSAGE:
"{message}"

Rules:
- organization: Organization name or "No explicit information found"
- recruitment: Job title/recruitment drive or "No explicit information found"
- selection_claim: Selection status (e.g. "Selected without interview") or "No explicit information found"
- payment: Payment/fee amount and purpose (e.g. "₹1,499 final registration fee") or "No explicit information found"
- contact: Email, phone, or person ONLY. A URL IS NOT A CONTACT. If none, "No explicit contact information found"

Return ONLY valid JSON matching this schema:
{{
  "organization": "string",
  "recruitment": "string",
  "selection_claim": "string",
  "payment": "string",
  "contact": "string"
}}
"""

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            )
        )
        if response.text:
            parsed = clean_and_parse_json(response.text)
            if parsed and isinstance(parsed, dict):
                res = {}
                for key in ["organization", "recruitment", "selection_claim", "payment", "contact"]:
                    val = str(parsed.get(key, "")).strip()
                    if not val or "not specified" in val.lower():
                        res[key] = deterministic[key]
                    else:
                        res[key] = val
                return res
    except Exception as e:
        logger.warning(f"LLM claim extraction via Gemini failed: {e}. Trying OpenRouter fallback...")

    # OpenRouter API fallback
    openrouter_key = (os.getenv("LLM_API_KEY") or "").strip()
    if openrouter_key.startswith("sk-or-v1-"):
        try:
            import httpx
            openrouter_url = "https://openrouter.ai/api/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {openrouter_key}",
                "Content-Type": "application/json"
            }
            or_payload = {
                "model": "google/gemini-2.5-flash",
                "messages": [{"role": "user", "content": prompt}],
                "response_format": {"type": "json_object"},
                "max_tokens": 1500,
                "temperature": 0.1
            }
            with httpx.Client(timeout=10.0) as client:
                or_resp = client.post(openrouter_url, headers=headers, json=or_payload)
                if or_resp.status_code == 200:
                    text_content = or_resp.json()['choices'][0]['message']['content']
                    parsed = clean_and_parse_json(text_content)
                    if parsed and isinstance(parsed, dict):
                        res = {}
                        for key in ["organization", "recruitment", "selection_claim", "payment", "contact"]:
                            val = str(parsed.get(key, "")).strip()
                            if not val or "not specified" in val.lower():
                                res[key] = deterministic[key]
                            else:
                                res[key] = val
                        return res
        except Exception as or_err:
            logger.warning(f"OpenRouter claim extraction failed: {or_err}")

    return deterministic
