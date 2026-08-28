from pathlib import Path
from pypdf import PdfReader

def extract_pdf_pages(pdf_path : str) ->list[dict]:
    reader = PdfReader(pdf_path)

    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if not text:
            continue

        text = " ".join(text.split())

        pages.append(
            {
                "page" : page_number,
                "text": text,
                "source": Path(pdf_path).name
            }
        )
    return pages

def chunk_pages(
    pages: list[dict],
    chunk_size: int = 1200,
    overlap: int = 200,
) -> list[dict]:
    chunks = []

    for page in pages:
        text = page["text"]

        start = 0
        chunk_index = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]

            chunks.append(
                {
                    "id": f"{page['source']}-p{page['page']}-c{chunk_index}",
                    "text": chunk_text,
                    "source": page["source"],
                    "page": page["page"],
                    "chunk_index": chunk_index,
                }
            )

            start += chunk_size - overlap
            chunk_index += 1

    return chunks