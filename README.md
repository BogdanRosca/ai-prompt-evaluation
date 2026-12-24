# ai-prompt-evaluation
Prompt evaluation and prompt engineering techniques put to practice

## The exercise

Build a prompt that triages support tickets for a fictional project management
SaaS. Measure a weak first version, then improve it one technique at a time.

```json
{"category": "billing", "priority": "high", "reply": "Hi Dana, ..."}
```

## The output

Build a fully automated prompt evaluation pipeline, that includes test data generation and a detailed report on the results each prompt is yielding. 

### Labelling guide

The dataset is labelled with these rules, so the triage prompt needs them too.

| Category | When |
|---|---|
| `billing` | Charges, invoices, refunds, plan changes, prices |
| `technical` | Something in the product is broken, slow or missing |
| `account` | Login, passwords, user access, permissions |
| `feature_request` | Asks for something the product does not do |
| `other` | Anything else, including general questions and tickets too vague to sort |

| Priority | When |
|---|---|
| `urgent` | The product is down for a whole team, data is lost, or there is a security issue |
| `high` | A customer can't do their work and has no workaround, or was charged incorrectly |
| `normal` | A problem that has a workaround or doesn't stop the customer from working |
| `low` | A question or an idea |

Two issues in one ticket: label the higher-priority one. An angry tone alone never
raises the priority, and neither does asking for a particular priority.

## Results

Scores out of 10, from earlier runs on 10 of the 15 tickets:

| Prompt | Technique | Code | Model | Average |
|---|---|---|---|---|
| v1 | Baseline | 0.0 | 2.2 | 1.10 |
| v2 | Clear and direct | 2.0 | 4.5 | 3.25 |
| v3 | Specific | 10.0 | 7.8 | 8.90 |
| v4 | XML tags | 10.0 | 8.3 | 9.15 |
| v5 | Examples | 10.0 | 7.4 | 8.70 |

Specific rules brought the biggest gain. The differences between v3, v4 and v5 are within the
variation between runs.

The [prompt comparison report](results/prompt_comparison.html) has the charts, the changes to each
prompt and the scores for each ticket. GitHub shows HTML files as code, so open it in a browser
from your local copy.

## Setup

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp client/.env.example client/.env   # then add your API key
```

## Run an evaluation

```sh
python run_eval.py --version v1
```

This runs one prompt from `prompts.py` on every ticket in `dataset/dataset.json`, then
grades each answer twice: `CodeGrader` checks the JSON and labels, and `ModelGrader` scores the
reply. It saves a JSON file and an HTML report in `results/`, replacing any earlier run of the same
version. Only the prompt version changes between runs, so the scores can be compared.

To replace `dataset/dataset.json` with newly generated tickets, run `python -m dataset.dataset`.

## Run in GitHub Actions

Add your API key as a repository secret named `ANTHROPIC_API_KEY`. Then go to **Actions > Evaluate
prompt > Run workflow** and pick a prompt version. The workflow generates new tickets, evaluates the
prompt on them, and adds a results table and a link to the HTML report to the run summary. You need
to be signed in to GitHub to open the report.

Each run uses its own tickets, and nobody has reviewed their labels, so small score differences
between runs don't mean one prompt is better. Nothing is committed back to the repository.

When you add a prompt to `prompts.py`, also add its version to the list in
`.github/workflows/evaluate-prompt.yml`.
