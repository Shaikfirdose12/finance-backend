from fastapi import FastAPI
from app.routers import auth, users, transactions, dashboard
from app.db.init_db import init_db
from app.middleware.rbac import RBACLoggingMiddleware

app = FastAPI(
    title="Finance Dashboard API",
    description="Role-based finance data backend",
    version="1.0.0"
)

app.add_middleware(RBACLoggingMiddleware)

# Wire up all the route groups
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(transactions.router, prefix="/transactions", tags=["Transactions"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/")
def root():
    return {"message": "Finance API is running"}