from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient
from backend.rag.rag_chain import create_rag_chain

async def create_helpdesk_tools( vector_store, employee_id):
    # Connect to MCP
    client = MultiServerMCPClient({
        "hr_database":{
            "transport":"stdio",
            "command":"python",
            "args":["backend/mcp_server/server.py"]
        }
    })

    mcp_tools = await client.get_tools()
    # Identify existing MCP tools
    tool_map= {tool.name: tool for tool in mcp_tools}
    required_tools = [
        "get_employee_profile",
        "get_leave_balance"
    ]

    for name in required_tools:
        if name not in tool_map:
            raise ValueError(f"Missing MCP tool: {name}")

    profile_tool=tool_map["get_employee_profile"]
    leave_tool=tool_map["get_leave_balance"]

    # Create employee specific mcp tools
    @tool 
    async def get_my_profile() -> str:
        """Retrieve the profile of the currently logged-in employee."""
        result=await profile_tool.ainvoke({
            "employee_id":employee_id
        })
        return str(result)

    @tool 
    async def get_my_leave_balance() -> str:
        """Retrieve the remaining leave balance of the currently logged-in employee."""
        result=await leave_tool.ainvoke({
            "employee_id":employee_id
            })
        return str(result)

        # Create RAG tool
    rag_answer = create_rag_chain(vector_store)

    @tool
    def search_company_policies(question: str) -> str:
        """Search company HR and IT policies and return an answer with supporting sources."""
        result = rag_answer(question)

        answer = result["answer"]
        sources = result["sources"]

        return (
            f"Answer: {answer}\n"
            f"Sources: {sources}"
        )

    tools = [
        search_company_policies,
        get_my_profile,
        get_my_leave_balance
    ]

    return tools, client