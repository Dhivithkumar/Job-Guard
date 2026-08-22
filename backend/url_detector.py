import re
import ipaddress
from typing import List, Optional
from urllib.parse import urlparse

# Pattern to extract http and https URLs
URL_PATTERN = re.compile(r'https?://[^\s<>"\'\]\)]+', re.IGNORECASE)

# Keywords indicating relevance to recruitment, job applications, payment, or verification
RELEVANCE_KEYWORDS = [
    "apply", "job", "vacancy", "recruitment", "career", "register",
    "registration", "verify", "verification", "interview", "selection",
    "payment", "pay", "form", "portal", "candidate", "offer"
]

def clean_url(url: str) -> str:
    """Strips trailing punctuation marks that might be attached from surrounding sentence structure."""
    return url.rstrip(".,;!?:)]}'\"")

def is_safe_url(url: str) -> bool:
    """
    Validates URL safety before forwarding to web crawlers.
    Rejects non-HTTP/HTTPS protocols, localhost, loopback, private IP ranges, and internal networks.
    """
    try:
        cleaned = clean_url(url)
        parsed = urlparse(cleaned)

        if parsed.scheme.lower() not in ("http", "https"):
            return False

        hostname = parsed.hostname
        if not hostname:
            return False

        hostname = hostname.lower()

        # Reject localhost & internal TLDs
        if hostname in ("localhost", "0.0.0.0", "127.0.0.1", "::1"):
            return False

        if hostname.endswith((".local", ".internal", ".lan", ".test", ".invalid", ".localhost")):
            return False

        # Check IP address targets
        try:
            ip = ipaddress.ip_address(hostname)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        except ValueError:
            # Hostname is a regular domain name, not an IP address
            pass

        return True
    except Exception:
        return False

def extract_urls(text: str) -> List[str]:
    """Extracts all safe HTTP/HTTPS URLs from the input text."""
    raw_matches = URL_PATTERN.findall(text)
    safe_urls = []

    for raw in raw_matches:
        cleaned = clean_url(raw)
        if cleaned and is_safe_url(cleaned) and cleaned not in safe_urls:
            safe_urls.append(cleaned)

    return safe_urls

def select_priority_url(text: str) -> Optional[str]:
    """
    Extracts URLs from text and prioritizes the one most relevant to job recruitment.
    Returns None if no safe URL is found.
    """
    urls = extract_urls(text)
    if not urls:
        return None

    # Check for keyword matches in URL string
    for url in urls:
        url_lower = url.lower()
        if any(kw in url_lower for kw in RELEVANCE_KEYWORDS):
            return url

    # Default to the first safe URL if no specific keyword match
    return urls[0]
