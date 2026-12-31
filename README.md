# License Mapping API 

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0) 


## Overview
A tool to map strings to SPDX licenses names or IDs. 

📄 [API Documentation](https://observatory.openebench.bsc.es/licenses-mapping/docs) 

🐳 [Docker image](https://github.com/inab/licenses-mapping/pkgs/container/licenses-mapping)

## Mapping more than one license

`POST /map` first looks up the complete `q` value, including known synonyms.
Single matches keep the existing response shape. For a flat expression such
as `MIT OR Apache-2.0`, the response contains the matching license objects
in order in `licenses` and the separators in `operators` (here, `["OR"]`).

Use `AND` or `OR` between names. For plain lists, commas, semicolons and
vertical bars are returned as written without assigning them a logical
meaning. If any name is unknown, the endpoint returns `null`.

## Licenses Data
SPDX licenses metadata and synonyms are stored in the files of the `licenses` directory. The database is generated and updated from these files. The update is triggered by commmits being pushed to `main` branch. 

### 🙌🏻 Contribution to licenses synonyms 
To contribute to the licenses synonyms, please edit the files in the `licenses` directory and submit a pull request.

## Webhooks 
The API is configured to listen to the following webhooks:
- `update`: update the database
- `ping`: ping the server

## CI - Database Update 
The database is updated by the following GitLab CI workflow:

```yaml
stages:
  - webhook

update:
  stage: webhook
  variables:
    DEPLOY_CURL_COMMAND: 'curl -H "Content-Type: application/json" --data @data.json https://gitlab.bsc.es/inb/elixir/software-observatory/license-mapping-api/webhooks'
  script:
    - 'eval "$DEPLOY_CURL_COMMAND"'
  rules:
    - changes:
      - licenses/*
      when: on_success
```


## Development
Start the server with:
```python
python3 -m uvicorn main:app --reload
``` 

## Releasing a new version

The version is defined only in `pyproject.toml` (the API reads it from there) and follows [Semantic Versioning](https://semver.org/).

1. Update `version` in `pyproject.toml` (e.g. `0.1.1`) and merge the change into `main`.

2. Tag that commit with the same version, prefixed with `v`, and push the tag:

   ```bash
   git tag v0.1.1
   git push origin v0.1.1
   ```

   Alternatively, publish a GitHub release with a new `v0.1.1` tag.

3. The [CI/CD workflow](.github/workflows/docker-image.yml) checks that the tag matches the version in `pyproject.toml`, then builds and pushes the Docker image as `ghcr.io/inab/licenses-mapping:v0.1.1` and `:latest`. If they don't match, nothing is published.

4. To deploy it, update the `licenses-mapping` image tag in the deployment's `docker-compose.yml` and run `docker compose up -d`.

Changes to the files in `licenses` don't need a release: they reach the database through the webhook described above.
