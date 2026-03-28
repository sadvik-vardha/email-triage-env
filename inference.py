"""
inference.py — Baseline inference script for Email Triage Environment
Runs an LLM agent directly against the environment (no HTTP server needed).
"""
import os
import json
import sys
sys.path.insert(0, ".")

from openai import OpenAI
from environment import EmailTriageEnv
from models import Action

# ── Config from environment variables ──────────────────────────────────────
API_BASE_URL   = os.environ.get("API_BASE_URL", "https://api.openai.com/v1")
MODEL_NAME     = os.environ.get("MODEL_NAME", "gpt-4o-mini")
HF_TOKEN       = os.environ.get("HF_TOKEN", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", HF_TOKEN)

MAX_STEPS   = 20
TEMPERATURE = 0.0
FALLBACK_ACTION = '{"action_type": "archive", "reply_text": null, "escalate_to": null}'

# ── Validate API key ────────────────────────────────────────────────────────
if not OPENAI_API_KEY:
    print("ERROR: No API key found. Set OPENAI_API_KEY or HF_TOKEN env variable.")
    sys.exit(1)

client = OpenAI(api_key=OPENAI_API_KEY, base_url=API_BASE_URL)

SYSTEM_PROMPT = """You are an expert email triage assistant.
You will be shown an email and must decide what action to take.

Respond ONLY with a valid JSON object. Example:
{"action_type": "spam", "reply_text": null, "escalate_to": null}

Valid action_type values:
- "spam"      : Email is spam/junk
- "archive"   : Legitimate but no action needed
- "reply"     : Needs a reply (set reply_text to your reply)
- "escalate"  : Needs human attention (set escalate_to: billing/support/manager)
- "flag"      : Suspicious, needs review

Return ONLY the JSON object. No explanation. No markdown."""


def build_prompt(observation) -> str:
    """Build prompt from observation (works with both dict and Observation object)."""
    # Handle both Pydantic model and dict
    if hasattr(observation, "dict"):
        obs = observation.dict()
    else:
        obs = observation

    email = obs.get("current_email")
    if not email:
        return "No email available."

    # email can be dict or Email object
    if hasattr(email, "dict"):
        email = email.dict()

    return f"""Task Instructions:
{obs.get('task_description', '').strip()}

Current Email to Process:
- Subject : {email.get('subject', 'N/A')}
- From    : {email.get('sender', 'N/A')}
- Body    : {email.get('body', 'N/A')}
- Priority: {email.get('priority', 'N/A')}

Progress: {obs.get('emails_processed', 0)} processed, {obs.get('emails_remaining', 0)} remaining
Last result: {obs.get('last_action_result', 'None')}

Respond with a JSON action object only."""


def parse_action(response_text: str) -> dict:
    """Safely parse model response into action dict."""
    try:
        text = response_text.strip()

        # Strip markdown code blocks if present
        if "```" in text:
            parts = text.split("```")
            # parts[1] is the content inside the code block
            if len(parts) >= 2:
                text = parts[1]
                # Remove language tag like 'json'
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()

        parsed = json.loads(text)

        # Validate action_type
        valid_actions = ["archive", "reply", "escalate", "spam", "flag"]
        if parsed.get("action_type") not in valid_actions:
            parsed["action_type"] = "archive"

        return parsed

    except (json.JSONDecodeError, IndexError, AttributeError):
        print(f"  WARNING: Could not parse response, using fallback. Response was: {response_text[:100]}")
        return {"action_type": "archive", "reply_text": None, "escalate_to": None}


def run_task(task_id: str) -> float:
    """Run one full episode for a task. Returns final score."""
    print(f"\n{'='*55}")
    print(f"  TASK: {task_id}")
    print(f"{'='*55}")

    # Create and reset environment directly (no HTTP needed)
    try:
        env = EmailTriageEnv(task_id=task_id)
    except ValueError as e:
        print(f"ERROR creating env: {e}")
        return 0.0

    observation = env.reset()
    final_score = 0.0
    history = []

    for step_num in range(MAX_STEPS):

        # Check if episode is already done
        obs_dict = observation.dict() if hasattr(observation, "dict") else observation
        current_email = obs_dict.get("current_email")

        if not current_email:
            print(f"  Step {step_num+1}: No more emails. Episode complete.")
            break

        # Build prompt and call LLM
        prompt = build_prompt(obs_dict)

        try:
            completion = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": prompt},
                ],
                temperature=TEMPERATURE,
                max_tokens=1000,
                stream=False,
            )
            response_text = completion.choices[0].message.content or FALLBACK_ACTION

        except Exception as exc:
            print(f"  Step {step_num+1}: Model call failed ({exc}). Using fallback.")
            response_text = FALLBACK_ACTION

        # Parse action
        action_dict = parse_action(response_text)

        # Get email id safely
        email_id = "unknown"
        if isinstance(current_email, dict):
            email_id = current_email.get("id", "unknown")
        elif hasattr(current_email, "id"):
            email_id = current_email.id

        print(f"  Step {step_num+1}: [{email_id}] -> action='{action_dict.get('action_type')}'", end="")

        # Create Action model and step environment
        try:
            action = Action(
                action_type=action_dict.get("action_type", "archive"),
                reply_text=action_dict.get("reply_text"),
                escalate_to=action_dict.get("escalate_to"),
            )
        except Exception as e:
            print(f"\n  WARNING: Bad action format ({e}). Using archive.")
            action = Action(action_type="archive")

        result = env.step(action)

        reward = result.reward or 0.0
        done   = result.done
        observation = result.observation

        print(f" | reward={reward:+.2f} | done={done}")
        history.append(f"Step {step_num+1}: {action_dict.get('action_type')} -> {reward:+.2f}")

        if done:
            final_score = result.info.get("final_score", reward)
            reason      = result.info.get("reason", "")
            print(f"\n  ✓ Episode done! Final score: {final_score:.2f} | {reason}")
            break

    else:
        # Max steps reached — get score from grader directly
        print(f"  ⚠ Reached max steps ({MAX_STEPS}). Grading what we have...")
        score, reason = env.task.grade(env._actions_taken)
        final_score = score
        print(f"  Partial score: {final_score:.2f} | {reason}")

    return final_score


def main():
    print("\n" + "="*55)
    print("  Email Triage Environment — Baseline Inference")
    print("="*55)
    print(f"  Model  : {MODEL_NAME}")
    print(f"  API URL: {API_BASE_URL}")
    print("="*55)

    tasks = [
        "task1_spam_detection",
        "task2_email_routing",
        "task3_full_triage",
    ]

    scores = {}
    for task_id in tasks:
        score = run_task(task_id)
        scores[task_id] = score

    print("\n" + "="*55)
    print("  FINAL BASELINE SCORES")
    print("="*55)
    for task_id, score in scores.items():
        bar = "█" * int(score * 20)
        print(f"  {task_id:<30} {score:.2f}  {bar}")
    avg = sum(scores.values()) / len(scores)
    print(f"\n  Average score: {avg:.2f}")
    print("="*55 + "\n")


if __name__ == "__main__":
    main()