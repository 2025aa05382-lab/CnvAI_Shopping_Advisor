# P11 - Conversational Shopping Advisor (Executable Package)

This folder is a standalone Streamlit package. Run `run_streamlit.bat` or:

```powershell
py -m pip install -r requirements.txt
py -m streamlit run streamlit_app.py
```

Open http://127.0.0.1:8501. SQLite state is created locally as `shopping.db`.

# P11 - Conversational Shopping Advisor

## Team

| Name | BITS ID | Coordinator | Technical responsibility (confirm with member) |
|---|---|---|---|
| Ganesan V | 2025aa05382 | Yes | Core dialogue and preference parsing |
| Suresha K | 2025aa05409 | No | SQLite memory and conversation logging |
| Paul J Palathingal | 2025aa05360 | No | Catalogue filtering and ranking |
| Lokesh N Rao | 2025aa05309 | No | Tests, evidence, report and reproduction |

Confirm individual responsibilities and challenge statements with all four members before submission.

## Requirements

- Python 3.9 or later
- Streamlit for the web interface (`requirements.txt`)
- Standard-library CLI dependencies require no third-party package

## Run

CLI:

```powershell
cd "C:\Ganesan\Tasks\Misc\Education\3_Sem\CNV\Assignments\A1"
& "C:\Python\Miniforge3\python.exe" app.py
```

Streamlit web app:

```powershell
cd "C:\Ganesan\Tasks\Misc\Education\3_Sem\CNV\Assignments\A1"
& "C:\Python\Miniforge3\python.exe" -m pip install -r requirements.txt
& "C:\Python\Miniforge3\python.exe" -m streamlit run streamlit_app.py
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
& "C:\Python\Miniforge3\python.exe" app.py --test
& "C:\Python\Miniforge3\python.exe" test_app.py
```

Each CLI launch and smoke run uses a new session ID, so saved preferences from a previous process cannot affect a fresh run. During one CLI session, preferences persist between turns in SQLite.

## Repository structure

- `app.py` - dialogue logic, parsing, memory, catalogue filtering and CLI
- `catalogue.json` - authorized synthetic catalogue containing 1,012 products across 19 categories
- `test_app.py` - 23 focused unit and negative tests
- `transcripts.txt` - five executable conversation records
- `contribution_matrix.md` - member evidence matrix
- `report.md` - technical report source
- `architecture.png` and `dialogue-flow.png` - annotated diagrams embedded in the report
- `architecture.svg` and `dialogue-flow.svg` - editable diagram sources
- `render_diagrams.py` - optional PNG renderer (requires Pillow; not needed to run the app)

## Reset state

Delete `shopping.db` to clear stored local session history. It is recreated automatically; fresh CLI and smoke-test sessions are isolated even when the file remains.
