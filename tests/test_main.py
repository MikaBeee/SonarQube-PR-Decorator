import os
import runpy
import unittest
from unittest.mock import patch

from src import main


class MainTests(unittest.TestCase):
    def test_runs_sonar_fetch_parse_and_github_post(self):
        environment = {
            "SONAR_TOKEN": "sonar-token",
            "SONAR_ORGANIZATION": "organization",
            "SONAR_PROJECT_KEY": "project",
            "SONAR_BASE_URL": "https://sonar.example/",
            "PULL_REQUEST_NUMBER": "123",
            "GITHUB_TOKEN": "github-token",
            "GITHUB_REPOSITORY": "owner/repo",
            "GITHUB_API_URL": "https://api.github.example/",
            "GITHUB_SERVER_URL": "https://github.com",
            "GIT_HEAD_SHA": "head-sha",
            "GITHUB_HEAD_REF": "feature/demo",
            "PR_HEAD_REPOSITORY": "contributor/repo",
        }
        issues = [{"rule": "example:rule"}]
        parsed_issues = [{"location": "src/app.py"}]

        with patch.dict(os.environ, environment, clear=True):
            with patch.object(main.utils, "preflight") as preflight:
                with patch.object(main.utils, "validate_authentication_sonar_project") as validate:
                    with patch.object(main.utils, "get_pr_issues", return_value=issues) as get_issues:
                        with patch.object(main.parser, "parse_issues", return_value=parsed_issues) as parse:
                            with patch.object(main.prc, "post_comment") as post_comment:
                                runpy.run_path(main.__file__, run_name="__main__")

        preflight.assert_called_once_with(
            "https://sonar.example/",
            "sonar-token",
            "organization",
            "project",
            "123",
            "github-token",
        )
        validate.assert_called_once_with(
            "https://sonar.example/",
            "sonar-token",
            "organization",
            "project",
        )
        get_issues.assert_called_once_with(
            "https://sonar.example/",
            "sonar-token",
            "organization",
            "project",
            "123",
        )
        parse.assert_called_once_with(issues)
        post_comment.assert_called_once_with(
            parsed_issues,
            "github-token",
            "https://api.github.example/repos/owner/repo",
            "123",
            "head-sha",
            "https://github.com/contributor/repo",
            "feature/demo",
            "https://sonar.example/",
            "project",
        )


if __name__ == "__main__":
    unittest.main()
