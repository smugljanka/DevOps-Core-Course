[![Python CI](https://github.com/smugljanka/DevOps-Core-Course/actions/workflows/github-ci.yml/badge.svg)](https://github.com/smugljanka/DevOps-Core-Course/actions/workflows/github-ci.yml)

# Setup Lab1

## Docker build

```shell
export VERSION=0.0.1
docker build --tag devops-info-service:${VERSION}  .

# всегда передвигаю тег latest на последний собранный имедж
docker tag devops-info-service:${VERSION} devops-info-service:latest
```

## Docker run

```shell
docker run -dit \
 --read-only --cap-drop=ALL \
 --env-file=.env \
 -p 127.0.0.1:5000:8080 \
 --rm \
 --name devops-info-service \
 devops-info-service:0.0.1

docker logs devops-info-service -f 
```

## Scan a docker image with Trivy

<details>
<summary>Documentation</summary>

- [How to install](https://trivy.dev/docs/latest/getting-started/installation/)
- [Release Packages](https://github.com/aquasecurity/trivy/releases/tag/v0.77.0)

</details>

```shell
mkdir trivy_src && cd trivy_src

wget https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-64bit.tar.gz
tar xf trivy_0.77.0_Linux-64bit.tar.gz
sudo mv ./trivy /usr/local/bin/
trivy --version # Version: 0.77.0

cd - 
rm -rf trivy_src
```

Сканирование на уязвимости локально

```shell
trivy fs ./app_python

2026-12-10T14:59:07+02:00	INFO	[vuln] Vulnerability scanning is enabled
2026-12-10T14:59:07+02:00	INFO	[secret] Secret scanning is enabled
2026-12-10T14:59:07+02:00	INFO	[secret] If your scanning is slow, please try '--scanners vuln' to disable secret scanning
2026-12-10T14:59:07+02:00	INFO	[secret] Please see https://trivy.dev/docs/v0.77/guide/scanner/secret#recommendation for faster secret detection
2026-12-10T14:59:09+02:00	INFO	Number of language-specific files	num=1
2026-12-10T14:59:09+02:00	INFO	[pip] Detecting vulnerabilities...

Report Summary

┌──────────────────┬──────┬─────────────────┬─────────┐
│      Target      │ Type │ Vulnerabilities │ Secrets │
├──────────────────┼──────┼─────────────────┼─────────┤
│ requirements.txt │ pip  │        0        │    -    │
└──────────────────┴──────┴─────────────────┴─────────┘
Legend:
- '-': Not scanned
- '0': Clean (no security findings detected)
```

Run scanning of the image:

```shell
cd app_python
trivy image --severity HIGH,CRITICAL --exit-code 1 devops-info-service:0.0.1 # Good for CI/CD

# Full informational scan — show every CVE by severity
trivy image devops-info-service:0.0.1 # выводит таблицу с найденными CVEs
# переопределяем образ базы данных CVE
trivy image --db-repository public.ecr.aws/aquasecurity/trivy-db:2 \
 devops-info-service:0.0.1 
```

## Generate PAT and push to registry

`PAT` - personal access token

Workflow:

- read [Github documentation](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)

**NOTE**: For GHCR (recommended): create a `Personal Access Token (classic)` with the `write:packages` scope.

```shell
export GHCR_PAT='ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'
echo "$GHCR_PAT" | docker login ghcr.io -u smugljanka --password-stdin
docker tag devops-info-service:0.0.1 ghcr.io/smugljanka/devops-info-service:0.0.1 
docker push ghcr.io/smugljanka/devops-info-service:0.0.1
```

## Требуемое ворк-флоу

flowchart LR:

- Push[📤 Push] --> Lint[🔍 Lint]
- Lint --> Test[🧪 Unit tests]
- Test --> Scan[🛡️ Vuln scan]
- Scan --> Build[🐳 Build image]
- Build --> Publish[📦 Push to GHCR]
- Publish -.->|Lab 13| Deploy[🚀 Deploy]

<details>
<summary>С помощью чего</summary>

- `🔍 Lint` — ruff / flake8 / pylint. Seconds.
- `🧪 Test` — pytest against Lab 1's endpoints. Tens of seconds.
- `🛡️ Scan` — Trivy or Grype on deps and image. ~1 min.
- `🐳 Build` — Lab 2's multi-stage Dockerfile, BuildKit cached.
- `📦 Publish` — GHCR (free for public, GitHub-native, GITHUB_TOKEN).

</details>

## Resources

### Links

- [Github Actions references](https://docs.github.com/actions)
- [Trivy](https://github.com/aquasecurity/trivy)
- [SemVer](https://semver.org/)
- [Pytest references](https://docs.pytest.org/en/stable/index.html)
- Github Actions 🛠️ Local tooling:
  - [act](https://github.com/nektos/act) (run Actions locally)
  - [actionlint](https://github.com/rhysd/actionlint) (lint workflows)
  - [gh](https://cli.github.com/) (gh run watch)