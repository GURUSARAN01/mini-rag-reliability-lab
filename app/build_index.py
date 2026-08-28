from app.ingest import chunk_pages, extract_pdf_pages
from app.vector_store import store_chunks


PDF_PATH = "data/documents/Generative-AI-and-LLMs-for-Dummies.pdf"


def main():
    print("Extracting document...")

    pages = extract_pdf_pages(PDF_PATH)
    chunks = chunk_pages(pages)

    print(f"Pages: {len(pages)}")
    print(f"Chunks: {len(chunks)}")

    print("Building vector index...")
    store_chunks(chunks)

    print("Done.")


if __name__ == "__main__":
    main()