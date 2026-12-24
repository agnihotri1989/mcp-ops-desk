from mcp.server.mcpserver import MCPServer   
from mcp_ops_desk.mock_data import ORDERS   

mcp = MCPServer("ops-desk")                 


@mcp.tool()                                                    
def get_order_status(order_id: str) -> dict:
    """Order ID ka live status aur details return karta hai."""
    return ORDERS.get(order_id, {"error": "Order not found"})

@mcp.tool()
def issue_refund(order_id: str) -> dict:
    """Delivered order ka refund process karta hai (Admin only)."""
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

if __name__ == "__main__":
    mcp.run(transport="streamable-http")

    