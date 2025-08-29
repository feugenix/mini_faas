import ast
import json
import logging
import os

import docker
import redis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

WRAPPER_SCRIPT = """
import json, importlib.util, sys

spec = importlib.util.spec_from_file_location("function", "function.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

with open("event.json") as f:
    event = json.load(f)

try:
    result = mod.handler(event)
    print("__RESULT_START__")
    print(json.dumps(result))
    print("__RESULT_END__")
except Exception as e:
    print("ERROR:", str(e), file=sys.stderr)
    sys.exit(1)
"""

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.Redis.from_url(REDIS_URL)
docker_client = docker.from_env()


def run_in_sandbox(code: str, payload: dict) -> tuple[str, str, int]:
    logger.info("Writing script to a disk")

    # temp_dir = tempfile.mkdtemp()
    temp_dir = "/tmp/tmpqblbhole/"
    func_path = os.path.join(temp_dir, "function.py")
    wrapper_path = os.path.join(temp_dir, "runner.py")
    event_path = os.path.join(temp_dir, "event.json")

    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    with open(func_path, "w") as f:
        f.write(code)

    with open(wrapper_path, "w") as f:
        f.write(WRAPPER_SCRIPT)

    with open(event_path, "w") as f:
        json.dump(payload, f)

    logger.info("Starting container")
    container = docker_client.containers.run(
        "python:3.13-alpine",
        command=["python", "runner.py"],
        volumes={temp_dir: {"bind": "/app", "mode": "rw"}},
        working_dir="/app",
        detach=True,
    )

    logger.info(f"Started container {container.id} for task")
    exit_code = container.wait(timeout=5)["StatusCode"]
    logs = container.logs().decode()

    result = ""
    if "__RESULT_START__" in logs and "__RESULT_END__" in logs:
        start = logs.index("__RESULT_START__") + len("__RESULT_START__\n")
        end = logs.index("__RESULT_END__")
        result_json = logs[start:end].strip()
        try:
            result = json.loads(result_json)
        except json.JSONDecodeError:
            result = result_json

        # Clean logs (remove markers)
        logs = logs.replace("__RESULT_START__", "").replace("__RESULT_END__", "").strip()

    container.remove()
    logger.info(f"Container {container.id} stopped")

    return logs, result, exit_code


def main():
    logger.info("Worker started...")

    while True:
        task_data = r.brpop("task_queue", timeout=5)
        if task_data:
            _, raw = task_data
            task = ast.literal_eval(raw.decode())
            func_id = task["func_id"]
            code = r.hget("functions", func_id).decode()

            logger.info(f"Running function {func_id}...")

            logs, result, exit_code = run_in_sandbox(code, task["payload"])
            r.lpush(f"logs:{func_id}", logs)
            if result:
                r.hset(f"results:{func_id}", task["task_id"], json.dumps(result))

            logger.info(f"Executed {task['task_id']} with exit code {exit_code}")


if __name__ == "__main__":
    main()
