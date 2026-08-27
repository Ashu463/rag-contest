import glob
import os

from backend.cleaning import clean_doc, pdf_to_text
from main import ingest


def ingest_path(path, document_type):
    document_id = os.path.splitext(os.path.basename(path))[0]
    text = clean_doc(pdf_to_text(path))

    count = ingest(
        document_id=document_id,
        document_type=document_type,
        text=text,
        source_name=path,
    )

    return count


def main():
    total_chunks = 0

    for path in sorted(glob.glob("docs-for-testing/*.pdf")):
        count = ingest_path(path, "numbered")
        total_chunks += count

    for path in sorted(glob.glob("transcripts-for-testing/*.pdf")):
        count = ingest_path(path, "conversation")
        total_chunks += count

    print(f"{total_chunks}")


if __name__ == "__main__":
    main()
