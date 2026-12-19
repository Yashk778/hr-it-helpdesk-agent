from sentence_transformers import CrossEncoder

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

def get_reranker():
    return CrossEncoder(MODEL_NAME)

def rerank_docs(query,documents,reranker,top_k=3):
    if not documents:
        return []
    
    pairs = [
        (query,document.page_content)
        for document in documents
    ]

    scores = reranker.predict(pairs)

    ranked_documents = sorted(
        zip(documents,scores),
        key = lambda item: item[1],
        reverse=True
    )

    return [
        {
        "document":document,
        "reranker_score":float(score)
    }
    for document,score in ranked_documents[:top_k]
    ]