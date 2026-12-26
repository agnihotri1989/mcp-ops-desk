import time
from contextvars import ContextVar
from starlette.responses import JSONResponse

TOKENS: dict[str, dict] = {                                                                          
    "tok-viewer-123": {"user": "rahul", "role": "viewer", "scopes": ["orders:read"]},                
    "tok-admin-999": {"user": "priya", "role": "admin", "scopes": ["orders:read", "refunds:write"]}, 
}                                                                                                    
TOOL_SCOPES: dict[str, str] ={
    "get_order_status": "orders:read",
    "issue_refund": "refunds:write",
}

current_user: ContextVar[dict | None] = ContextVar("current_user", default=None)

def verify_bearer_token(auth_header: str | None) -> dict | None:
    if not auth_header or not auth_header.startswith("Bearer "):   
        return None
    return TOKENS.get(auth_header.removeprefix("Bearer ").strip())

def has_tool_access(tool_name: str, user: dict | None = None) -> bool:
    active = user if user is not None else current_user.get()
    required_scope = TOOL_SCOPES.get(tool_name)
    return bool(active and required_scope in active.get("scopes", []))

class BearerAuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":                                                      
            headers = dict(scope.get("headers", []))                                     
            user = verify_bearer_token(headers.get(b"authorization", b"").decode())      
            if not user:                                                                 
                return await JSONResponse({"error": "Unauthorized"}, 401)(scope, receive, send)
            ctx_token = current_user.set(user)
            start = time.perf_counter()
            try:
                return await self.app(scope, receive, send)
            finally:
                ms = (time.perf_counter() - start) * 1000
                print(f"[PROFILE] user={user['user']} role={user['role']} path={scope['path']} latency={ms:.2f}ms")
                current_user.reset(ctx_token)  
        await self.app(scope, receive, send)





