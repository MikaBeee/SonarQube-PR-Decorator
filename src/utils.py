import urllib.request
import urllib.parse
import urllib.error
import json

def preflight(sonar_base_url, sonar_token, sonar_org, project_key, pull_request_num, github_token):
    # Preflight checks for required environment variables
    if not sonar_base_url or not sonar_base_url.strip():
        sonar_base_url = "https://sonarcloud.io"
        print_blue(f"INFO: SONAR_BASE_URL not set, using default: {sonar_base_url}")
    if not sonar_token:
        print_red("ERR: SONAR_TOKEN is not set")
    if not sonar_org:
        print_red("ERR: SONAR_ORGANIZATION is not set")
    if not project_key:
        print_red("ERR: SONAR_PROJECT_KEY is not set")
    if not pull_request_num:
        print_red("ERR: PULL_REQUEST_BRANCH is not set")
    if not github_token:
        print_red("ERR: GITHUB_TOKEN is not set")

    if not sonar_token or not sonar_org or not project_key or not pull_request_num or not github_token:
        print_red("One or more required environment variables are not set. Exiting.")
        exit(1)

# Functions for printing colored messages to the terminal using ANSI escape codes
def print_blue(message): print(f"\033[94m{message}\033[00m")
def print_green(message): print(f"\033[92m{message}\033[00m")
def print_yellow(message): print(f"\033[93m{message}\033[00m")
def print_red(message): print(f"\033[91m{message}\033[00m")


def validate_authentication_sonar_project(SONAR_BASE_URL, SONAR_TOKEN, SONAR_ORGANIZATION, SONAR_PROJECT_KEY):
    params = urllib.parse.urlencode({
        "organization": SONAR_ORGANIZATION,
        "projects": SONAR_PROJECT_KEY,
    })
    url = f"{SONAR_BASE_URL.rstrip('/')}/api/projects/search?{params}"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {SONAR_TOKEN}")

    try:
        urllib.request.urlopen(req)
        print_green("Sonar project found, Authentication succesful!")
    except urllib.error.HTTPError as e:
        print_red(f"Sonar HTTP error: {e.code} {e.reason}")
        raise
    
def get_pr_issues(SONAR_BASE_URL, SONAR_TOKEN, SONAR_ORGANIZATION, SONAR_PROJECT_KEY, PULL_REQUEST_NUMBER):
    params = urllib.parse.urlencode({
        "organization": SONAR_ORGANIZATION,
        "projects": SONAR_PROJECT_KEY,
        "pullRequest": PULL_REQUEST_NUMBER
    })
    url = f"{SONAR_BASE_URL.rstrip('/')}/api/issues/search?{params}"
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {SONAR_TOKEN}")
    try:
        resp = urllib.request.urlopen(req)
        return json.load(resp)["issues"]
    except urllib.error.HTTPError as e:
        print_red(f"Sonar HTTP error: {e.code} {e.reason}")
        raise
