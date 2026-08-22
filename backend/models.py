from typing import List, Optional
from pydantic import BaseModel, Field

class AnalyzeRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="The recruitment/job message text to analyze"
    )

class SignalItem(BaseModel):
    type: str = Field(..., description="Category code of the signal, e.g., PAYMENT_REQUEST")
    severity: str = Field(..., description="Severity of signal: HIGH, MEDIUM, or LOW")
    evidence: str = Field(..., description="Exact snippet or matching string from the message")
    description: str = Field(..., description="Human-understandable signal explanation")

class ComparisonAspect(BaseModel):
    message_claim: str = Field(default="No explicit information found", description="Claim extracted from recruitment message")
    source_evidence: str = Field(default="No matching evidence found", description="Evidence or text found on linked webpage")
    status: str = Field(default="NOT_VERIFIED", description="MATCH | MISMATCH | NOT_VERIFIED")

class SourceVerificationResult(BaseModel):
    source_url: str = Field(..., description="The verified web URL")
    page_title: Optional[str] = Field(None, description="Title of the target webpage")
    organization: ComparisonAspect
    recruitment: ComparisonAspect
    selection_claim: ComparisonAspect
    payment: ComparisonAspect
    contact: ComparisonAspect
    overall_status: str = Field(..., description="VERIFIED_CONSISTENT | CONCERNS_FOUND | NOT_VERIFIED | COMPARISON_FAILED | SOURCE_ACCESS_FAILED | SOURCE_NOT_FOUND | COULD_NOT_VERIFY")
    concerns: List[str] = Field(default_factory=list, description="List of identified discrepancies or concerns")
    explanation: str = Field(..., description="Summary explanation of the source comparison findings")
    recommendations: List[str] = Field(default_factory=list, description="Actionable recommendations based on source verification")

class AnalyzeResponse(BaseModel):
    risk_level: str = Field(..., description="Final combined risk level: LOW, MEDIUM, or HIGH")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score from 0 to 100")
    summary: str = Field(..., description="Brief one-line summary of findings")
    signals: List[SignalItem] = Field(default_factory=list, description="List of detected rule-based red flags")
    deterministic_signals_count: int = Field(default=0, description="Number of rule-based signals detected")
    deterministic_score: int = Field(default=0, description="Raw rule-based score contribution from 0 to 100")
    ai_contextual_risk: str = Field(default="LOW", description="Contextual risk level evaluated by AI: LOW, MEDIUM, HIGH, or NOT_CONFIGURED")
    explanation: str = Field(..., description="Detailed AI and deterministic risk reasoning")
    recommendations: List[str] = Field(default_factory=list, description="Actionable safety steps for the user")
    source_verification: Optional[SourceVerificationResult] = Field(None, description="Optional automatic source verification result if a URL was present")
