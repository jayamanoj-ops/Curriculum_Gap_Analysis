# download_and_parse_vtu.py
import requests, re, os
from pathlib import Path
from pdfminer.high_level import extract_text

VTU_PDF_URLS = [
    "https://vtu.ac.in/pdf/2021syll/csesch.pdf",
    "https://vtu.ac.in/pdf/2014syll/cs.pdf",
    "https://vtu.ac.in/wp-content/uploads/2021/07/cse.pdf"
    # add or modify URLs if VTU updates scheme
]

out_dir = Path("data/vtu_pdfs")
out_dir.mkdir(parents=True, exist_ok=True)

def download_pdfs():
    for url in VTU_PDF_URLS:
        fname = out_dir / Path(url).name
        if not fname.exists():
            print("Downloading", url)
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            fname.write_bytes(r.content)
        else:
            print("Already downloaded", fname)

def extract_course_list_from_pdf(pdf_path):
    text = extract_text(pdf_path, maxpages=10)  # adjust pages if needed
    # heuristics: find lines with "Course Title" or lines that look like "Course Code - Course Name"
    lines = text.splitlines()
    courses = set()
    for ln in lines:
        ln = ln.strip()
        if not ln: continue
        # heuristic patterns: "Course Title : <name>" or "Course Code Course Name"
        # common VTU pattern: subject names are uppercase words with spaces
        if re.search(r"\b(Computer|Data|Database|Machine|Operating|Software|Cloud|Networks|AI|Machine Learning)\b", ln, re.I):
            # filter out header/footer lines
            if len(ln) < 120 and len(ln.split()) > 2:
                courses.add(re.sub(r'\s{2,}', ' ', ln))
    return sorted(courses)

if __name__ == "__main__":
    download_pdfs()
    all_courses = []
    for pdf in out_dir.glob("*.pdf"):
        print("Parsing:", pdf)
        try:
            cs = extract_course_list_from_pdf(pdf)
            for c in cs:
                all_courses.append({"source_pdf": pdf.name, "course_line": c})
        except Exception as e:
            print("Failed to parse", pdf, e)
    # Write to CSV
    import csv
    out_csv = Path("data/vtu_courses_extracted.csv")
    with open(out_csv, "w", newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=["source_pdf", "course_line"])
        writer.writeheader()
        writer.writerows(all_courses)
    print("Saved extracted courses to", out_csv)
