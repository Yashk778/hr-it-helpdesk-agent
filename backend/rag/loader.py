from pathlib import Path 
import re


DOCUMENT_DIR = Path(__file__).resolve().parents[2]/"documents"

def clean_text(text):
    text= text.replace("\r\n" , "\n")
    text= text.replace("\r" , "\n")

    #remove whitespaces form each line
    text = "\n".join(line.rstrip() for line in text.splitlines())

    #collapse excessive blank lines
    text = re.sub(r"\n{3,}","\n\n",text)

    return text.strip()

def extract_metadata(text,file_path):
    title_match= re.search(
        r"^#\s+(.+)$", text, re.MULTILINE
    )
    policy_id_match=re.search(
         r"\*\*Policy ID:\*\*\s*(.+)", text
    )
    version_match = re.search(
        r"\*\*Version:\*\*\s*(.+)", text
    )

    date_match = re.search(
        r"\*\*Effective Date:\*\*\s*(.+)", text
    )


    return {
        "document_id": file_path.stem,
        "source": file_path.name,
        "title": title_match.group(1).strip() if title_match else "Unknown",
        "policy_id": policy_id_match.group(1).strip() if policy_id_match else "Unknown",
        "version": version_match.group(1).strip() if version_match else "Unknown",
        "effective_date": date_match.group(1).strip() if date_match else "Unknown"
        }

def load_docs():
    documents = []
   

    for file_path in sorted(DOCUMENT_DIR.glob("*.md")):
        content = file_path.read_text(encoding="utf-8")
        content = clean_text(content)

        if not content:
            continue



        documents.append({
            "content":content,
            "metadata":extract_metadata(content,file_path)

        })

    return documents

