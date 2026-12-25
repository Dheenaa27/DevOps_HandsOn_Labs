# POC 05 — Jenkins CI Pipeline

## 1. Project Overview

This hands-on DevOps project demonstrates the implementation of a distributed Continuous Integration (CI) pipeline using Jenkins, Docker, GitHub, Python, Flask and pytest.

The project simulates a production-oriented CI environment where the Jenkins controller orchestrates pipeline execution while a dedicated Docker-based SSH agent performs application checkout, dependency installation, automated testing, packaging and artifact generation.

The project also demonstrates infrastructure troubleshooting, SSH authentication, dependency management, agent image versioning, recovery and build validation.

## 2. Project Objectives

- Configure a containerized Jenkins controller.
- Implement a dedicated Docker-based Jenkins SSH agent.
- Establish SSH key-based authentication.
- Integrate Jenkins with GitHub.
- Implement Pipeline as Code using a declarative Jenkinsfile.
- Create an isolated Python virtual environment.
- Automate application dependency installation.
- Execute automated application tests.
- Publish JUnit-compatible test reports.
- Generate and archive application build artifacts.
- Implement artifact fingerprinting for traceability.
- Troubleshoot agent connectivity and dependency failures.
- Maintain infrastructure configuration using Git.

## 3. Architecture

```mermaid
flowchart TD
    A[Developer] -->|Git Push| B[GitHub Repository]
    C[Jenkins Controller] -->|Retrieve Jenkinsfile| B
    D[Manual Build Trigger] --> C

    subgraph Docker Compose Environment
        C -->|SSH Port 22| E[Jenkins SSH Agent v1.1]
        E --> F[Source Code Checkout]
        F --> G[Prepare Python Environment]
        G --> H[Install Dependencies]
        H --> I[Automated Tests]
        I --> J[Package Application]
        J --> K[Archive Artifact]
    end

    B -->|Git Checkout| F
    I --> L[JUnit Test Report]
    K --> M[Artifact Fingerprinting]
    L --> C
    M --> C
```

The Jenkins controller manages pipeline orchestration, build history, test reports and artifact storage.

The dedicated SSH agent executes the CI workload inside an isolated container environment.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Jenkins | Continuous Integration and orchestration |
| Docker | Containerized infrastructure |
| Docker Compose | Multi-container management |
| Git | Version control |
| GitHub | Source code management |
| SSH | Controller-to-agent communication |
| Java 21 | Jenkins controller and agent runtime |
| Python 3.13.5 | Application runtime |
| Flask 3.1.2 | Sample web application |
| pytest 8.4.2 | Automated application testing |
| Python venv | Dependency isolation |
| JUnit XML | Test result reporting |
| TAR and GZIP | Application packaging |

## 5. Repository Structure

```text
poc-05-jenkins-ci/
├── app/
│   ├── main.py
│   └── requirements.txt
├── tests/
│   └── test_app.py
├── jenkins-agent/
│   └── Dockerfile
├── screenshots/
├── .gitignore
├── compose.yaml
├── Jenkinsfile
├── README.md
└── troubleshooting.md
```

Runtime-generated directories:

- `.venv/` — Python virtual environment
- `reports/` — Automated test reports
- `dist/` — Generated application artifacts
- `.secrets/` — Local sensitive configuration, if used

These runtime-generated directories are excluded from version control.

## 6. Infrastructure Configuration

### Jenkins Controller

| Parameter | Configuration |
|---|---|
| Base Image | jenkins/jenkins:lts-jdk21 |
| Container Name | poc05-jenkins |
| Host Port | 8085 |
| Container Port | 8080 |
| Host Binding | 127.0.0.1 |
| Persistent Volume | jenkins-home |
| Restart Policy | unless-stopped |

Jenkins is accessible locally at:

http://localhost:8085

### Jenkins SSH Agent

| Parameter | Configuration |
|---|---|
| Base Image | jenkins/ssh-agent:jdk21 |
| Custom Image | poc05-jenkins-agent:1.1 |
| Container Name | poc05-jenkins-agent |
| Jenkins Node | poc05-ssh-agent |
| Remote Root Directory | /home/jenkins/agent |
| Agent Labels | docker-agent, linux, poc05 |
| Executors | 1 |
| Launch Method | SSH |
| Workspace Volume | jenkins-agent-workspace |

