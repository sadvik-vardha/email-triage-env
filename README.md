---
title: Email Triage Environment
emoji: 📧
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
tags:
  - openenv
---

# 📧 Email Triage Environment

An OpenEnv-compatible environment where AI agents learn to triage emails —
classifying spam, routing to departments, and writing professional replies.

## Why This Task?
Email triage is a universal real-world task. Every company handles hundreds
of emails daily. Training agents to do this accurately saves hours of human work.

## Tasks

| Task | Difficulty | Description | Score |
|------|-----------|-------------|-------|
| task1_spam_detection | Easy | Classify spam vs legitimate | correct/total |
| task2_email_routing | Medium | Route to correct department | correct/total |
| task3_full_triage | Hard | Classify + write quality replies | 50% action + 50% reply |

## Action Space

| Field | Type | Values |
|-------|------|--------|
| action_type | string | archive, reply, escalate, spam, flag |
| reply_text | string (optional) | Reply content for reply actions |
| escalate_to | string (optional) | billing, support, manager |

## Observation Space

| Field | Description |
|-------|-------------|
| current_email | Email with subject, sender, body, priority |
| emails_remaining | How many emails left |
| task_description | Task instructions |
| last_action_result | Feedback from last action |

## API Endpoints

- `POST /reset/{task_id}` — Start/restart a task
- `POST /step/{task_id}` — Submit an action
- `GET /state/{task_id}` — Get current state
- `GET /tasks` — List all tasks

## Setup
```bash
pip install -r requirements.txt
python main.py
# Server runs at http://localhost:7860
```

## Baseline Scores
```
task1_spam_detection : 1.00
task2_email_routing  : 0.83
task3_full_triage    : 0.75
Average              : 0.86
```

## Run Inference
```bash
export OPENAI_API_KEY=your_key
export MODEL_NAME=gpt-4o-mini
export API_BASE_URL=https://api.openai.com/v1
export ENV_URL=http://localhost:7860
python inference.py
```