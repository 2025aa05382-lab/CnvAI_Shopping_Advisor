# Conversational Shopping Advisor

## Assignment and Team

Course: Conversational AI (S1-26_AIMLCZG521)  
Assessment: Assignment 1, Phase I  
Allotted project: P11 - Conversational Shopping Advisor  
BITS IDs: 2025aa05382, 2025aa05409, 2025aa05360, 2025aa05309

Project allocation: `(5382 + 5409 + 5360 + 5309) mod 50 + 1 = 11`.

## 1. Problem Definition

Application domain: consumer retail and product discovery.  
Target users: shoppers who need a short, constrained product shortlist.  
Problem: catalogue search forms are inefficient when a customer expresses budget, brand, category and quality preferences through several turns.  
Benefit: the advisor combines constraints, retains context and explains why each item qualifies.

In scope: synthetic catalogue search, constraint parsing, SQLite session memory, conversational follow-ups, ranking and negative cases.  
Out of scope: payment, account access, real inventory, order placement, external actions, live product scraping and legal/financial advice.

Success criteria:

- Parse category, brand, budget and rating constraints.
- Preserve prior constraints across multi-turn sessions.
- Return only products satisfying active constraints.
- Return a clear no-match result instead of a false positive.
- Execute at least five representative conversations and pass all focused tests.

## 2. Course and Capability Mapping

Lessons: L1 dialogue goals and interaction; L2 conversational state and context; L3 dialogue management; L4 tool-oriented catalogue operations; L5 memory and user preferences; L6 retrieval-style catalogue lookup; L7 grounding and response structure; L8 evaluation and limitations.

Selected L4 capability: a deterministic catalogue-filter tool called by the dialogue controller.  
Selected L5 capability: SQLite-backed session preference memory that survives turns in the same session.

## 3. Five Conversational Use Cases

| ID | Goal | Input and context | System operation | Response | Success condition | Lessons |
|---|---|---|---|---|---|---|
| S1 | Laptop search | `Find a laptop under 60000`; no prior context | Parse category and budget; filter SQLite-backed catalogue | Ranked laptop list | All results are laptops <= INR 60,000 | L1-L4 |
| S2 | Brand refinement | `I prefer Dell`; laptop/budget from S1 | Merge brand preference with existing memory | Dell laptop list | Dell constraint and prior context remain active | L2, L3, L5 |
| S3 | Quality refinement | `rating at least 4.5`; prior laptop/brand/budget | Merge rating and filter | Matching product | Rating >= 4.5 and all prior constraints hold | L4-L8 |
| S4 | Negative test | Apple laptop below 10000 | Apply contradictory constraints | Explicit no-match response | No false positive is returned | L7-L8 |
| S5 | Context switch | `Find headphones below 5000`; previous session | Update category/budget, preserve only applicable state | Ranked headphones | Every result is headphones <= INR 5,000 | L3-L5 |

## 4. Architecture

The implementation uses a `respond()` controller. It records turns, calls `parse_request()` to extract constraints, merges extracted values into SQLite preference memory, calls `filter_catalogue()`, ranks allowed items and returns a grounded response. Catalogue data is local synthetic JSON. No API key or external action is used.

Core modules: `run_cli`, `respond`, `parse_request`, `save_preference`, `get_preferences`, `filter_catalogue`, `format_response` and `record_turn`.

## 5. Implementation Evidence

Run `python app.py --test` for deterministic smoke cases and `python test_app.py` for unit tests. The SQLite database is recreated locally, and `shopping.db` stores session preferences and conversation turns. `catalogue.json` contains 12 synthetic products across five categories.

## 6. Initial Evaluation

Test coverage includes budget filtering, brand filtering, rating filtering, multi-turn memory, category switching and no-match behavior. Acceptance is successful when the test suite reports six tests passed and representative smoke scenarios return only qualifying items.

Negative test: Apple laptops below INR 10,000 yields no match because no catalogue row combines the constraints.

## 7. Limitations

The parser supports known categories and brands and is therefore intentionally limited. It does not perform semantic paraphrase understanding, live inventory access or LLM reasoning. It does not claim actual purchase availability or market-wide product coverage.

## 8. Phase II Plan Only

Possible enhancement: add a local or hosted embedding retriever over an expanded catalogue and add LLM-based fallback parsing. It is not implemented or tested in Phase I.

## 9. Reproduction and References

Use Python 3.9+, run `python app.py`, or execute the test commands in `README.md`. Repository evidence and phase tag must match the report and video.

Reference: Python sqlite3 and json standard library documentation; course handout lessons L1-L8. No external customer data or credentials were used.
