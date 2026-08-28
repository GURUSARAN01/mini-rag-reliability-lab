from app.config import client
from app.vector_store import search_chunks


def ask_rag(question: str, top_k: int = 3) -> dict:
    results = search_chunks(question, top_k=top_k)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]


    context_parts = []

    for i, (document, metadata) in enumerate(
        zip(documents, metadatas),
        start=1,
    ):
        context_parts.append(
            f"""
SOURCE {i}
File: {metadata["source"]}
Page: {metadata["page"]}

{document}
"""
        )

    context = "\n".join(context_parts)

    prompt = f"""
Answer the question using ONLY the document context below.

If the context does not contain enough information, say:
"I could not find enough information in the document."

Give a concise answer and mention the supporting page number.

QUESTION:
{question}

DOCUMENT CONTEXT:
{context}
"""

    interaction = client.interactions.create(
        model="gemini-3.6-flash",
        input=prompt,
    )


    answer = interaction.output_text

    if not answer:
        answer = "Gemini returned an empty response."

    sources = [
        {
            "source": metadata["source"],
            "page": metadata["page"],
            "distance": round(distance, 4),
        }
        for metadata, distance in zip(metadatas, distances)
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
    }