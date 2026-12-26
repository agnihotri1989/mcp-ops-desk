        
uv run python -c "import asyncio
from mcp_ops_desk.auth import BearerAuthMiddleware

# 1. Response save karne ke liye ek khali list
sent = []

# 2. Middleware ka object banaya (asli app ki jagah None diya hai)
mw = BearerAuthMiddleware(None)

# 3. Fake send function: jo bhi message aaye, usse 'sent' list mein add kar do
async def fake_send(message):
    sent.append(message)

# 4. Fake scope aur receive ke saath middleware chalaya
fake_scope = {'type': 'http', 'headers': []}
fake_receive = None

asyncio.run(mw(fake_scope, fake_receive, fake_send))

# 5. Pehle message ka status print kiya
print('Status:', sent[0]['status'])"