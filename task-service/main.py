from fastapi import FastAPI

from routers.functions import functions_router

app = FastAPI(title="Mini-FaaS Task Service")
app.include_router(functions_router, prefix="/functions")
