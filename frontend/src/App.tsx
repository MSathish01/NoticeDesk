import { useState } from 'react';
import { 
  FileText, 
  Calendar, 
  CheckSquare, 
  Copy, 
  Check, 
  BookOpen, 
  Sparkles,
  ArrowRight,
  ExternalLink
} from 'lucide-react';

interface Citation {
  act: string;
  section_or_rule: string;
  url: string;
  quoted_passage: string;
}

interface AnalysisResult {
  case_id: string;
  verdict: string;
  notice_type: string;
  statutory_deadline: {
    date: string | null;
    days_remaining: number;
    urgency: string;
  };
  plain_summary: string;
  action_checklist: string[];
  required_documents: string[];
  draft_reply: string;
  citations: Citation[];
  confidence_score: number;
  escalate_to_ca: boolean;
  escalation_reason?: string;
  language: string;
}

const PRESET_NOTICES = [
  {
    title: "DRC-01C: Excess ITC Discrepancy",
    tag: "Rule 88D · 7 Days",
    text: "INTIMATION UNDER RULE 88D (FORM GST DRC-01C Part A): It is noticed that the Input Tax Credit availed by you in Form GSTR-3B for October 2026 exceeds the credit available in GSTR-2B by Rs. 24,500. You are requested to either pay the differential amount along with applicable interest under Section 50 via DRC-03 or file an explanation in Part B within seven (7) days."
  },
  {
    title: "DRC-01B: Tax Liability Mismatch",
    tag: "Rule 88C · 7 Days",
    text: "INTIMATION UNDER RULE 88C (FORM GST DRC-01B Part A): Analysis of returns indicates outward tax liability declared in Form GSTR-1 exceeds tax paid in Form GSTR-3B by Rs. 18,200. Reconcile differences and submit explanation in Part B or pay differential tax with interest within 7 days."
  },
  {
    title: "ASMT-10: Scrutiny of Returns",
    tag: "Section 61 · 30 Days",
    text: "NOTICE UNDER SECTION 61 READ WITH RULE 99 (FORM GST ASMT-10): Scrutiny of your returns for FY 2025-26 revealed variances in turnover reported versus bank realization and purchase credit eligibility. Furnish explanation in Form ASMT-11 within thirty (30) days."
  },
  {
    title: "GSTR-3A: Return Defaulter Notice",
    tag: "Section 46 · 15 Days",
    text: "NOTICE TO RETURN DEFAULTER UNDER SECTION 46 (FORM GST GSTR-3A): You have failed to furnish your monthly return in Form GSTR-3B for September 2026 by the due date. You are hereby called upon to furnish the return within 15 days, failing which tax liability will be assessed under Section 62."
  },
  {
    title: "REG-17: Proposed Registration Cancellation",
    tag: "Section 29 · 7 Days",
    text: "SHOW CAUSE NOTICE UNDER SECTION 29(2) (FORM GST REG-17): Whereas you have failed to furnish continuous returns for a period of six months, notice is hereby given to show cause why your registration should not be cancelled. Furnish reply in Form REG-18 within seven (7) working days."
  }
];

