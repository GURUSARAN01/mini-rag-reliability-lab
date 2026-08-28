import json
import time
from pathlib import Path

from app.vector_store import search_chunks


EVAL_FILE = Path("evals/questions.json")


def run_evaluation(top_k: int = 3):
    with open(EVAL_FILE, "r", encoding="utf-8") as file:
        questions = json.load(file)

    retrieval_hits = 0
    total_latency = 0

    print("\n" + "=" * 55)
    print(f"RAG RETRIEVAL EVALUATION — TOP K = {top_k}")
    print("=" * 55)

    for index, item in enumerate(questions, start=1):
        question = item["question"]
        expected_page = item["expected_page"]

        start = time.perf_counter()

        results = search_chunks(
            query=question,
            top_k=top_k,
        )

        latency = time.perf_counter() - start

        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        retrieved_pages = [
            metadata["page"]
            for metadata in metadatas
        ]

        retrieval_hit = expected_page in retrieved_pages

        if retrieval_hit:
            retrieval_hits += 1

        total_latency += latency

        status = "PASS" if retrieval_hit else "FAIL"

        print(f"\n[{index}] {status}")
        print(f"Question: {question}")
        print(f"Expected page: {expected_page}")
        print(f"Retrieved pages: {retrieved_pages}")
        print(
            "Distances:",
            [round(distance, 4) for distance in distances]
        )
        print(f"Retrieval latency: {latency * 1000:.2f} ms")

    total = len(questions)

    hit_rate = retrieval_hits / total
    avg_latency = total_latency / total

    print("\n" + "=" * 55)
    print("FINAL RESULTS")
    print("=" * 55)

    print(f"Questions:              {total}")
    print(f"Retrieval Hit@{top_k}:       {hit_rate:.0%}")
    print(f"Average retrieval:      {avg_latency * 1000:.2f} ms")
    print(f"Retrieval failures:     {total - retrieval_hits}")


if __name__ == "__main__":
    run_evaluation(top_k=3)