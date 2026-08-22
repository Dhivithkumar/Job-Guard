import os
import logging
import httpx
from typing import Dict, Any, Optional

logger = logging.getLogger("apify_crawler")

def crawl_page_with_apify(url: str) -> Dict[str, Any]:
    """
    Crawls a target public URL using the Apify Website Content Crawler API.
    Returns extracted text, title, and metadata, or a failure status indicator.
    """
    token = (os.getenv("APIFY_API_TOKEN") or os.getenv("APIFY_KEY") or "").strip()

    if not token or "your_apify_api_token" in token.lower():
        logger.warning("APIFY_API_TOKEN not configured or placeholder detected.")
        return {
            "success": False,
            "error_reason": "APIFY_FAILED",
            "url": url,
            "title": None,
            "content": None
        }

    # Apify Website Content Crawler synchronous endpoint
    apify_url = f"https://api.apify.com/v2/acts/apify~website-content-crawler/run-sync-get-dataset-items?token={token}"
    
    payload = {
        "startUrls": [{"url": url}],
        "maxCrawlPages": 1,
        "maxCrawlDepth": 0,
        "crawlerType": "cheerio",
        "saveMarkdown": True,
        "saveHtml": False
    }

    try:
        with httpx.Client(timeout=25.0) as client:
            response = client.post(apify_url, json=payload)
            
            if response.status_code in (200, 201):
                items = response.json()
                if isinstance(items, list) and len(items) > 0:
                    item = items[0]
                    
                    status_code = item.get("httpStatusCode") or item.get("statusCode") or 200
                    if status_code in (401, 403):
                        return {
                            "success": False,
                            "error_reason": "AUTH_REQUIRED",
                            "url": url,
                            "title": item.get("title"),
                            "content": None
                        }
                    elif status_code in (404, 500, 502, 503):
                        return {
                            "success": False,
                            "error_reason": "PAGE_UNAVAILABLE",
                            "url": url,
                            "title": None,
                            "content": None
                        }

                    # Extract title and primary text/markdown content
                    title = item.get("title") or item.get("pageTitle") or ""
                    raw_text = item.get("markdown") or item.get("text") or item.get("rawText") or ""
                    
                    # Clean and limit content to max ~3500 characters
                    cleaned_text = " ".join(raw_text.split())
                    if len(cleaned_text) > 3500:
                        cleaned_text = cleaned_text[:3500] + "... [content truncated]"

                    if not cleaned_text or len(cleaned_text) < 20:
                        return {
                            "success": False,
                            "error_reason": "PAGE_UNAVAILABLE",
                            "url": url,
                            "title": title,
                            "content": None
                        }

                    return {
                        "success": True,
                        "error_reason": None,
                        "url": url,
                        "title": title,
                        "content": cleaned_text
                    }
                else:
                    return {
                        "success": False,
                        "error_reason": "PAGE_UNAVAILABLE",
                        "url": url,
                        "title": None,
                        "content": None
                    }
            elif response.status_code in (401, 403):
                logger.error(f"Apify API Authentication failure: {response.status_code}")
                return {
                    "success": False,
                    "error_reason": "APIFY_FAILED",
                    "url": url,
                    "title": None,
                    "content": None
                }
            else:
                logger.error(f"Apify API returned HTTP {response.status_code}: {response.text[:200]}")
                return {
                    "success": False,
                    "error_reason": "APIFY_FAILED",
                    "url": url,
                    "title": None,
                    "content": None
                }

    except httpx.TimeoutException:
        logger.error(f"Apify crawling timed out for URL: {url}")
        return {
            "success": False,
            "error_reason": "PAGE_UNAVAILABLE",
            "url": url,
            "title": None,
            "content": None
        }
    except Exception as e:
        logger.error(f"Apify crawl error for {url}: {e}")
        return {
            "success": False,
            "error_reason": "APIFY_FAILED",
            "url": url,
            "title": None,
            "content": None
        }
