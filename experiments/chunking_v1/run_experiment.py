
from pathlib import Path

from backend.rag.loader import load_docs
from backend.rag.chunker_v2 import chunk_docs
from backend.rag.embedder import get_embedding_model
from backend.rag.vector_store import create_vector_store, VECTOR_DB_DIR

# Load policy documents
documents = load_docs()

# Generate chunks using Chunking V1
chunks = chunk_docs(documents)

print("Total documents:", len(documents))
print("Total chunks:", len(chunks))

# Load the same embedding model as baseline
embedding_model = get_embedding_model()

# Create a separate ChromaDB store for Experiment 1
vector_store = create_vector_store(
    chunks,
    embedding_model,
    collection_name="hr_it_policies_chunking_v1",
    persist_directory=VECTOR_DB_DIR / "chunking_v1"
)

print("Experiment 1 vector store created successfully.")
