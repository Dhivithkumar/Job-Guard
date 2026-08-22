# JobGuard Lite — Explainable AI Job Scam Message Detector

> **Check suspicious recruitment messages before you act.**
> JobGuard Lite is a lightweight, explainable recruitment fraud risk analyzer combining deterministic pattern detection with LLM contextual reasoning to evaluate job offers, calculate numerical scam risk scores (0–100), extract observable evidence snippets, and provide actionable safety recommendations.

---

## 1. Problem Statement

Job recruitment fraud and fake employment scams have proliferated across messaging platforms (SMS, WhatsApp, Telegram, Email, and social media). Job seekers are frequently targeted with fraudulent offers requiring upfront "registration fees", "equipment deposits", or sensitive personal documents (Aadhaar, PAN, bank account details, OTPs). Victims suffer financial losses and identity theft. Most existing solutions either offer generic security warnings or rely blindly on opaque black-box AI classifiers that fail to explain *why* a message is dangerous.

---

## 2. The Solution

**JobGuard Lite** provides a fast, transparent, and explainable safety analysis engine for recruitment messages:
1. **Deterministic Red Flag Detection**: Instantly scans observable fraud patterns (payment requests, sensitive ID demands, guaranteed selection claims, unofficial contact channels, time pressure).
2. **Contextual LLM Analysis**: Evaluates language context and intent using Google Gemini AI.
3. **Explainable Risk Engine**: Blends rule severities and AI reasoning into a clear 0–100 score and LOW / MEDIUM / HIGH risk level.
4. **Evidence & Safety Checklist**: Highlights exact matching phrases from the original text alongside clear recommendations on what the user should do next.

---

## 3. System Architecture

```
                               ┌──────────────────────────────────────────────┐
                               │             USER INTERFACE                   │
                               │        React + Vite + Tailwind CSS           │
                               └──────────────────────┬───────────────────────┘
                                                      │ POST /api/analyze
                                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                           FASTAPI BACKEND                                                   │
│                                                                                                             │
│   ┌─────────────────────────────┐        ┌─────────────────────────────┐       ┌────────────────────────┐   │
│   │ Deterministic Signal Engine │        │    Contextual LLM Analyzer   │       │   Explainable Risk     │   │
│   │   (Regex Rule Matcher)      │───────►│    (Google Gemini API)      │──────►│        Engine          │   │
│   │ - Payment Request           │        │ - JSON Schema Enforcement   │       │ - Severity Weighting   │   │
│   │ - Sensitive ID Request      │        │ - Objective Cautious Tone   │       │ - 0-100 Score Mapping  │   │
│   │ - Guaranteed Selection      │        │ - Automatic Fallback Guard  │       │ - Recommendation Merge │   │
│   │ - Urgency / Unofficial Links│        └─────────────────────────────┘       └───────────┬────────────┘   │
│   └──────────────┬──────────────┘                                                          │                │
└──────────────────┼─────────────────────────────────────────────────────────────────────────┼────────────────┘
                   │                                                                         │
                   └─────────────────────────────────────────────────────────────────────────┘
                                                      │
                                                      ▼
                                       Structured JSON API Response
```

---

## 4. Key Design Decision: Hybrid Deterministic + LLM Engine

### Why Not Rely Entirely on LLM?
* **Hallucinations & Inconsistency**: Pure LLM classification can produce inconsistent scores for identical messages or output unstructured markdown.
* **Latency & Reliability**: API rate limits, network outages, or key misconfigurations shouldn't break the application.
* **Observable Rules are Absolute**: Certain red flags—such as asking for a "₹2,999 registration fee" or an "OTP"—are objective indicators of high risk regardless of how convincingly phrased the message is.

### Hybrid Strategy
* **Deterministic Signals** guarantee fast, deterministic evidence extraction (+40 score for payment requests, +25 for sensitive documents).
* **Contextual LLM** handles nuance (distinguishing between a legitimate HR interview schedule and pressure tactics).
* **Fallback Guarantee**: If the LLM API is unavailable, the application gracefully functions on deterministic rules without crashing or stalling.

---

## 5. AI Usage

AI is utilized in two distinct areas:
1. **Product Analysis (`llm_analyzer.py`)**: Google Gemini AI model analyzes contextual risk, summarizes findings, and generates tailored safety recommendations using structured JSON output.
2. **Development Assistance**: AI pair-programming assistant was used to scaffold endpoints, write Pytest test suites, and style Tailwind UI components. All AI mistakes encountered during build are transparently documented in [`AI_NOTES.md`](file:///c:/Users/dhivi/Desktop/Job%20Gaurd/AI_NOTES.md).

---

## 6. System Limitations

> [!IMPORTANT]
> * **Risk Advisor, Not Fraud Authority**: JobGuard Lite provides risk assessment recommendations; it cannot guarantee whether a specific company or vacancy is 100% genuine or fraudulent.
> * **False Positives**: Standard urgency phrases in legitimate hiring (e.g. "apply today") may trigger low-severity urgency signals.
> * **Manual Verification Required**: Job seekers must always verify job openings directly on official corporate portals (e.g. company domain email or career site).

---

## 7. Setup & Run Instructions

### Prerequisites
* Python 3.10+
* Node.js 18+ & npm

### 1. Backend Setup
Navigate to the `backend/` directory:
```powershell
cd backend
pip install -r requirements.txt
```

Create `.env` file (copied from `.env.example`):
```env
GEMINI_API_KEY=your_gemini_api_key_here
PORT=8000
HOST=0.0.0.0
```

Start the FastAPI server:
```powershell
python main.py
```
Backend will be available at: `http://localhost:8000` (Health check: `http://localhost:8000/api/health`)

### 2. Frontend Setup
Navigate to the `frontend/` directory in a separate terminal:
```powershell
cd frontend
npm install
npm run dev
```
Frontend will be available at: `http://localhost:5173`

---

## 8. Environment Variables

| Variable | Description | Required | Default |
| :--- | :--- | :--- | :--- |
| `GEMINI_API_KEY` | Google Gemini API Key for LLM contextual analysis | No (Falls back to rules) | `""` |
| `PORT` | Backend server port | No | `8000` |
| `HOST` | Backend binding address | No | `0.0.0.0` |

