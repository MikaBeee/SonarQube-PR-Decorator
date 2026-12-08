# ingest a parsed issue list and post comments on github PR
import urllib.request
import urllib.parse
import urllib.error
import json

from parser import ParsedIssue
from utils import print_red

# Construct message for a single issue on PR
def message_constructor(issue: ParsedIssue):
    message = f"""
#Rule: {issue['rule']}
Type: {issue['type']}
Location: {issue['location']}
Message: {issue['message']}
    
Lines {issue['startline']}-{issue['endline']}
    """
    
    return message

# Post the inline comment to the targeted PR
def post_comment(issues_parsed, GITHUB_TOKEN, repository_url, pr_num, head_sha):
    url = f"{repository_url.rstrip('/')}/pulls/{pr_num}/reviews"

    payload = {
        "commit_id": head_sha,
        "event": "COMMENT",
        "body": "Sonar analysis results",
        "comments": [
            {
                "path": issue["location"],
                "start_line": issue["startline"],
                "line": issue["endline"],
                "side": "RIGHT",
                "body": message_constructor(issue),
            }
            for issue in issues_parsed
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        urllib.request.urlopen(req)
    except:
        print_red("ERR: Failed to post comment, is this token allowed to POST?")
        print(json.dumps(payload))
        pass

