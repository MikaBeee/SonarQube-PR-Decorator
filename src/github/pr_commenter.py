import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from src.utils import print_red


ISSUE_MARKER = "<!-- sonar-pr-decorator:issue={key} -->"


def message_constructor(
    issue,
    repository_html_url,
    head_ref,
    sonar_base_url,
    sonar_project_key,
    pull_request_number,
):
    issue_key = issue["key"]
    path = quote(issue["location"], safe="/")
    branch = quote(head_ref, safe="/")
    startline = issue["startline"]
    endline = issue["endline"]
    source_url = (
        f"{repository_html_url}/blob/{branch}/{path}"
        f"#L{startline}-L{endline}"
    )
    sonar_issue_url = (
        f"{sonar_base_url.rstrip('/')}/project/issues"
        f"?id={quote(sonar_project_key, safe='')}"
        f"&pullRequest={quote(str(pull_request_number), safe='')}"
        f"&open={quote(issue_key, safe='')}"
    )

    return "\n".join(
        [
            ISSUE_MARKER.format(key=issue_key),
            f"# Rule: [{issue['rule']}]({sonar_issue_url})",
            f"**Type:** {issue['type']}",
            f"**Severity:** {issue['severity']}",
            f"**Location:** [{issue['location']}]({source_url})",
            f"**Message:** {issue['message']}",
            f"**Lines:** {startline}-{endline}\n\n",
            f"<sub>**Effort:** {issue.get('effort') or 'Not specified'}</sub>"
        ]
    )


def _request(url, token, method="GET", body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        method=method,
    )
    try:
        with urlopen(request) as response:
            response_body = response.read()
        return json.loads(response_body.decode("utf-8")) if response_body else None
    except HTTPError as error:
        print_red(f"ERR: GitHub API request failed ({error.code}): {error.reason}")
        raise
    except (URLError, OSError) as error:
        print_red(f"ERR: GitHub API request failed: {error}")
        raise


def _get_review_comments(repository_url, pull_request_number, token):
    comments = []
    page = 1
    while True:
        url = (
            f"{repository_url.rstrip('/')}/pulls/{pull_request_number}/comments"
            f"?per_page=100&page={page}"
        )
        page_comments = _request(url, token) or []
        comments.extend(page_comments)
        if len(page_comments) < 100:
            return comments
        page += 1


def _issue_key(comment):
    match = re.search(
        r"<!-- sonar-pr-decorator:issue=([^ ]+) -->",
        comment.get("body") or "",
    )
    return match.group(1) if match else None


def _comment_location(comment):
    line = comment.get("line")
    if line is None:
        line = comment.get("original_line")
    start_line = comment.get("start_line")
    if start_line is None:
        start_line = comment.get("original_start_line", line)
    return comment.get("path"), start_line, line


def _issue_location(issue):
    return issue["location"], issue["startline"], issue["endline"]


def _legacy_comment_matches(comment, issue):
    if _comment_location(comment) != _issue_location(issue):
        return False
    body = comment.get("body") or ""
    return (
        f"Rule: {issue['rule']}" in body
        and f"Message: {issue['message']}" in body
    )


def _status_body(comment, status, note):
    body = comment.get("body") or ""
    updated_body, replacements = re.subn(
        r"^# (?:Resolved|Moved|Updated): Rule:",
        f"# {status}: Rule:",
        body,
        count=1,
        flags=re.MULTILINE,
    )
    if not replacements:
        updated_body = re.sub(
            r"^# Rule:",
            f"# {status}: Rule:",
            body,
            count=1,
            flags=re.MULTILINE,
        )
    if note not in updated_body:
        updated_body = f"{updated_body.rstrip()}\n\n{note}"
    return updated_body


def _update_comment(repository_url, comment_id, token, body):
    return _request(
        f"{repository_url.rstrip('/')}/pulls/comments/{comment_id}",
        token,
        method="PATCH",
        body={"body": body},
    )


def _create_review(repository_url, pull_request_number, token, head_sha, comments):
    return _request(
        f"{repository_url.rstrip('/')}/pulls/{pull_request_number}/reviews",
        token,
        method="POST",
        body={
            "commit_id": head_sha,
            "body": "Sonar analysis results",
            "event": "COMMENT",
            "comments": comments,
        },
    )


def post_comment(
    issues,
    token,
    repository_url,
    pull_request_number,
    head_sha,
    repository_html_url,
    head_ref,
    sonar_base_url,
    sonar_project_key,
):
    existing_comments = _get_review_comments(
        repository_url,
        pull_request_number,
        token,
    )
    comments_by_key = {}
    for comment in existing_comments:
        key = _issue_key(comment)
        if key:
            comments_by_key.setdefault(key, []).append(comment)

    matched_comment_ids = set()
    comments_to_create = []

    for issue in issues:
        body = message_constructor(
            issue,
            repository_html_url,
            head_ref,
            sonar_base_url,
            sonar_project_key,
            pull_request_number,
        )
        candidates = comments_by_key.get(issue["key"], [])
        current_comment = next(
            (
                comment
                for comment in candidates
                if comment.get("id") not in matched_comment_ids
                and _comment_location(comment) == _issue_location(issue)
            ),
            None,
        )
        if current_comment is None:
            current_comment = next(
                (
                    comment
                    for comment in existing_comments
                    if not _issue_key(comment)
                    and comment.get("id") not in matched_comment_ids
                    and _legacy_comment_matches(comment, issue)
                ),
                None,
            )

        if current_comment:
            matched_comment_ids.add(current_comment["id"])
            if current_comment.get("body") != body:
                _update_comment(
                    repository_url,
                    current_comment["id"],
                    token,
                    body,
                )
        else:
            comments_to_create.append(
                {
                    "path": issue["location"],
                    "start_line": issue["startline"],
                    "line": issue["endline"],
                    "side": "RIGHT",
                    "body": body,
                }
            )

    if comments_to_create:
        _create_review(
            repository_url,
            pull_request_number,
            token,
            head_sha,
            comments_to_create,
        )

    issue_keys = {issue["key"] for issue in issues}
    issues_by_key = {issue["key"]: issue for issue in issues}
    for comment in existing_comments:
        comment_id = comment.get("id")
        key = _issue_key(comment)
        if not key or comment_id in matched_comment_ids:
            continue
        if key in issue_keys:
            if _comment_location(comment) == _issue_location(issues_by_key[key]):
                body = _status_body(
                    comment,
                    "Resolved",
                    "A duplicate comment was superseded by the current inline comment.",
                )
            else:
                body = _status_body(
                    comment,
                    "Moved",
                    "This finding has moved to a different location. See the new inline comment.",
                )
        else:
            body = _status_body(
                comment,
                "Resolved",
                "This finding is no longer present in the latest Sonar analysis.",
            )
        if body != comment.get("body"):
            _update_comment(repository_url, comment_id, token, body)
