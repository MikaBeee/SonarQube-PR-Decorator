[![Quality gate status](https://sonarcloud.io/api/project_badges/measure?project=mikabeee_sonarqube-pr-decorator&metric=alert_status&token=0ea855f2eeeebcf4389329bd5ddf317c29e372ba)](https://sonarcloud.io/summary/new_code?id=mikabeee_sonarqube-pr-decorator)

# SonarQube PR decorator

The SonarQube PR decorator brings findings from SonarQube or SonarCloud directly into GitHub pull requests as inline review comments. It is useful when you want actionable PR feedback without linking your GitHub organization to SonarQube.

## What the action does

For the pull request you specify, the action fetches its issues from Sonar and posts an inline comment at each finding's location. Comments include:

- The Sonar rule, linked to the finding in the relevant pull request analysis
- Issue type, severity, and estimated effort
- The file and affected lines, linked to that file in the PR head branch (including fork branches)
- Sonar's issue message

The action reconciles its comments when it runs again, rather than adding duplicates:

- An unchanged finding at the same file and lines keeps its existing comment, even when the PR has a newer commit.
- If finding details change at the same location, the existing comment is updated.
- If a finding moves, a comment is added at its new location and the old comment is marked as moved.
- If a finding is no longer returned by Sonar, its old comment is marked as resolved.

## Usage

Run the action after Sonar has analyzed the pull request. The workflow token needs permission to create and update pull-request review comments:

```yaml
permissions:
  contents: read
  pull-requests: write
```

Add the action as a step in your pull-request workflow:

```yaml
- name: Sonar PR decoration
  uses: MikaBeee/SonarQube-PR-Decorator@master
  with:
    sonar-token: ${{ secrets.SONAR_TOKEN }}
    sonar-organization: ${{ secrets.SONAR_ORGANIZATION }}
    sonar-project-key: ${{ secrets.SONAR_PROJECT_KEY }}
    pull-request-number: ${{ github.event.pull_request.number }}
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    # Optional; defaults to https://sonarcloud.io
    sonar-base-url: ${{ vars.SONAR_BASE_URL }}
```

## Inputs

| Input | Required | Description |
| --- | --- | --- |
| `sonar-token` | Yes | SonarQube/SonarCloud token with permission to read the project and its issues. |
| `sonar-organization` | Yes | Sonar organization key. |
| `sonar-project-key` | Yes | Sonar project key. |
| `pull-request-number` | Yes | Number of the pull request to decorate. |
| `GITHUB_TOKEN` | Yes | GitHub token with `pull-requests: write` permission. |
| `sonar-base-url` | No | Sonar server URL; defaults to `https://sonarcloud.io`. |

## Example output

<img width="1122" height="987" alt="image" src="https://github.com/user-attachments/assets/fcfebf22-1945-41de-abb7-0d7193b5dc71" />
