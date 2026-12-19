from pathlib import Path 
from langchain_chroma import Chroma

VECTOR_DB_DIR = Path(__file__).resolve().parents[2] / "chroma_db" / "production"

COLLECTION_NAME = "hr_it_policies_production"

def create_vector_store(
    chunks,
    embedding_model,
    collection_name=COLLECTION_NAME,
    persist_directory=VECTOR_DB_DIR,
    enrich_context=False
):
    if not chunks:
        raise ValueError("No chunks provided to store.")

    # Remove the previous collection to prevent stale records.
    existing_store = Chroma(
        collection_name=collection_name,
        embedding_function=embedding_model,
        persist_directory=str(persist_directory)
    )

    existing_store.delete_collection()

    texts = [chunk["content"] for chunk in chunks]

    metadatas = [chunk["metadata"] for chunk in chunks]

    ids = [
        f'{metadata["source"]}_{metadata["section"]}_{metadata["chunk_index"]}'
        for metadata in metadatas
    ]

    vector_store = Chroma.from_texts(
        texts=texts,
        embedding=embedding_model,
        metadatas=metadatas,
        ids=ids,
        collection_name=collection_name,
        persist_directory=str(persist_directory)
    )

    return vector_store



def create_context_v2_vector_store(
    chunks,
    embedding_model,
    collection_name="hr_it_policies_context_v2",
    persist_directory=VECTOR_DB_DIR / "context_v2"
):
    if not chunks:
        raise ValueError("No chunks provided to store.")

    original_texts = [chunk["content"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    ids = [
        f'{metadata["source"]}_{metadata["section"]}_{metadata["chunk_index"]}'
        for metadata in metadatas
    ]

    enriched_texts = []

    for chunk in chunks:
        metadata = chunk["metadata"]

        context = (
            f'Policy: {metadata.get("title", "Unknown Policy")}\n'
            f'Policy ID: {metadata.get("policy_id", "Unknown")}\n'
            f'Parent Section: {metadata.get("parent_section", "Unknown")}\n'
            f'Subsection: {metadata.get("section", "Unknown")}\n\n'
        )

        enriched_texts.append(context + chunk["content"])

    # Generate embeddings from enriched text.
    embeddings = embedding_model.embed_documents(enriched_texts)

    # Create a separate Context V2 collection.
    vector_store = Chroma(
        collection_name=collection_name,
        embedding_function=embedding_model,
        persist_directory=str(persist_directory)
    )

    # Store original text with the enriched embeddings.
    vector_store._collection.add(
        ids=ids,
        documents=original_texts,
        metadatas=metadatas,
        embeddings=embeddings
    )

    return vector_store
