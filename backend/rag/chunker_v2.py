
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_into_sections(text):
    
    # split Markdown content using H3 headings.
    # Keep the latest H2 heading as parent context.
    

    lines = text.splitlines()

    sections = []
    current_parent = "General"
    current_heading = "General"
    current_content = []

    def save_section():
        content = "\n".join(current_content).strip()

        if content:
            sections.append({
                "parent_section": current_parent,
                "section": current_heading,
                "content": content
            })

    for line in lines:
        h2_match = re.match(r"^##\s+(.+)$", line)
        h3_match = re.match(r"^###\s+(.+)$", line)

        if h2_match:
            save_section()
            current_parent = h2_match.group(1).strip()
            current_heading = current_parent
            current_content = []

        elif h3_match:
            save_section()
            current_heading = h3_match.group(1).strip()
            current_content = [line]

        else:
            current_content.append(line)

    save_section()

    return sections


def chunk_docs(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for doc in documents:
        sections = split_into_sections(doc["content"])

        for section_data in sections:
            section_chunks = splitter.split_text(
                section_data["content"]
            )

            for index, content in enumerate(section_chunks):
                chunks.append({
                    "content": content,
                    "metadata": {
                        **doc["metadata"],
                        "parent_section": section_data["parent_section"],
                        "section": section_data["section"],
                        "chunk_index": index
                    }
                })

    return chunks
