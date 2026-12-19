from backend.agent.tools import create_helpdesk_tools
from backend.agent.graph import build_graph
from backend.rag.embedder import get_embedding_model
from backend.rag.vector_store import create_vector_store
from backend.rag.loader import load_docs
from backend.rag.chunker_v2 import chunk_docs
from backend.client import get_llm_with_tools

async def create_helpdesk_agent(employee_id):

    # load docs
    documents = load_docs()

    # chunking
    chunks = chunk_docs(documents)

    # embedding
    embedding_model = get_embedding_model()

    # vector store
    vector_store=create_vector_store(chunks,embedding_model)

    # RAG and MCP tools
    tools , mcp_client= await create_helpdesk_tools(
        vector_store,
        employee_id

    )

    # bind tools to llm 
    model = get_llm_with_tools(tools)

    graph= build_graph(tools,model)

    return graph,mcp_client

import asyncio
from langchain_core.messages import HumanMessage


async def main():
    employee_id = "E102"  # Demo employee

    print("\nInitializing HR/IT Helpdesk Agent...")

    graph, mcp_client = await create_helpdesk_agent(employee_id)

    print("\nHelpdesk Agent is ready!")
    print("Type 'exit' to quit.\n")

    try:
        while True:
            question = input("You: ").strip()

            if question.lower() in ["exit", "quit"]:
                print("Shutting down Helpdesk Agent...")
                break

            if not question:
                continue

            result = await graph.ainvoke({
                "messages": [HumanMessage(content=question)],
                "employee_id": employee_id,
                "sources": [],
                "answer": "",
                "blocked": False
            })

            print("\nAssistant:", result.get("answer", "No answer returned."))
            print()

    finally:
        print("Session ended.")


if __name__ == "__main__":
    asyncio.run(main())



