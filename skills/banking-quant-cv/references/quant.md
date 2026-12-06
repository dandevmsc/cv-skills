# Quant CVs: QR, QT, QD, strats, risk

## Contents
- What each role screens for
- Grades, competitions, publications
- Projects that survive the deep dive
- Skills
- PhD to industry
- Experienced quants
- Quant red flags

## What each role screens for

| Role | Screened for | Lead with |
|---|---|---|
| Quant researcher (QR) | measurable research results plus working code | research and projects: data, method, validation, honest outcome |
| Quant trader (QT) | probability, decisions under uncertainty, Python data analysis (most trading is automated; mental maths is necessary, not sufficient) | competitions, games, trading internships, data work alongside engineers |
| Quant developer (QD) | modern C++ (name the standard), systems depth: caching, branch prediction, networking, Linux | latency and throughput numbers, systems you built |
| Bank strats / desk quant | stochastic calculus, pricing, numerical methods | models built or calibrated (Monte Carlo, PDE), the library and desk they served |
| Risk / model validation | model risk, regulation, statistics | model classes validated, challenger models built, findings raised; the posting's vocabulary (SR 26-2, which replaced SR 11-7 in 2026; PRA SS1/23; FRTB; IFRS 9; XVA) |

## Grades, competitions, publications

- Application forms at most trading firms collect GPA with scale, test scores or transcripts anyway, so leaving a weak grade off the CV hides nothing. Give every grade with its scale and context ("4.75/5, top 5% of class"; "First, 82% average, 3rd of 140").
- Put competitive evidence high on page 1, not under Activities. Format: `Name, year: result (rank of field size, or level reached)`: "IMO 2019: silver medal"; "British MO 2020: round 2"; "Putnam 2023: Honorable Mention"; "Codeforces: Master, max 2210"; "IMC Prosperity 2025: 38th of 12,600+ teams"; "Kaggle [competition]: bronze medal, 150th of 2,100 teams". Selection and participation at national level count, not only medals.
- School-era olympiads stay on while they are among your strongest signals. Excellence outside STEM (music, chess, a start-up, published writing) also counts.
- Publications: count them from the candidate's list ("11 refereed papers, 4 as first author"), then list only the two to four strongest (first-author or top venue), venue first. For ML research roles the venue is the signal (NeurIPS, ICML, ICLR).

## Projects that survive the deep dive

Interviewers pick one project and drill until you hit the edge of your knowledge; "tell me about your favourite project" can outweigh every other question. One deep, self-directed project beats five shallow ones. Prepare a minute on every phrase.

| Weak | Strong |
|---|---|
| Used machine learning to predict stock prices with 95% accuracy | Tested 40 short-horizon signals on 10 years of US equity data with purged walk-forward cross-validation and 5 bp costs; 3 survived out of sample |
| Built a trading bot that made 30% returns | Built an Avellaneda-Stoikov market maker in Python for IMC Prosperity 2025; inventory-skewed quotes beat a fixed-spread baseline in 9 of 10 test days; 38th of 12,600+ teams |
| Optimised C++ code for speed | Replaced a mutex-guarded queue with a lock-free SPSC ring buffer (C++20); p99 order-book update latency fell from 2.1 µs to 0.9 µs |

- Never headline backtest returns or Sharpe for a student or personal strategy: reviewers read Sharpe 3+ as overfitting. State the data span, the out-of-sample design, the costs, how many variants you tried and what survived.
- Confidential work: scope and outcome, never the recipe.
- Link GitHub only if the code is clean, substantial and yours. Weak code undoes a good bullet. Never upload employer code.

## Skills

- No self-rated levels ("expert", "advanced", "very good"): firms calibrate any stated level against professionals, not fellow students. Show depth with specifics: "C++20 (STL, templates, multithreading), Python (NumPy, pandas, PyTorch), kdb+/q, SQL".
- List first the language you would choose to be interviewed in; that is the one you will be tested on.
- Only languages you could code in live. Drop Microsoft Office, LaTeX and IDEs.
- Students can fold skills into experience bullets and keep the skills line short.

## PhD to industry

- Length: one page in the US; in the UK, two pages, optionally with a publications appendix.
- Keep the technical substance (method names, estimators, numerics). Under the thesis title, write one plain-English line on what the work does, from the title and description ("GPU simulations of how cracks spread through composite materials"); ask for the main finding rather than guess it. Don't dilute it into vague "transferable skills": interviewers probe your research domain.
- Show code and scale: "Wrote a 20k-line C++/CUDA lattice Monte Carlo code that scaled to 64 GPUs".
- Cut teaching, talks, outreach and grant details to one line or nothing.

## Experienced quants

- Describe strategies by asset class, horizon and style ("mid-frequency equity stat-arb, Europe"), never by signal.
- Front-office (QR, PM, trader): keep the CV to one or two pages and put the numbers in a separate track-record page: P&L, volatility, Sharpe, drawdowns, capital, behaviour across regimes. Separate your own P&L from team or franchise P&L.
- Name the actual employer (the consultancy, not only the client bank) and don't omit jobs: background checks surface them.

## Quant red flags

- Headline Sharpe or returns on student backtests; "95% accuracy" price prediction.
- Self-rated skills, long language lists, buzzwords (AI, deep learning) with no concrete artefact.
- Prestige blurbs ("4th-best economics department in the country").
- Text that reads as AI-written: some firms screen for it, and the candidate must own every word.
- Interests you can't talk about for two minutes ("reading" gets asked about).