export default function App() {
  const [noticeText, setNoticeText] = useState("");
  const [language, setLanguage] = useState("en");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [copied, setCopied] = useState(false);

  const handleAnalyze = async () => {
    if (!noticeText.trim()) return;
    setLoading(true);

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ notice_text: noticeText, language })
      });
      if (!response.ok) throw new Error("Failed to analyze notice");
      const data: AnalysisResult = await response.json();
      setResult(data);
    } catch (err) {
      console.error(err);
      alert("Error contacting the NoticeDesk engine. Ensure the backend server is running.");
    } finally {
      setLoading(false);
    }
  };

  const handleCopy = () => {
    if (!result?.draft_reply) return;
    navigator.clipboard.writeText(result.draft_reply);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      {/* Header */}
      <header className="border-b border-ink/15 bg-surface px-6 py-4">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-primary text-white flex items-center justify-center font-serif font-bold text-lg">
              N
            </div>
            <div>
              <h1 className="font-serif text-xl font-bold tracking-tight">NoticeDesk</h1>
              <p className="text-xs text-ink-muted">Indian GST Notice Explainer & Defense Assistant</p>
            </div>
          </div>
          
          <div className="flex items-center gap-3 text-xs">
            <span className="font-mono text-ink-muted">Track: LLM Apps · Solo C1</span>
            <div className="flex bg-canvas border border-ink/20 rounded p-0.5">
              <button 
                onClick={() => setLanguage('en')}
                className={`px-2 py-1 rounded text-xs font-medium transition ${language === 'en' ? 'bg-primary text-white' : 'text-ink-muted'}`}
              >
                English
              </button>
              <button 
                onClick={() => setLanguage('ta')}
                className={`px-2 py-1 rounded text-xs font-medium transition ${language === 'ta' ? 'bg-primary text-white' : 'text-ink-muted'}`}
              >
                தமிழ்
              </button>
              <button 
                onClick={() => setLanguage('hi')}
                className={`px-2 py-1 rounded text-xs font-medium transition ${language === 'hi' ? 'bg-primary text-white' : 'text-ink-muted'}`}
              >
                हिन्दी
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Two-Pane Body */}
      <main className="flex-1 max-w-7xl mx-auto w-full p-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Left Pane: Notice Input & Presets */}
        <div className="lg:col-span-5 flex flex-col gap-5">
          <div className="bg-surface border border-ink/15 rounded p-5 shadow-sm">
            <h2 className="font-serif font-bold text-lg mb-2 flex items-center gap-2">
              <FileText className="w-4 h-4 text-primary" />
              Statutory Notice Input
            </h2>
            <p className="text-xs text-ink-muted mb-4">
              Paste your GST notice text or discrepancy intimation below. Synthetic samples are pre-loaded.
            </p>

            <textarea
              className="w-full h-48 p-3 text-sm bg-canvas border border-ink/20 rounded font-mono focus:outline-none focus:border-primary resize-none"
              placeholder="Paste notice body, order details, or DRC intimation here..."
              value={noticeText}
              onChange={(e) => setNoticeText(e.target.value)}
            />

            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs text-ink-muted">
                {noticeText.length} characters
              </span>
              <button
                onClick={handleAnalyze}
                disabled={loading || !noticeText.trim()}
                className="px-4 py-2 bg-primary hover:bg-primary-hover disabled:opacity-50 text-white rounded font-medium text-sm flex items-center gap-2 transition"
              >
                {loading ? (
                  <>Verifying Sources...</>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    Analyze & Ground
                  </>
                )}
              </button>
            </div>
          </div>

          {/* Synthetic Presets */}
          <div className="bg-surface border border-ink/15 rounded p-5 shadow-sm">
            <h3 className="font-serif font-semibold text-sm mb-3 text-ink-muted uppercase tracking-wider">
              Quick Synthetic Presets (Try These)
            </h3>
            <div className="flex flex-col gap-2.5">
              {PRESET_NOTICES.map((preset, idx) => (
                <button
                  key={idx}
                  onClick={() => setNoticeText(preset.text)}
                  className="text-left p-3 rounded border border-ink/15 hover:border-primary bg-canvas/60 hover:bg-canvas transition flex flex-col gap-1"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-medium text-xs text-ink">{preset.title}</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-accent-deadline/15 text-accent-deadline font-bold">
                      {preset.tag}
                    </span>
                  </div>
                  <span className="text-xs text-ink-muted line-clamp-1 font-mono">
                    {preset.text}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Right Pane: Generated Case File */}
        <div className="lg:col-span-7 flex flex-col">
          {result ? (
            <div className="bg-surface border border-ink/15 rounded p-6 shadow-sm flex flex-col gap-6">
              
              {/* Header Case Title & Case ID */}
              <div className="flex items-start justify-between border-b border-ink/10 pb-4">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs font-mono px-2 py-0.5 rounded bg-ink/10 text-ink font-semibold">
                      {result.case_id}
                    </span>
                    <span className="text-xs font-mono font-bold text-primary">
                      {result.notice_type}
                    </span>
                  </div>
                  <h3 className="font-serif font-bold text-xl text-ink">
                    {result.verdict}
                  </h3>
                </div>

                {/* Saffron Deadline Badge */}
                <div className="flex flex-col items-end">
                  <div className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-accent-deadline/15 border border-accent-deadline text-accent-deadline font-mono font-bold text-xs">
                    <Calendar className="w-3.5 h-3.5" />
                    <span>{result.statutory_deadline.days_remaining} Days to Respond</span>
                  </div>
                  <span className="text-[10px] text-ink-muted mt-1">Statutory Response Window</span>
                </div>
              </div>

              {/* Plain Meaning */}
              <div>
                <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted mb-1.5">
                  Plain Language Meaning
                </h4>
                <p className="text-sm leading-relaxed text-ink/90 bg-canvas/40 p-3 rounded border border-ink/10">
                  {result.plain_summary}
                </p>
              </div>

              {/* Action Steps Checklist */}
              <div>
                <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted mb-2 flex items-center gap-1.5">
                  <CheckSquare className="w-3.5 h-3.5 text-primary" />
                  Immediate Steps to Take
                </h4>
                <div className="flex flex-col gap-2">
                  {result.action_checklist.map((step, i) => (
                    <div key={i} className="flex items-start gap-2 text-sm text-ink/90">
                      <span className="w-4 h-4 rounded-full bg-primary/10 text-primary text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5">
                        {i + 1}
                      </span>
                      <span>{step}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Documents Needed */}
              <div>
                <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted mb-1.5">
                  Required Documents
                </h4>
                <div className="flex flex-wrap gap-2">
                  {result.required_documents.map((doc, idx) => (
                    <span key={idx} className="text-xs px-2.5 py-1 rounded bg-canvas border border-ink/15 font-mono text-ink">
                      {doc}
                    </span>
                  ))}
                </div>
              </div>

              {/* Draft Reply Box with 1-Click Copy */}
              <div className="border border-ink/15 rounded bg-canvas/30 p-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted">
                    Formal Legal Draft Reply
                  </h4>
                  <button
                    onClick={handleCopy}
                    className="flex items-center gap-1 text-xs font-medium text-primary hover:text-primary-hover transition"
                  >
                    {copied ? (
                      <>
                        <Check className="w-3.5 h-3.5 text-success" />
                        Copied!
                      </>
                    ) : (
                      <>
                        <Copy className="w-3.5 h-3.5" />
                        Copy Draft
                      </>
                    )}
                  </button>
                </div>
                <pre className="font-mono text-xs text-ink/80 whitespace-pre-wrap leading-relaxed max-h-48 overflow-y-auto bg-surface p-3 rounded border border-ink/10">
                  {result.draft_reply}
                </pre>
              </div>

              {/* Verified Sources & Citations */}
              <div className="border-t border-ink/10 pt-4 flex flex-col gap-2">
                <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted flex items-center gap-1.5">
                  <BookOpen className="w-3.5 h-3.5 text-primary" />
                  Verified Statutory Citations
                </h4>
                {result.citations.map((c, i) => (
                  <div key={i} className="flex items-center justify-between bg-surface p-2.5 rounded border border-ink/15 text-xs">
                    <div>
                      <span className="font-bold font-mono text-primary mr-2">[{c.section_or_rule}]</span>
                      <span className="text-ink-muted">{c.act}</span>
                    </div>
                    <a 
                      href={c.url} 
                      target="_blank" 
                      rel="noreferrer" 
                      className="text-primary hover:underline flex items-center gap-1 font-mono text-[11px]"
                    >
                      Official Gazette
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                ))}
              </div>

              {/* Confidence / Guardrail Status */}
              <div className="bg-canvas border border-ink/15 rounded p-3 flex items-center justify-between text-xs font-mono">
                <span className="text-ink-muted">
                  Grounding Confidence: <strong className="text-primary">{(result.confidence_score * 100).toFixed(0)}%</strong>
                </span>
                <span className="text-ink-muted">
                  Status: <strong className="text-success">Verified Against CBIC Rules</strong>
                </span>
              </div>

            </div>
          ) : (
            <div className="h-full bg-surface border border-ink/15 border-dashed rounded p-12 flex flex-col items-center justify-center text-center text-ink-muted">
              <FileText className="w-12 h-12 text-ink/20 mb-3" />
              <h3 className="font-serif font-bold text-base text-ink mb-1">
                No Notice Analyzed Yet
              </h3>
              <p className="text-xs max-w-sm mb-4">
                Select one of the sample notices on the left or paste your own GST query to generate a complete legal case file.
              </p>
              <button
                onClick={() => setNoticeText(PRESET_NOTICES[0].text)}
                className="text-xs font-medium text-primary hover:underline flex items-center gap-1"
              >
                Load Sample Notice DRC-01C
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          )}
        </div>

      </main>

      {/* Footer / Disclaimer */}
      <footer className="border-t border-ink/10 bg-surface/50 py-3 px-6 text-center text-xs text-ink-muted">
        NoticeDesk is an assistive legal intelligence tool for Indian MSMEs. Strictly uses synthetic examples for demonstration. Not formal legal advice.
      </footer>
    </div>
  );
}