The custom agent image includes:

- Git
- curl
- Python 3
- Python pip
- Python venv

The controller and agent communicate through the Docker Compose network.

## 7. Environment Setup

### Prerequisites

- Docker Engine or Docker Desktop
- Docker Compose
- Git
- SSH key pair
- Jenkins controller configuration
- Internet connectivity for image and dependency downloads

### SSH Authentication Configuration

The agent public key is supplied through the environment variable:

```text
JENKINS_AGENT_SSH_PUBKEY
```

The corresponding private key is configured in Jenkins credentials.

The agent startup script initializes the authorized_keys file and configures the required ownership and permissions.

Sensitive local configuration must not be committed to Git.

### Start the Environment

```bash
docker compose up -d --build
```

Builds the custom agent image and starts the configured containers in detached mode.

```bash
docker compose ps
```

Displays the status of the Docker Compose services.

```bash
docker images
```

Lists locally available container images and their version tags.

### Validate Agent Runtime

```bash
docker exec poc05-jenkins-agent python3 --version
```

Verifies Python availability inside the Jenkins agent.

```bash
docker exec poc05-jenkins-agent git --version
```

Verifies Git availability inside the Jenkins agent.

## 8. Sample Application

The project uses a lightweight Python Flask application to demonstrate automated CI validation.

### Application Endpoints

| Endpoint | Expected HTTP Status | Purpose |
|---|---|---|
| / | 200 | Application response |
| /health | 200 | Application health validation |
| /invalid | 404 | Invalid endpoint validation |

### Home Endpoint Response

```json
{
  "message": "POC 05 - Jenkins CI Pipeline",
  "status": "success"
}
```

### Health Endpoint Response

```json
{
  "status": "healthy"
}
```

## 9. Jenkins Pipeline Configuration

The pipeline is implemented using a declarative Jenkinsfile stored in GitHub.

| Parameter | Configuration |
|---|---|
| Pipeline Name | poc05-ci-pipeline |
| Definition | Pipeline script from SCM |
| SCM | Git |
| Development Branch | feature/poc-05-jenkins-ci |
| Script Path | poc-05-jenkins-ci/Jenkinsfile |
| Execution Agent | poc05 |
| Build Trigger | Manual |

Repository:

https://github.com/Dheenaa27/DevOps_HandsOn_Labs.git

The pipeline uses the following execution controls:

- timestamps() — Adds timestamps to console logs.
- skipDefaultCheckout(true) — Prevents redundant automatic checkout.
- disableConcurrentBuilds() — Prevents overlapping executions of the same pipeline.

## 10. CI Pipeline Stages

### Stage 1 — Checkout

- Cleans the previous workspace.
- Retrieves the source code from GitHub.
- Checks out the configured Git revision.

Jenkins instructions:

```groovy
deleteDir()
checkout scm
```

This ensures the pipeline starts with a clean workspace.

### Stage 2 — Prepare Environment

```bash
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip --version
```

The pipeline validates Python availability, creates an isolated virtual environment and verifies pip.

### Stage 3 — Install Dependencies

```bash
.venv/bin/python -m pip install -r app/requirements.txt
```

Installs the application dependencies inside the virtual environment using the requirements file.

### Stage 4 — Automated Tests

```bash
mkdir -p reports
.venv/bin/python -m pytest tests/ -v \
    --junitxml=reports/pytest.xml
```

Executes the automated tests and generates a JUnit-compatible XML report.

The test report is published to Jenkins using the junit pipeline step.

A failed test causes the test stage to fail and prevents subsequent normal packaging and archiving stages from executing.

### Stage 5 — Package Application

```bash
mkdir -p dist
tar -czf dist/poc05-app.tar.gz \
    app/main.py app/requirements.txt
```

Packages the application source code and dependency requirements into a compressed archive.

### Stage 6 — Archive Artifact

