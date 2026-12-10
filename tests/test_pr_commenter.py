import json
import unittest
from unittest.mock import patch

from src.github import pr_commenter


class MessageConstructorTests(unittest.TestCase):
    def test_includes_issue_details(self):
        issue = {
            "rule": "example:rule",
            "type": "BUG",
            "location": "src/app.py",
            "message": "Example finding",
            "startline": 4,
            "endline": 6,
        }

        message = pr_commenter.message_constructor(issue)

        self.assertIn("#Rule: example:rule", message)
        self.assertIn("Type: BUG", message)
        self.assertIn("Location: src/app.py", message)
        self.assertIn("Message: Example finding", message)
        self.assertIn("Lines 4-6", message)


class PostCommentTests(unittest.TestCase):
    def test_posts_review_with_inline_comments(self):
        issue = {
            "rule": "example:rule",
            "type": "BUG",
            "location": "src/app.py",
            "message": "Example finding",
            "startline": 4,
            "endline": 6,
        }

        with patch.object(pr_commenter.urllib.request, "urlopen") as urlopen:
            pr_commenter.post_comment(
                [issue],
                "github-token",
                "https://api.github.example/repos/owner/repo/",
                "123",
                "head-sha",
            )

        request = urlopen.call_args[0][0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(
            request.full_url,
            "https://api.github.example/repos/owner/repo/pulls/123/reviews",
        )
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Authorization"), "Bearer github-token")
        self.assertEqual(request.get_header("Accept"), "application/vnd.github+json")
        self.assertEqual(request.get_header("Content-type"), "application/json")
        self.assertEqual(payload["commit_id"], "head-sha")
        self.assertEqual(payload["event"], "COMMENT")
        self.assertEqual(payload["body"], "Sonar analysis results")
        self.assertEqual(
            payload["comments"],
            [
                {
                    "path": "src/app.py",
                    "start_line": 4,
                    "line": 6,
                    "side": "RIGHT",
                    "body": pr_commenter.message_constructor(issue),
                }
            ],
        )

    def test_logs_when_github_request_fails(self):
        with patch.object(
            pr_commenter.urllib.request,
            "urlopen",
            side_effect=OSError("network unavailable"),
        ):
            with patch.object(pr_commenter, "print_red") as print_red:
                pr_commenter.post_comment(
                    [],
                    "github-token",
                    "https://api.github.example/repos/owner/repo",
                    "123",
                    "head-sha",
                )

        print_red.assert_called_once_with(
            "ERR: Failed to post comment, is this token allowed to POST?"
        )


if __name__ == "__main__":
    unittest.main()
