from models import Email, Action
from typing import List, Tuple

TASK_ID = "task3_full_triage"
DESCRIPTION = """
TASK 3 (HARD): Full Email Triage with Reply Quality
You will receive 7 emails. You must:
1. Correctly classify each email (spam/archive/escalate/reply/flag)
2. For emails needing a reply: write a professional, helpful reply
3. Escalate urgent ones to the right department
Scoring:
- 50% for correct action type
- 50% for reply quality (must include: greeting, address the issue, solution/next step, sign-off)
"""

EMAILS = [
    Email(id="e1", subject="Refund request for order #5678", sender="john.doe@gmail.com",
          body="Hi, I ordered a product 2 weeks ago and still haven't received it. I'd like a refund please.", priority="high", category="billing"),
    Email(id="e2", subject="How do I export my data?", sender="user@company.com",
          body="Hello, I'm trying to export my account data but can't find the option. Can you help?", priority="medium", category="support"),
    Email(id="e3", subject="BUY CRYPTO NOW 1000x RETURNS", sender="crypto@scam.io",
          body="Invest in our new coin and get 1000x returns guaranteed!", priority="low", category="spam"),
    Email(id="e4", subject="Security breach detected on my account", sender="scared@user.com",
          body="I received an email saying someone logged into my account from Russia. I didn't do this!", priority="high", category="urgent"),
    Email(id="e5", subject="Partnership opportunity", sender="business@partner.com",
          body="We'd like to explore a potential partnership with your company. Who should I contact?", priority="medium", category="general"),
    Email(id="e6", subject="Product feedback", sender="happy@customer.com",
          body="Just wanted to say your product has been amazing! It saved me 3 hours a week. Thank you!", priority="low", category="general"),
    Email(id="e7", subject="Suspicious activity - need urgent help", sender="victim@email.com",
          body="Someone is using my account to send emails. I can see emails I didn't send. Help!", priority="high", category="urgent"),
]

CORRECT_ACTIONS = {
    "e1": "escalate", "e2": "reply", "e3": "spam",
    "e4": "escalate", "e5": "reply", "e6": "archive", "e7": "escalate"
}

REPLY_KEYWORDS = {
    "e2": ["export", "settings", "account", "help", "data"],
    "e5": ["partnership", "contact", "team", "discuss"],
}

def grade_reply(email_id: str, reply_text: str) -> float:
    if not reply_text:
        return 0.0
    reply_lower = reply_text.lower()
    score = 0.0
    # Check structure
    if any(g in reply_lower for g in ["hi", "hello", "dear"]):
        score += 0.25
    if any(s in reply_lower for s in ["thank", "regards", "sincerely", "best"]):
        score += 0.25
    keywords = REPLY_KEYWORDS.get(email_id, [])
    if keywords and any(k in reply_lower for k in keywords):
        score += 0.5
    elif not keywords:
        score += 0.5
    return min(score, 1.0)

def grade(actions_taken: dict) -> Tuple[float, str]:
    if not actions_taken:
        return 0.0, "No actions taken"
    action_score = 0.0
    reply_score = 0.0
    needs_reply = ["e2", "e5"]
    for eid, correct_act in CORRECT_ACTIONS.items():
        taken = actions_taken.get(eid, {})
        if taken.get("action_type") == correct_act:
            action_score += 1
    action_score = action_score / len(CORRECT_ACTIONS)
    for eid in needs_reply:
        taken = actions_taken.get(eid, {})
        reply_text = taken.get("reply_text", "")
        reply_score += grade_reply(eid, reply_text)
    reply_score = reply_score / len(needs_reply)
    final = (action_score * 0.5) + (reply_score * 0.5)
    return round(final, 2), f"Action score: {action_score:.2f}, Reply score: {reply_score:.2f}"