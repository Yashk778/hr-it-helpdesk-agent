import re 
from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_into_sentences(text):
    sections=re.split(
        r"(?=^#{1,3}\s+)",
        text,
        flags=re.MULTILINE
    )

    return[section.strip() for section in sections if section.strip()]

def chunk_docs(documents):
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]

    )

    chunks = []

    for doc in documents:
        sections = split_into_sentences(doc["content"])
        for section in sections:
            heading_match=re.search(
                  r"^#{1,3}\s+(.+)$",
                section,
                re.MULTILINE
            )

            heading=heading_match.group(1).strip() if heading_match else "General"
            section_chunks=splitter.split_text(section)

            for index,content in enumerate(section_chunks):
                chunks.append({
                    "content": content,
                    "metadata": {
                        **doc["metadata"],
                        "section": heading,
                        "chunk_index": index
                }
                })
    return chunks


