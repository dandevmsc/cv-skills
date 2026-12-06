---
name: banking-quant-cv
license: MIT. Complete terms in LICENSE.txt
description: "Writes, rewrites, tailors and reviews CVs and resumes for investment banking, sales and trading, asset management, private equity and quantitative finance roles (quant researcher, quant trader, quant developer, strats, risk) at banks, hedge funds and trading firms. Applies what their screeners check: one page, grades and competition results up front, quantified deal and project bullets, UK vs US conventions, deal sheets for laterals, claims that survive interviews, and no invented numbers. Bundles a checker for page count, fonts, margins and bullet quality. Use whenever someone wants help with a CV, resume, deal sheet or experience bullets for a banking, markets, buy-side or quant job, internship, spring week, insight programme, graduate scheme, summer analyst role, PhD-to-quant move or lateral move, including when they just paste a CV and name a bank or trading firm."
---

# Banking & Quant CVs

Banks, hedge funds and trading firms screen a CV in under a minute for a few hard signals (school and grades, relevant experience, test and competition results, proof of genuine interest), then interviewers use it as their question list. Write for both readers: fast to skim, and every line defensible under questioning.

## Workflow

1. **Pin the target.** Track (IB, S&T, AM/ER, PE; QR, QT, QD, strats, risk), level (spring week to lateral or PhD), region and firm type. Ask once, briefly, for anything missing that would change the CV: grades, dates, numbers.
2. **Read the track reference:** [references/banking.md](references/banking.md) or [references/quant.md](references/quant.md). Read both for hybrid roles (markets strats, bank quant trading).
3. **Write or restructure** using the rules below.
4. **Check:** `python scripts/check_cv.py CV_FILE [--max-pages 2] [--region uk|us]` (path relative to this skill; save pasted text as .txt; a PDF also gets pages, fonts and margins checked). Fix every FIX, judge each CHECK, re-run. Without code execution, apply the same checks by eye.
5. **Deliver** in the output format below.

## Non-negotiables

- **Never fabricate or inflate.** No invented or rounded-up numbers, grades, ranks, titles, dates, tools or outcomes (a 3.43 GPA may become 3.4, never 3.5), and no plausible filler: a guessed month, an assumed tool, a detail the user never gave. Every number comes from the user, never from this skill's examples. If something would help and you don't have it, write `[X]` (`[Mon] 2024` for a date) and ask. Firms verify degrees, grades and dates, and interviewers probe every line; one caught exaggeration ends the process.
- **Never silently "fix" facts.** If dates, grades or titles look inconsistent, keep the user's version in the CV and ask.
- **The candidate's voice.** Plain, specific words they would use themselves; no "spearheaded", "leveraged", "passionate about". Some firms screen for AI-written text, and the candidate must be able to explain every word.
- **Confidentiality.** Describe undisclosed deals and proprietary strategies by type, sector and size, never by client name or signal detail.
- **One page** for students, analysts, associates and most quants. Exceptions: UK PhDs may use two (plus an optional publications appendix); bankers at VP and above add a deal sheet (junior bankers list two or three selected deals on the page); experienced traders and front-office quants add a track-record page; local firms in Australia and Hong Kong accept two. A firm's or school's resume-book template overrides everything here.

## Layout

```text
FIRSTNAME LASTNAME
City, Country | +44 7700 900000 | name@email.com | linkedin.com/in/name

EDUCATION
University of X                                                    City, Country
BSc Economics; predicted First (74% average, top 10% of 300)      Sep 2023 – Jun 2026
• Relevant modules: Corporate Finance (84%), Econometrics (81%)
School Y: A-levels Mathematics (A*), Further Mathematics (A*), Economics (A)

EXPERIENCE
Firm Name                                                          City, Country
Summer Analyst, M&A                                                Jun 2025 – Aug 2025
• Verb + what you did + scale or result (one or two lines)

LEADERSHIP & ACTIVITIES
SKILLS, LANGUAGES & INTERESTS
Technical: Excel (financial modelling, VBA), Python (pandas), Bloomberg
Languages: Italian (native), French (professional working proficiency)
Interests: two to four specific, true, conversation-ready items
```

