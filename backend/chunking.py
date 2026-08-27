import re


def chunk_conversation(text, turns_per_chunk=4):
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    chunks = []

    for i in range(0, len(lines), turns_per_chunk):
        turns = lines[i:i + turns_per_chunk]
        labelled_turns = []

        for j, text in enumerate(turns):
            turn_number = i + j
            speaker = "Speaker A" if turn_number % 2 == 0 else "Speaker B"
            labelled_turns.append(f"{speaker}: {text}")

        chunk_id = len(chunks) + 1

        chunks.append({
            "text": "\n".join(labelled_turns),
            "metadata": {
                "document_id": "conversation_001",
                "document_type": "conversation",
                "chunk_id": chunk_id,
                "turn_start": i + 1,
                "turn_end": i + len(turns),
                "speakers": ["Speaker A", "Speaker B"],
                "page_start": None,
                "page_end": None
            }
        })

    return chunks


def chunk_numbered_doc(text, document_id="numbered_001"):
    chunks = []
    current_chunk = []
    current_section_number = None
    current_section_title = None

    for line in text.splitlines():
        indentation = len(line) - len(line.lstrip())
        match = re.match(r"^\s*(\d+)\.\s+(.+)", line)

        if indentation == 0 and match:
            if current_chunk:
                chunk_id = len(chunks) + 1
                chunks.append({
                    "text": "\n".join(current_chunk).strip(),
                    "metadata": {
                        "document_id": document_id,
                        "document_type": "numbered_document",
                        "chunk_id": chunk_id,
                        "section_number": current_section_number,
                        "section_title": current_section_title,
                        "page_start": None,
                        "page_end": None
                    }
                })

            current_section_number = match.group(1)
            current_section_title = match.group(2)
            current_chunk = [line.strip()]

        elif line.strip():
            current_chunk.append(line.strip())

    if current_chunk:
        chunk_id = len(chunks) + 1
        chunks.append({
            "text": "\n".join(current_chunk).strip(),
            "metadata": {
                "document_id": document_id,
                "document_type": "numbered_document",
                "chunk_id": chunk_id,
                "section_number": current_section_number,
                "section_title": current_section_title,
                "page_start": None,
                "page_end": None
            }
        })

    return chunks


TOPIC_HEADING = re.compile(r"^\s*(TAG|MRT|SQ):\s*(.+)", re.IGNORECASE)


def chunk_by_topic(text, document_id="topic_001"):
    chunks = []
    current_chunk = []
    topic_id = None
    topic_title = None

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        match = TOPIC_HEADING.match(line)

        if match:
            if current_chunk:
                chunk_id = len(chunks) + 1
                chunks.append({
                    "text": "\n".join(current_chunk),
                    "metadata": {
                        "document_id": document_id,
                        "document_type": "topic_document",
                        "chunk_id": chunk_id,
                        "topic_id": topic_id,
                        "topic_title": topic_title,
                        "page_start": None,
                        "page_end": None
                    }
                })

            topic_id = match.group(1).upper()
            topic_title = match.group(2)
            current_chunk = [line]

        else:
            current_chunk.append(line)

    if current_chunk:
        chunk_id = len(chunks) + 1
        chunks.append({
            "text": "\n".join(current_chunk),
            "metadata": {
                "document_id": document_id,
                "document_type": "topic_document",
                "chunk_id": chunk_id,
                "topic_id": topic_id,
                "topic_title": topic_title,
                "page_start": None,
                "page_end": None
            }
        })

    return chunks


CHAPTER_PATTERN = re.compile(
    r"^\s*(chapter\s+\d+|chapter\s+[ivxlcdm]+)\s*[:\-]?\s*(.*)$",
    re.IGNORECASE
)

SECTION_PATTERN = re.compile(
    r"^\s*((?:\d+\.)+\d*|section\s+\d+(?:\.\d+)*)\s+(.+)$",
    re.IGNORECASE
)


def word_count(text):
    return len(text.split())


def parse_book(text):
    lines = text.replace("\r\n", "\n").split("\n")

    chapters = []
    current_chapter = None
    current_section = None
    current_paragraph = []

    def save_paragraph():
        nonlocal current_paragraph

        if current_paragraph and current_section:
            paragraph = " ".join(
                x.strip() for x in current_paragraph
            ).strip()

            if paragraph:
                current_section["paragraphs"].append(paragraph)

        current_paragraph = []

    for line in lines:
        line = line.strip()

        if not line:
            save_paragraph()
            continue

        chapter_match = CHAPTER_PATTERN.match(line)

        if chapter_match:
            save_paragraph()

            current_chapter = {
                "title": line,
                "sections": []
            }

            chapters.append(current_chapter)

            current_section = {
                "title": "",
                "paragraphs": []
            }

            current_chapter["sections"].append(current_section)

            continue

        section_match = SECTION_PATTERN.match(line)

        if section_match and current_chapter:
            save_paragraph()

            current_section = {
                "title": line,
                "paragraphs": []
            }

            current_chapter["sections"].append(current_section)

            continue

        if current_section is not None:
            current_paragraph.append(line)

    save_paragraph()

    return chapters


def build_chunk(chapter, section, paragraphs):
    parts = []

    if chapter:
        parts.append(chapter)

    if section:
        parts.append(section)

    parts.extend(paragraphs)

    return "\n\n".join(parts)


def chunk_book(
    text,
    document_id="book_001",
    max_words=500
):
    chapters = parse_book(text)
    chunks = []

    for chapter in chapters:
        chapter_title = chapter["title"]

        for section in chapter["sections"]:
            section_title = section["title"]
            paragraphs = section["paragraphs"]

            current_paragraphs = []
            current_words = 0

            for paragraph in paragraphs:
                paragraph_words = word_count(paragraph)

                if (
                    current_paragraphs
                    and current_words + paragraph_words > max_words
                ):
                    chunk_id = len(chunks) + 1

                    chunks.append({
                        "text": build_chunk(
                            chapter_title,
                            section_title,
                            current_paragraphs
                        ),
                        "metadata": {
                            "document_id": document_id,
                            "document_type": "book",
                            "chunk_id": chunk_id,
                            "chapter": chapter_title,
                            "section": section_title,
                            "page_start": None,
                            "page_end": None
                        }
                    })

                    current_paragraphs = []
                    current_words = 0

                current_paragraphs.append(paragraph)
                current_words += paragraph_words

            if current_paragraphs:
                chunk_id = len(chunks) + 1

                chunks.append({
                    "text": build_chunk(
                        chapter_title,
                        section_title,
                        current_paragraphs
                    ),
                    "metadata": {
                        "document_id": document_id,
                        "document_type": "book",
                        "chunk_id": chunk_id,
                        "chapter": chapter_title,
                        "section": section_title,
                        "page_start": None,
                        "page_end": None
                    }
                })

    return chunks


def split_oversized_chunks(chunks, max_words=400):
    result = []

    for chunk in chunks:
        words = chunk["text"].split()

        if len(words) <= max_words:
            result.append(chunk)
            continue

        for i in range(0, len(words), max_words):
            piece_words = words[i:i + max_words]
            piece_metadata = dict(chunk["metadata"])
            piece_metadata["chunk_id"] = len(result) + 1
            piece_metadata["split_from_chunk"] = chunk["metadata"].get("chunk_id")

            result.append({
                "text": " ".join(piece_words),
                "metadata": piece_metadata,
            })

    return result