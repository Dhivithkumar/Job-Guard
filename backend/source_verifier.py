import os
import json
import re
import logging
from typing import Dict, Any, Optional
import httpx

from models import SourceVerificationResult, ComparisonAspect
from claim_extractor import extract_message_claims

logger = logging.getLogger("source_verifier")

SYSTEM_PROMPT = """
You are JobGuard Source Verification Engine.
Your task is to compare PRE-EXTRACTED CLAIMS from a recruitment message against EXTRACTED TEXT from a linked webpage.

CRITICAL CERTAINTY & EVIDENCE RULES:
1. NEVER invent, hallucinate, or assume facts not present in the provided webpage text or original message claims.
2. Ground all source_evidence ONLY in the provided webpage text. If the webpage text does not contain matching evidence, set source_evidence to "No matching evidence found on linked webpage".
3. PRESERVE MESSAGE CLAIMS:
   - Do NOT erase or clear the provided message claims. Keep the exact message_claim provided in the input prompt for each aspect.
4. STRICT CONTACT ISOLATION:
   - Contact information includes ONLY email addresses, phone numbers, or named contact persons. A URL IS NOT CONTACT INFORMATION.
5. STATUS DEFINITIONS:
   - "MATCH": Webpage evidence directly aligns with and confirms the message claim.
   - "MISMATCH": Webpage evidence conflicts with or refutes the message claim (e.g. message claims "selected without interview", webpage says "applications open for submission").
   - "NOT_VERIFIED": Webpage was accessed, but contains insufficient evidence to confirm or reject the claim.

OVERALL STATUS:
- "VERIFIED_CONSISTENT": Webpage evidence directly aligns with message claims with no mismatches.
- "CONCERNS_FOUND": One or more clear mismatches or suspicious discrepancies were identified.
- "NOT_VERIFIED": Webpage was accessed, but contains insufficient evidence to verify claims.

OUTPUT FORMAT REQUIREMENT:
Return ONLY valid JSON matching this exact structure:
{
  "organization": {
    "message_claim": "Claim provided in input",
    "source_evidence": "Exact evidence snippet from page or 'No matching evidence found'",
    "status": "MATCH" | "MISMATCH" | "NOT_VERIFIED"
  },
  "recruitment": {
    "message_claim": "Claim provided in input",
    "source_evidence": "Exact evidence snippet from page or 'No matching evidence found'",
    "status": "MATCH" | "MISMATCH" | "NOT_VERIFIED"
  },
  "selection_claim": {
    "message_claim": "Claim provided in input",
    "source_evidence": "Exact evidence snippet from page or 'No matching evidence found'",
    "status": "MATCH" | "MISMATCH" | "NOT_VERIFIED"
  },
  "payment": {
    "message_claim": "Claim provided in input",
    "source_evidence": "Exact evidence snippet from page or 'No matching evidence found'",
    "status": "MATCH" | "MISMATCH" | "NOT_VERIFIED"
  },
  "contact": {
    "message_claim": "Claim provided in input",
    "source_evidence": "Email/phone/person on page or 'No contact information found'",
    "status": "MATCH" | "MISMATCH" | "NOT_VERIFIED"
  },
  "overall_status": "VERIFIED_CONSISTENT" | "CONCERNS_FOUND" | "NOT_VERIFIED",
  "concerns": [
    "Specific discrepancy or concern 1"
  ],
  "explanation": "Objective summary of comparison findings based strictly on evidence.",
  "recommendations": [
    "Verify the opportunity through an independently obtained official source.",
    "Do not make payments until independently verified."
  ]
}
"""

def clean_and_parse_json(text_content: str) -> Optional[Dict[str, Any]]:
    """Robust JSON parser that strips markdown fences, handles control chars, and extracts json object."""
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

