<<<<<<< HEAD
# App Generation Pipeline

This project implements a deterministic multi-stage app generation pipeline with strict schema enforcement, validation/repair, runtime simulation, and evaluation metrics.

## Architecture

- `app/intents.py`: Extracts structured intent from open-ended prompts.
- `app/design.py`: Converts intent into system architecture (entities, flows, roles).
- `app/generator.py`: Generates UI config, API config, DB schema, and auth rules.
- `app/validator.py`: Validates and repairs inconsistencies across layers.
- `app/runtime.py`: Simulates execution and verifies the output is usable.
- `app/eval.py`: Runs dataset evaluation and reports metrics.
- `app/main.py`: FastAPI interface for live prompt input and JSON output.

## Run locally

1. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

2. Start the interface:

```powershell
uvicorn app.main:app --reload --port 8000
```

3. Open `http://127.0.0.1:8000` in your browser.

## CLI usage

```powershell
python -m app.eval
```

## Design goals

- Multi-stage pipeline: intent extraction → design → schema generation → refinement.
- Strict schema enforcement using Pydantic models.
- Validation and repair engine to fix missing keys, mismatches, and inconsistencies.
- Deterministic behavior using rule-based generation and stable ordering.
- Execution awareness by simulating runtime readiness.
- Evaluation framework with prompt dataset and edge cases.
=======
# unstop-task-1
>>>>>>> 99218e5053137a2ab65180ca661b16b75c02efa0
