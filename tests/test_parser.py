import json
import unittest
from src.parser import parse_issues

class ParseIssuesTests(unittest.TestCase):
    def test_extracts_file_path_and_issue_details(self):
        issues = json.loads("""[
    {
      "key": "01fc972e-2a3c-433e-bcae-0bd7f88f5123",
      "component": "com.github.kevinsawicki:http-request:com.github.kevinsawicki.http.HttpRequest",
      "project": "com.github.kevinsawicki:http-request",
      "rule": "checkstyle:com.puppycrawl.tools.checkstyle.checks.coding.MagicNumberCheck",
      "issueStatus": "CLOSED",
      "status": "RESOLVED",
      "resolution": "FALSE-POSITIVE",
      "severity": "MINOR",
      "message": "'3' is a magic number.",
      "line": 81,
      "hash": "a227e508d6646b55a086ee11d63b21e9",
      "author": "Developer 1",
      "effort": "2h1min",
      "creationDate": "2013-05-13T17:55:39+0200",
      "updateDate": "2013-05-13T17:55:39+0200",
      "tags": [
        "bug"
      ],
      "internalTags": [
        "advanced",
        "sast"
      ],
      "type": "RELIABILITY",
      "comments": [
        {
          "key": "7d7c56f5-7b5a-41b9-87f8-36fa70caa5ba",
          "login": "john.smith",
          "htmlText": "Must be &quot;final&quot;!",
          "markdown": "Must be \\\"final\\\"!",
          "updatable": false,
          "createdAt": "2013-05-13T18:08:34+0200"
        }
      ],
      "attr": {
        "jira-issue-key": "SONAR-1234"
      },
      "transitions": [
        "unconfirm",
        "resolve",
        "falsepositive"
      ],
      "actions": [
        "comment"
      ],
      "textRange": {
        "startLine": 2,
        "endLine": 2,
        "startOffset": 0,
        "endOffset": 204
      },
      "flows": [
        {
          "locations": [
            {
              "textRange": {
                "startLine": 16,
                "endLine": 16,
                "startOffset": 0,
                "endOffset": 30
              },
              "msg": "Expected position: 5"
            }
          ]
        },
        {
          "locations": [
            {
              "textRange": {
                "startLine": 15,
                "endLine": 15,
                "startOffset": 0,
                "endOffset": 37
              },
              "msg": "Expected position: 6"
            }
          ]
        }
      ],
      "ruleDescriptionContextKey": "spring",
      "cleanCodeAttributeCategory": "INTENTIONAL",
      "cleanCodeAttribute": "CLEAR",
      "impacts": [
        {
          "softwareQuality": "MAINTAINABILITY",
          "severity": "HIGH"
        }
      ],
      "lastChangeAnalysisUuid": "AXoWz3nkfL8J6pLLHx4K",
      "lastChangeSource": "ANALYSIS"
    }
  ]""")
        result = parse_issues(issues)

        self.assertEqual(result[0]["key"], "01fc972e-2a3c-433e-bcae-0bd7f88f5123")
        self.assertEqual(result[0]["rule"], "checkstyle:com.puppycrawl.tools.checkstyle.checks.coding.MagicNumberCheck")
        self.assertEqual(result[0]["message"], "'3' is a magic number.")
        self.assertEqual(result[0]["severity"], "MINOR")
        self.assertEqual(result[0]["location"], "com.github.kevinsawicki.http.HttpRequest")
        self.assertEqual(result[0]["startline"], 2)
        self.assertEqual(result[0]["endline"], 2)
        self.assertEqual(result[0]["type"], "RELIABILITY")
        self.assertEqual(result[0]["impacts"], [
        {
          "softwareQuality": "MAINTAINABILITY",
          "severity": "HIGH"
        }
        ])
        self.assertEqual(result[0]["effort"], "2h1min")
        

if __name__ == "__main__":
    unittest.main()