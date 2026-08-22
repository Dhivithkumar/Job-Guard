from typing import List, Dict, Any, Tuple, Optional
from models import SignalItem, AnalyzeResponse

# Numerical weights for deterministic signals
WEIGHT_MAP = {
    "PAYMENT_REQUEST": 40,
    "SENSITIVE_INFORMATION_REQUEST": 25,
    "GUARANTEED_SELECTION": 20,
    "UNOFFICIAL_CONTACT": 15,
    "SUSPICIOUS_LINK": 15,
    "URGENCY_PRESSURE": 5,
}

DEFAULT_RECOMMENDATIONS = [
    "Never make upfront payments or transfer money for job registration, security deposits, or training.",
    "Verify the job opportunity directly on the employer's official website or official career portal.",
    "Never share OTPs, bank credentials, Aadhaar, PAN, or confidential personal information.",
    "Be cautious of recruitment conducted exclusively via WhatsApp, Telegram, or personal mobile numbers."
]

def calculate_risk(
    signals: List[SignalItem],
    llm_result: Optional[Dict[str, Any]] = None
) -> Tuple[int, str, str, str, List[str], int, str]:
    """
    Calculates final numerical risk score (0-100), risk level (LOW, MEDIUM, HIGH),
    summary statement, actionable safety recommendations, deterministic base score,
    and AI contextual risk level.
    """
    # 1. Deterministic base score calculation
    raw_score = 0
    high_severity_count = 0
    
    for sig in signals:
        weight = WEIGHT_MAP.get(sig.type, 10)
        raw_score += weight
        if sig.severity == "HIGH":
            high_severity_count += 1

    # Cap raw score at 100
    base_score = min(raw_score, 100)

    # 2. Integrate LLM Contextual Analysis if present
    llm_contextual_risk = "LOW"
    llm_explanation = ""
    llm_summary = ""
    llm_recs = []

    if llm_result:
        llm_contextual_risk = str(llm_result.get("contextual_risk", "LOW")).upper()
        llm_explanation = llm_result.get("explanation", "").strip()
        llm_summary = llm_result.get("summary", "").strip()
        llm_recs = llm_result.get("recommendations", [])

    # Score adjustments based on LLM assessment
    final_score = base_score
    if llm_contextual_risk == "HIGH":
        final_score = max(final_score, 70 if high_severity_count > 0 else 60)
    elif llm_contextual_risk == "MEDIUM":
        final_score = max(final_score, 40)
    elif llm_contextual_risk == "LOW" and high_severity_count == 0:
        final_score = min(final_score, 15 if not llm_result else 30)

    final_score = min(max(final_score, 0), 100)

    # 3. Determine Risk Level
    if final_score >= 66:
        risk_level = "HIGH"
    elif final_score >= 31:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    # 4. Generate Summary & Explanation if LLM didn't supply them
    if not llm_summary:
        if risk_level == "HIGH":
            llm_summary = "High-risk recruitment fraud indicators detected in message."
        elif risk_level == "MEDIUM":
            llm_summary = "Potential recruitment risk signals detected requiring independent verification."
        else:
            llm_summary = "No explicit high-risk indicators detected in message."

    if not llm_explanation:
        if signals:
            sig_types = [s.type for s in signals]
            explanations = []
            
            if "PAYMENT_REQUEST" in sig_types and "GUARANTEED_SELECTION" in sig_types:
                explanations.append("The message claims selection without a formal interview and requests upfront payment for final registration. Upfront financial requests combined with guaranteed-selection claims are major risk indicators.")
            elif "PAYMENT_REQUEST" in sig_types:
                explanations.append("The message requests upfront payment or registration fees, which is a key indicator of potential recruitment risk.")
            elif "GUARANTEED_SELECTION" in sig_types:
                explanations.append("The message claims guaranteed selection or appointment without a standard evaluation or formal interview process.")
            
            if "UNOFFICIAL_CONTACT" in sig_types:
                explanations.append("Communication is directed through unofficial personal chat channels.")
            if "URGENCY_PRESSURE" in sig_types:
                explanations.append("Time pressure or urgent registration deadlines are used to encourage hasty action.")

            llm_explanation = " ".join(explanations) if explanations else f"Analysis detected key observable indicators: {', '.join(sig_types)}."
        else:
            llm_explanation = "No explicit suspicious keywords or high-risk rules were triggered. Exercise standard caution."

    # 5. Merge Recommendations
    recommendations = list(DEFAULT_RECOMMENDATIONS)
    if llm_recs and isinstance(llm_recs, list):
        for rec in llm_recs:
            if rec and isinstance(rec, str) and rec not in recommendations:
                recommendations.append(rec)

    ai_risk_label = llm_contextual_risk if llm_result else "NOT_CONFIGURED"

    return final_score, risk_level, llm_summary, llm_explanation, recommendations[:5], base_score, ai_risk_label
