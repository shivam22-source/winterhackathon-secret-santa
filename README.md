# Secret Santa Draw (WeMakeDevs AWS Winter Hackathon)

## Who This App Is For
This app is built for friends, families, student clubs, and workplace or hackathon teams organizing a Secret Santa gift exchange who want fair, conflict-free pairings without manual coordination.

## What It Does
- **Circular Gift Exchange:** Shuffles all participants into a single closed loop where every person gives a gift to the next person in the circle.
- **Blocked Pair Protection:** Supports blocked-pair rules (e.g., partners, roommates, or repeat matches) and automatically reshuffles if a blocked pair appears.
- **Minimal-Impact Dropout Handling:** If a participant drops out after the draw, their assigned Santa takes over the dropout's recipient—updating only one person's assignment—while verifying that the new pairing is not blocked.
- **Serverless Ready:** Built in Python with zero external dependencies, ready for AWS Lambda or local execution via AWS SAM CLI.

## Project Structure
- `src/draw.py` — Core `draw_circle` and `handle_dropout` logic.
- `src/handler.py` — Thin AWS Lambda handler for `POST /draw` and `POST /dropout`.
- `template.yaml` — AWS SAM template (`python3.12`).
- `tests/test_draw.py` — Unit tests using Python's built-in `unittest`.

## Run Tests Locally
```bash
python -m unittest discover -s tests -v
```

## Run Locally with AWS SAM CLI (requires Docker)
```bash
sam build
sam local start-api
```

### Example Requests
**Draw (`POST /draw`):**
```json
{
  "participants": ["Alice", "Bob", "Charlie", "Dana"],
  "blockedPairs": [["Alice", "Bob"]]
}
```

**Dropout (`POST /dropout`):**
```json
{
  "assignments": {
    "Alice": "Charlie",
    "Charlie": "Bob",
    "Bob": "Dana",
    "Dana": "Alice"
  },
  "dropout": "Bob",
  "blockedPairs": [["Charlie", "Dana"]]
}
```
