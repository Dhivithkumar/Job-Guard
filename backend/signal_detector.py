import re
from typing import List
from models import SignalItem

# Pattern definitions for deterministic rule detector
SIGNAL_PATTERNS = [
    {
        "type": "PAYMENT_REQUEST",
        "severity": "HIGH",
        "description": "Requests upfront payment, registration fee, or security deposit.",
        "patterns": [
            r"pay(?:ing|ment)?\s*(?:of\s*)?(?:₹|rs\.?|inr|\$)\s*\d+",
            r"(?:₹|rs\.?|inr|\$)\s*\d+(?:,\d+)*(?:\s*(?:registration|processing|fee|deposit|charge))?",
            r"registration\s+fee",
            r"processing\s+fee",
            r"security\s+deposit",
            r"training\s+fee",
            r"refundable\s+deposit",
            r"document\s+charge",
            r"(?:pay|paying|transfer|send)\s+money",
            r"payment\s+required",
            r"upfront\s+payment",
            r"paying\s+.*?\s*registration",
        ]
    },
    {
        "type": "SENSITIVE_INFORMATION_REQUEST",
        "severity": "HIGH",
        "description": "Requests confidential financial details, government ID, or security OTP.",
        "patterns": [
            r"\baadhaar\b",
            r"\bpan\s+card\b",
            r"\bpan\s+number\b",
            r"\bbank\s+account\b",
            r"\botp\b",
            r"\bcard\s+number\b",
            r"\baccount\s+details\b",
            r"\bpassbook\b",
            r"\bcvv\b",
            r"\bnet\s*banking\b",
        ]
    },
    {
        "type": "GUARANTEED_SELECTION",
        "severity": "HIGH",
        "description": "Promises 100% selection or confirmed employment without formal evaluation.",
        "patterns": [
            r"guaranteed\s+job",
            r"100%\s+selection",
            r"confirmed\s+job",
            r"job\s+guaranteed",
            r"selected\s+without\s+(?:an?\s+)?interview",
            r"direct\s+selection",
            r"no\s+interview\s+(?:is\s+)?required",
            r"direct\s+hiring\s+without",
            r"instant\s+offer\s+letter",
            r"have\s+been\s+selected",
            r"application\s+has\s+been\s+approved",
        ]
    },
    {
        "type": "UNOFFICIAL_CONTACT",
        "severity": "MEDIUM",
        "description": "Directs recruitment exclusively through unofficial chat channels or personal numbers.",
        "patterns": [
            r"whatsapp(?:\s*-?\s*only)?\s+recruitment",
            r"telegram\s+recruitment",
            r"contact\s+(?:this|our)?\s*personal\s+number",
            r"message\s+(?:this|on)?\s*whatsapp",
            r"contact\s+us\s+on\s+(?:whatsapp|telegram)",
            r"reach\s+us\s+on\s+(?:whatsapp|telegram)",
            r"join\s+telegram\s+group",
            r"whatsapp\s+(?:us|group|number)",
        ]
    },
    {
        "type": "SUSPICIOUS_LINK",
        "severity": "MEDIUM",
        "description": "Contains URL shorteners or suspicious non-corporate domains.",
        "patterns": [
            r"https?://(?:bit\.ly|tinyurl\.com|t\.co|is\.gd|buff\.ly|rb\.gy|t\.me|wa\.me)/[^\s]+",
            r"https?://[^\s]+\.(?:weebly|blogspot|wixsite|000webhostapp)\.com[^\s]*",
            r"https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}[^\s]*",
        ]
    },
    {
        "type": "URGENCY_PRESSURE",
        "severity": "LOW",
        "description": "Uses artificial time pressure to induce hasty action.",
        "patterns": [
            r"\bimmediately\b",
            r"\burgent\b",
            r"today\s+only",
            r"act\s+now",
            r"within\s+\d+\s+hour",
            r"pay\s+immediately",
            r"offer\s+expires",
            r"limited\s+slots?\s+left",
            r"last\s+chance",
            r"final\s+registration",
        ]
    }
]

def detect_signals(text: str) -> List[SignalItem]:
    """
    Scans the given message against regex rule sets and returns matching signals with matched text evidence.
    """
    detected_signals: List[SignalItem] = []
    seen_types = set()

    for spec in SIGNAL_PATTERNS:
        sig_type = spec["type"]
        severity = spec["severity"]
        description = spec["description"]

        for pattern in spec["patterns"]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                evidence_snippet = match.group(0).strip()
                # Expand slightly for context if snippet is very short
                start = max(0, match.start() - 10)
                end = min(len(text), match.end() + 10)
                context_snippet = text[start:end].strip()
                if len(context_snippet) > len(evidence_snippet):
                    evidence_snippet = context_snippet

                # Avoid duplicate signal types unless distinct patterns matched
                dedup_key = f"{sig_type}:{evidence_snippet.lower()}"
                if dedup_key not in seen_types:
                    seen_types.add(dedup_key)
                    detected_signals.append(
                        SignalItem(
                            type=sig_type,
                            severity=severity,
                            evidence=evidence_snippet,
                            description=description
                        )
                    )
                    # Limit to max 2 items per signal type to avoid cluttering
                    type_count = sum(1 for s in detected_signals if s.type == sig_type)
                    if type_count >= 2:
                        break

    return detected_signals