def create_fallback_verification(
    url: str,
    overall_status: str,
    explanation: str,
    message_claims: Dict[str, str],
    title: Optional[str] = None
) -> SourceVerificationResult:
    """Helper to return a clean SourceVerificationResult preserving message claims when crawl or AI comparison fails."""
    def build_fallback_aspect(key: str, default_msg: str) -> ComparisonAspect:
        claim_val = message_claims.get(key, default_msg)
        return ComparisonAspect(
            message_claim=claim_val if claim_val else default_msg,
            source_evidence="No matching evidence found",
            status="NOT_VERIFIED"
        )

    default_recs = [
        "Verify the opportunity directly through an independently obtained official website.",
        "Do not make upfront payments or share confidential credentials.",
        "Contact the employer using contact details obtained independently."
    ]

    return SourceVerificationResult(
        source_url=url,
        page_title=title or "Linked Source",
        organization=build_fallback_aspect("organization", "No explicit information found"),
        recruitment=build_fallback_aspect("recruitment", "No explicit information found"),
        selection_claim=build_fallback_aspect("selection_claim", "No explicit information found"),
        payment=build_fallback_aspect("payment", "No explicit information found"),
        contact=build_fallback_aspect("contact", "No explicit contact information found"),
        overall_status=overall_status,
        concerns=[],
        explanation=explanation,
        recommendations=default_recs
    )

