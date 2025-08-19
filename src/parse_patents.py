import argparse
import re
import sys
from pathlib import Path
import pandas as pd

# Try importing pdfminer only when needed (so .txt works without it)
def extract_text_pdf(pdf_path: Path) -> str:
    try:
        from pdfminer.high_level import extract_text
    except Exception as e:
        raise RuntimeError("Please install pdfminer.six to parse PDFs. pip install pdfminer.six") from e
    return extract_text(str(pdf_path))

def extract_text_any(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        return extract_text_pdf(path)
    else:
        return path.read_text(encoding="utf-8", errors="ignore")

# Very simple heuristics to get fields from text
RE_PUB_NUM = re.compile(r"(?:US|EP|WO|IN)\s?\d{4,}[A-Z]?(?:\s?[A-Z]\d+)?")
RE_APP_NUM = re.compile(r"(?:Application\s*No\.?|Appl\.?\s*No\.?)\s*[:\-]?\s*([A-Z]{2}\d{2,}|\d{4,}[\/]?\d{1,})", re.IGNORECASE)
RE_DATE = re.compile(r"(\b\d{1,2}[\-/ ](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\-/ ]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{2}[\-/]\d{2}[\-/]\d{4}\b)", re.IGNORECASE)
RE_IPC = re.compile(r"\b([A-HY]\d{2}[A-Z]\s?\d{1,4}\/\d{1,4})\b")  # simplistic IPC/CPC capture
RE_ASSIGNEE = re.compile(r"Assignee\s*[:\-]\s*(.+)", re.IGNORECASE)

def simple_title(text: str) -> str:
    # Title often appears in the first ~5 lines
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    return lines[0][:150] if lines else ""

def simple_abstract(text: str) -> str:
    # Abstract often introduced by 'Abstract' header
    m = re.search(r"\bAbstract\b\s*[:\-]?\s*(.+?)(?:\n\s*\n|\n[A-Z ]{3,}|\Z)", text, flags=re.IGNORECASE|re.DOTALL)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()[:2000]
    # Fallback: first long-ish paragraph
    paras = [p.strip() for p in text.split("\n\n") if len(p.split()) > 20]
    return paras[0][:2000] if paras else ""

def parse_one(path: Path) -> dict:
    raw = extract_text_any(path)
    title = simple_title(raw)
    abstract = simple_abstract(raw)
    pub_nums = "; ".join(sorted(set(RE_PUB_NUM.findall(raw))))
    app_nums = "; ".join(sorted(set(m.group(1) for m in RE_APP_NUM.finditer(raw))))
    dates = "; ".join(sorted(set(RE_DATE.findall(raw))))
    ipcs = "; ".join(sorted(set(RE_IPC.findall(raw))))
    assignee = ""
    m = RE_ASSIGNEE.search(raw)
    if m:
        assignee = m.group(1).strip().splitlines()[0][:200]
    return {
        "file": path.name,
        "title": title,
        "abstract": abstract,
        "publication_numbers": pub_nums,
        "application_numbers": app_nums,
        "dates_found": dates,
        "ipc_cpc_codes": ipcs,
        "assignee": assignee,
    }

def main():
    ap = argparse.ArgumentParser(description="Extract simple patent metadata from PDFs/text files.")
    ap.add_argument("--input", required=True, help="Folder containing .pdf or .txt")
    ap.add_argument("--out", required=True, help="Output CSV path")
    args = ap.parse_args()

    in_dir = Path(args.input)
    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for p in sorted(in_dir.glob("**/*")):
        if p.is_file() and p.suffix.lower() in {".pdf", ".txt"}:
            try:
                rows.append(parse_one(p))
            except Exception as e:
                rows.append({"file": p.name, "error": str(e)})
    df = pd.DataFrame(rows)
    df.to_csv(out_csv, index=False)
    print(f"Wrote {out_csv} with {len(df)} rows.")

if __name__ == "__main__":
    main()
