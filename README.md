    # RAG Reliability Lab

A lightweight Retrieval-Augmented Generation (RAG) system for document question answering, built to explore an important AI engineering question:

> **How do retrieval choices affect RAG reliability?**

The project ingests a PDF, chunks and embeds its contents locally, stores vectors in ChromaDB, retrieves relevant context for a question, and uses Gemini to generate a grounded answer with source-page information.

More importantly, it includes a small retrieval evaluation pipeline to measure whether changes actually improve the system.

---

## Key Result

A 10-question evaluation benchmark was used to compare different retrieval configurations.

| Configuration      | Chunk Size | Overlap | Top-K | Retrieval Hit Rate | Avg. Retrieval Latency |
| ------------------ | ---------: | ------: | ----: | -----------------: | ---------------------: |
| Baseline           |        800 |     100 |     3 |                70% |                 231 ms |
| More retrieval     |        800 |     100 |     5 |                70% |                 207 ms |
| Optimized chunking |       1200 |     200 |     3 |            **80%** |                 239 ms |

### Finding

Increasing retrieval depth from Top-3 to Top-5 did **not** improve retrieval accuracy.

Increasing chunk size and overlap improved Hit@3 from **70% to 80%**, suggesting that preserving more complete semantic context had a greater effect than simply retrieving more chunks.

---

## Architecture

```text
                    INGESTION

PDF
 ↓
PyPDF
 ↓
Text extraction
 ↓
Chunking
 ↓
Local embeddings
 ↓
ChromaDB


                     QUERY

User question
 ↓
Query embedding
 ↓
ChromaDB semantic search
 ↓
Top-K relevant chunks
 ↓
Context construction
 ↓
Gemini
 ↓
Grounded answer + source pages
```

---

## Tech Stack

* **Python 3.12**
* **uv** — Python project and dependency management
* **FastAPI** — REST API
* **Pydantic** — request validation
* **ChromaDB** — local vector database
* **PyPDF** — PDF text extraction
* **Gemini API** — answer generation
* **Local embeddings** — semantic retrieval
* **pytest** — testing foundation

---

## Features

* PDF text extraction
* configurable chunk size and overlap
* persistent local ChromaDB vector store
* semantic similarity search
* Top-K retrieval
* RAG-based document question answering
* page-level source metadata
* FastAPI `/ask` endpoint
* automated retrieval evaluation
* retrieval latency measurement
* configurable retrieval experiments

---

## Project Structure

```text
mini-rag-reliability-lab/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── ingest.py
│   ├── vector_store.py
│   ├── rag.py
│   ├── build_index.py
│   └── main.py
│
├── data/
│   └── documents/
│
├── evals/
│   ├── questions.json
│   └── run_eval.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd mini-rag-reliability-lab
```

### 2. Install dependencies

The project uses `uv`.

```bash
uv sync
```

### 3. Configure Gemini

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit `.env`.

---

## Add a Document

Place a PDF inside:

```text
data/documents/
```

Then update the PDF path in `app/build_index.py` if necessary.

The example document used during development is not included in the repository.

---

## Build the Vector Index

```bash
uv run python -m app.build_index
```

The pipeline will:

1. extract text from the PDF
2. split pages into overlapping chunks
3. generate embeddings
4. store the chunks and metadata in ChromaDB

---

## Run the API

```bash
uv run uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

FastAPI provides an interactive Swagger interface.

---

## Ask a Question

Use:

```text
POST /ask
```

Example request:

```json
{
  "question": "What does the document say about the LLM project lifecycle?"
}
```

Example response:

```json
{
  "question": "What does the document say about the LLM project lifecycle?",
  "answer": "The document describes...",
  "sources": [
    {
      "source": "document.pdf",
      "page": 25,
      "distance": 1.27
    }
  ]
}
```

---

# Evaluation

A separate retrieval evaluation is used so retrieval quality can be measured independently from LLM generation quality.

Run:

```bash
uv run python -m evals.run_eval
```

The benchmark checks whether the known relevant page appears within the retrieved Top-K results.

Example:

```text
Expected page: 25
Retrieved pages: [18, 25, 27]

PASS
```

This contributes to:

```text
Retrieval Hit@3
```

---

## Why Evaluate Retrieval Separately?

A wrong RAG answer can happen for different reasons.

```text
Question
 ↓
Bad retrieval
 ↓
Wrong evidence
 ↓
Wrong answer
```

or:

```text
Question
 ↓
Correct retrieval
 ↓
Correct evidence
 ↓
LLM generates poor answer
```

Evaluating retrieval separately makes it easier to identify which part of the system needs improvement.

---

# Experiment

### Baseline

```text
chunk_size = 800
overlap = 100
top_k = 3
```

Result:

```text
Retrieval Hit@3 = 70%
Average retrieval ≈ 231 ms
```

### Increasing Top-K

```text
chunk_size = 800
overlap = 100
top_k = 5
```

Result:

```text
Retrieval Hit@5 = 70%
Average retrieval ≈ 207 ms
```

Increasing the number of retrieved chunks did not improve the benchmark.

### Chunking Experiment

```text
chunk_size = 1200
overlap = 200
top_k = 3
```

Result:

```text
Retrieval Hit@3 = 80%
Average retrieval ≈ 239 ms
```

This became the final configuration.

---

# What I Learned

This project reinforced several practical AI engineering concepts:

* RAG consists of distinct **retrieval and generation** stages.
* Vector similarity scores should not be interpreted as simple percentages.
* The first retrieved chunk is not necessarily the chunk containing the answer.
* Increasing Top-K does not automatically improve a RAG system.
* Chunking strategy can significantly affect retrieval quality.
* RAG changes should be evaluated rather than judged only by a few manual questions.
* Evaluation datasets themselves can contain imperfect ground truth.
* External LLM APIs introduce failure modes independently of application code.
* FastAPI allows the AI system to be exposed independently from any specific frontend.

---

# Limitations

This is intentionally a small reliability-focused project.

Current limitations include:

* only a small 10-question evaluation dataset
* page-based ground truth can be overly strict
* generation quality is not yet evaluated systematically
* no reranking
* no hybrid keyword + vector retrieval
* no authentication
* no frontend
* designed primarily around one document during development
* scanned PDFs requiring OCR are not supported

---

# Possible Improvements

Future experiments could include:

* Recall@K and Mean Reciprocal Rank
* citation correctness evaluation
* LLM-as-a-judge evaluation
* reranking
* hybrid search
* sentence/section-aware chunking
* multiple-document retrieval
* structured LLM outputs
* provider fallback and retry handling
* automated tests
* Docker deployment

---

## Why This Project Exists

The goal was not to build another generic “chat with PDF” application.

The goal was to build a small RAG system where changes could be **measured**, failures could be investigated, and retrieval decisions could be justified using actual evaluation results.