```groovy
archiveArtifacts(
    artifacts: 'poc-05-jenkins-ci/dist/*.tar.gz',
    fingerprint: true
)
```

Archives the generated application package in Jenkins and records its fingerprint for build traceability.

## 11. Pipeline Execution Results

| Validation | Result |
|---|---|
| Agent Connectivity | Successful |
| Git Checkout | Successful |
| Python Environment | Successful |
| Dependency Installation | Successful |
| Automated Tests | 3 Passed |
| Failed Tests | 0 |
| Skipped Tests | 0 |
| JUnit Report | Published |
| Application Packaging | Successful |
| Artifact Archiving | Successful |
| Artifact Fingerprinting | Enabled |
| Final Pipeline Status | SUCCESS |

### Automated Test Results

| Test Case | Result |
|---|---|
| test_home | PASSED |
| test_health | PASSED |
| test_invalid_endpoint | PASSED |

The validated pipeline executed successfully on the dedicated Jenkins SSH agent.

## 12. Artifact Validation

Generated artifact:

```text
poc05-app.tar.gz
```

Archive contents:

```text
app/main.py
app/requirements.txt
```

The artifact was downloaded from Jenkins and inspected locally.

The downloaded file was available as an uncompressed TAR archive on the local macOS system.

```bash
tar -tvf ~/Downloads/poc05-app.tar
```

Displays the archived files and their metadata.

```bash
tar -tf ~/Downloads/poc05-app.tar > /dev/null \
    && echo "Artifact archive validation passed"
```

Validates that the archive can be read successfully.

Validation result:

```text
Artifact archive validation passed
```

## 13. Troubleshooting and Recovery

Several practical infrastructure and pipeline issues were encountered during implementation.

| Issue | Resolution |
|---|---|
| SSH authentication and permission issues | Investigated authorized_keys ownership and permissions |
| Python virtual environment dependency issue | Added python3-venv to the custom agent image |
| Agent image compatibility and recovery | Rebuilt and validated the agent image |
| Agent image version management | Updated custom image from v1.0 to v1.1 |
| SSH connectivity after agent changes | Validated host key trust and agent connectivity |

The corrected infrastructure configuration was committed to Git and pushed to the development branch.

Validated Git revision:

```text
84e1681
```

Commit message:

```text
fix(poc05): add Python venv support and upgrade Jenkins agent to v1.1
```

Detailed troubleshooting and root cause analysis:

[ Troubleshooting Documentation ](troubleshooting.md)

## 14. Security Practices

The following security practices were incorporated into the lab:

- SSH key-based authentication.
- Jenkins credential management.
- SSH host key verification.
- Localhost-only Jenkins port binding.
- Environment-based public key configuration.
- Exclusion of sensitive files from Git.
- Isolation of Python application dependencies.
- Dedicated agent-based pipeline execution.
- Artifact fingerprinting for traceability.

Sensitive and runtime-generated files excluded through .gitignore include:

- .env
- .env.*
- .secrets/
- SSH private keys
- PEM files
- Python virtual environments
- Python cache files
- Generated reports
- Generated artifacts

The .env exclusion was validated using:

```bash
git check-ignore -v .env
```

These controls demonstrate foundational security practices for a local CI environment. They do not constitute comprehensive production security hardening.

## 15. Implementation Evidence

### Jenkins Environment

![Jenkins Dashboard](screenshots/05.jenkins_dashboard.png)

### Custom Agent Configuration

![Agent Dockerfile](screenshots/11.jenkins-agent-dockerfile.png)

### Agent Connectivity

![Agent Connection Log](screenshots/44.agentconnection_log.png)

![Agent Online](screenshots/45.agent_online.png)

### Image Versioning and Runtime Validation

![Image Versioning](screenshots/38.corrrectedimage_versioning.png)

![Agent Runtime Validation](screenshots/39.agentruntime_ven_validation.png)

### Security Validation

![Git Security Validation](screenshots/48.git_security_validation.png)

### Successful CI Pipeline

![Pipeline Success](screenshots/49.pipeline_sucess.png)

### Automated Testing

