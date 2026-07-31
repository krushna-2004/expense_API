# AI Notes

This project was built with Claude (Anthropic) as a pair-programmer inside
an agentic coding session, based on the assignment spec (add / view /
filter / total / delete expenses, REST API, in-memory or JSON storage).

## 1. What was AI-generated vs. human-written

Everything in `src/` and `tests/` was initially drafted by Claude in one
pass, based on the requirements above. There was no separately
hand-written portion in this submission — the "human" role in this
workflow was direction, review, and verification rather than writing code
from scratch. In a real team setting, this is the part I'd expect an
engineer to own even when using AI heavily:

- Choosing the stack (FastAPI over Flask/Express) and the storage
  approach (in-memory dict + JSON-file mirror, rather than a database or
  file-only storage) based on the assignment's constraints.
- Defining the exact endpoint contract (what `GET /expenses/total` returns
  with/without a `category` param, what status codes mean what, that
  category filtering should be case-insensitive) before generating code,
  so the AI wasn't guessing at API shape.
- Deciding on the required repo layout (`src/`, `tests/`, README,
  AI_NOTES) to match the assignment's grading structure.
- Reviewing, running, and fixing the generated code (see section 2) —
  nothing was accepted un-run.

## 2. What was validated, tested, or changed, and why

I didn't just accept the first generated output — I ran it end-to-end
before considering it done:

- **Ran the full pytest suite** (`pytest tests/ -v`) — all 17 tests pass.
  I intentionally included negative-path tests (negative amount, zero
  amount, blank title, missing field, malformed date, deleting a
  non-existent id) rather than only happy-path tests, since those are the
  cases most likely to reveal shallow validation logic.
- **Manually smoke-tested the running server with `curl`**, not just the
  test client: started `uvicorn`, POSTed two expenses, listed them,
  filtered by category, checked both total endpoints, deleted one, and
  confirmed `data.json` on disk matched what was expected after the
  delete. This caught a scenario the automated tests alone wouldn't:
  confirming the persisted JSON file is actually written and stays
  consistent with in-memory state across a real process, not just inside
  a test fixture.
- **Verified install/run commands work from a clean checkout** — copied
  the repo to a separate directory and reinstalled dependencies from
  `requirements.txt` before finalizing the README, specifically so the
  documented commands wouldn't silently rely on packages already present
  in my working environment.
- **Checked category filtering is case-insensitive** on purpose (e.g.
  `Food` vs `food`), since that's an easy edge case to get wrong and the
  assignment didn't specify it either way — I made and documented that
  choice rather than leaving it ambiguous.
- **Checked amount validation** — the first draft only rejected negative
  amounts; I asked for `gt=0` instead of `ge=0` so a `0.00` expense
  (unlikely to be a real expense) is also rejected, and added a test for
  it.

## 3. AI suggestions I decided not to use, and why

- **A database (SQLite) instead of JSON-file storage.** The generated
  first draft offered SQLite as an option. I kept plain in-memory +
  JSON-file storage instead, since the assignment explicitly says no
  database is required and a hand-rolled JSON persistence layer is easier
  for a reviewer to read end-to-end in a few minutes.
- **Soft-delete (marking expenses as deleted instead of removing them).**
  Suggested as a "more production-like" pattern, but it adds complexity
  (filtering deleted records everywhere, an undelete endpoint) the
  assignment doesn't ask for. A personal expense tracker doesn't need an
  audit trail, so I kept `DELETE` as a real removal.
- **Auto-detecting/parsing loose date formats (e.g. "Jan 15 2026",
  "15/01/2026").** This was suggested to be more forgiving of client
  input, but I rejected it in favor of strict ISO `YYYY-MM-DD` validation
  via Pydantic's `date` type — being strict and explicit about the one
  accepted date format avoids silent misinterpretation (e.g. is `01/02/2026`
  Jan 2nd or Feb 1st?), which matters more for a finance-adjacent tool
  than convenience.
- **Returning `204 No Content` for delete.** I kept `200` with a small
  JSON body (`{"deleted": true, "id": ...}`) instead, since it makes the
  API easier to exercise manually with `curl`/Swagger UI and to assert
  against in tests, at the cost of being slightly less strictly RESTful.
