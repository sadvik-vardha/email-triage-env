from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class Email(BaseModel):
    id: str
    subject: str
    sender: str
    body: str
    priority: str  # low, medium, high
    category: str  # spam, support, billing, general, urgent

class Action(BaseModel):
    action_type: str  # archive, reply, escalate, spam, flag
    reply_text: Optional[str] = None
    escalate_to: Optional[str] = None

class Observation(BaseModel):
    current_email: Optional[Email] = None
    emails_remaining: int = 0
    emails_processed: int = 0
    current_task_id: str = ""
    task_description: str = ""
    inbox: List[Email] = []
    last_action_result: str = ""
    last_action_error: Optional[str] = None
    screenshot_uri: Optional[str] = None

class Reward(BaseModel):
    value: float
    reason: str
    partial_credit: float = 0.0

class StepResult(BaseModel):
    observation: Observation
    reward: float
    done: bool
    info: Dict[str, Any] = {}