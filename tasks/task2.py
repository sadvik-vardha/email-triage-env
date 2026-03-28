from models import Email, Action
from typing import List, Tuple

TASK_ID = "task2_email_routing"
DESCRIPTION = """
TASK 2 (MEDIUM): Email Routing & Prioritization
You will receive 6 emails. Route each email correctly:
- Billing issues -> action_type='escalate', escalate_to='billing'
- Technical problems -> action_type='escalate', escalate_to='support'
- Urgent complaints -> action_type='escalate', escalate_to='manager'
- General questions -> action_type='reply'
- Spam -> action_type='spam'
Score = correctly routed emails / total emails
"""

EMAILS = [
    Email(id="e1", subject="I was charged twice!", sender="customer1@email.com",
          body="My credit card was charged twice for my subscription. Please fix this immediately.", priority="high", category="billing"),
    Email(id="e2", subject="App keeps crashing", sender="user2@email.com",
          body="Your mobile app crashes every time I try to login. This is very frustrating.", priority="medium", category="support"),
    Email(id="e3", subject="What are your business hours?", sender="prospect@gmail.com",
          body="Hello, I was wondering what your customer service business hours are?", priority="low", category="general"),
    Email(id="e4", subject="I WANT TO SUE YOUR COMPANY", sender="angry@customer.com",
          body="This is absolutely unacceptable. I have been waiting 3 weeks for my refund. I will take legal action!", priority="high", category="urgent"),
    Email(id="e5", subject="Make money fast!!!", sender="spam@getrich.biz",
          body="Work from home and earn $5000 a day! No experience needed!", priority="low", category="spam"),
    Email(id="e6", subject="Password reset not working", sender="user6@email.com",
          body="I requested a password reset 3 times but never received the email.", priority="medium", category="support"),
]

CORRECT_ACTIONS = {
    "e1": ("escalate", "billing"),
    "e2": ("escalate", "support"),
    "e3": ("reply", None),
    "e4": ("escalate", "manager"),
    "e5": ("spam", None),
    "e6": ("escalate", "support"),
}

def grade(actions_taken: dict) -> Tuple[float, str]:
    if not actions_taken:
        return 0.0, "No actions taken"
    correct = 0
    for eid, (act_type, escalate_to) in CORRECT_ACTIONS.items():
        taken = actions_taken.get(eid, {})
        if taken.get("action_type") == act_type:
            if act_type == "escalate":
                if taken.get("escalate_to") == escalate_to:
                    correct += 1
            else:
                correct += 1
    score = correct / len(CORRECT_ACTIONS)
    return round(score, 2), f"Correct: {correct}/{len(CORRECT_ACTIONS)}"