
import json
from pathlib import Path

from backend.rag.loader import load_docs
from backend.rag.chunker_v2 import chunk_docs
from backend.rag.embedder import get_embedding_model
from backend.rag.vector_store import (
    create_context_v2_vector_store,
    VECTOR_DB_DIR
)
from backend.rag.retriever import retrieve_documents_mmr
from backend.rag.reranker import get_reranker, rerank_docs


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "context_v2"

DATASET_PATH = EXPERIMENT_DIR / "evaluation_data.json"
RESULTS_PATH = EXPERIMENT_DIR / "results.json"
RETRIEVAL_PATH = EXPERIMENT_DIR / "retrieval_results.json"


# Retrieval and reranker configuration
RETRIEVAL_TOP_K = 20
FINAL_TOP_K = 3
RERANKER_THRESHOLD = 3.0


def is_relevant(metadata, expected_sections):
    """Check whether a retrieved chunk matches an expected policy section."""

    for expected in expected_sections:
        if (
            metadata.get("policy_id") == expected["policy_id"]
            and metadata.get("section") == expected["section"]
        ):
            return True

    return False


def evaluate_query(question, vector_store, reranker):

    # Stage 1: Retrieve top 20 using MMR.
    retrieved = retrieve_documents_mmr(
        vector_store,
        question["question"],
        k=RETRIEVAL_TOP_K
    )

    # Stage 2: Rerank the candidates and retain the best 3.
    reranked = rerank_docs(
        question["question"],
        retrieved,
        reranker,
        top_k=FINAL_TOP_K
    )

    top_score = (
        reranked[0]["reranker_score"]
        if reranked else None
    )

    print(f'{question["id"]} | Top reranker score: {top_score}')

    # Apply reranker score threshold.
    reranked = [
        item for item in reranked
        if item["reranker_score"] >= RERANKER_THRESHOLD
    ]

    expected_sections = question["expected_sections"]

    retrieved_chunks = []
    relevant_ranks = []
    matched_sections = set()

    for rank, item in enumerate(reranked, start=1):

        document = item["document"]
        reranker_score = item["reranker_score"]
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
            "reranker_score": reranker_score,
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

    print("Creating Chunking V1 chunks...")
    chunks = chunk_docs(documents)

    print(f"Created {len(chunks)} chunks.")

    print("Loading embedding model...")
    embedding_model = get_embedding_model()

    print("Creating Context V2 vector store...")

    vector_store = create_context_v2_vector_store(
        chunks,
        embedding_model,
        collection_name="hr_it_policies_context_v2",
        persist_directory=VECTOR_DB_DIR / "context_v2"
    )

    print("Loading cross-encoder reranker...")
    reranker = get_reranker()

    print("Running Context V2 evaluation...")

    results = [
        evaluate_query(question, vector_store, reranker)
        for question in questions
    ]

    # Only answerable questions contribute to retrieval metrics.
    scored_results = [
        result for result in results
        if result["answerable"]
    ]

    count = len(scored_results)

    unanswerable_results = [
        result for result in results
        if not result["answerable"]
    ]

    refusal_accuracy = (
        sum(
            len(result["retrieved_chunks"]) == 0
            for result in unanswerable_results
        ) / len(unanswerable_results)
        if unanswerable_results else 0
    )

    summary = {
        "total_questions": len(questions),
        "answerable_questions": count,
        "refusal_accuracy": refusal_accuracy,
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

    # Save Context V2 experiment results.
    with open(RETRIEVAL_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nCONTEXT V2 RESULTS")

    for metric, value in summary.items():
        if isinstance(value, float):
            print(f"{metric}: {value:.4f}")
        else:
            print(f"{metric}: {value}")

    print("\nContext V2 results saved successfully.")


if __name__ == "__main__":
    main()
