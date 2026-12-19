
import json
from pathlib import Path

from backend.rag.loader import load_docs
from backend.rag.chunker_v2 import chunk_docs
from backend.rag.embedder import get_embedding_model
from backend.rag.vector_store import create_vector_store, VECTOR_DB_DIR
from backend.rag.retriever import retrieve_documents


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "chunking_v1"

DATASET_PATH = EXPERIMENT_DIR / "evaluation_data.json"
RESULTS_PATH = EXPERIMENT_DIR / "results.json"
RETRIEVAL_PATH = EXPERIMENT_DIR / "retrieval_results.json"


# Baseline configuration
TOP_K = 3


def is_relevant(metadata, expected_sections):
    """Check whether a retrieved chunk matches an expected policy section."""

    for expected in expected_sections:
        if (
            metadata.get("policy_id") == expected["policy_id"]
            and metadata.get("section") == expected["section"]
        ):
            return True

    return False


def evaluate_query(question, vector_store):
    retrieved = retrieve_documents(
        vector_store,
        question["question"],
        k=TOP_K
    )

    expected_sections = question["expected_sections"]

    retrieved_chunks = []
    relevant_ranks = []
    matched_sections = set()

    for rank, document in enumerate(retrieved, start=1):

        metadata = document.metadata

        relevant = is_relevant(metadata, expected_sections)

        if relevant:
            relevant_ranks.append(rank)

            matched_sections.add(
                (metadata.get("policy_id"), metadata.get("section"))
            )

        retrieved_chunks.append({
            "rank": rank,
            "content": document.page_content,
            "metadata": metadata,
            "relevant": relevant
        })

    # Unanswerable questions are recorded separately.
    if not question["answerable"]:
        return {
            "id": question["id"],
            "question": question["question"],
            "answerable": False,
            "retrieved_chunks": retrieved_chunks,
            "note": "Excluded from retrieval relevance metrics."
        }

    precision = (
        sum(chunk["relevant"] for chunk in retrieved_chunks)
        / len(retrieved_chunks)
        if retrieved_chunks else 0
    )

    recall = (
        len(matched_sections) / len(expected_sections)
        if expected_sections else 0
    )

    reciprocal_rank = (
        1 / relevant_ranks[0]
        if relevant_ranks else 0
    )

    return {
        "id": question["id"],
        "question": question["question"],
        "answerable": True,
        "retrieved_chunks": retrieved_chunks,
        "matched_sections": [
            {"policy_id": policy, "section": section}
            for policy, section in sorted(matched_sections)
        ],
        "metrics": {
            "hit_at_3": int(bool(relevant_ranks)),
            "precision_at_3": precision,
            "recall_at_3": recall,
            "mrr": reciprocal_rank
        }
    }


def main():

    print("Loading evaluation dataset...")

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        questions = json.load(file)

    print("Loading policy documents...")
    documents = load_docs()

    print(f"Loaded {len(documents)} policy documents.")

    print("Creating chunks...")
    chunks = chunk_docs(documents)

    print(f"Created {len(chunks)} chunks.")

    print("Loading embedding model...")
    embedding_model = get_embedding_model()

    print(print("Creating Chunking V1 vector store..."))
    vector_store = create_vector_store(
    chunks,
    embedding_model,
    collection_name="hr_it_policies_chunking_v1",
    persist_directory=VECTOR_DB_DIR / "chunking_v1"
    )

    print("Running Chunking V1 retrieval evaluation...")

    results = [
        evaluate_query(question, vector_store)
        for question in questions
    ]

    # Only answerable questions contribute to retrieval metrics.
    scored_results = [
        result for result in results
        if result["answerable"]
    ]

    count = len(scored_results)

    summary = {
        "total_questions": len(questions),
        "answerable_questions": count,
        "unanswerable_questions": len(questions) - count,
        "hit_rate_at_3": sum(
            r["metrics"]["hit_at_3"] for r in scored_results
        ) / count if count else 0,
        "precision_at_3": sum(
            r["metrics"]["precision_at_3"] for r in scored_results
        ) / count if count else 0,
        "recall_at_3": sum(
            r["metrics"]["recall_at_3"] for r in scored_results
        ) / count if count else 0,
        "mrr": sum(
            r["metrics"]["mrr"] for r in scored_results
        ) / count if count else 0
    }

    # Save experiment results.
    with open(RETRIEVAL_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nCHUNKING V1 RESULTS")

    for metric, value in summary.items():
        if isinstance(value, float):
            print(f"{metric}: {value:.4f}")
        else:
            print(f"{metric}: {value}")

    print("\nResults saved successfully.")


if __name__ == "__main__":
    main()
