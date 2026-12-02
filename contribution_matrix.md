# Individual Contribution Matrix

| Member | BITS ID | Technical responsibility | Source evidence | Challenge resolved |
|---|---|---|---|---|
| Member 1 | 2025aa05382 | Core dialogue flow and natural-language constraint parsing | `app.py`: `parse_request`, `respond`, `run_cli` | Added direct parsing of category, budget, brand and rating constraints |
| Member 2 | 2025aa05409 | Session memory and conversation persistence | `app.py`: `init_database`, `save_preference`, `get_preferences`, `record_turn` | Added SQLite upsert behavior so a turn can retain earlier preferences |
| Member 3 | 2025aa05360 | Synthetic catalogue and matching/ranking | `catalogue.json`; `app.py`: `filter_catalogue`, `format_response` | Implemented filtering across category, brand, budget and rating |
| Member 4 | 2025aa05309 | Test evidence and documentation | `test_app.py`; `README.md`; `report.md`; `transcripts.txt` | Fixed category precedence where "headphones" was incorrectly parsed as "phone" |

Replace placeholders for names and add GitHub commit IDs and individual video timestamps before final submission.
