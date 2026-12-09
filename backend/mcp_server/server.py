# initialize MCP server

import os 
import psycopg #- To comminuicate directly with postgres 
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("HR Helpdesk Server")

def get_db_connection():
    return psycopg.connect(
        host='localhost',
        port = 5432,
        dbname=os.getenv('POSTGRES_DB'),
        user=os.getenv("MCP_DB_USER"),
        password=os.getenv("MCP_DB_PASSWORD")
    )


# Tool 1:for employee profile 
@mcp.tool()
def get_employee_profile(employee_id:str) -> dict:
    """Retrives employee profile using employee id"""

    query = """
        SELECT id, name, email, phone, department, manager
        FROM employees
        WHERE id = %s;
    """

    with get_db_connection() as conn:
        with conn.cursor() as cur :
            cur.execute(query, (employee_id,))
            result = cur.fetchone()

            if result is None:
                return {"error": "Employee not found"}

            return {
                "id": result[0],
                "name": result[1],
                "email": result[2],
                "phone": result[3],
                "department": result[4],
                "manager": result[5]
            }

# Tool 2:for employee leave balance
@mcp.tool()
def get_leave_balance(employee_id:str) -> dict:

     """Retrieve employee annual leave balance"""

     query = """
            SELECT
            employee_id,
            total,
            used,
            (total - used) AS remaining --gives name to col remng
        FROM leave_balances
        WHERE employee_id = %s;
        """

     with get_db_connection() as conn:
             with conn.cursor() as cur :
                 cur.execute(query, (employee_id,))
                 result = cur.fetchone()
     
                 if result is None:
                     return {"error": "Leave balance not found"}
     
                 return {
                     "employee_id": result[0],
                    "total": result[1],
                    "used": result[2],
                    "remaining": result[3]
                 }


if __name__ == "__main__":
    mcp.run(transport="stdio")
     

     