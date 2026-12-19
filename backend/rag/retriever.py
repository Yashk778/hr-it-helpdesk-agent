from backend.rag.reranker import rerank_docs


def retrieve_documents(vector_store,query,k=3):
    results = vector_store.similarity_search(
        query,
        k=k
    )
    return results


def retrieve_documents_mmr(vector_store, query, k=3):
    results = vector_store.max_marginal_relevance_search(
        query,
        k=k,
        fetch_k=40,
        lambda_mult=0.5
    )
    return results

def retrieve_and_rerank_documents(
    vector_store,
    query,
    reranker,
    candidate_k=20,
    top_k=3,
    score_threshold=3.0
):
    # Retrieve top 20 candidates using similarity search
    candidates = vector_store.similarity_search(
        query,
        k=candidate_k
    )

    if not candidates:
        return []

    # Re-rank candidates using the Cross-Encoder.
   

    ranked_results = rerank_docs(
        query=query,
        documents=candidates,
        reranker=reranker,
        top_k=top_k
    )

    # Reject results below the score threshold.
    filtered_results = [
        item["document"]
        for item in ranked_results
        if item["reranker_score"] >= score_threshold
    ]

    return filtered_results
