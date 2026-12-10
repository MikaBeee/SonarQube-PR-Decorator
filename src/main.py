"""
Main entry point for the SonarCloud PR decorator action.
"""

import os
from src import parser, utils
from src.github import pr_commenter as prc

def main():
    sonar_token = os.getenv("SONAR_TOKEN")
    sonar_organization = os.getenv("SONAR_ORGANIZATION")
    sonar_project_key = os.getenv("SONAR_PROJECT_KEY")
    sonar_base_url = (os.getenv("SONAR_BASE_URL") or "").strip() or "https://sonarcloud.io"
    pull_request_number = os.getenv("PULL_REQUEST_NUMBER")
    github_token = os.getenv("GITHUB_TOKEN")
    repository = os.getenv("GITHUB_REPOSITORY")
    github_api_url = os.getenv("GITHUB_API_URL")
    git_head_sha = os.getenv("GIT_HEAD_SHA")
    repository_url = f"{github_api_url.rstrip('/')}/repos/{repository}"

    utils.preflight(
        sonar_base_url,
        sonar_token,
        sonar_organization,
        sonar_project_key,
        pull_request_number,
        github_token,
    )
    print("Preflight done, continuing...")
    utils.validate_authentication_sonar_project(
        sonar_base_url,
        sonar_token,
        sonar_organization,
        sonar_project_key,
    )

    print("Starting SonarCloud PR decorator...")
    print("Fetching PR issues")
    issues = utils.get_pr_issues(
        sonar_base_url,
        sonar_token,
        sonar_organization,
        sonar_project_key,
        pull_request_number,
    )
    print(f"Found {len(issues)} issues.")

    print("Sending PR decoration")
    prc.post_comment(
        parser.parse_issues(issues),
        github_token,
        repository_url,
        pull_request_number,
        git_head_sha,
    )
    print("PR decoration sent, exiting succesfully!")


if __name__ == "__main__":
    main()