![Automated Tests](screenshots/52.pipeline_automated_tests.png)

![JUnit Test Report](screenshots/53.test_report.png)

Additional implementation and troubleshooting evidence is available in the screenshots directory.

## 16. Key Learnings

- Understanding Jenkins controller-agent architecture.
- Implementing distributed CI execution.
- Building custom container images for CI workloads.
- Configuring SSH-based agent connectivity.
- Troubleshooting authentication and permission failures.
- Managing infrastructure configuration through Git.
- Implementing declarative Pipeline as Code.
- Managing Python dependencies using virtual environments.
- Automating application testing and quality gates.
- Publishing structured test reports.
- Packaging and archiving application artifacts.
- Understanding artifact traceability through fingerprinting.
- Managing agent image versions and recovery.
- Applying foundational CI security practices.

## 17. Future Enhancements

- GitHub webhook-based automatic build triggers.
- Multibranch pipeline configuration.
- Static code analysis and quality gates.
- Dependency vulnerability scanning.
- Container image security scanning.
- External artifact repository integration.
- Immutable container image references.
- Automated deployment to target environments.
- Continuous Delivery and rollback automation.
- Jenkins monitoring and alerting.

## 18. Conclusion

This project demonstrates an end-to-end Continuous Integration workflow using Jenkins and a dedicated Docker-based SSH agent.

The implementation successfully validates source code checkout, isolated environment preparation, dependency installation, automated testing, application packaging, artifact archiving and build traceability.

The project also provides practical experience in infrastructure troubleshooting, dependency remediation, SSH authentication, image versioning and recovery.

This is a hands-on DevOps learning project designed to simulate production-oriented CI engineering practices.

---

Part of the DevOps Hands-On Labs Series.

Repository:
https://github.com/Dheenaa27/DevOps_HandsOn_Labs

## 19. Final Git Workflow and Repository Validation

The Jenkins CI implementation, technical documentation and troubleshooting
evidence were integrated into the main branch using a feature branch and
pull request workflow.

### 19.1 GitHub Branch Comparison

Validated the feature branch against the main branch and confirmed
that the implementation could be merged without conflicts.

![GitHub Branch Comparison](screenshots/59.github_branch_comparison.png)

### 19.2 Pull Request Creation

Created Pull Request #6 with the implementation summary,
troubleshooting details, validation results and project scope.

![Pull Request Creation](screenshots/60.pullrequest_creation.png)

### 19.3 Pull Request and Git Security Validation

Submitted a pull request review comment and performed a tracked-file
security check. No filenames matching the tested sensitive-file
patterns were identified.

This filename-based check does not replace comprehensive secret scanning.

![Git Security Validation](screenshots/61.pullrequest_review.png)

### 19.4 Pull Request Merge

Successfully merged Pull Request #6 into the main branch,
integrating four commits, 67 changed files and 1,430 additions.

![Pull Request Merge](screenshots/62.pull_request_merge.png)

### 19.5 Local Main Branch Synchronization

Synchronized the local main branch with origin/main using a
fast-forward pull.

Verified identical local and remote-tracking commit IDs,
project file availability and a clean Git working directory.

![Local Main Synchronization](screenshots/63.local_main_sync.png)

### 19.6 Final GitHub Repository Validation

Verified the availability of the Jenkins CI project on the main
branch, including application source code, Jenkins configuration,
automated tests, documentation and screenshot evidence.

![Final GitHub Repository Validation](screenshots/64.final_github_validation.png)

### 19.7 Final Implementation Status

| Validation Area | Result |
| --- | --- |
| Jenkins CI Pipeline | SUCCESS |
| Automated Tests | 3 Passed, 0 Failed |
| JUnit Report | Published |
| Build Artifact | Archived and Fingerprinted |
| Pull Request #6 | Merged |
| Local and Remote-Tracking Main | Synchronized |
| Git Working Directory | Clean at Initial Merge Validation |
| Evidence Milestones | 01-64 |

The project demonstrates a production-oriented Continuous Integration
workflow in a hands-on lab environment. Automated deployment and
Continuous Delivery remain outside the scope of this POC.