def verify_source_with_llm(
    message: str,
    url: str,
    crawl_result: Dict[str, Any],
    message_claims: Optional[Dict[str, str]] = None
) -> SourceVerificationResult:
    """
    Compares the recruitment message against crawled webpage content using Gemini LLM.
    Handles crawl failure and comparison failure cases gracefully while preserving message claims.
    """
    # Step 1: Guarantee message claims are extracted
    if not message_claims:
        message_claims = extract_message_claims(message)

    logger.debug(f"[DEBUG] Extracted Target URL: {url}")
    logger.debug(f"[DEBUG] Extracted Message Claims: {message_claims}")

    # Step 2: Handle crawl failures
    if not crawl_result.get("success"):
        reason = crawl_result.get("error_reason")
        status_code = "SOURCE_NOT_FOUND" if reason == "PAGE_UNAVAILABLE" else "SOURCE_ACCESS_FAILED"
        explanation_msg = (
            "The linked source page could not be accessed."
            if status_code == "SOURCE_NOT_FOUND"
            else "The linked source requires authentication or could not be accessed."
        )
        logger.debug(f"[DEBUG] Crawl failed with reason: {reason}. Returning {status_code}.")
        return create_fallback_verification(
            url,
            status_code,
            explanation_msg,
            message_claims
        )

    webpage_title = crawl_result.get("title") or "Linked Source"
    raw_content = crawl_result.get("content") or ""
    
    # Step 2b: Clean and truncate webpage text to max 12,000 chars (Step 9)
    webpage_content = re.sub(r'\n{3,}', '\n\n', raw_content).strip()
    if len(webpage_content) > 12000:
        webpage_content = webpage_content[:12000] + "\n...[Source content truncated for analysis]..."

    logger.info(f"[SOURCE VERIFIER] Apify Crawl Success. Title: '{webpage_title}', Length: {len(raw_content)} chars (Truncated to {len(webpage_content)})")
    if webpage_content:
        logger.info(f"[SOURCE VERIFIER] Source Preview: '{webpage_content[:150]}...'")

    if not webpage_content:
        return create_fallback_verification(
            url,
            "COMPARISON_FAILED",
            "The linked page contained no readable text content for comparison.",
            message_claims,
            title=webpage_title
        )

    # Step 3: Check for API keys
    api_key = (os.getenv("GEMINI_API_KEY") or "").strip()
    openrouter_key = (os.getenv("LLM_API_KEY") or "").strip()

    user_prompt = f"""
SOURCE URL: {url}
WEBPAGE TITLE: {webpage_title}

--- ORIGINAL RECRUITMENT MESSAGE ---
{message}
--- END MESSAGE ---

--- EXTRACTED MESSAGE CLAIMS ---
- Organization: {message_claims.get('organization', 'No explicit information found')}
- Recruitment: {message_claims.get('recruitment', 'No explicit information found')}
- Selection Claim: {message_claims.get('selection_claim', 'No explicit information found')}
- Payment: {message_claims.get('payment', 'No explicit information found')}
- Contact: {message_claims.get('contact', 'No explicit contact information found')}
--- END MESSAGE CLAIMS ---

--- EXTRACTED WEBPAGE CONTENT ---
{webpage_content}
--- END WEBPAGE CONTENT ---

Compare the extracted message claims against the webpage content and return structured JSON.
"""

    logger.info(f"[SOURCE VERIFIER] GEMINI REQUEST STARTED for URL: {url}")
    parsed_json = None

    # Attempt 1: google-genai SDK
    if api_key and len(api_key) >= 10 and "your_gemini" not in api_key.lower():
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
                            temperature=0.1,
                        )
                    )
                    if response.text:
                        logger.info(f"[SOURCE VERIFIER] GEMINI RAW RESPONSE RECEIVED: {response.text[:150]}...")
                        parsed_json = json.loads(response.text)
                        logger.info("[SOURCE VERIFIER] GEMINI RESPONSE PARSED SUCCESSFULLY")
                        break
                except Exception as inner_e:
                    logger.warning(f"[SOURCE VERIFIER] GEMINI ERROR (SDK {model_name}): {inner_e}")
                    continue
        except Exception as sdk_err:
            logger.warning(f"[SOURCE VERIFIER] Google GenAI SDK failed: {sdk_err}. Trying REST API...")

    # Attempt 2: REST API fallback
    if not parsed_json and api_key and len(api_key) >= 10 and "your_gemini" not in api_key.lower():
        try:
            for model_name in ["gemini-3.6-flash"]:
                rest_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                payload = {
                    "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{user_prompt}"}]}],
                    "generationConfig": {"response_mime_type": "application/json", "temperature": 0.1}
                }
                with httpx.Client(timeout=10.0) as client:
                    resp = client.post(rest_url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        text_content = data['candidates'][0]['content']['parts'][0]['text']
                        logger.info(f"[SOURCE VERIFIER] GEMINI REST RAW RESPONSE RECEIVED: {text_content[:150]}...")
                        parsed_json = json.loads(text_content)
                        logger.info("[SOURCE VERIFIER] GEMINI REST RESPONSE PARSED SUCCESSFULLY")
                        break
                    else:
                        logger.warning(f"[SOURCE VERIFIER] GEMINI REST API Error: Status {resp.status_code} - {resp.text[:150]}")
        except Exception as rest_err:
            logger.error(f"[SOURCE VERIFIER] Gemini REST API call failed: {rest_err}")

    # Attempt 3: OpenRouter API fallback if Gemini API is rate-limited / failed
    if not parsed_json and openrouter_key.startswith("sk-or-v1-"):
        logger.info("[SOURCE VERIFIER] Gemini API hit rate limit or unconfigured. Attempting OpenRouter API fallback...")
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
                "max_tokens": 3000,
                "temperature": 0.1
            }
            with httpx.Client(timeout=20.0) as client:
                or_resp = client.post(openrouter_url, headers=headers, json=or_payload)
                if or_resp.status_code == 200:
                    text_content = or_resp.json()['choices'][0]['message']['content']
                    logger.info(f"[SOURCE VERIFIER] OPENROUTER RAW RESPONSE RECEIVED: {text_content[:150]}...")
                    parsed_json = clean_and_parse_json(text_content)
                    if parsed_json:
                        logger.info("[SOURCE VERIFIER] OPENROUTER RESPONSE PARSED SUCCESSFULLY")
                    else:
                        logger.error("[SOURCE VERIFIER] OPENROUTER JSON PARSING FAILED despite HTTP 200")
                else:
                    logger.warning(f"[SOURCE VERIFIER] OpenRouter API Error: Status {or_resp.status_code} - {or_resp.text[:200]}")
        except Exception as or_err:
            logger.error(f"[SOURCE VERIFIER] OpenRouter API fallback failed: {or_err}")

    # Process and validate response
    if parsed_json and isinstance(parsed_json, dict):
        try:
            logger.debug(f"[DEBUG] Parsed Structured Response: {parsed_json}")
            
            # Helper to construct aspect, preserving extracted message claims
            def build_aspect(key: str, default_msg: str) -> ComparisonAspect:
                data = parsed_json.get(key)
                fallback_msg = message_claims.get(key, default_msg)
                
                if isinstance(data, dict):
                    msg_claim = str(data.get("message_claim", "")).strip()
                    if not msg_claim or "not specified" in msg_claim.lower():
                        msg_claim = fallback_msg
                        
                    src_evid = str(data.get("source_evidence", data.get("source_claim", "No matching evidence found"))).strip()
                    st = str(data.get("status", "NOT_VERIFIED")).upper()
                    if st not in ("MATCH", "MISMATCH", "NOT_VERIFIED"):
                        st = "NOT_VERIFIED"
                    return ComparisonAspect(
                        message_claim=msg_claim or fallback_msg,
                        source_evidence=src_evid or "No matching evidence found",
                        status=st
                    )
                return ComparisonAspect(message_claim=fallback_msg, source_evidence="No matching evidence found", status="NOT_VERIFIED")

            org_aspect = build_aspect("organization", "No explicit information found")
            rec_aspect = build_aspect("recruitment", "No explicit information found")
            sel_aspect = build_aspect("selection_claim", "No explicit information found")
            pay_aspect = build_aspect("payment", "No explicit information found")
            con_aspect = build_aspect("contact", "No explicit contact information found")

            # Post-process CONTACT: Reject URLs in contact fields!
            url_pattern = re.compile(r'https?://|www\.', re.IGNORECASE)
            if url_pattern.search(con_aspect.message_claim):
                con_aspect.message_claim = message_claims.get("contact", "No explicit contact information found")
            if url_pattern.search(con_aspect.source_evidence):
                con_aspect.source_evidence = "No contact information found"

            overall_status = str(parsed_json.get("overall_status", "NOT_VERIFIED")).upper()
            if overall_status in ("CONSISTENT", "VERIFIED_CONSISTENT"):
                overall_status = "VERIFIED_CONSISTENT"
            elif overall_status not in ("VERIFIED_CONSISTENT", "CONCERNS_FOUND", "NOT_VERIFIED"):
                overall_status = "NOT_VERIFIED"

            # If any status is MISMATCH, guarantee CONCERNS_FOUND
            if any(a.status == "MISMATCH" for a in [org_aspect, rec_aspect, sel_aspect, pay_aspect, con_aspect]):
                overall_status = "CONCERNS_FOUND"

            res = SourceVerificationResult(
                source_url=url,
                page_title=webpage_title,
                organization=org_aspect,
                recruitment=rec_aspect,
                selection_claim=sel_aspect,
                payment=pay_aspect,
                contact=con_aspect,
                overall_status=overall_status,
                concerns=parsed_json.get("concerns", []),
                explanation=parsed_json.get("explanation", "Source comparison completed."),
                recommendations=parsed_json.get("recommendations", [])
            )
            logger.debug(f"[DEBUG] Final SourceVerificationResult sent to frontend: {res}")
            return res

        except Exception as parse_err:
            logger.error(f"Error parsing Gemini response into SourceVerificationResult: {parse_err}")

    # Fallback if Gemini response could not be parsed or call failed
    logger.debug("[DEBUG] Gemini comparison failed or rate limited. Returning COMPARISON_FAILED.")
    return create_fallback_verification(
        url,
        "COMPARISON_FAILED",
        "Source content was retrieved, but AI comparison could not be completed.",
        message_claims,
        title=webpage_title
    )
