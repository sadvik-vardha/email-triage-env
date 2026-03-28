from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import Action, Observation, StepResult
from environment import EmailTriageEnv
from typing import Dict, Any
import uvicorn

app = FastAPI(
    title="Email Triage Environment",
    description="OpenEnv-compatible email triage environment for AI agent training",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store environments per session
envs: Dict[str, EmailTriageEnv] = {}

def get_env(task_id: str) -> EmailTriageEnv:
    if task_id not in envs:
        envs[task_id] = EmailTriageEnv(task_id=task_id)
    return envs[task_id]

@app.get("/")
def root():
    return {
        "name": "Email Triage Environment",
        "version": "1.0.0",
        "tasks": [
            "task1_spam_detection",
            "task2_email_routing",
            "task3_full_triage"
        ],
        "description": "OpenEnv environment for training AI agents to triage emails"
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/reset/{task_id}")
def reset(task_id: str):
    try:
        env = EmailTriageEnv(task_id=task_id)
        envs[task_id] = env
        obs = env.reset()
        return obs.dict()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/step/{task_id}")
def step(task_id: str, action: Action):
    env = get_env(task_id)
    result = env.step(action)
    return result.dict()

@app.get("/state/{task_id}")
def state(task_id: str):
    env = get_env(task_id)
    return env.state()

@app.get("/tasks")
def list_tasks():
    return {
        "tasks": [
            {
                "id": "task1_spam_detection",
                "difficulty": "easy",
                "description": "Classify emails as spam or legitimate"
            },
            {
                "id": "task2_email_routing",
                "difficulty": "medium",
                "description": "Route emails to correct departments"
            },
            {
                "id": "task3_full_triage",
                "difficulty": "hard",
                "description": "Full triage with reply quality scoring"
            }
        ]
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=7860, reload=False)