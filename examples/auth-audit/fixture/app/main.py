from fastapi import Depends, FastAPI

from .routers import admin, auth, loans, members, public, reports, tools, webhooks
from .security import require_staff

app = FastAPI(title="Toolshed")

app.include_router(public.router)
app.include_router(auth.router)
app.include_router(tools.router)
app.include_router(loans.router)
app.include_router(members.router)
app.include_router(admin.router, dependencies=[Depends(require_staff)])
app.include_router(reports.router)
app.include_router(webhooks.router)
