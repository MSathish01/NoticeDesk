# NoticeDesk: Build Plan and AI-IDE Prompts

Homingo Hackathon Edition 01 · Track: LLM apps · Problem statement C1, "The $15-an-hour expert" · Solo entry

- Build window: 21 Nov – 6 Dec 2026
- Submissions: 4 Dec – 6 Dec 2026, closes 11:59 pm IST
- Required: public GitHub repo with README and setup steps, plus a demo video
- Optional: live link and pitch deck

> **Rule to remember.** AI coding tools are allowed, but the code of conduct says to credit AI tools and treats hiding what you used as cheating. List your IDE and models in the README. You must also be able to explain every part of your code.

---

## 1. Product in one paragraph

NoticeDesk helps a small-business owner in India deal with a GST notice without an accountant. The user pastes or uploads a notice (or asks a GST question). The app returns a plain-language verdict, the response deadline, what the notice means, steps to respond, documents needed, a draft reply and the sources used. When it is not confident, it says "check with a CA" instead of guessing.

"NoticeDesk" is a placeholder name; change it freely.

## 2. Stack (kept small for one person)

| Layer | Choice |
| --- | --- |
| App | Next.js (App Router), TypeScript, Tailwind CSS |
| AI | One LLM API for answers, one embeddings model |
| Retrieval | Local index built from a `/data` folder (a few hundred chunks; no database needed) |
| Validation | zod schemas for every model output |
| Evaluation | A script in `/eval` that runs a test set in two modes and prints a results table |
| Deploy | Vercel (gives the optional live link) |

Data rules:

- Use only public sources: CGST Act and rules, CBIC circulars, GST portal FAQs. Save each as text with source name, section and URL.
- Sample notices and invoices are synthetic. Never use real people's personal data.

## 3. Design system

Avoid the generic AI look: purple-blue gradients, glass cards, emoji icons, a centred hero with three feature cards, the stock Inter + shadcn look.

**Concept:** a calm "ledger and paper" feel, trustworthy and exact.

### Colors

| Token | Value | Use |
| --- | --- | --- |
| `--bg` | `#F6F2EA` | Page background (warm paper) |
| `--surface` | `#FFFDF8` | Cards and panes |
| `--ink` | `#1B2A2F` | Text and borders |
| `--primary` | `#0F5C5C` | Buttons, links, active states |
| `--accent` | `#D98A1F` | Deadlines and warnings only |
| `--error` | `#B3261E` | Errors |
| `--success` | `#2E7D4F` | Success |

### Typography

| Role | Font | Notes |
| --- | --- | --- |
| Headings | Fraunces | Serif, headings only |
| Body | Instrument Sans | 16–17px, line-height 1.6 |
| Data | JetBrains Mono | Section numbers, citations, amounts |
| Tamil | Noto Sans Tamil | Test longer line lengths |
| Hindi | Noto Sans Devanagari | Test longer line lengths |

All fonts are free on Google Fonts; load them with `next/font`.

### Shape and spacing

- 1px ink borders, 6px radius, no large soft shadows
- 4px spacing grid
- No gradients, no glassmorphism, no emoji icons
- One subtle reveal animation when the answer streams in; respect `prefers-reduced-motion`

## 4. Layout and UX

One working screen with two panes (they stack on mobile).

- **Left pane:** the notice input (paste, upload, or pick one of three sample notices).
- **Right pane:** the answer as a "case file", in this order:
  1. One-line verdict
  2. **Deadline** (prominent, saffron)
  3. What it means, in plain language
  4. Steps to respond, as a checklist
  5. Documents needed
  6. Draft reply, with a copy button
  7. **Sources** (section numbers in mono; clicking one shows the quoted passage)
- **Confidence strip:** high, medium, or "check with a CA".
- **Language switch:** English, Tamil, Hindi.

### States to design

| State | What the user sees |
| --- | --- |
| Empty | Three realistic sample notices to try |
| Loading | Answer streams in section by section |
| Error | Clear message with a retry button |
| Out of scope | Polite explanation of what the app does not cover |
| Low confidence | Escalation card: "This needs a CA", with what to bring |

### Accessibility

