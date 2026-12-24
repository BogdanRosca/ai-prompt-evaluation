# ai-prompt-evaluation
Prompt evaluation and prompt engineering techniques put to practice

## The exercise

Build a prompt that triages support tickets for **Nimbus**, a fictional project
management SaaS. Measure a weak first version, then improve it one technique at a time.

```json
{"category": "billing", "priority": "high", "reply": "Hi Dana, ..."}
```

## The output

Build a fully automated prompt evaluation pipeline, that includes test data generation and a detailed report on the results each prompt is yielding. 

### Labelling guide

Categories: `billing`, `technical`, `account`, `feature_request`, `other`

| Priority | When |
|---|---|
| `urgent` | Outage, data loss or security issue |
| `high` | A customer can't do their work, or was charged incorrectly |
| `normal` | A problem with a workaround |
| `low` | A question or an idea |

Two issues in one ticket: label the higher-priority one. An angry tone alone never
raises the priority.

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp client/.env.example client/.env   # then add your API key
```
