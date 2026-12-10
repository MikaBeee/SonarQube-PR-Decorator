import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

from src.github import pr_commenter


TOKEN = "github-token"
REPOSITORY_URL = "https://api.github.example/repos/owner/repo/"
PR_NUMBER = "123"
HEAD_SHA = "head-sha"
REPOSITORY_HTML_URL = "https://github.com/contributor/repo"
HEAD_REF = "feature/demo"
SONAR_BASE_URL = "https://sonar.example/"
SONAR_PROJECT_KEY = "project"


def make_issue(**overrides):
    issue = {
        "key": "issue-1",
        "rule": "example:rule",
        "type": "BUG",
        "severity": "MAJOR",
        "location": "src/app.py",
        "message": "Example finding",
        "startline": 4,
        "endline": 6,
        "effort": "10min",
    }
    issue.update(overrides)
    return issue


def make_comment(issue, body=None, **overrides):
    comment = {
        "id": 42,
        "path": issue["location"],
        "start_line": issue["startline"],
        "line": issue["endline"],
        "commit_id": "an-earlier-commit",
        "body": body
        or pr_commenter.message_constructor(
            issue,
            REPOSITORY_HTML_URL,
            HEAD_REF,
            SONAR_BASE_URL,
            SONAR_PROJECT_KEY,
            PR_NUMBER,
        ),
    }
    comment.update(overrides)
    return comment


def make_response(payload):
    response = MagicMock()
    response.read.return_value = json.dumps(payload).encode("utf-8")
    response.__enter__.return_value = response
    response.__exit__.return_value = False
    return response


def post_comment(issues):
    return pr_commenter.post_comment(
        issues,
        TOKEN,
        REPOSITORY_URL,
        PR_NUMBER,
        HEAD_SHA,
        REPOSITORY_HTML_URL,
        HEAD_REF,
        SONAR_BASE_URL,
        SONAR_PROJECT_KEY,
    )


class MessageConstructorTests(unittest.TestCase):
    def test_includes_metadata_and_fork_branch_links(self):
        issue = make_issue()

        message = pr_commenter.message_constructor(
            issue,
            REPOSITORY_HTML_URL,
            HEAD_REF,
            SONAR_BASE_URL,
            SONAR_PROJECT_KEY,
            PR_NUMBER,
        )

        self.assertIn("<!-- sonar-pr-decorator:issue=issue-1 -->", message)
        self.assertIn(
            "[example:rule](https://sonar.example/project/issues"
            "?id=project&pullRequest=123&open=issue-1)",
            message,
        )
        self.assertIn("**Severity:** MAJOR", message)
        self.assertIn(
            "[src/app.py](https://github.com/contributor/repo/blob/feature/demo/src/app.py#L4-L6)",
            message,
        )
        self.assertIn("**Effort:** 10min", message)
        self.assertIn("**Message:** Example finding", message)

    def test_preserves_sonar_issue_key_verbatim(self):
        issue = make_issue(key="AaJgBHefYSUdqw7lsNc-")

        message = pr_commenter.message_constructor(
            issue,
            REPOSITORY_HTML_URL,
            HEAD_REF,
            SONAR_BASE_URL,
            SONAR_PROJECT_KEY,
            "3",
        )

        self.assertIn(
            "open=AaJgBHefYSUdqw7lsNc-",
            message,
        )