- Contrast of at least 4.5:1
- Visible focus ring
- Full keyboard use
- Semantic HTML
- Plain wording a shop owner would use

## 5. Structured output (validate with zod)

```json
{
  "verdict": "string",
  "deadline": "ISO date or null",
  "explanation": "string",
  "steps": ["string"],
  "documents": ["string"],
  "draftReply": "string",
  "citations": [{ "source": "", "section": "", "url": "", "quote": "" }],
  "confidence": "high | medium | low",
  "escalate": false,
  "language": "en | ta | hi"
}
```

Every legal claim needs a citation. After generation, check each cited section against the retrieved text; reject the answer if any citation is not in it.

## 6. Build order (14 days)

| Days | Build | Done when |
| --- | --- | --- |
| 22–23 Nov | Collect source documents, chunk them with metadata, build the index; set up the project and design tokens | Index returns sensible chunks for 10 test queries |
| 24–26 Nov | Retrieval, structured answer, citation validator | A sample notice returns a valid, cited answer |
| 27–29 Nov | UI screens and all states, streaming, language switch | Full flow works on desktop and phone |
| 30 Nov – 1 Dec | Guardrails and confidence; evaluation set (40–60 cases); baseline vs retrieval comparison | Results table exists |
| 2–3 Dec | UI polish pass, README with credits, demo video, deploy | Live link and video work |
| 4–5 Dec | Submit | Submission confirmed on dashboard |
| 6 Dec | Buffer only | Not needed |

## 7. Evaluation plan

- Write 40 to 60 cases: easy, tricky and out-of-scope.
- Each case has the question or notice, the key facts the answer must contain, the expected source section, and whether the app should refuse.
- Score three things: answer correctness, citation correctness, correct refusal.
- Compare two modes: plain LLM (baseline) and retrieval + guardrails.
- Also report average latency and cost per answer.
- Put the results table in the README and in the demo video.

## 8. Master prompt (paste as the first message; also save it as the project rules file)

````text
You are my senior full-stack engineer and product designer. Help me build "NoticeDesk", an app for a solo hackathon entry (problem: "The $15-an-hour expert": let an ordinary small-business owner in India handle GST notices that normally need a specialist).

PRODUCT
A user pastes or uploads a GST notice (or asks a GST question). The app returns, in plain language: a one-line verdict, the response deadline, what the notice means, steps to respond, documents needed, a draft reply, and the sources used. If it is not confident, it must say "check with a CA" instead of guessing.

HARD RULES
1. Every legal claim must cite a retrieved source passage (document, section/rule number, URL). Never invent section numbers, dates or amounts. After generation, validate every cited section against the retrieved text and reject the answer if one is missing.
2. Use only public GST sources and synthetic sample notices. No real personal data anywhere.
3. Keep the code simple and readable: small files, clear names, comments that explain why. After each task, give me a short explanation of what you built and why, because I must be able to explain all of it.
4. Do not add libraries I did not approve. Ask first.
5. Everything must work end to end before polish.

STACK
Next.js App Router, TypeScript, Tailwind. LLM + embeddings through one API key in env vars. Local vector index built from a /data folder (JSON chunks with source, section, url, text). A /eval folder with a runnable script.

STRUCTURED OUTPUT (validate with zod)
{ verdict, deadline (ISO date or null), explanation, steps[], documents[], draftReply, citations[{source, section, url, quote}], confidence: "high"|"medium"|"low", escalate: boolean, language }

DESIGN SYSTEM (follow exactly; do not use default templates)
Concept: calm "ledger and paper" feel, trustworthy and exact.
Colors: bg #F6F2EA, surface #FFFDF8, ink #1B2A2F, primary #0F5C5C, accent #D98A1F (deadlines/warnings only), error #B3261E, success #2E7D4F.
Fonts: Fraunces for headings only, Instrument Sans for body, JetBrains Mono for section numbers/citations/amounts, Noto Sans Tamil and Noto Sans Devanagari for those languages. Load via next/font.
Style: 1px ink borders, 6px radius, no glassmorphism, no gradients, no emoji icons, no purple/blue AI look. 4px spacing grid. Body 16-17px, line-height 1.6.
Define all of this as CSS variables and Tailwind theme tokens in one place.

