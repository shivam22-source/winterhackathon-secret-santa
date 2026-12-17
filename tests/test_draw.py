import json
import unittest

from src.draw import draw_circle, handle_dropout
from src.handler import lambda_handler


class SecretSantaTests(unittest.TestCase):
    def assert_single_cycle(self, assignments: dict[str, str], expected: list[str]) -> None:
        self.assertEqual(len(assignments), len(expected))
        visited: set[str] = set()
        current = next(iter(assignments))
        for _ in range(len(assignments)):
            self.assertNotIn(current, visited, "Cycle visited a node twice early")
            visited.add(current)
            current = assignments[current]
        self.assertEqual(current, next(iter(assignments)), "Cycle did not close")
        self.assertEqual(visited, set(expected))

    def test_draw_circle_creates_single_cycle(self) -> None:
        participants = ["Alice", "Bob", "Charlie", "Dana"]
        result = draw_circle(participants)
        self.assertEqual(len(result["cycle"]), 4)
        self.assert_single_cycle(result["assignments"], participants)

    def test_draw_circle_avoids_blocked_pairs(self) -> None:
        participants = ["Alice", "Bob", "Charlie", "Dana"]
        blocked = [("Alice", "Bob"), ("Bob", "Alice"), ("Charlie", "Dana")]
        for _ in range(20):
            result = draw_circle(participants, blocked)
            assignments = result["assignments"]
            self.assert_single_cycle(assignments, participants)
            self.assertNotEqual(assignments["Alice"], "Bob")
            self.assertNotEqual(assignments["Bob"], "Alice")
            self.assertNotEqual(assignments["Charlie"], "Dana")

    def test_draw_circle_raises_when_impossible(self) -> None:
        with self.assertRaisesRegex(ValueError, "Could not find a valid Secret Santa circle"):
            draw_circle(["Alice", "Bob"], [("Alice", "Bob")], max_attempts=20)

    def test_handle_dropout_changes_only_one_assignment(self) -> None:
        initial = {
            "Alice": "Bob",
            "Bob": "Charlie",
            "Charlie": "Dana",
            "Dana": "Alice",
        }
        result = handle_dropout(initial, "Bob")
        self.assertEqual(
            result["updated"],
            {"santa": "Alice", "previousTarget": "Bob", "newTarget": "Charlie"},
        )
        self.assertEqual(
            result["assignments"],
            {"Alice": "Charlie", "Charlie": "Dana", "Dana": "Alice"},
        )
        self.assert_single_cycle(result["assignments"], ["Alice", "Charlie", "Dana"])

    def test_handle_dropout_rejects_blocked_new_pair(self) -> None:
        initial = {"Alice": "Bob", "Bob": "Charlie", "Charlie": "Alice"}
        with self.assertRaisesRegex(ValueError, "pair is blocked"):
            handle_dropout(initial, "Bob", [("Alice", "Charlie")])

    def test_lambda_handler_draw_and_dropout(self) -> None:
        draw_res = lambda_handler(
            {
                "rawPath": "/draw",
                "body": json.dumps({"participants": ["Alice", "Bob", "Charlie"]}),
            }
        )
        self.assertEqual(draw_res["statusCode"], 200)
        draw_body = json.loads(draw_res["body"])
        self.assert_single_cycle(draw_body["assignments"], ["Alice", "Bob", "Charlie"])

        dropout_res = lambda_handler(
            {
                "rawPath": "/dropout",
                "body": json.dumps(
                    {"assignments": draw_body["assignments"], "dropout": "Bob"}
                ),
            }
        )
        self.assertEqual(dropout_res["statusCode"], 200)
        dropout_body = json.loads(dropout_res["body"])
        self.assert_single_cycle(dropout_body["assignments"], ["Alice", "Charlie"])

    def test_lambda_handler_returns_400_on_invalid_input(self) -> None:
        bad_json = lambda_handler({"rawPath": "/draw", "body": "{bad"})
        self.assertEqual(bad_json["statusCode"], 400)

        bad_input = lambda_handler(
            {"rawPath": "/draw", "body": json.dumps({"participants": ["OnlyOne"]})}
        )
        self.assertEqual(bad_input["statusCode"], 400)

    def test_lambda_handler_cors_preflight(self) -> None:
        res = lambda_handler({"requestContext": {"http": {"method": "OPTIONS"}}})
        self.assertEqual(res["statusCode"], 200)
        self.assertEqual(res["headers"]["Access-Control-Allow-Origin"], "*")


if __name__ == "__main__":
    unittest.main()
