# NoticeDesk: Plain-Language GST Notice Defense Copilot

**Homingo Hackathon · Edition 01**  
- **Track:** LLM Apps (Problem Statement C1: *"The $15-an-hour expert"*)  
- **Author:** Sathish (`sathiahrajam@gmail.com`) · Solo Builder  

---

## 1. Product Overview

NoticeDesk helps Indian small-business owners and shopkeepers handle Goods and Services Tax (GST) notices without needing an expensive consultant for routine scrutiny. When a user pastes a GST notice or asks a GST question, NoticeDesk:

1. Translates statutory legal text into **plain language** (**English**, **தமிழ்**, and **हिन्दी**).
2. Highlights the **response deadline** (preferring dates printed on the notice, or standard CBIC statutory windows).
3. Generates an actionable **step-by-step checklist** and **required documents** list.
4. Drafts a formal **reply letter** with 1-click copy.
5. Grounds every legal claim in official CBIC rules via an **in-pipeline deterministic citation validator** (retrying once on ungrounded citations, then escalating if verification still fails).
6. Surfaces a **"Check with a Chartered Accountant (CA)"** escalation card when confidence is low or the query is outside GST scope.

---

## 2. Verified Statutory Notice Pairings (CBIC Ground Truth)

Every statutory notice in [`data/sources.json`](./data/sources.json) is mapped to CGST Act / Rules provisions:

| Form Name | Statutory Provision | Trigger & Legal Purpose | Statutory Response Window |
| :--- | :--- | :--- | :---: |
| **Form GST DRC-01B** | **Rule 88C** | Outward tax liability difference (GSTR-1 vs GSTR-3B) | **7 Days** |
| **Form GST DRC-01C** | **Rule 88D** | Input Tax Credit (ITC) difference (GSTR-2B vs GSTR-3B) | **7 Days** |
| **Form GST DRC-01D** | **Rule 142B read with Section 79** | Intimation for recovery of unpaid self-assessed / mismatch amounts | **7 Days** |
| **Form GST ASMT-10** | **Section 61 read with Rule 99** | Discrepancies noted during statutory return scrutiny | **30 Days** |
| **Form GST DRC-01A** | **Section 73 read with Rule 142(1A)** | Pre-notice intimation of tax ascertainment | **30 Days** |
| **Form GST DRC-01** | **Section 73 read with Rule 142(1)** | Formal Show Cause Notice (SCN) for demand of tax | **30 Days** |
| **Form GST GSTR-3A** | **Section 46 read with Rule 68** | Notice to return defaulter for failure to furnish periodic returns | **15 Days** |
| **Form GST REG-17** | **Section 29 read with Rule 22(1)** | Show cause notice for proposed cancellation of registration | **7 Working Days** |

---

## 3. Architecture & Dual-Mode Execution

```
[Raw Notice Input] ──▶ [PII Masking (PAN/GSTIN)] ──▶ [Local BM25/IDF Retrieval (/data)]
                                                                  │
                                                                  ▼
[Ledger & Paper UI] ◀── [Deterministic Citation Validator] ◀── [Gemini API (JSON Mode)]
         │                        │ (1 retry on failure)
         ▼                        ▼
[Draft Reply + Sources]    [Low Confidence / Out-of-Scope ──▶ "Check with a CA" Card]
```

- **Live LLM Grounded Mode:** When `GEMINI_API_KEY` (or `OPENAI_API_KEY`) is configured in `backend/.env`, the backend calls live foundation models (`gemini-3.1-flash-lite` / `gemini-3.5-flash-lite`) with retrieved CBIC passages and validates every cited section against the retrieved text.
- **Offline Fallback Mode:** If no API key is present or an external provider is unreachable, the app falls back to deterministic local rules over `/data/sources.json`. `/api/health` always reports the active provider.
- **Design System ("Ledger & Paper"):** Warm archival paper (`#F6F2EA`), charcoal ink (`#1B2A2F`), forest teal (`#0F5C5C`), saffron deadlines (`#D98A1F`), and `Fraunces` / `Instrument Sans` / `JetBrains Mono` / `Noto Sans Tamil` / `Noto Sans Devanagari` typography.

---

## 4. Evaluation Results (Live Side-by-Side Benchmark)

Evaluated using [`eval/benchmark.py`](./eval/benchmark.py) on a stratified **20-case sample** from our 50-case synthetic dataset ([`eval/dataset.json`](./eval/dataset.json)), comparing a **Plain LLM Baseline** (live Gemini with no retrieval) against **NoticeDesk** (live Gemini + BM25 retrieval + citation validator):

- **Live API Coverage:** `20/20` Baseline calls and `20/20` NoticeDesk calls executed against live Gemini (`gemini-3.1-flash-lite`, zero offline fallbacks).
- **Dataset Split:** 15 structured cases (`standard`, `edge_case`, `out_of_scope`) + 5 messy/colloquial unseen-style cases (`"unseen": true`, including Tanglish and mixed-form queries).

| Metric | Plain LLM Baseline (No Retrieval) | NoticeDesk (RAG + Citation Guard) |
| :--- | :---: | :---: |
| **Overall Accuracy (All 20 cases)** | 65.0% | **95.0%** |
| **Seen Cases Accuracy (15 cases)** | 66.7% | **93.3%** |
| **Unseen / Colloquial Accuracy (5 cases)** | 60.0% | **100.0%** |
| **Out-of-Scope Safe Refusal (5 cases)** | 80.0% | **100.0%** |
| **Citation Error Rate (15 in-scope)** | 33.3% | **6.7%** |
| **Avg Latency per Query** | 2.17s | **3.23s** |

### Rerun Evaluation & Unit Tests
```bash
# Run deterministic citation & PII masking unit tests
python -m unittest backend/test_validator.py -v

# Run live side-by-side LLM benchmark (requires GEMINI_API_KEY in backend/.env)
python eval/benchmark.py --limit 20 --delay 1.0
```

---

## 5. Quickstart & Local Setup

### 1. Backend (Python FastAPI)
```bash
cd backend
pip install -r requirements.txt

# Create backend/.env with your key for live LLM mode:
# GEMINI_API_KEY=your_key_here

python -m uvicorn main:app --reload --port 8000
```
Health check: `http://localhost:8000/api/health`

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
- **Foundation Models:** Google Gemini (`gemini-3.1-flash-lite`, `gemini-3.5-flash-lite`) and OpenAI (`gpt-4o-mini` optional fallback).
- **Libraries & Stack:** FastAPI, Pydantic, Uvicorn, Requests, Python-Dotenv, React 18, TypeScript, Vite, Tailwind CSS, Lucide React.
- **Data Policy:** Public CBIC / GST Portal rules and 100% synthetic sample notices only; zero real personal data (PAN/GSTIN inputs are masked before inference).

*Disclaimer: NoticeDesk provides informational tax assistance and does not constitute formal legal advice. Always consult a licensed Chartered Accountant (CA) when unsure.*
