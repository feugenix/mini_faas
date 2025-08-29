import json
import os
import uuid

import redis
from fastapi import APIRouter, HTTPException

from services.functions import FunctionsService

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

functions_router = APIRouter(tags=["functions"])
r = redis.Redis.from_url(REDIS_URL)


@functions_router.post("/")
def register_function(payload: dict):
    if not payload.get("code"):
        raise HTTPException(status_code=400, detail="Missing 'code' in payload")

    if not FunctionsService().validate_code_has_handler(payload["code"]):
        raise HTTPException(status_code=400, detail="Uploaded code must define a function named 'handler(event)'")

    func_id = str(uuid.uuid4())
    r.hset("functions", func_id, payload["code"])
    return {"id": func_id, "status": "registered"}


@functions_router.post("/invoke/{func_id}")
def invoke(func_id: str, payload: dict):
    task_id = str(uuid.uuid4())
    task_data = {"task_id": task_id, "func_id": func_id, "payload": payload}
    r.lpush("task_queue", str(task_data))
    return {"task_id": task_id, "status": "queued"}


@functions_router.get("/logs/{func_id}")
def get_logs(func_id: str):
    logs = r.lrange(f"logs:{func_id}", 0, -1)
    return {"logs": [log.decode() for log in logs]}


@functions_router.get("/results/{func_id}/{task_id}")
def get_result(func_id: str, task_id: str):
    result = r.hget(f"results:{func_id}", task_id)
    if not result:
        return {"status": "no_result"}

    return {"status": "done", "result": json.loads(result)}
