import os
import logging
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from models import AnalyzeRequest, AnalyzeResponse, SignalItem
from signal_detector import detect_signals
from llm_analyzer import analyze_with_llm
from risk_engine import calculate_risk
from url_detector import select_priority_url
from apify_crawler import crawl_page_with_apify
from source_verifier import verify_source_with_llm

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("jobguard")

app = FastAPI(
    title="JobGuard Lite API",
    description="Explainable AI Job Scam Message Detector Backend",
    version="1.0.0"
)

# Enable CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows requests from Vite dev server or production builds
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health", summary="Health Check")
def health_check():
    """Returns the operational status of the JobGuard Lite backend API."""
    return {"status": "ok", "app": "JobGuard Lite", "version": "1.0.0"}

@app.post(
    "/api/analyze",
    response_model=AnalyzeResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze Recruitment Message"
)
def analyze_message(payload: AnalyzeRequest):
    """
    Validates job/recruitment message input, runs deterministic red-flag scanner,
    calls contextual LLM analysis, calculates overall risk, and automatically performs
    URL source verification if a relevant URL is detected.
    """
    message_text = payload.message.strip()

    if not message_text:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Message cannot be empty or blank."
        )

    try:
        # Step 1: Rule-based signal detector
        signals: list[SignalItem] = detect_signals(message_text)

        # Step 2: Contextual LLM analysis (with graceful fallback if unconfigured/failed)
        llm_result = analyze_with_llm(message_text, signals)

        # Step 3: Combined Risk Engine calculation
        score, risk_level, summary, explanation, recommendations, det_score, ai_risk = calculate_risk(
            signals, llm_result
        )

        # Step 4: Automatic URL Source Verification (if URL is present)
        source_verification_res = None
        target_url = select_priority_url(message_text)

        if target_url:
            logger.info(f"Relevant URL detected ({target_url}). Running automatic source verification...")
            try:
                from claim_extractor import extract_message_claims
                msg_claims = extract_message_claims(message_text)
                crawl_res = crawl_page_with_apify(target_url)
                source_verification_res = verify_source_with_llm(
                    message_text, target_url, crawl_res, msg_claims
                )
            except Exception as sv_err:
                logger.error(f"Source verification execution failed silently: {sv_err}", exc_info=True)
                source_verification_res = None

        return AnalyzeResponse(
            risk_level=risk_level,
            risk_score=score,
            summary=summary,
            signals=signals,
            deterministic_signals_count=len(signals),
            deterministic_score=det_score,
            ai_contextual_risk=ai_risk,
            explanation=explanation,
            recommendations=recommendations,
            source_verification=source_verification_res
        )

    except HTTPException:
        raise
    except Exception as err:
        logger.error(f"Unexpected analysis failure: {err}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="We couldn't analyze this message right now. Please try again."
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run("main:app", host=host, port=port, reload=True)