class PostCommentTests(unittest.TestCase):
    def test_creates_review_comments_for_new_findings(self):
        issue = make_issue()
        with patch.object(
            pr_commenter,
            "urlopen",
            side_effect=[make_response([]), make_response({})],
        ) as urlopen:
            post_comment([issue])

        get_request = urlopen.call_args_list[0][0][0]
        review_request = urlopen.call_args_list[1][0][0]
        payload = json.loads(review_request.data.decode("utf-8"))
        self.assertEqual(
            get_request.full_url,
            "https://api.github.example/repos/owner/repo/pulls/123/comments?per_page=100&page=1",
        )
        self.assertEqual(get_request.get_method(), "GET")
        self.assertEqual(review_request.get_method(), "POST")
        self.assertEqual(
            review_request.full_url,
            "https://api.github.example/repos/owner/repo/pulls/123/reviews",
        )
        self.assertEqual(payload["commit_id"], HEAD_SHA)
        self.assertEqual(payload["event"], "COMMENT")
        self.assertEqual(
            payload["comments"],
            [
                {
                    "path": "src/app.py",
                    "start_line": 4,
                    "line": 6,
                    "side": "RIGHT",
                    "body": pr_commenter.message_constructor(
                        issue,
                        REPOSITORY_HTML_URL,
                        HEAD_REF,
                        SONAR_BASE_URL,
                        SONAR_PROJECT_KEY,
                        PR_NUMBER,
                    ),
                }
            ],
        )

    def test_unchanged_finding_is_not_updated_for_a_new_commit(self):
        issue = make_issue()
        old_comment = make_comment(issue, commit_id="old-commit")
        with patch.object(
            pr_commenter,
            "urlopen",
            return_value=make_response([old_comment]),
        ) as urlopen:
            post_comment([issue])

        self.assertEqual(urlopen.call_count, 1)

    def test_updates_existing_comment_when_its_content_changes(self):
        issue = make_issue()
        old_comment = make_comment(
            issue,
            body="<!-- sonar-pr-decorator:issue=issue-1 -->\nold body",
        )
        with patch.object(
            pr_commenter,
            "urlopen",
            side_effect=[make_response([old_comment]), make_response({})],
        ) as urlopen:
            post_comment([issue])

        update_request = urlopen.call_args_list[1][0][0]
        payload = json.loads(update_request.data.decode("utf-8"))
        self.assertEqual(update_request.get_method(), "PATCH")
        self.assertEqual(
            update_request.full_url,
            "https://api.github.example/repos/owner/repo/pulls/comments/42",
        )
        self.assertIn("<!-- sonar-pr-decorator:issue=issue-1 -->", payload["body"])

    def test_migrates_matching_legacy_comment(self):
        issue = make_issue()
        legacy_comment = make_comment(
            issue,
            body=(
                "#Rule: example:rule\n"
                "Type: BUG\n"
                "Location: src/app.py\n"
                "Message: Example finding\n"
                "Lines 4-6"
            ),
        )
        with patch.object(
            pr_commenter,
            "urlopen",
            side_effect=[make_response([legacy_comment]), make_response({})],
        ) as urlopen:
            post_comment([issue])

        update_request = urlopen.call_args_list[1][0][0]
        payload = json.loads(update_request.data.decode("utf-8"))
        self.assertEqual(update_request.get_method(), "PATCH")
        self.assertIn("<!-- sonar-pr-decorator:issue=issue-1 -->", payload["body"])

    def test_posts_new_location_and_marks_previous_comment_moved(self):
        issue = make_issue(location="src/renamed.py", startline=8, endline=9)
        previous_issue = make_issue()
        previous_comment = make_comment(previous_issue)
        with patch.object(
            pr_commenter,
            "urlopen",
            side_effect=[
                make_response([previous_comment]),
                make_response({}),
                make_response({}),
            ],
        ) as urlopen:
            post_comment([issue])

        review_request = urlopen.call_args_list[1][0][0]
        moved_request = urlopen.call_args_list[2][0][0]
        new_comment = json.loads(review_request.data.decode("utf-8"))["comments"][0]
        moved_body = json.loads(moved_request.data.decode("utf-8"))["body"]
        self.assertEqual(new_comment["path"], "src/renamed.py")
        self.assertIn("# Moved: Rule:", moved_body)
        self.assertIn("moved to a different location", moved_body)

    def test_marks_absent_findings_resolved(self):
        previous_issue = make_issue()
        previous_comment = make_comment(previous_issue)
        with patch.object(
            pr_commenter,
            "urlopen",
            side_effect=[make_response([previous_comment]), make_response({})],
        ) as urlopen:
            post_comment([])

        update_request = urlopen.call_args_list[1][0][0]
        body = json.loads(update_request.data.decode("utf-8"))["body"]
        self.assertIn("# Resolved: Rule:", body)
        self.assertIn("no longer present", body)

    def test_paginates_existing_review_comments(self):
        comments = [{"id": number} for number in range(100)]
        with patch.object(
            pr_commenter,
            "urlopen",
            side_effect=[make_response(comments), make_response([])],
        ) as urlopen:
            post_comment([])

        self.assertEqual(urlopen.call_count, 2)
        self.assertIn("page=2", urlopen.call_args_list[1][0][0].full_url)

    def test_surfaces_github_api_errors(self):
        error = HTTPError(
            "https://api.github.example",
            403,
            "Forbidden",
            None,
            None,
        )
        with patch.object(pr_commenter, "urlopen", side_effect=error):
            with patch.object(pr_commenter, "print_red") as print_red:
                with self.assertRaises(HTTPError):
                    post_comment([])

        print_red.assert_called_once_with(
            "ERR: GitHub API request failed (403): Forbidden"
        )


if __name__ == "__main__":
    unittest.main()
