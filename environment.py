import copy
import sys
sys.path.insert(0, ".")
from models import Email, Action, Observation, Reward, StepResult
from tasks import task1, task2, task3

TASKS = {
    "task1_spam_detection": task1,
    "task2_email_routing": task2,
    "task3_full_triage": task3,
}

class EmailTriageEnv:
    def __init__(self, task_id: str = "task1_spam_detection"):
        if task_id not in TASKS:
            raise ValueError(f"Unknown task: {task_id}. Choose from {list(TASKS.keys())}")
        self.task_id = task_id
        self.task = TASKS[task_id]
        self._actions_taken = {}
        self._emails = []
        self._current_index = 0
        self._done = False
        self._total_reward = 0.0
        self._steps = 0

    def reset(self) -> Observation:
        self._emails = copy.deepcopy(self.task.EMAILS)
        self._actions_taken = {}
        self._current_index = 0
        self._done = False
        self._total_reward = 0.0
        self._steps = 0
        return self._make_observation(last_result="Environment reset. Start triaging emails.")

    def step(self, action: Action) -> StepResult:
        if self._done:
            obs = self._make_observation(last_result="Episode already done. Call reset().")
            return StepResult(observation=obs, reward=0.0, done=True, info={})

        if self._current_index >= len(self._emails):
            self._done = True
            final_score, reason = self.task.grade(self._actions_taken)
            obs = self._make_observation(last_result=f"All emails processed. Final score: {final_score}")
            return StepResult(observation=obs, reward=final_score, done=True,
                              info={"final_score": final_score, "reason": reason})

        current_email = self._emails[self._current_index]
        reward, error = self._process_action(action, current_email)
        self._total_reward += reward
        self._steps += 1
        self._current_index += 1

        if self._current_index >= len(self._emails):
            self._done = True
            final_score, reason = self.task.grade(self._actions_taken)
            obs = self._make_observation(
                last_result=f"Last email processed. Final grade: {final_score}",
                error=error
            )
            return StepResult(observation=obs, reward=final_score, done=True,
                              info={"final_score": final_score, "reason": reason, "steps": self._steps})

        obs = self._make_observation(last_result=f"Action '{action.action_type}' applied. Reward: {reward:.2f}", error=error)
        return StepResult(observation=obs, reward=reward, done=False, info={"steps": self._steps})

    def _process_action(self, action: Action, email: Email):
        valid_actions = ["archive", "reply", "escalate", "spam", "flag"]
        error = None
        reward = 0.0

        if action.action_type not in valid_actions:
            error = f"Invalid action '{action.action_type}'. Valid: {valid_actions}"
            reward = -0.1
        else:
            self._actions_taken[email.id] = {
                "action_type": action.action_type,
                "reply_text": action.reply_text or "",
                "escalate_to": action.escalate_to or "",
            }
            # Partial reward: check if action type is correct
            from tasks import task1, task2, task3
            correct = None
            if hasattr(self.task, "CORRECT_ACTIONS"):
                correct = self.task.CORRECT_ACTIONS.get(email.id)
            if correct:
                if isinstance(correct, tuple):
                    if action.action_type == correct[0]:
                        reward = 0.5
                        if action.escalate_to == correct[1]:
                            reward = 1.0
                elif action.action_type == correct:
                    reward = 1.0
            else:
                reward = 0.2  # partial credit for attempting

        return reward, error

    def _make_observation(self, last_result: str = "", error=None) -> Observation:
        current = None
        if self._current_index < len(self._emails):
            current = self._emails[self._current_index]
        return Observation(
            current_email=current,
            emails_remaining=max(0, len(self._emails) - self._current_index),
            emails_processed=self._current_index,
            current_task_id=self.task_id,
            task_description=self.task.DESCRIPTION,
            inbox=self._emails,
            last_action_result=last_result,
            last_action_error=error,
        )

    def state(self) -> dict:
        return {
            "task_id": self.task_id,
            "current_index": self._current_index,
            "total_emails": len(self._emails),
            "emails_processed": self._current_index,
            "emails_remaining": max(0, len(self._emails) - self._current_index),
            "actions_taken": self._actions_taken,
            "total_reward": self._total_reward,
            "done": self._done,
            "steps": self._steps,
        }