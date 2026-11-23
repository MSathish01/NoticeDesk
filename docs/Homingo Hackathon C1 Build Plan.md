# Homingo Hackathon: C1 Build Plan

Nov 22, 2026 · @Sathish

## Where you stand

You are registered solo on the LLM apps track and have 14 days to build and submit a project for problem statement C1, "The $15-an-hour expert".

- Kick-off was 21 Nov; the problem statements are out.
- Team formation closed 18 Nov, so you build alone.
- Submissions open 4 Dec and close 6 Dec, 11:59 pm IST.
- Required: a public GitHub repo with README and setup steps, plus a demo video. A live link and a deck are optional.
- Judging: problem fit and impact, technical depth, reliability and evaluation, product and experience, demo and communication.

## Domain: GST and tax help for small businesses

This is the domain I recommend, because the answers can be checked against public rules and scored. Other options are listed below.

| Option | Why it works solo | Risk |
| --- | --- | --- |
| GST / tax notice helper for small shops | Public rules (CBIC circulars, GST FAQs) to ground answers; right and wrong answers are easy to check; real Indian pain point | Rules change, so cite sources and show "not sure" |
| Insurance / health-claim rejection helper | Clear workflow: read the reason, find the clause, draft an appeal | Real claim documents are personal data, so use synthetic ones |
| Technical support copilot for a product | Easiest to build and test | Weaker "real problem" story; crowded |
| Legal paperwork (rent agreements, notices) | Template-driven | Legal-advice risk; quality is hard to measure |

## What to build

Build one web app where a shop owner pastes a GST notice or invoice question and gets a plain-language answer with a citation, next steps and a drafted reply.

- **Retrieval:** an index over public GST documents; every answer cites its source passage.
- **Structured output:** summary, deadline, required documents, draft reply, confidence.
- **Guardrails:** refuse or escalate to a CA when confidence is low; never invent section numbers.
- **UI:** simple web interface, English plus Tamil or Hindi if time allows.
- **Data:** synthetic sample notices only; never real people's personal data.

## Evaluation

Measure the app against a baseline so you can show numbers; "reliability and evaluation" is its own judging criterion.

- Write 40 to 60 test questions and notices with expected answers, mixing easy, tricky and out-of-scope cases.
- Score three things: answer correctness, citation correctness, and correct refusal on out-of-scope questions.
- Compare a plain LLM baseline against your retrieval version and put the results table in the README and the demo.
- Track latency and cost per answer, since the track also judges those.

## Day-by-day plan

Submit on 4 Dec when submissions open; keep 6 Dec only as a buffer.

1. **22–23 Nov:** lock the domain, collect and clean the source documents, write the problem paragraph, claim the perks you will use, star Keploy.
2. **24–26 Nov:** build retrieval and the structured answer flow; write the first 20 test cases.
3. **27 Nov – 1 Dec:** add guardrails and confidence handling, build the UI, finish the evaluation set, run baseline against your version; use a mentor check-in.
4. **2–3 Dec:** fix the weakest evaluation cases, write the README with credits for every tool, library, model and AI assistant, record the demo video.
5. **4–5 Dec:** submit; 6 Dec is the buffer.

## Perks and deadlines

Claim only the perks your project will use; the codes are on your dashboard.

| Perk | What you must do | Deadline |
| --- | --- | --- |
| n8n Cloud Pro, 1 month | Press "Get my n8n coupon" once; repeat requests can get you banned | Redeem by 9 Dec |
| Crustdata credits (about $1,500 worth) | Redeem your code | Expire 6 Dec |
| Homingo Learn: 2 agent courses | Enrol with your code, using your registered email | Code works until 6 Dec |
| Olostep: 5,000 credits and a "Best use of Olostep" cash prize | Use Olostep in the project; post on LinkedIn or X tagging Olostep | Not stated |
| Keploy gold/silver/bronze badges (top 3) | Star Keploy on GitHub, then verify the star on your dashboard | Before submitting |
| Bitsbee Tree Pro and Bitsbee Ops, 2 months each | Claim from the dashboard or the form | Not stated |
| .xyz domain (top 350, after judging) | Code arrives by email | Use by 31 Jan 2027 |

## Demo video and submission checklist

Keep the demo to about 3 minutes.

1. The problem: a shop owner gets a GST notice and has no accountant.
2. A live run on a synthetic notice, showing the citation and the drafted reply.
3. A case where the app refuses or escalates.
4. Your evaluation table, then who would use it and how it could grow.

Before you submit:

- [ ] Public GitHub repo with README and setup steps
- [ ] README credits every library, API, model and AI tool used
- [ ] Demo video link works with sharing on
- [ ] Only open or synthetic data used
- [ ] Optional: live link and pitch deck
