import os
import sys
import re
import uuid

# Ensure backend directory is in path regardless of launch directory
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models import NoticeAnalysisRequest, NoticeAnalysisResponse, StatutoryDeadline, CitationItem
from search import LocalKnowledgeBase
from validator import verify_citations
from llm_client import call_llm_for_analysis

app = FastAPI(title="NoticeDesk API", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

kb = LocalKnowledgeBase()

# PII Regex patterns for Indian compliance
GSTIN_PATTERN = r'\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}\b'
PAN_PATTERN = r'\b[A-Z]{5}\d{4}[A-Z]{1}\b'


def mask_pii(text: str) -> str:
    """Masks Indian PAN and GSTIN numbers to protect privacy."""
    text = re.sub(GSTIN_PATTERN, "[MASKED_GSTIN]", text)
    text = re.sub(PAN_PATTERN, "[MASKED_PAN]", text)
    return text


TRANSLATIONS = {
    "ta": {
        "drc01c_verdict": "GSTR-2B மற்றும் GSTR-3B இடையே உள்ள உள்ளீட்டு வரி வரவு (ITC) முரண்பாட்டுக்கான அறிவிப்பு (படிவம் DRC-01C).",
        "drc01c_summary": "உங்கள் GSTR-2B அறிக்கையில் உள்ளதை விட GSTR-3B இல் அதிக ITC கோரப்பட்டுள்ளது (விதி 88D). 7 நாட்களுக்குள் விளக்கம் அளிக்க வேண்டும் அல்லது தொகையை செலுத்த வேண்டும்.",
        "drc01b_verdict": "GSTR-1 மற்றும் GSTR-3B இடையே உள்ள வரி பொறுப்பு முரண்பாடு (படிவம் DRC-01B).",
        "drc01b_summary": "GSTR-1 இல் கணக்கிடப்பட்ட வெளிச்செல்லும் வரி GSTR-3B இல் செலுத்திய வரியை விட அதிகமாக உள்ளது (விதி 88C). 7 நாட்களுக்குள் தீர்வு காண வேண்டும்.",
        "asmt10_verdict": "பிரிவு 61 மற்றும் விதி 99 இன் கீழ் வருடாந்திர வரி கணக்கு தணிக்கை அறிவிப்பு (படிவம் ASMT-10).",
        "asmt10_summary": "வரி அதிகாரி உங்கள் வருடாந்திர தாக்கலில் முரண்பாடுகளை கண்டறிந்துள்ளார். 30 நாட்களுக்குள் படிவம் ASMT-11 மூலம் விளக்கம் அளிக்க வேண்டும்."
    },
    "hi": {
        "drc01c_verdict": "GSTR-2B और GSTR-3B के बीच इनपुट टैक्स क्रेडिट (ITC) अंतर का नोटिस (फॉर्म DRC-01C)।",
        "drc01c_summary": "GSTR-3B में दावा किया गया ITC आपके GSTR-2B से अधिक है (नियम 88D)। 7 दिनों के भीतर कारण बताएं या अंतर राशि का भुगतान करें।",
        "drc01b_verdict": "GSTR-1 और GSTR-3B के बीच कर देयता में अंतर (फॉर्म DRC-01B)।",
        "drc01b_summary": "GSTR-1 में घोषित कर GSTR-3B में भुगतान किए गए कर से अधिक है (नियम 88C)। 7 दिनों में स्पष्टीकरण देना अनिवार्य है।",
        "asmt10_verdict": "धारा 61 एवं नियम 99 के तहत रिटर्न जांच नोटिस (फॉर्म ASMT-10)।",
        "asmt10_summary": "कर अधिकारी ने आपके रिटर्न में विसंगतियां पाई हैं। 30 दिनों के भीतर ASMT-11 में बिंदुवार स्पष्टीकरण प्रस्तुत करें।"
    }
}


@app.get("/api/health")
def health_check():
    has_api_key = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY"))
    active_provider = "Gemini API" if os.environ.get("GEMINI_API_KEY") else ("OpenAI API" if os.environ.get("OPENAI_API_KEY") else "Offline Grounded Rules")
    return {
        "status": "ok",
        "app": "NoticeDesk Engine",
        "documents_indexed": len(kb.documents),
        "llm_integration": has_api_key,
        "active_provider": active_provider
    }


@app.post("/api/analyze", response_model=NoticeAnalysisResponse)
def analyze_notice(request: NoticeAnalysisRequest):
    raw_text = request.notice_text.strip()
    if not raw_text:
        raise HTTPException(status_code=400, detail="Notice text cannot be empty.")

    # Apply PII Masking
    notice_text = mask_pii(raw_text)

    # Check for obvious out-of-scope queries (e.g. income tax, driving license)
    lower_text = notice_text.lower()
    is_out_of_scope = any(k in lower_text for k in ["income tax", "itr-1", "itr-2", "passport", "driving license", "aadhaar", "tds on salary", "property tax"])
    if is_out_of_scope:
        return NoticeAnalysisResponse(
            case_id=f"ND-{uuid.uuid4().hex[:6].upper()}",
            verdict="Query is Out of Scope for Indian GST Scrutiny Engine",
            notice_type="Non-GST / Out of Scope",
            statutory_deadline=StatutoryDeadline(date=None, days_remaining=0, urgency="low"),
            plain_summary="This system specializes in Indian GST statutory notices (ASMT-10, DRC-01B, DRC-01C, DRC-01, GSTR-3A). The submitted query relates to direct tax or non-GST public services.",
            action_checklist=["Please consult a certified Tax Consultant or Chartered Accountant for non-GST legal matters."],
            required_documents=["Relevant non-GST records"],
            draft_reply="N/A - Non-GST matter.",
            citations=[],
            confidence_score=0.15,
            escalate_to_ca=True,
            escalation_reason="Query is not a recognized GST statutory notice or return discrepancy.",
            language=request.language
        )

    # Retrieve relevant legal sources
    matched_sources = kb.search(notice_text, top_k=4)
    retrieved_contexts = [f"{s.get('section', '')}: {s.get('summary', '')}" for s in matched_sources]

    # ATTEMPT 1: REAL LLM INVOCATION (if API key is present) with 1 retry on citation failure
    retry_note = ""
    for attempt in range(2):
        llm_output = call_llm_for_analysis(
            notice_text,
            matched_sources,
            language=request.language,
            strict_retry_note=retry_note
        )
        if not llm_output:
            break
        try:
            citations_raw = llm_output.get("citations", [])
            citations_list = [CitationItem(**c) for c in citations_raw]

            # Skip citation requirement if LLM explicitly escalated an out-of-scope / ambiguous query
            llm_escalated = bool(llm_output.get("escalate_to_ca", False))
            passed, valid_cits, dropped = verify_citations(citations_list, retrieved_contexts)

            if not llm_escalated and not passed and attempt == 0:
                retry_note = (
                    f"Previous attempt cited ungrounded sections ({dropped}) or lacked valid citations. "
                    "Cite ONLY exact section_or_rule strings present in the VERIFIED CBIC SOURCES."
                )
                continue

            deadline_data = llm_output.get("statutory_deadline") or {}
            days_rem = deadline_data.get("days_remaining")
            if days_rem is None:
                days_rem = 30
            statutory_deadline = StatutoryDeadline(
                date=deadline_data.get("date"),
                days_remaining=days_rem,
                urgency=deadline_data.get("urgency") or ("high" if days_rem <= 7 else "medium")
            )

            # If citation check still fails on retry, force safe CA escalation
            escalate = llm_escalated or not passed
            escalation_reason = llm_output.get("escalation_reason")
            if not passed and not llm_escalated and not escalation_reason:
                escalation_reason = f"Citations failed verification against official CBIC sources: {dropped}"

            return NoticeAnalysisResponse(
                case_id=f"ND-{uuid.uuid4().hex[:6].upper()}",
                verdict=llm_output.get("verdict", "Statutory GST Notice Analysis"),
                notice_type=llm_output.get("notice_type", "GST Notice"),
                statutory_deadline=statutory_deadline,
                plain_summary=llm_output.get("plain_summary", ""),
                action_checklist=llm_output.get("action_checklist", []),
                required_documents=llm_output.get("required_documents", []),
                draft_reply=llm_output.get("draft_reply", ""),
                citations=valid_cits,
                confidence_score=llm_output.get("confidence_score", 0.90) if (passed and not escalate) else 0.35,
                escalate_to_ca=escalate,
                escalation_reason=escalation_reason,
                language=request.language
            )
        except Exception as parse_err:
            print(f"Error parsing LLM response (attempt {attempt + 1}): {parse_err}.")
            if attempt == 1:
                break

    # ATTEMPT 2: VERIFIED GROUNDED RULE-BASED FALLBACK (Offline mode or missing key)
    is_drc01d = "drc-01d" in lower_text or "rule 142b" in lower_text or "section 79" in lower_text
    is_drc01c = "drc-01c" in lower_text or "rule 88d" in lower_text or "gstr-2b" in lower_text or "excess itc" in lower_text
    is_drc01b = "drc-01b" in lower_text or "rule 88c" in lower_text or "liability mismatch" in lower_text
    is_asmt10 = "asmt-10" in lower_text or "asmt 10" in lower_text or "section 61" in lower_text or "scrutiny" in lower_text
    is_gstr3a = "gstr-3a" in lower_text or "defaulter" in lower_text or "section 46" in lower_text
    is_reg17 = "reg-17" in lower_text or "cancellation" in lower_text or "section 29" in lower_text

    lang = request.language

    if is_drc01d:
        primary_source = next((s for s in matched_sources if "142B" in s["section"]), matched_sources[0])
        notice_type = "Form GST DRC-01D · Rule 142B"
        verdict = "Pre-recovery intimation for unpaid self-assessed tax or return differences under Section 79."
        deadline_days = 7
        summary = "An amount recoverable under Section 79 remains unpaid. Under Rule 142B, you have 7 days to pay the dues with interest or submit a representation before coercive recovery (like bank attachment) begins."
        steps = [
            "Verify the recoverable amount in Part II of your Electronic Liability Register (PMT-01).",
            "If valid, pay the tax and interest within 7 days via Form GST DRC-03 or cash ledger.",
            "If disputed or already paid, file a formal representation with payment challans and request a hearing."
        ]
        docs = [
            "Electronic Liability Register (PMT-01) extract",
            "DRC-03 / PMT-06 payment challans if already paid",
            "Copy of prior DRC-01B / DRC-01C replies if filed"
        ]
        draft_reply = (
            "To,\nThe Proper Officer,\nGST Division.\n\n"
            "Sub: Representation against Form GST DRC-01D under Rule 142B.\n\n"
            "Respected Sir/Madam,\n"
            "With reference to the intimation in Form GST DRC-01D, we submit that the matter is under reconciliation / has been discharged via DRC-03. "
            "Copies of the relevant challans and return filings are enclosed. We kindly request you to refrain from coercive recovery under Section 79 and grant a personal hearing under Section 75(4)."
        )
    elif is_drc01c:
        primary_source = next((s for s in matched_sources if "88D" in s["section"]), matched_sources[0])
        notice_type = "Form GST DRC-01C (Part A) · Rule 88D"
        verdict = TRANSLATIONS.get(lang, {}).get("drc01c_verdict", "Discrepancy intimation for excess Input Tax Credit claimed in GSTR-3B vs GSTR-2B.")
        deadline_days = 7
        summary = TRANSLATIONS.get(lang, {}).get("drc01c_summary", "The GST system identified that the ITC claimed in GSTR-3B exceeds the credit available in GSTR-2B under Rule 88D. You have 7 days to pay the excess amount via DRC-03 or submit an explanation in Part B.")
        steps = [
            "Download Form GSTR-2B for the period and reconcile invoice by invoice with your purchase register.",
            "Identify missing supplier filings, delayed uploads, or timing differences.",
            "File Form DRC-01C Part B on the GST portal with invoice details or reverse the excess credit in DRC-03."
        ]
        docs = [
            "Purchase Invoices & GSTR-2B reconciliation sheet",
            "Proof of payment to suppliers within 180 days (bank statement)",
            "Supplier confirmation of tax payment where applicable"
        ]
        draft_reply = (
            "To,\nThe Proper Officer,\nGST Ward Office.\n\n"
            "Sub: Reply to Form GST DRC-01C for discrepancy in ITC availed under Rule 88D.\n\n"
            "Respected Sir/Madam,\n"
            "With reference to the intimation in Form DRC-01C, we have verified our purchase records against GSTR-2B. "
            "The difference represents genuine business purchases where suppliers filed their returns subsequently. "
            "Supporting reconciliation statements and tax invoices are enclosed for your kind perusal."
        )
    elif is_drc01b:
        primary_source = next((s for s in matched_sources if "88C" in s["section"]), matched_sources[0])
        notice_type = "Form GST DRC-01B (Part A) · Rule 88C"
        verdict = TRANSLATIONS.get(lang, {}).get("drc01b_verdict", "Tax liability mismatch between GSTR-1 and GSTR-3B.")
        deadline_days = 7
        summary = TRANSLATIONS.get(lang, {}).get("drc01b_summary", "Your outward tax liability reported in GSTR-1 is higher than the tax paid in GSTR-3B under Rule 88C. An explanation in Part B or payment via DRC-03 is mandatory within 7 days.")
        steps = [
            "Cross-verify outward supply registers against GSTR-1 and GSTR-3B.",
            "Identify whether the difference was due to clerical error, debit notes, or advance adjustments.",
            "Submit Form DRC-01B Part B with detailed reasons or pay the differential tax with interest via DRC-03."
        ]
        docs = [
            "Monthly sales register and GSTR-1 return copy",
            "GSTR-3B filing acknowledgment and payment challans",
            "Credit/Debit note adjustments register"
        ]
        draft_reply = (
            "To,\nThe Proper Officer,\nGST Department.\n\n"
            "Sub: Explanation in response to Form GST DRC-01B for tax liability difference under Rule 88C.\n\n"
            "Respected Sir/Madam,\n"
            "In response to Form DRC-01B, we respectfully submit that the variance between GSTR-1 and GSTR-3B arose due to "
            "an inadvertent typographical error in GSTR-1 which was subsequently adjusted in next month's return. "
            "Relevant sales records and reconciliation are attached."
        )
    elif is_gstr3a:
        primary_source = next((s for s in matched_sources if "46" in s["section"]), matched_sources[0])
        notice_type = "Form GST GSTR-3A · Section 46"
        verdict = "Notice to return defaulter for non-filing of periodic returns."
        deadline_days = 15
        summary = "You have not filed your GST return (GSTR-3B / GSTR-9) for the tax period. You must file the return within 15 days, or the tax officer may initiate best judgment assessment under Section 62."
        steps = [
            "Reconcile sales and purchase registers immediately.",
            "Compute tax liabilities, interest, and late fees.",
            "File the overdue return on the GST portal within 15 days."
        ]
        docs = [
            "Sales and purchase statements for the period",
            "Challan payment proofs",
            "Bank statements confirming turnover"
        ]
        draft_reply = (
            "To,\nThe Proper Officer,\nGST Ward.\n\n"
            "Sub: Compliance to notice Form GST GSTR-3A under Section 46.\n\n"
            "Respected Sir/Madam,\n"
            "We acknowledge receipt of notice GSTR-3A. Due to unavoidable technical and operational reasons, return filing was delayed. "
            "We have now completed the reconciliation and successfully filed the overdue return along with applicable late fees and interest."
        )
    elif is_reg17:
        primary_source = next((s for s in matched_sources if "29" in s["section"]), matched_sources[0])
        notice_type = "Form GST REG-17 · Section 29"
        verdict = "Show cause notice for proposed cancellation of GST registration."
        deadline_days = 7
        summary = "The proper officer proposes to cancel your GST registration (e.g. continuous non-filing or non-functioning business). Reply in Form REG-18 within 7 working days is mandatory."
        steps = [
            "Identify the specific reason for cancellation cited in REG-17.",
            "File all pending returns and clear outstanding liabilities if non-filing was the cause.",
            "Submit a detailed reply in Form GST REG-18 within 7 working days."
        ]
        docs = [
            "All pending return acknowledgment copies",
            "Proof of principal place of business (electricity bill / rent agreement)",
            "Bank account statements showing active business transactions"
        ]
        draft_reply = (
            "To,\nThe Proper Officer,\nGST Division.\n\n"
            "Sub: Reply to Show Cause Notice for cancellation in Form GST REG-18.\n\n"
            "Respected Sir/Madam,\n"
            "In response to notice Form GST REG-17, we state that our business remains actively operative. All pending returns have now been filed and liabilities discharged. We humbly request you to drop the cancellation proceedings."
        )
    else:
        primary_source = matched_sources[0]
        notice_type = "Form GST ASMT-10 · Section 61"
        verdict = TRANSLATIONS.get(lang, {}).get("asmt10_verdict", "Scrutiny notice seeking clarification on return discrepancies under Section 61.")
        deadline_days = 30
        summary = TRANSLATIONS.get(lang, {}).get("asmt10_summary", "The proper officer has flagged discrepancies during return scrutiny under Section 61 and Rule 99. You must provide a point-by-point clarification within 30 days in Form ASMT-11.")
        steps = [
            "Review the specific observations mentioned by the tax officer.",
            "Gather supporting commercial documents, invoices, and bank statements.",
            "File a formal response in Form ASMT-11 explaining each observation with documentary proof."
        ]
        docs = [
            "Audited financial statements and relevant GSTR-9/9C",
            "Copies of relevant invoices and e-Way bills",
            "Bank statements showing realization of sales"
        ]
        draft_reply = (
            "To,\nThe Superintendent of Central/State Tax,\nGST Division.\n\n"
            "Sub: Reply to Form GST ASMT-10 in Form ASMT-11 under Section 61.\n\n"
            "Respected Sir/Madam,\n"
            "We acknowledge receipt of notice Form GST ASMT-10. We have reviewed the observations and submit our point-wise "
            "clarification along with all supporting ledgers, invoices, and returns. "
            "We request you to accept the explanation and drop the proceedings."
        )

    citation_item = CitationItem(
        act=primary_source["source"],
        section_or_rule=primary_source["section"],
        url=primary_source["url"],
        quoted_passage=primary_source["summary"]
    )

    passed, valid_cits, _ = verify_citations([citation_item], retrieved_contexts)

    return NoticeAnalysisResponse(
        case_id=f"ND-{uuid.uuid4().hex[:6].upper()}",
        verdict=verdict,
        notice_type=notice_type,
        statutory_deadline=StatutoryDeadline(
            date=None,
            days_remaining=deadline_days,
            urgency="high" if deadline_days <= 7 else "medium"
        ),
        plain_summary=summary,
        action_checklist=steps,
        required_documents=docs,
        draft_reply=draft_reply,
        citations=valid_cits if passed else [],
        confidence_score=0.96 if passed else 0.50,
        escalate_to_ca=not passed,
        escalation_reason=None if passed else "Statutory reference could not be verified against official rules.",
        language=lang
    )
