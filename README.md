# Secret Santa Draw (WeMakeDevs AWS Winter Hackathon)

## Who This App Is For
This app is built for friends, families, student clubs, and workplace or hackathon teams organizing a Secret Santa gift exchange who want fair, conflict-free pairings without manual coordination.

## What It Does
- **Circular Gift Exchange:** Shuffles all participants into a single closed loop where every person gives a gift to the next person in the circle.
- **Blocked Pair Protection:** Supports blocked-pair rules (e.g., partners, roommates, or repeat matches) and automatically reshuffles if a blocked pair appears.
- **Minimal-Impact Dropout Handling:** If a participant drops out after the draw, their assigned Santa takes over the dropout's recipient—updating only one person's assignment—while verifying that the new pairing is not blocked.
- **Serverless Ready:** Designed to run as an AWS Lambda function (or locally via AWS SAM CLI with Docker).
