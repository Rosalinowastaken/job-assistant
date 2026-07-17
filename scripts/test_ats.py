#!/usr/bin/env python3
"""Test ATS compliance of all CV and cover letter PDFs."""
import fitz
import os
import glob

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CV_DIR = os.path.join(PROJECT, "cv")
CL_DIR = os.path.join(PROJECT, "cover_letters")


def test_pdf(path):
    doc = fitz.open(path)
    pages = doc.page_count
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()

    issues = []
    if "(cid:" in text or "\ufffd" in text:
        issues.append("CID/Unicode replacement chars")
    if len(text.strip()) < 200:
        issues.append("Very little text extracted")
    if not any(w in text.lower() for w in ["rosalino", "martinez"]):
        issues.append("Name not found")
    if not any(w in text.lower() for w in ["@", "email"]):
        issues.append("Email not found")

    status = "PASS" if not issues else "WARN"
    detail = " | ".join(issues) if issues else "OK"
    return status, pages, len(text), detail


print("=" * 70)
print("CV ATS COMPLIANCE TEST")
print("=" * 70)
cv_files = sorted(glob.glob(os.path.join(CV_DIR, "main_*.pdf")))
for pdf in cv_files:
    name = os.path.basename(pdf)
    status, pages, chars, detail = test_pdf(pdf)
    print(f"  {status:4s} | {name:45s} | {pages}p | {chars:5d} chars | {detail}")

print()
print("=" * 70)
print("COVER LETTER ATS COMPLIANCE TEST")
print("=" * 70)
cl_files = sorted(glob.glob(os.path.join(CL_DIR, "cover_*.pdf")))
for pdf in cl_files:
    name = os.path.basename(pdf)
    status, pages, chars, detail = test_pdf(pdf)
    print(f"  {status:4s} | {name:55s} | {pages}p | {chars:5d} chars | {detail}")

print()
total = len(cv_files) + len(cl_files)
passed = sum(1 for f in cv_files + cl_files if test_pdf(f)[0] == "PASS")
print(f"RESULT: {passed}/{total} files ATS-parseable")
