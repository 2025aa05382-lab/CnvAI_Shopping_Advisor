# P11 - Conversational Shopping Advisor

## Team

| Name | BITS ID | Coordinator | Technical responsibility |
|---|---|---|---|
| Member 1 | 2025aa05382 | Yes | Core dialogue and preference parsing |
| Member 2 | 2025aa05409 | No | SQLite memory and conversation logging |
| Member 3 | 2025aa05360 | No | Catalogue filtering and ranking |
| Member 4 | 2025aa05309 | No | Tests, evidence, report and reproduction |

Names are not provided in the assignment prompt, so they must be replaced before submission.

## Requirements

- Python 3.9 or later
- No third-party Python dependencies

## Run

```powershell
cd "C:\Ganesan\Tasks\Misc\Education\3_Sem\CNV\Assignments\A1"
& "C:\Program Files\BOSCH\python39\python.exe" app.py
```

Example conversation:

```text
You: Find a laptop under 60000
You: I prefer Dell
You: Only options with rating at least 4.5
You: exit
```

## Deterministic smoke test

```powershell
& "C:\Program Files\BOSCH\python39\python.exe" app.py --test
& "C:\Program Files\BOSCH\python39\python.exe" test_app.py
```

## Repository structure

- `app.py` - dialogue logic, parsing, memory, catalogue filtering and CLI
- `catalogue.json` - authorized synthetic catalogue
- `test_app.py` - focused unit and negative tests
- `transcripts.txt` - five executable conversation records
- `contribution_matrix.md` - member evidence matrix
- `report.md` - technical report source

## Reset state

Delete `shopping.db` before a clean demonstration. The application recreates it automatically on startup.
