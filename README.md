# SonarQube PR decorator

The SonarQube PR decorator is made for organizations and people who do not want or can't link their orgs to SonarQube, this action decorates PRs with findings added as inline comments.

## Usage

```YAML
- name: Sonar PR decoration
  uses: MikaBeee/SonarQube-PR-Decorator@master
  with:
    sonar-token: ${{ secrets.SONAR_TOKEN }}
    sonar-organization: ${{ secrets.SONAR_ORGANIZATION }}
    sonar-project-key: ${{ secrets.SONAR_PROJECT_KEY }}
    pull-request-number: ${{ github.event.pull_request.number }}
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    # optional base url edit (only if running your own Sonar Instance)
    sonar-base-url: ${{ vars.SONAR_BASE_URL }}

```