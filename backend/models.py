from typing import List, Optional
from pydantic import BaseModel, Field


class CitationItem(BaseModel):
    act: str = Field(description="Act or set of rules (e.g. CGST Act 2017)")
    section_or_rule: str = Field(description="Exact section or rule cited")
    url: str = Field(description="Reference official CBIC / portal URL")
    quoted_passage: str = Field(description="Excerpt or summarized rationale")


class StatutoryDeadline(BaseModel):
    date: Optional[str] = Field(default=None, description="ISO format date YYYY-MM-DD or null")
    days_remaining: Optional[int] = Field(default=None, description="Days from today or standard statutory window")
    urgency: str = Field(default="medium", description="high, medium, or low")


class NoticeAnalysisResponse(BaseModel):
    case_id: str
    verdict: str
    notice_type: str
    statutory_deadline: StatutoryDeadline
    plain_summary: str
    action_checklist: List[str]
    required_documents: List[str]
    draft_reply: str
    citations: List[CitationItem]
    confidence_score: float
    escalate_to_ca: bool
    escalation_reason: Optional[str] = None
    language: str = "en"


class NoticeAnalysisRequest(BaseModel):
    notice_text: str
    language: str = "en"
