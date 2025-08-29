import os

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

TASK_SERVICE_URL = os.getenv("TASK_SERVICE_URL", "http://localhost:8001")

app = FastAPI(title="Mini-FaaS API Gateway")

origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/functions/")
async def upload_function(payload: dict):
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{TASK_SERVICE_URL}/functions/", json=payload)
    return resp.json()


@app.post("/invoke/{func_id}")
async def invoke_function(func_id: str, payload: dict):
    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{TASK_SERVICE_URL}/functions/invoke/{func_id}", json=payload)
    return resp.json()


@app.get("/logs/{func_id}")
async def get_logs(func_id: str):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{TASK_SERVICE_URL}/functions/logs/{func_id}")
    return resp.json()


@app.get("/results/{func_id}/{task_id}")
async def get_results(func_id: str, task_id: str):
    async with httpx.AsyncClient() as client:
        resp = await client.get(f"{TASK_SERVICE_URL}/functions/results/{func_id}/{task_id}")
    return resp.json()
