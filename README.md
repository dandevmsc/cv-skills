By https://www.tradermaths.com/

# cv-skills

A Claude skill, `banking-quant-cv`, that writes and reviews CVs (resumes) for investment banking, sales and trading, asset management, private equity, and quant research, trading and developer jobs.

Give Claude your CV or your details and say what you're applying for. It rewrites or reviews the CV to the conventions those firms expect: one page, grades near the top, numbers in the bullets, UK or US format. It doesn't make up facts. Anything it doesn't know becomes `[X]` with a question. It ends by listing the lines an interviewer is most likely to ask about.

## Install

Claude Code:

```text
/plugin marketplace add dandevmsc/cv-skills
/plugin install banking-quant-cv@cv-skills
```

Or copy `skills/banking-quant-cv` into `~/.claude/skills/`.

claude.ai or the desktop app: zip the `skills/banking-quant-cv` folder and upload it under Customize > Skills (+, then Upload a skill). Code execution needs to be on (Settings > Capabilities).

Other agents: `npx skills add dandevmsc/cv-skills`

## Use

Just ask. For example:

- "Here's my CV. I'm applying to summer analyst programmes in London, M&A first choice. Be brutal."
- "Turn my physics PhD CV into a one-page quant researcher CV for Two Sigma and Citadel."
- "I'm a second-year IB analyst moving to private equity. Rework my resume and build my deal sheet."

## The checker

`scripts/check_cv.py` checks a PDF, Word or text CV for page count, paper size, font size, margins, photos, two-column layouts, weak or overlong bullets, bullets without numbers, missing grades, wrong CFA wording, mixed date formats and mixed UK/US spelling, among other things. Claude runs it as part of the skill. You can also run it yourself:

```text
python skills/banking-quant-cv/scripts/check_cv.py my_cv.pdf --region uk
```

It needs Python 3. PDFs also need pdfplumber, pypdf or pdftotext. If LibreOffice is installed, the checker uses it to check the layout of Word files.

## Files

```text
skills/banking-quant-cv/
├── SKILL.md              main instructions
├── references/
│   ├── banking.md        IB, S&T, AM/ER, PE
│   └── quant.md          QR, QT, QD, strats, risk
├── scripts/check_cv.py   the checker
├── evals/evals.json      test prompts
└── LICENSE.txt
tests/test_check_cv.py    checker tests: python tests/test_check_cv.py
```

## Sources

Application pages and FAQs from banks and trading firms (J.P. Morgan, Goldman Sachs, Lazard, Deutsche Bank, Citadel, Jane Street, IMC, HRT, D. E. Shaw, G-Research), CFA Institute, the Federal Reserve, university careers services (Duke, Penn, Wharton, LSE, Cambridge, Imperial), eFinancialCareers, Mergers & Inquisitions and Wall Street Prep.

Recruiting rules change every year. Last checked December 2026. If something is out of date, open an issue.

## License

MIT
