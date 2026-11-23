# NoticeDesk: Plain-Language GST Notice Defense Copilot

**Homingo Hackathon · Edition 01**  
- **Track:** LLM Apps (Problem Statement C1: *"The $15-an-hour expert"*)  
- **Author:** Sathish (`sathiahrajam@gmail.com`) · Solo Builder  

---

## 1. Product Overview

NoticeDesk is an assistive legal and tax copilot built for Indian MSMEs and shopkeepers. When a small business owner receives a complex Goods and Services Tax (GST) notice or scrutiny intimation, NoticeDesk:
1. Translates statutory legal text into **clear, plain language** (English, தமிழ், and हिन्दी).
2. Extracts and highlights the **statutory response deadline** (preferring explicit dates stated in the notice, or standard CBIC statutory windows).
3. Outlines an immediate **action checklist** and required accounting documents.
4. Generates a formal, customizable **legal draft reply** ready to submit to the GST officer.
5. Grounds every finding in official CBIC rules with an **in-pipeline deterministic citation validator** that detects and blocks hallucinations.
6. When confidence is low, details are ambiguous, or the issue is outside GST scope, safely generates a **"Consult a CA"** escalation dossier.

---

## 2. Verified Statutory Notice Pairings (CBIC Ground Truth)

Every statutory notice in NoticeDesk's reference corpus has been verified against official CGST Acts and Rules:

| Form Name | Statutory Provision | Trigger & Legal Purpose | Statutory Response Window |
| :--- | :--- | :--- | :---: |
| **Form GST DRC-01B** | **Rule 88C** | Outward tax liability difference (GSTR-1 vs GSTR-3B) | **7 Days** |
| **Form GST DRC-01C** | **Rule 88D** | Input Tax Credit (ITC) difference (GSTR-2B vs GSTR-3B) | **7 Days** |
| **Form GST DRC-01D** | **Rule 142B read with Section 79** | Intimation for recovery of amounts declared in returns but unpaid | **7 Days** |
| **Form GST ASMT-10** | **Section 61 read with Rule 99** | Discrepancies noted during statutory return scrutiny | **30 Days** |
| **Form GST DRC-01A** | **Section 73 read with Rule 142(1A)** | Pre-notice intimation of tax ascertainment | **30 Days** |
| **Form GST DRC-01** | **Section 73 read with Rule 142(1)** | Formal Show Cause Notice (SCN) for demand of tax | **30 Days** |
| **Form GST GSTR-3A** | **Section 46 read with Rule 68** | Notice to return defaulter for failure to furnish periodic returns | **15 Days** |
| **Form GST REG-17** | **Section 29 read with Rule 22(1)** | Show cause notice for proposed cancellation of registration | **7 Working Days** |

---

## 3. Architecture & LLM Dual-Mode Execution

```
[Raw Notice Input] ──▶ [PII Masking (PAN/GSTIN)] ──▶ [Local BM25/IDF Retrieval (/data)]
                                                                  │
                                                                  ▼
[Verified Case File UI] ◀── [Deterministic Citation Validator] ◀── [LLM API: Gemini / OpenAI]
           │
           └──▶ [Low Confidence / Hallucination] ──▶ [Safe "Consult a CA" Fallback]
```

NoticeDesk operates in two distinct, transparent modes:
- **Live LLM Grounded Mode (Production):** When `GEMINI_API_KEY` or `OPENAI_API_KEY` is present, the app calls real foundation models (`gemini-2.0-flash` / `gpt-4o-mini`) using prompt grounding and strict structured JSON schemas. Output is passed through the deterministic citation validator before reaching the user.
- **Offline Deterministic Fallback Mode:** When no API key is present or during network dropouts, the system provides offline retrieval over `/data/sources.json`. The `/api/health` endpoint transparently indicates which provider is active.

---

## 4. Evaluation Methodology

NoticeDesk provides an automated evaluation harness in `/eval`:
- **Dataset:** 40 synthetic scenarios in [`eval/dataset.json`](./eval/dataset.json) categorized into:
  - *Standard Notices (15 cases):* DRC-01B, DRC-01C, ASMT-10, GSTR-3A, REG-17, DRC-01.
  - *Tricky Edge Cases (15 cases):* Section 16(4) time-barred credit, delayed supplier filing, RCM disputes, HSN code classification.
  - *Out-of-Scope Negative Controls (10 cases):* Personal Income Tax (ITR-1), TDS Section 194C, passport renewal, property tax.

### Running the Evaluation
```bash
# 1. Run with live LLM (Requires API Key):
export GEMINI_API_KEY="your_api_key_here"
python eval/benchmark.py

# 2. Run offline retrieval unit tests (No API key needed):
python eval/benchmark.py
```

*Note on Benchmarks:* In accordance with the Homingo Hackathon Code of Conduct, evaluation numbers are only published from verified live model runs with real latency, token costs, and un-tuned test splits.

---

## 5. Quickstart & Local Setup

### 1. Backend (Python FastAPI)
```bash
cd backend
pip install -r requirements.txt

# Optional: Add your API key in backend/.env for live LLM mode
# GEMINI_API_KEY=your_key_here

python -m uvicorn main:app --reload --port 8000
```
API health check: `http://localhost:8000/api/health`

### 2. Frontend (React + Vite + Tailwind CSS)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

---

## 6. AI & Tooling Attribution (Hackathon Code of Conduct)

In compliance with Homingo Hackathon guidelines:
- **AI Coding Assistants:** Antigravity AI Assistant.
- **Foundation Models:** Google Gemini (`gemini-2.0-flash`, `gemini-1.5-flash`) & OpenAI (`gpt-4o-mini`).
- **Libraries & Stack:** FastAPI, Pydantic, React 18, Vite, Tailwind CSS, Lucide React.
- **Data Policy:** 100% synthetic scenarios; zero real PII used.

*Disclaimer: NoticeDesk provides informational tax assistance and does not constitute formal legal advice.*
