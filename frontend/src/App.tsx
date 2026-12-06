import { useEffect, useState } from 'react';
import {
  FileText,
  Calendar,
  CheckSquare,
  Copy,
  Check,
  ShieldAlert,
  BookOpen,
  Sparkles,
  ArrowRight,
  ExternalLink,
  AlertCircle,
  RotateCcw,
  ChevronDown,
  ChevronUp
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

interface HealthStatus {
  status: string;
  active_provider: string;
  documents_indexed: number;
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
    title: "Out-of-Scope Test (Income Tax)",
    tag: "Guardrail Check",
    text: "Received an intimation under Section 143(1) of the Income Tax Act for ITR-1 salary TDS mismatch of Rs. 6,400. How should I respond?"
  }
];

export default function App() {
  const [noticeText, setNoticeText] = useState("");
  const [language, setLanguage] = useState("en");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [copied, setCopied] = useState(false);
  const [expandedCitation, setExpandedCitation] = useState<number | null>(0);
  const [health, setHealth] = useState<HealthStatus | null>(null);

  useEffect(() => {
    fetch('/api/health')
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data) setHealth(data);
      })
      .catch(() => setHealth(null));
  }, []);

  const handleAnalyze = async () => {
    if (!noticeText.trim()) return;
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ notice_text: noticeText, language })
      });
      if (!response.ok) {
        throw new Error(`Server returned status ${response.status}`);
      }
      const data: AnalysisResult = await response.json();
      setResult(data);
      setExpandedCitation(0);
    } catch (err) {
      console.error(err);
      setError("Could not reach the NoticeDesk API. Make sure the Python backend is running on port 8000.");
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

  const confidenceLabel = result
    ? result.escalate_to_ca || result.confidence_score < 0.6
      ? "Check with a CA"
      : result.confidence_score >= 0.85
      ? "High Confidence"
      : "Medium Confidence"
    : "";

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      {/* Header */}
      <header className="border-b border-ink/15 bg-surface px-6 py-4">
        <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-primary text-white flex items-center justify-center font-serif font-bold text-lg">
              N
            </div>
            <div>
              <h1 className="font-serif text-xl font-bold tracking-tight">NoticeDesk</h1>
              <p className="text-xs text-ink-muted">Plain-Language GST Notice Copilot for Indian Small Businesses</p>
            </div>
          </div>

          <div className="flex items-center gap-3 text-xs">
            {health && (
              <span className="hidden sm:inline-flex items-center gap-1.5 font-mono px-2.5 py-1 rounded bg-canvas border border-ink/15 text-ink-muted">
                <span className="w-1.5 h-1.5 rounded-full bg-success" />
                {health.active_provider} · {health.documents_indexed} rules
              </span>
            )}
            <div className="flex bg-canvas border border-ink/20 rounded p-0.5" role="group" aria-label="Output language">
              <button
                onClick={() => setLanguage('en')}
                className={`px-2.5 py-1 rounded text-xs font-medium transition ${language === 'en' ? 'bg-primary text-white' : 'text-ink-muted hover:text-ink'}`}
              >
                English
              </button>
              <button
                onClick={() => setLanguage('ta')}
                className={`px-2.5 py-1 rounded text-xs font-medium transition ${language === 'ta' ? 'bg-primary text-white' : 'text-ink-muted hover:text-ink'}`}
              >
                தமிழ்
              </button>
              <button
                onClick={() => setLanguage('hi')}
                className={`px-2.5 py-1 rounded text-xs font-medium transition ${language === 'hi' ? 'bg-primary text-white' : 'text-ink-muted hover:text-ink'}`}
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
          <div className="bg-surface border border-ink/15 rounded p-5">
            <h2 className="font-serif font-bold text-lg mb-1.5 flex items-center gap-2">
              <FileText className="w-4 h-4 text-primary" />
              Statutory Notice Input
            </h2>
            <p className="text-xs text-ink-muted mb-4">
              Paste your GST notice text or question below. PAN and GSTIN numbers are masked automatically.
            </p>

            <textarea
              aria-label="GST notice text"
              className="w-full h-48 p-3 text-sm bg-canvas border border-ink/20 rounded font-mono focus:outline-none focus:ring-2 focus:ring-primary/40 focus:border-primary resize-none"
              placeholder="Paste notice body, order details, or DRC intimation here..."
              value={noticeText}
              onChange={(e) => setNoticeText(e.target.value)}
            />

            <div className="mt-4 flex items-center justify-between">
              <span className="text-xs font-mono text-ink-muted">
                {noticeText.length} chars
              </span>
              <button
                onClick={handleAnalyze}
                disabled={loading || !noticeText.trim()}
                className="px-4 py-2 bg-primary hover:bg-primary-hover disabled:opacity-50 text-white rounded font-medium text-sm flex items-center gap-2 transition focus:outline-none focus:ring-2 focus:ring-primary/50"
              >
                {loading ? (
                  <>Analyzing & Verifying...</>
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
          <div className="bg-surface border border-ink/15 rounded p-5">
            <h3 className="font-serif font-semibold text-xs mb-3 text-ink-muted uppercase tracking-wider">
              Sample Synthetic Notices
            </h3>
            <div className="flex flex-col gap-2.5">
              {PRESET_NOTICES.map((preset, idx) => (
                <button
                  key={idx}
                  onClick={() => {
                    setNoticeText(preset.text);
                    setError(null);
                  }}
                  className="text-left p-3 rounded border border-ink/15 hover:border-primary bg-canvas/60 hover:bg-canvas transition flex flex-col gap-1 focus:outline-none focus:ring-2 focus:ring-primary/40"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-medium text-xs text-ink">{preset.title}</span>
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-accent-deadline/15 text-accent-deadline font-bold shrink-0">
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
          {error ? (
            <div className="bg-surface border border-danger/40 rounded p-6 flex flex-col gap-3">
              <div className="flex items-center gap-2 text-danger font-serif font-bold text-base">
                <AlertCircle className="w-5 h-5" />
                Analysis Request Failed
              </div>
              <p className="text-sm text-ink/80">{error}</p>
              <div>
                <button
                  onClick={handleAnalyze}
                  className="px-3.5 py-1.5 bg-primary text-white rounded text-xs font-medium inline-flex items-center gap-1.5 hover:bg-primary-hover transition"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  Retry Analysis
                </button>
              </div>
            </div>
          ) : loading ? (
            <div className="bg-surface border border-ink/15 rounded p-8 flex flex-col gap-4 animate-pulse">
              <div className="h-5 w-40 bg-ink/10 rounded" />
              <div className="h-7 w-3/4 bg-ink/10 rounded" />
              <div className="h-20 w-full bg-ink/5 rounded border border-ink/10" />
              <div className="h-28 w-full bg-ink/5 rounded border border-ink/10" />
            </div>
          ) : result ? (
            <div className="bg-surface border border-ink/15 rounded p-6 flex flex-col gap-6">
              {/* Escalation Banner when confidence is low or out-of-scope */}
              {result.escalate_to_ca && (
                <div className="bg-danger/5 border border-danger/40 rounded p-4 flex items-start gap-3">
                  <ShieldAlert className="w-5 h-5 text-danger shrink-0 mt-0.5" />
                  <div>
                    <h4 className="font-serif font-bold text-sm text-danger">
                      Check with a Chartered Accountant (CA)
                    </h4>
                    <p className="text-xs text-ink/80 mt-1 leading-relaxed">
                      {result.escalation_reason || "NoticeDesk could not verify all statutory citations or this query falls outside standard GST notice rules."}
                    </p>
                  </div>
                </div>
              )}

              {/* Header Case Title & Deadline */}
              <div className="flex flex-wrap items-start justify-between gap-4 border-b border-ink/10 pb-4">
                <div className="flex-1 min-w-[240px]">
                  <div className="flex flex-wrap items-center gap-2 mb-1.5">
                    <span className="text-xs font-mono px-2 py-0.5 rounded bg-ink/10 text-ink font-semibold">
                      {result.case_id}
                    </span>
                    <span className="text-xs font-mono font-bold text-primary">
                      {result.notice_type}
                    </span>
                  </div>
                  <h3 className="font-serif font-bold text-xl text-ink leading-snug">
                    {result.verdict}
                  </h3>
                </div>

                {/* Saffron Deadline Badge */}
                {!result.escalate_to_ca && (
                  <div className="flex flex-col items-end shrink-0">
                    <div className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-accent-deadline/15 border border-accent-deadline text-accent-deadline font-mono font-bold text-xs">
                      <Calendar className="w-3.5 h-3.5" />
                      <span>
                        {result.statutory_deadline.date
                          ? `Due ${result.statutory_deadline.date}`
                          : `${result.statutory_deadline.days_remaining} Days to Respond`}
                      </span>
                    </div>
                    <span className="text-[10px] text-ink-muted mt-1 font-mono">
                      {result.statutory_deadline.date
                        ? `Printed notice deadline`
                        : "Statutory response window"}
                    </span>
                  </div>
                )}
              </div>

              {/* Plain Meaning */}
              <div>
                <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted mb-1.5">
                  Plain Language Meaning
                </h4>
                <p className="text-[15px] leading-relaxed text-ink/90 bg-canvas/50 p-3.5 rounded border border-ink/10">
                  {result.plain_summary}
                </p>
              </div>

              {/* Action Steps Checklist */}
              {result.action_checklist.length > 0 && (
                <div>
                  <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted mb-2 flex items-center gap-1.5">
                    <CheckSquare className="w-3.5 h-3.5 text-primary" />
                    Steps to Respond
                  </h4>
                  <div className="flex flex-col gap-2">
                    {result.action_checklist.map((step, i) => (
                      <div key={i} className="flex items-start gap-2.5 text-sm text-ink/90">
                        <span className="w-5 h-5 rounded-full bg-primary/10 text-primary text-[11px] font-mono font-bold flex items-center justify-center shrink-0 mt-0.5">
                          {i + 1}
                        </span>
                        <span className="leading-relaxed">{step}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Documents Needed */}
              {result.required_documents.length > 0 && (
                <div>
                  <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted mb-1.5">
                    Documents Needed
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {result.required_documents.map((doc, idx) => (
                      <span key={idx} className="text-xs px-2.5 py-1 rounded bg-canvas border border-ink/15 font-mono text-ink">
                        {doc}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Draft Reply Box with 1-Click Copy */}
              {!result.escalate_to_ca && result.draft_reply && (
                <div className="border border-ink/15 rounded bg-canvas/30 p-4">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted">
                      Draft Reply
                    </h4>
                    <button
                      onClick={handleCopy}
                      className="flex items-center gap-1 text-xs font-medium text-primary hover:text-primary-hover transition"
                    >
                      {copied ? (
                        <>
                          <Check className="w-3.5 h-3.5 text-success" />
                          Copied
                        </>
                      ) : (
                        <>
                          <Copy className="w-3.5 h-3.5" />
                          Copy Draft
                        </>
                      )}
                    </button>
                  </div>
                  <pre className="font-mono text-xs text-ink/85 whitespace-pre-wrap leading-relaxed max-h-48 overflow-y-auto bg-surface p-3 rounded border border-ink/10">
                    {result.draft_reply}
                  </pre>
                </div>
              )}

              {/* Verified Sources & Interactive Citations */}
              {result.citations.length > 0 && (
                <div className="border-t border-ink/10 pt-4 flex flex-col gap-2">
                  <h4 className="text-xs uppercase tracking-wider font-bold text-ink-muted flex items-center gap-1.5">
                    <BookOpen className="w-3.5 h-3.5 text-primary" />
                    Sources (Click to Inspect Quoted Passage)
                  </h4>
                  {result.citations.map((c, i) => {
                    const isOpen = expandedCitation === i;
                    return (
                      <div key={i} className="bg-surface rounded border border-ink/15 text-xs overflow-hidden">
                        <div className="flex items-center justify-between p-2.5 gap-2">
                          <button
                            onClick={() => setExpandedCitation(isOpen ? null : i)}
                            className="flex items-center gap-2 text-left flex-1 hover:text-primary transition"
                          >
                            {isOpen ? <ChevronUp className="w-3.5 h-3.5 shrink-0" /> : <ChevronDown className="w-3.5 h-3.5 shrink-0" />}
                            <span className="font-bold font-mono text-primary">[{c.section_or_rule}]</span>
                            <span className="text-ink-muted truncate">{c.act}</span>
                          </button>
                          <a
                            href={c.url}
                            target="_blank"
                            rel="noreferrer"
                            className="text-primary hover:underline flex items-center gap-1 font-mono text-[11px] shrink-0"
                          >
                            Source
                            <ExternalLink className="w-3 h-3" />
                          </a>
                        </div>
                        {isOpen && c.quoted_passage && (
                          <div className="px-3 pb-3 pt-2 border-t border-ink/10 bg-canvas/50 font-mono text-[11px] text-ink/80 leading-relaxed">
                            "{c.quoted_passage}"
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Confidence Strip */}
              <div className="bg-canvas border border-ink/15 rounded p-3 flex flex-wrap items-center justify-between gap-2 text-xs font-mono">
                <span className="text-ink-muted">
                  Confidence:{' '}
                  <strong className={result.escalate_to_ca ? 'text-danger' : 'text-primary'}>
                    {confidenceLabel} ({(result.confidence_score * 100).toFixed(0)}%)
                  </strong>
                </span>
                <span className="text-ink-muted">
                  Status:{' '}
                  <strong className={result.escalate_to_ca ? 'text-danger' : 'text-success'}>
                    {result.escalate_to_ca ? 'Escalated to CA' : 'Citations Verified Against CBIC Rules'}
                  </strong>
                </span>
              </div>
            </div>
          ) : (
            <div className="h-full bg-surface border border-ink/15 border-dashed rounded p-12 flex flex-col items-center justify-center text-center text-ink-muted">
              <FileText className="w-12 h-12 text-ink/20 mb-3" />
              <h3 className="font-serif font-bold text-base text-ink mb-1">
                No Notice Analyzed Yet
              </h3>
              <p className="text-xs max-w-sm mb-4 leading-relaxed">
                Select one of the sample synthetic notices on the left or paste your own GST notice to generate a grounded case file.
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
        NoticeDesk is an informational GST assistant for Indian small businesses using synthetic sample data. Not formal legal advice — consult a CA when unsure.
      </footer>
    </div>
  );
}
