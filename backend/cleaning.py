import pymupdf
import re

def pdf_to_text(path: str) -> str:
    doc = pymupdf.open(path)

    text = "\n".join(page.get_text() for page in doc)

    return text

# Written by GPT. 
BOOK_NOISE_PATTERNS = [
    # A line containing only a page number:
    # "47", " 47 ", "123"
    re.compile(r"^\s*\d+\s*$"),

    # "Page 47", "Page 47 of 300"
    re.compile(r"^\s*Page\s+\d+(\s+of\s+\d+)?\s*$", re.IGNORECASE),

    # "47 | Page"
    # Matches the footer style visible in the example PDF.
    re.compile(r"^\s*\d+\s*\|\s*Page\s*$", re.IGNORECASE),

    # "Page 2 | 3"
    # Useful for documents using "Page X | Y".
    re.compile(r"^\s*Page\s+\d+\s*\|\s*\d+\s*$", re.IGNORECASE),

    # Example date-based footer:
    # "Reviewed 2/26/2024"
    # Only enable this if you know this is a footer in your corpus.
    re.compile(r"^\s*Reviewed\s+\d{1,2}/\d{1,2}/\d{4}\s*$", re.IGNORECASE),

    # Example publication footer from the screenshot.
    # Again: use only when this is genuinely repeated document metadata.
    re.compile(
        r"^\s*2022\s+Colorado\s+Community\s+Corrections\s+Standards\s*$",
        re.IGNORECASE,
    ),

    re.compile(
        r"^\s*Published\s*:\s*October\s+2022\s*$",
        re.IGNORECASE,
    ),
]
def is_book_noise_line(line: str) -> bool:
    return any(pattern.fullmatch(line) for pattern in BOOK_NOISE_PATTERNS)

def clean_doc(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    cleaned_lines = []

    for line in text.split("\n"):
        line = line.strip()

        if not line:
            cleaned_lines.append("")
            continue

        if is_book_noise_line(line):
            continue

        cleaned_lines.append(line)

    cleaned_text = "\n".join(cleaned_lines)

    # Avoid huge runs of blank lines.
    cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text)

    return cleaned_text.strip()

def clean_transcripts(text: str) -> str:
    

    lines = [
        line.strip() for line in text.splitlines() if line.strip()
    ]
    records = []
    for turn_number, utterance in enumerate(lines, start=1):
        speaker = "Speaker A" if turn_number % 2 == 1 else "Speaker B"

        records.append({
            "turn": turn_number,
            "speaker": speaker,
            "text": utterance,
        })
    return "\n".join(
        f"{record['speaker']}: {record['text']}"
        for record in records
    )

def main():

    docs = [] # docs path
    transcripts = []
    cleaned_docs = []
    cleaned_transcripts = []
    for pdf in docs:
        text = pdf_to_text(pdf)
        cleaned_docs.append(clean_doc(text))

    for pdf in transcripts:
        text = pdf_to_text(pdf)
        cleaned_transcripts.append(cleaned_transcripts(text))

    return cleaned_transcripts + cleaned_docs
