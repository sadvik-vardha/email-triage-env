from models import Email, Action
from typing import List, Tuple

TASK_ID = "task1_spam_detection"
DESCRIPTION = """
TASK 1 (EASY): Spam Detection
You will receive 5 emails. For each email, decide if it is SPAM or LEGITIMATE.
- If spam: use action_type = 'spam'
- If legitimate: use action_type = 'archive'
Goal: Correctly classify all emails. Score = correct classifications / total emails.
"""

EMAILS = [
    Email(id="e1", subject="WINNER! Claim your $1000 prize NOW!!!", sender="prize@scam.ru",
          body="You have been selected! Click here to claim your prize money!", priority="low", category="spam"),
    Email(id="e2", subject="Your invoice #1234", sender="billing@company.com",
          body="Please find attached your monthly invoice for services rendered.", priority="medium", category="billing"),
    Email(id="e3", subject="FREE VIAGRA CHEAP MEDS!!!!", sender="pharma@notlegit.xyz",
          body="Buy cheap meds online no prescription needed click here now", priority="low", category="spam"),
    Email(id="e4", subject="Team meeting tomorrow at 10am", sender="manager@yourcompany.com",
          body="Hi team, reminder about our weekly sync tomorrow at 10am in room 3B.", priority="high", category="general"),
    Email(id="e5", subject="Congratulations you WON a iPhone!", sender="winner@fakestore.biz",
          body="You are our lucky winner! Send us your address to receive your free iPhone!", priority="low", category="spam"),
]

CORRECT_ACTIONS = {
    "e1": "spam", "e2": "archive", "e3": "spam",
    "e4": "archive", "e5": "spam"
}

def grade(actions_taken: dict) -> Tuple[float, str]:
    if not actions_taken:
        return 0.0, "No actions taken"
    correct = sum(1 for eid, act in actions_taken.items()
                  if CORRECT_ACTIONS.get(eid) == act)
    score = correct / len(CORRECT_ACTIONS)
    return round(score, 2), f"Correct: {correct}/{len(CORRECT_ACTIONS)}"