"""Regression tests for skills/banking-quant-cv/scripts/check_cv.py.

Run: python -m pytest tests/  (or: python tests/test_check_cv.py)
"""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/banking-quant-cv/scripts/check_cv.py"

CLEAN = """Priya Raman
New York, NY | +1 (646) 555-0199 | priya.raman@example.edu | github.com/praman

EDUCATION
Massachusetts Institute of Technology, BS Mathematics                May 2026
GPA: 3.94/4.00; Coursework: Probability, Stochastic Calculus, Real Analysis I and II

EXPERIENCE
Hudson River Trading, Algorithm Developer Intern                    Jun 2025 – Aug 2025
• Built a C++20 feature pipeline for US equities order-book data; cut p99 latency from 2.1 µs to 0.9 µs
• Tested 40 short-horizon signals with purged walk-forward cross-validation; 3 passed cost-adjusted hurdles

AWARDS
Putnam 2023: Honorable Mention (top 100); Codeforces: Master (max rating 2210)

SKILLS
C++ (C++20, STL), Python (NumPy, pandas, PyTorch), kdb+/q, SQL
Interests: bridge (ACBL Life Master); marathon running (3:05, Boston 2025)
"""

MESSY = """CURRICULUM VITAE
John Smith
Date of Birth: 01/02/2003
john.smith@email.com | 07700 900111

PERSONAL PROFILE
A hard-working team player who is passionate about finance.

EDUCATION
University of Warwick, BSc Economics, Sept 2021 - Jun 2024
GPA 3.8
CFA Level I candidate

WORK EXPERIENCE
Big Bank plc, Summer Analyst, June 2023 – August 2023
• Responsible for building models and helping the team
• I analysed comparable companies for pitches
• Developed a DCF model
• Developed a database
• Developed a screening tool which was optimized for speed
• Organised analyst socials

SKILLS
Microsoft Office, Modelling, analyzed data

REFERENCES
References available upon request
"""


def run(text, *args):
    p = subprocess.run([sys.executable, str(SCRIPT), "-", *args], input=text,
                       capture_output=True, text=True, check=False)
    return p.returncode, p.stdout


def test_clean_cv_passes_without_findings():
    code, out = run(CLEAN, "--region", "us")
    assert code == 0, out
    assert "FIX" not in out and "CHECK" not in out, out


def test_messy_cv_flags_the_known_problems():
    code, out = run(MESSY, "--region", "uk")
    assert code == 1, out
    for needle in ["Delete references", "date of birth", "CFA Program", "Profile/summary",
                   "'CV'/'Resume' title", "GPA 3.8 has no scale", "Microsoft Office",
                   "Weak openers", "First-person", "Cliches", "developed x3",
                   "Dates mix formats", "Date ranges mix separators", "-ise and -ize",
                   "Mixed UK/US spelling"]:
        assert needle in out, f"missing: {needle}\n{out}"


def test_cfa_program_wording_is_accepted():
    code, out = run(CLEAN + "\nPassed Level I of the CFA Program\n")
    assert "CFA Institute" not in out, out


def test_partial_cfa_wording_and_us_visa_line_are_flagged():
    code, out = run(CLEAN + "\nCFA (expected 2026)\nF-1 visa, STEM OPT eligible\n", "--region", "us")
    assert code == 1, out
    assert "partial CFA designation" in out and "Visa status" in out, out
    for wording in ("CFA, Level II", "CFA L1 candidate"):
        assert "partial CFA designation" in run(CLEAN + "\n" + wording + "\n")[1], wording
    assert "Visa status" not in run(CLEAN + "\nVisa Inc., Summer Analyst\n", "--region", "us")[1]


def test_missing_grades_are_flagged():
    code, out = run(CLEAN.replace("GPA: 3.94/4.00; ", ""), "--region", "us")
    assert "No grades found" in out, out


def test_encrypted_pdf_is_flagged():
    try:
        from pypdf import PdfWriter
    except ImportError:
        return
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "cv.pdf"
        w = PdfWriter()
        w.add_blank_page(width=612, height=792)
        w.encrypt(user_password="", owner_password="owner")
        with open(path, "wb") as f:
            w.write(f)
        p = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True,
                           text=True, check=False)
        assert p.returncode == 1 and "PDF is encrypted" in p.stdout, p.stdout + p.stderr


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
