"""
Main entry point for the SonarCloud PR decorator action.
"""

import os
from src import parser, utils
from src.github import pr_commenter as prc

SONAR_TOKEN = os.getenv("SONAR_TOKEN")                                  # required for SonarCloud authentication
SONAR_ORGANIZATION = os.getenv("SONAR_ORGANIZATION")                    # required for SonarCloud organization
SONAR_PROJECT_KEY = os.getenv("SONAR_PROJECT_KEY")                      # required for SonarCloud project
SONAR_BASE_URL = (os.getenv("SONAR_BASE_URL") or "").strip() or "https://sonarcloud.io"  # optional, defaults to https://sonarcloud.io
PULL_REQUEST_NUMBER = os.getenv("PULL_REQUEST_NUMBER")                  # required for PR analysis
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")                                # required for GitHub authentication
REPOSITORY = os.getenv("GITHUB_REPOSITORY")                             # owner/repo
GITHUB_API_URL = os.getenv("GITHUB_API_URL")                            # GitHub API base URL
GIT_HEAD_SHA = os.getenv("GIT_HEAD_SHA")                                # SHA of the pr head starting the fetch
repository_url = f"{GITHUB_API_URL.rstrip('/')}/repos/{REPOSITORY}"

# Perform preflight checks for required environment variables
utils.preflight(SONAR_BASE_URL, SONAR_TOKEN, SONAR_ORGANIZATION, SONAR_PROJECT_KEY, PULL_REQUEST_NUMBER, GITHUB_TOKEN)
print("Preflight done, continuing...")
utils.validate_authentication_sonar_project(SONAR_BASE_URL, SONAR_TOKEN, SONAR_ORGANIZATION, SONAR_PROJECT_KEY)

print("Starting SonarCloud PR decorator...")
print("Fetching PR issues")
issues = utils.get_pr_issues(SONAR_BASE_URL, SONAR_TOKEN, SONAR_ORGANIZATION, SONAR_PROJECT_KEY, PULL_REQUEST_NUMBER)
print(f"Found {len(issues)} issues.")

print("Sending PR decoration")
prc.post_comment(parser.parse_issues(issues),GITHUB_TOKEN,repository_url,PULL_REQUEST_NUMBER,GIT_HEAD_SHA)
print("PR decoration sent, exiting succesfully!")

