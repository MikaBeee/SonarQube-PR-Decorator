import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from src import utils


class PreflightTests(unittest.TestCase):
    def test_exits_when_required_configuration_is_missing(self):
        with patch.object(utils, "print_red") as print_red:
            with self.assertRaises(SystemExit) as error:
                utils.preflight(
                    "https://sonar.example",
                    None,
                    "organization",
                    "project",
                    "123",
                    "github-token",
                )

        self.assertEqual(error.exception.code, 1)
        print_red.assert_any_call("ERR: SONAR_TOKEN is not set")
        print_red.assert_any_call("One or more required environment variables are not set. Exiting.")

    def test_reports_default_base_url_when_it_is_blank(self):
        with patch.object(utils, "print_blue") as print_blue:
            utils.preflight(" ", "sonar-token", "organization", "project", "123", "github-token")

        print_blue.assert_called_once_with(
            "INFO: SONAR_BASE_URL not set, using default: https://sonarcloud.io"
        )


class SonarRequestTests(unittest.TestCase):
    def test_validates_project_with_authorized_request(self):
        with patch("src.utils.urllib.request.urlopen") as urlopen:
            utils.validate_authentication_sonar_project(
                "https://sonar.example/",
                "sonar-token",
                "my organization",
                "my project",
            )

        request = urlopen.call_args[0][0]
        self.assertEqual(
            request.full_url,
            "https://sonar.example/api/projects/search?organization=my+organization&projects=my+project",
        )
        self.assertEqual(request.get_header("Authorization"), "Bearer sonar-token")

    def test_validation_reraises_http_errors(self):
        error = urllib.error.HTTPError(
            "https://sonar.example/api/projects/search",
            401,
            "Unauthorized",
            None,
            None,
        )

        with patch("src.utils.urllib.request.urlopen", side_effect=error):
            with patch.object(utils, "print_red") as print_red:
                with self.assertRaises(urllib.error.HTTPError):
                    utils.validate_authentication_sonar_project(
                        "https://sonar.example",
                        "sonar-token",
                        "organization",
                        "project",
                    )

        print_red.assert_called_once_with("Sonar HTTP error: 401 Unauthorized")

    def test_fetches_and_decodes_pull_request_issues(self):
        response_body = {
            "total": 1,
            "issues": [{"rule": "example:rule"}],
        }
        response = io.BytesIO(json.dumps(response_body).encode("utf-8"))

        with patch("src.utils.urllib.request.urlopen", return_value=response) as urlopen:
            result = utils.get_pr_issues(
                "https://sonar.example/",
                "sonar-token",
                "my organization",
                "my project",
                "123",
            )

        request = urlopen.call_args[0][0]
        self.assertEqual(
            request.full_url,
            "https://sonar.example/api/issues/search?organization=my+organization&projects=my+project&pullRequest=123",
        )
        self.assertEqual(request.get_header("Authorization"), "Bearer sonar-token")
        self.assertEqual(result, response_body["issues"])

    def test_fetch_reraises_http_errors(self):
        error = urllib.error.HTTPError(
            "https://sonar.example/api/issues/search",
            500,
            "Server Error",
            None,
            None,
        )

        with patch("src.utils.urllib.request.urlopen", side_effect=error):
            with patch.object(utils, "print_red") as print_red:
                with self.assertRaises(urllib.error.HTTPError):
                    utils.get_pr_issues(
                        "https://sonar.example",
                        "sonar-token",
                        "organization",
                        "project",
                        "123",
                    )

        print_red.assert_called_once_with("Sonar HTTP error: 500 Server Error")


if __name__ == "__main__":
    unittest.main()
