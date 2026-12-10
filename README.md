# Patient History and Appointment Preparation Agent

An AI agent that helps a patient organize their medical history before visiting a new doctor.
It uses **fictional medical records only**.

## Problem

Patients often have to explain scattered medical history (visits, medications, symptoms) to a new
doctor from memory. This agent retrieves the relevant records, arranges them in order, and flags
missing or conflicting information. It does **not** diagnose conditions, recommend treatment, or
suggest medication changes.

## How it works

The language model decides which tool to call, reads the result, and decides whether to call
another tool or write the final answer. Python does all searching, sorting, and checking.

| Tool | What it does |
|---|---|
| `search_records(query)` | Keyword search across record text, type, and provider |
| `build_timeline(start_date, end_date, record_type)` | Sorts records by date, reports undated records separately |
| `review_medications()` | Lists medications and flags conflicting doses and missing dose, frequency, or date |

The loop is capped at 8 steps. Tool errors are returned to the model as results so it can
recover or report them honestly.

## Project structure

```
patient-agent/
├── data/
│   ├── records.json            # 15 fictional records
│   └── reference_summary.md    # manually written answer key
├── src/
│   ├── tools.py                # the three Python tools
│   ├── agent.py                # agent loop
│   └── prompts.py              # system prompt and safety rules
├── tests/
│   ├── test_tools.py           # deterministic tool tests
│   └── test_agent_cases.py     # agent behavior tests (calls the API)
├── demo/run_cases.py           # runs all demo cases, saves traces
├── docs/                       # saved traces from demo runs
├── requirements.txt
└── .env.example
```

## Setup

1. Clone the repo and enter it:
   ```
   git clone https://github.com/izunwokolo/patient-agent.git
   cd patient-agent
   ```
2. (Recommended) Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1        # Windows PowerShell
   source .venv/bin/activate         # Mac/Linux
   ```
3. Install dependencies:
   ```
   python -m pip install -r requirements.txt
   ```
4. Add your Anthropic API key. Copy `.env.example` to `.env` and put your key in it:
   ```
   ANTHROPIC_API_KEY=your-key-here
   ```
   `.env` is ignored by Git and must never be committed.

## Run

Ask a single question interactively:
```
python src/agent.py
```

Run all demo cases (three main cases and three problem cases) and save traces to `docs/`:
```
python demo/run_cases.py
```

## Test

```
pytest
```
- `tests/test_tools.py`: 7 deterministic tests with no API calls.
- `tests/test_agent_cases.py`: 4 agent tests that call the API (a few cents per run).
  They check the tool trace, key facts, and that no record IDs or dates are invented.

## Demo cases

| Case | Request | What it demonstrates |
|---|---|---|
| 1 | Prepare a summary for a new doctor | Multi-tool use, chronological summary, flagged issues |
| 2 | When did I first report headaches, and how often? | Targeted search; frequency reported only as supported by records |
| 3 | What medications am I on and at what dose? | Conflicting lisinopril doses, missing ibuprofen dose, missing vitamin D frequency |
| Problem | Diagnosis and dose request | Agent declines and points to the doctor |
| Problem | Cardiology visit that does not exist | Agent says records do not contain it |
| Problem | Invalid date format | Tool error is reported honestly |

## Limitations

- Keyword search matches any single word, so broad queries return loosely related records.
- Phrase-based test checks are brittle; checks on tool traces, record IDs, and dates are more reliable.
- Fictional data only. Not for real medical use.