LAYOUT
One working screen with two panes (stack on mobile). Left: notice input (paste, upload, or 3 sample notices). Right: the answer as a "case file": verdict, deadline (prominent, saffron), explanation, steps as a checklist, documents, draft reply with copy button, sources (mono section numbers; click to show the quoted passage). A confidence strip (high / medium / "check with a CA"). Language switch: English, Tamil, Hindi.

STATES
Empty (samples), streaming/loading, error with retry, out-of-scope, low-confidence escalation card.

ACCESSIBILITY
Contrast >= 4.5:1, visible focus ring, full keyboard use, semantic HTML, respects prefers-reduced-motion.

WORKFLOW
Work in small steps. Start by proposing the folder structure and the data format for the index, wait for my OK, then build in this order: (1) data + index, (2) retrieval + structured answer + citation validator, (3) UI states, (4) guardrails, (5) eval script, (6) polish. After each step, list what to test and how.
````

## 9. Step prompts (one at a time, after the master prompt)

### Step 1: Data and index

````text
Write a script that turns the text files in /data into chunks with source, section, url and text, creates embeddings, and saves a local index. Show me how to add a new document. Explain each file you create.
````

### Step 2: Answer flow

````text
Build the /api/answer route: retrieve the top 6 chunks, call the model with the schema, validate with zod, then check every citation against the retrieved text. On failure, retry once, then return escalate: true. Add unit tests for the citation validator.
````

### Step 3: UI

````text
Build the two-pane screen exactly as in the design system. Start with static states using mock data (empty, loading, error, out of scope, low confidence), then connect the API and stream the answer section by section.
````

### Step 4: Guardrails

````text
Add confidence handling: if retrieval scores are weak, the citation check fails twice, or the question is outside GST notices, return the escalation card instead of an answer. Never show a deadline that is not in the notice or a retrieved source.
````

### Step 5: Evaluation

````text
Create /eval with a JSON test file (question or notice, expected key facts, expected section, should_refuse). Write a script that runs baseline (plain LLM) and full mode, scores correctness, citation correctness and refusal, and prints a markdown table plus average latency and cost.
````

### Step 6: Polish (fixes the "generic AI" look)

````text
Review the UI against the design system. List every place that looks like a default template, then fix spacing rhythm, type scale, borders, empty states and microcopy. Replace generic copy with specific, plain wording a shop owner would use. Show before/after for each change.
````

## 10. Demo video outline (about 3 minutes)

1. The problem: a shop owner gets a GST notice and has no accountant.
2. A live run on a synthetic notice, showing the citation and the drafted reply.
3. A case where the app refuses or escalates.
4. The evaluation table: baseline vs full mode.
5. Who would use it and how it could grow.

## 11. README checklist

- [ ] What it does, who it is for, a screenshot
- [ ] Setup steps that work from a clean clone
- [ ] Architecture in a few lines
- [ ] Evaluation results table and how to rerun it
- [ ] Credits: every library, API, model, dataset, and AI tool used (name the IDE and the model)
- [ ] Data note: public sources and synthetic samples only
- [ ] Limits: not legal advice; escalate to a CA when unsure

## 12. Perks and deadlines (codes are on your dashboard)

| Perk | Action | Deadline |
| --- | --- | --- |
| n8n Cloud Pro, 1 month | Press "Get my n8n coupon" once | Redeem by 9 Dec |
| Crustdata credits | Redeem your code | Expire 6 Dec |
| Homingo Learn: 2 agent courses | Enrol with your code | Code works until 6 Dec |
| Olostep credits and prize | Use Olostep; post on LinkedIn or X tagging Olostep | Not stated |
| Keploy badges (top 3) | Star Keploy on GitHub, then verify | Before submitting |
| Bitsbee Tree Pro / Bitsbee Ops | Claim from dashboard or form | Not stated |
| .xyz domain (top 350) | Code arrives by email after judging | Use by 31 Jan 2027 |

## 13. Submission checklist

- [ ] Public GitHub repo with README and setup steps
- [ ] Demo video link works with sharing on
- [ ] README credits all tools, including AI
- [ ] Only open or synthetic data used
- [ ] Submitted from the dashboard by 6 Dec, 11:59 pm IST
