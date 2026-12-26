import uvicorn
from mcp.server.mcpserver import MCPServer   
from starlette.middleware.cors import CORSMiddleware
from mcp_ops_desk.auth import BearerAuthMiddleware,current_user, has_tool_access
from mcp_ops_desk.mock_data import ORDERS, REFUND_POLICY   

             

class RBACMCPServer(MCPServer):
    async def list_tools(self):
        tools = await super().list_tools()
        return [t for t in tools if has_tool_access(t.name)]
    
mcp = RBACMCPServer("ops-desk")  



@mcp.tool()                                                    
def get_order_status(order_id: str) -> dict:
    """Order ID ka live status aur details return karta hai."""
    return ORDERS.get(order_id, {"error": "Order not found"})

@mcp.tool()
def issue_refund(order_id: str) -> dict:
    """Delivered order ka refund process karta hai (Admin only)."""
    if not has_tool_access("issue_refund"):
        return {"error": "403 Forbidden: admin scope required"}
    if order_id not in ORDERS:
        return {"error": "Order not found"}
    ORDERS[order_id]["status"] = "Refunded"
    return {"order_id": order_id, "status": "Refunded"}

@mcp.resource("policy://refund-rules")
def get_refund_policy() -> str:
    """Company ki official refund policy return karta hai."""
    return REFUND_POLICY

@mcp.prompt()
def refund_audit_prompt(order_id: str) -> str:
    """Refund audit ke liye ready-made prompt template deta hai."""
    return f"Order {order_id} ka status aur refund policy check karo."


app = CORSMiddleware(                                     
    BearerAuthMiddleware(mcp.streamable_http_app()),
    allow_origins=["*"],                                  
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],   
    allow_headers=["*"],                                  
    expose_headers=["mcp-session-id"],                    
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)