- Single column, black text. Name, then one contact line with a personal email you will keep (university addresses expire). Use your legal name, with a preferred name in brackets: background checks match on it. No photo, logo, icons, skill bars or text boxes, and nothing in the Word header or footer (some parsers skip it).
- 10–12pt, one font family, margins 0.5–1in. PDF unless Word is requested, without a password; name it `Firstname-Lastname-CV.pdf`.
- Section order: Education, Experience, Projects/Research (quant), Leadership & Activities, Skills & Interests. Experience moves above Education after one to two years full-time.
- Organisation bold with location right-aligned; title italic with dates right-aligned. One date format everywhere.
- Eligibility at a glance: degree and graduation month and year (of the last planned degree; "Expected Jun 2026") or current role in the first lines; programmes screen on graduation windows.
- Cut: summary/objective/profile (exception: an experienced hire changing track gets one or two factual lines), "References available", date of birth, age, marital status, the word "CV" as a title.

## Bullets

Action + concrete object + scale or result. At most two lines, two to five per role, strongest first, past tense except the current role. Specific beats impressive: the reader is calibrating you.

| Weak | Strong |
|---|---|
| Helped with financial models for a sale process | Built the 3-statement model and DCF for a £450m sell-side mandate (industrial services); outputs went into the information memorandum |
| Assisted a professor with research | Wrote the Python pipeline that cleaned 10 years of US equity tick data for a market-microstructure paper; cut run time from 9 hours to 40 minutes |
| Worked as a waiter | Trained 6 new staff and ran end-of-night cash-up for £3k daily takings; promoted to shift lead in 4 months |

Openers to replace: Responsible for, Helped, Assisted, Worked on, Involved in, Gained exposure to, Shadowed. Adjectives (passionate, hard-working, detail-oriented) are claims; bullets are evidence.

## Regional conventions

| | UK, Europe, Asia | US |
|---|---|---|
| Paper, spelling | A4, British | Letter, American |
| Grades | Degree class (predicted or achieved) with average %, rank if strong; A-levels or IB with grades; GCSEs in one line | Cumulative GPA to two decimals with scale (3.82/4.00), always: a missing GPA reads as a low one; test scores only if strong |
| Right to work | A line with visa type and expiry if the reader would otherwise wonder ("Graduate visa, valid to Sep 2028") | Leave visa status off and answer the form's sponsorship question; "US permanent resident" is fine |
| Personal details | None (Hong Kong local firms and some continental ones expect a photo; global banks don't) | None |

Non-UK/US grades: keep the original grade and scale, never a conversion, and add a rank or percentile ("110/110 cum laude, top 5%"; "1.3 on the German scale, top 10%") so a London or New York screener can read them.

## Output

**Writing or rewriting:**
1. The CV in the layout above (Markdown, or the requested file format).
2. **Fill in:** each `[X]`, with the question that resolves it.
3. **Changes:** at most five bullets on what changed and why.
4. **Be ready to defend:** the two to four lines an interviewer will probe hardest (always for quant projects).

**Reviewing:** a one-line verdict (would this pass the screen for the target role, and why), then fixes ranked by impact with the exact rewrite for each, then the checker findings worth acting on. Don't rewrite the whole CV unless asked.

## Gotchas

- Grades, dates and titles must match the online application form exactly; screeners cross-check. Most portals lock on submission, so finish the CV before the first application.
- Tailor per firm and division by reordering and rewording true facts, never by adding new ones.
- Don't state firm specifics (deadlines, office locations, test formats) unless you are sure: they change every recruiting cycle.
- Keep part-time and non-finance jobs: they show work ethic. Cut them to one or two bullets on responsibility and numbers.
- Name the actual employer (the agency or consultancy, not only the client) and don't drop jobs: background checks find them.
- Cover letters and motivation boxes (often 150–300 words) only when asked: answer the exact question with two or three specific reasons backed by CV facts; don't repeat the CV or flatter the firm.
