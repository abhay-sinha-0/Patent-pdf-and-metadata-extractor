# Patent PDF & Metadata Extractor (CLI)

A lightweight CLI tool to batch-extract basic metadata (title, abstract, filing/publication numbers, IPC/CPC codes, assignee, dates) from patent PDFs or plain text files.

## Features
- Process a folder of PDFs or .txt files.
- Heuristic extraction of Title and Abstract.
- Regex-based detection for application/publication numbers, IPC/CPC codes, and dates.
- Outputs a clean CSV for downstream analysis.

## Folder Structure
```
01-patent-pdf-and-metadata-extractor/
├─ data/                 # put your .pdf or .txt files here
├─ outputs/              # CSV output goes here
├─ src/
│  └─ parse_patents.py
├─ tests/
│  └─ sample_abstract.txt
├─ requirements.txt
└─ README.md
```

## Quickstart
1) Create & activate a virtual env (optional)
```bash
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
```
2) Install dependencies
```bash
pip install -r requirements.txt
```
3) Put your PDFs or .txt files into `data/` and run:
```bash
python src/parse_patents.py --input data --out outputs/extracted.csv
```

## Notes
- PDF text extraction uses `pdfminer.six`. For scanned PDFs, use OCR (e.g., Tesseract) beforehand.
- Heuristics are intentionally simple and transparent for a fresher-friendly starting point.
