from typing import List, Optional, TypedDict

class IssueImpact(TypedDict):
    softwareQuality: str
    severity: str

class ParsedIssue(TypedDict):
    key: str
    rule: str
    message: str
    severity: str
    location: str
    startline: int
    endline: int
    type: str
    impacts: List[IssueImpact]
    effort: Optional[str]

# Return dict of issue content we care about
def parse_issues(issues):
    issues_parsed = []

    for issue in issues:
        issue_dict: ParsedIssue = {
            "key": issue["key"],
            "rule": issue["rule"],
            "message": issue["message"],
            "severity": issue["severity"],
            "location": parse_location(issue["component"], issue["project"]),
            "startline": issue["textRange"]["startLine"],
            "endline": issue["textRange"]["endLine"],
            "type": issue["type"],
            "impacts": issue["impacts"],
            "effort": issue["effort"] if "effort" in issue else None
        }
        issues_parsed.append(issue_dict)

    return issues_parsed

# Extract location, the api returns projectkey + path, we only want path
def parse_location(location, projectkey):
    location = location.replace(projectkey + ":", "")
    return location


