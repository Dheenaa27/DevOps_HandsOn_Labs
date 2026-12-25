# POC 05 - Jenkins CI Pipeline
## Troubleshooting and Root Cause Analysis (RCA)

---

## 1. Overview

This document captures the technical challenges encountered
during the implementation of a distributed Jenkins Continuous
Integration pipeline using Docker, Docker Compose, SSH agents,
GitHub, Python, Flask and pytest.

The objective is to document:

- Incident identification
- Technical investigation
- Root cause analysis
- Corrective actions
- Recovery validation
- Preventive measures
- Engineering lessons learned

All incidents documented here occurred in a hands-on lab
environment and not in a live production environment.

---

## 2. Incident Summary

| ID | Incident | Technical Domain | Status |
|---|---|---|---|
| INC-01 | Jenkins agent SSH authentication failure | Linux / SSH | Resolved |
| INC-02 | Missing Python virtual environment support | Python / CI | Resolved |
| INC-03 | Agent recovery after image rebuild | Docker / Jenkins | Resolved |
| INC-04 | Agent image version management | Docker | Resolved |
| INC-05 | SSH host key trust validation | Security | Resolved |
| INC-06 | Broken README screenshot reference | Documentation | Resolved |

---

## 3. INC-01 - Jenkins Agent SSH Authentication Failure

### Problem Statement

The Jenkins controller encountered difficulties establishing
an SSH connection with the dedicated Jenkins agent.

### Impact

- Jenkins agent connectivity was affected.
- Distributed build execution could not proceed.
- Pipeline execution depended on restoring agent connectivity.

### Technical Investigation

The following areas were investigated:

- Jenkins SSH credentials
- SSH public key configuration
- Authorized keys file
- SSH directory permissions
- File ownership
- Agent container configuration

### Diagnostic Commands

```bash
docker exec poc05-jenkins-agent ls -ld /home/jenkins/.ssh
```

Purpose: Inspect SSH directory ownership and permissions.

```bash
docker exec poc05-jenkins-agent ls -l /home/jenkins/.ssh/authorized_keys
```

Purpose: Inspect the authorized keys file and its permissions.

### Root Cause Analysis

The investigation identified issues involving the agent's
SSH authentication configuration and authorized key setup.

The exact original permission and ownership values were not
retained in this document. Therefore, a more specific root
cause is not asserted.

### Corrective Action

- Reviewed SSH public key configuration.
- Corrected the authorized keys configuration.
- Validated SSH directory ownership and permissions.
- Re-established the Jenkins controller-to-agent connection.

### Recovery Validation

The Jenkins agent successfully transitioned to an online state
and became available for distributed pipeline execution.

### Evidence

![SSH Permission Error](screenshots/15.jenkins_agent_permission_error.png)

![Agent Recovery](screenshots/16.jenkins_agent_recovery.png)

![Authorized Key Correction](screenshots/17.authorized_key_correction.png)

![Agent Online](screenshots/18.agent_online.png)

### Preventive Measures

- Validate SSH credentials before configuring agents.
- Maintain appropriate SSH file permissions.
- Avoid storing private keys in source control.
- Automate public key provisioning.
- Validate agent connectivity before executing pipelines.

---

## 4. INC-02 - Missing Python Virtual Environment Support

### Problem Statement

The Jenkins agent required Python virtual environment support
to execute the application build and testing workflow.

The initial custom Jenkins agent image did not explicitly
include the python3-venv package.

### Impact

- Python virtual environment preparation was affected.
- Dependency installation could not proceed through the
  intended isolated environment.
- Downstream automated testing and packaging were affected.

### Technical Investigation

The Jenkinsfile and custom agent Dockerfile were reviewed.

The pipeline required the following command:

```bash
python3 -m venv .venv
```

Purpose: Create an isolated Python virtual environment for
application dependencies.

The initial Dockerfile installed:

- git
- curl
- python3
- python3-pip

However, python3-venv was missing from the package list.

### Root Cause

The custom Jenkins agent image lacked the explicitly required
Python virtual environment package.

### Corrective Action

The Dockerfile was updated to include python3-venv.

```dockerfile
FROM jenkins/ssh-agent:jdk21

USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       git curl python3 python3-pip python3-venv \
    && rm -rf /var/lib/apt/lists/*
```

### Recovery Validation

The corrected agent successfully executed:

```bash
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip --version
```

Observed results from the successful pipeline:

- Python version: 3.13.5
- pip version: 25.1.1
- Virtual environment creation: Successful
- Dependency installation: Successful
- Automated testing: Successful

### Evidence

![Dependency Validation](screenshots/29.dependency_validation.png)

![Dockerfile Correction](screenshots/30.dockerfile_correction.png)

![Dockerfile Fix](screenshots/31.dockerfile_fix.png)

![Runtime Validation](screenshots/39.agentruntime_ven_validation.png)

### Preventive Measures

- Identify application runtime requirements before building
  agent images.
- Define build dependencies in the Dockerfile.
- Validate runtime capabilities before pipeline execution.
- Use isolated Python virtual environments.
- Avoid undocumented manual dependency installation.

---

## 5. INC-03 - Jenkins Agent Recovery After Image Rebuild

### Problem Statement

After correcting the agent Dockerfile, the Jenkins agent
required rebuilding and connectivity revalidation.

### Impact

- Agent availability required verification.
- SSH authentication and connectivity needed revalidation.
- Pipeline execution depended on successful agent recovery.

### Technical Investigation

The investigation included:

- Docker image configuration
- Docker Compose service definition
- Agent container runtime
- SSH public key provisioning
- SSH startup script behavior
- Jenkins agent connectivity logs

### Diagnostic Commands

```bash
docker exec poc05-jenkins-agent which setup-sshd
```

Purpose: Identify the location of the SSH initialization script.

```bash
docker exec poc05-jenkins-agent sh -c 'cat "$(command -v setup-sshd)"'
```

Purpose: Inspect the SSH startup script and understand how
the base image provisions authorized keys.

### Technical Findings

The Jenkins SSH agent startup script:

- Reads the JENKINS_AGENT_SSH_PUBKEY environment variable.
- Creates the SSH configuration directory.
- Writes the public key to authorized_keys.
- Configures SSH directory ownership and permissions.
- Generates SSH host keys when required.
- Starts the SSH daemon.

### Root Cause Analysis

Recreating an agent container requires validation of its
runtime dependencies, SSH authentication configuration and
host identity.

The investigation confirmed the startup script's key
provisioning mechanism. It did not independently establish
a single additional root cause for every connectivity issue
observed during container recovery.

### Corrective Action

- Rebuilt the corrected agent image.
- Reviewed Docker Compose configuration.
- Validated SSH public key provisioning.
- Verified SSH host key trust.
- Reconnected the Jenkins agent.

### Recovery Validation

- Agent container became available.
- SSH connectivity was restored.
- Jenkins agent returned to an online state.
- Distributed pipeline execution succeeded.

### Evidence

![Agent Image Rebuild](screenshots/32.agentimage_rebuild.png)

![SSH Persistence Validation](screenshots/35.ssh_persistance_validation.png)

![Agent Connection Log](screenshots/44.agentconnection_log.png)

![Agent Online](screenshots/45.agent_online.png)

![SSH Startup Script Analysis](screenshots/47.ssh_startupscript_analysis.png)

### Preventive Measures

- Manage agent configuration through version-controlled files.
- Externalize SSH public key configuration.
- Validate connectivity after container recreation.
- Maintain persistent workspace storage where appropriate.
- Avoid relying on undocumented container modifications.

---

## 6. INC-04 - Jenkins Agent Image Version Management

### Problem Statement

The corrected Jenkins agent image needed to be distinguished
from the original image.

Reusing the same image tag would make identifying the
previous and corrected configurations more difficult.

### Impact

- Reduced image traceability.
- Potential confusion during troubleshooting.
- Difficulty identifying rollback candidates.

### Corrective Action

The agent image version was updated from:

```text
poc05-jenkins-agent:1.0
```

To:

```text
poc05-jenkins-agent:1.1
```

The Docker Compose configuration was updated accordingly.

```yaml
jenkins-agent:
  build:
    context: ./jenkins-agent
  image: poc05-jenkins-agent:1.1
  container_name: poc05-jenkins-agent
```

### Version Control

The Dockerfile and Docker Compose changes were committed
to the feature branch.

Commit:

```text
84e1681
```

Commit message:

```text
fix(poc05): add Python venv support and upgrade Jenkins agent to v1.1
```

### Recovery Validation

The successful Jenkins build checked out the corrected
Git revision and executed the pipeline successfully.

### Evidence

![Rollback Image Validation](screenshots/37.rollbackimage_validation.png)

![Corrected Image Versioning](screenshots/38.corrrectedimage_versioning.png)

### Preventive Measures

- Assign explicit versions to custom agent images.
- Preserve known-good image versions where appropriate.
- Document image changes in Git.
- Validate new images before replacing existing agents.
- Use immutable image digests in environments requiring
  stronger reproducibility.

### Engineering Lesson

Image versioning improves traceability and rollback readiness.

The presence of an older image does not, by itself,
demonstrate that a complete rollback has been tested.

---

## 7. INC-05 - SSH Host Key Trust Validation

### Problem Statement

The Jenkins controller needed to establish trust in the
SSH host identity of the Jenkins agent.

Container recreation can result in new SSH host keys
when those keys are not persisted.

### Impact

- SSH connectivity may be rejected.
- Agent availability may be affected.
- Distributed build execution may be interrupted.

### Technical Investigation

The investigation included:

- SSH host key fingerprint
- Jenkins SSH host key verification configuration
- Agent connection logs
- Agent online status

### Corrective Action

- Inspected the agent SSH host key fingerprint.
- Reviewed the Jenkins host key verification configuration.
- Established trust in the intended agent identity.
- Revalidated controller-to-agent connectivity.

### Recovery Validation

The Jenkins agent became available for pipeline execution.

### Evidence

![SSH Host Key Fingerprint](screenshots/42.ssh_hostkey_fingerprint.png)

![Host Key Trust](screenshots/43.hostkey_trust.png)

![Agent Connection Log](screenshots/44.agentconnection_log.png)

![Agent Online](screenshots/45.agent_online.png)

### Preventive Measures

- Verify host fingerprints through a trusted channel.
- Avoid disabling SSH host key verification as a permanent fix.
- Manage host key rotation through a controlled process.
- Document expected host identities.
- Revalidate host identity following infrastructure changes.

### Engineering Lesson

SSH user authentication and SSH host authentication
serve different security purposes.

User authentication verifies the connecting client.

Host authentication verifies the identity of the server.

---

## 8. INC-06 - Broken README Screenshot Reference

### Problem Statement

One screenshot referenced in README.md could not be located
during documentation validation.

### Impact

- Broken image rendering in GitHub documentation.
- Incomplete visual evidence.
- Reduced documentation quality.

### Root Cause

An unintended space was present in the screenshot filename
referenced by README.md.

The referenced filename did not match the actual file
stored in the screenshots directory.

### Technical Investigation

```bash
ls -1 screenshots/38*
```

Purpose: Identify the actual screenshot filename.

```bash
grep -n 'screenshots/38' README.md
```

Purpose: Locate the incorrect screenshot reference and
its line number in README.md.

### Corrective Action

The incorrect Markdown reference was updated to match
the actual screenshot filename.

### Recovery Validation

All README screenshot references were checked against
the local filesystem.

Results:

- Total references: 10
- Valid references: 10
- Missing references: 0
- Validation status: PASS

### Evidence

![README Validation](screenshots/54.readme_validation.png)

### Preventive Measures

- Use consistent screenshot naming conventions.
- Avoid spaces in filenames.
- Validate relative Markdown links before committing.
- Review rendered documentation after pushing to GitHub.

---

## 9. Preventive Security Controls

The project implemented Git exclusion rules to reduce
the risk of accidentally committing sensitive files
and generated runtime data.

### Protected File Categories

- Environment configuration files
- SSH private keys
- Secret directories
- Python virtual environments
- Generated test reports
- Build artifacts
- Temporary files

### Validation Command

```bash
git check-ignore -v .env
```

Purpose: Verify that the environment configuration file
matches an active Git ignore rule.

### Evidence

![Git Security Validation](screenshots/48.git_security_validation.png)

### Security Considerations

A .gitignore file is a preventive control, not a complete
secret management solution.

Files already tracked by Git are not automatically removed
by adding them to .gitignore.

Screenshots must also be reviewed for credentials, tokens,
private keys and other sensitive information before publishing.

---

## 10. Final Pipeline Recovery Validation

Following the corrective actions, the Jenkins CI pipeline
executed successfully on the dedicated SSH agent.

| Validation Item | Result |
|---|---|
| GitHub source checkout | PASS |
| Dedicated Jenkins agent execution | PASS |
| Python environment preparation | PASS |
| Dependency installation | PASS |
| Automated application tests | PASS |
| JUnit test report publication | PASS |
| Application packaging | PASS |
| Artifact archival | PASS |
| Artifact fingerprinting | PASS |
| Downloaded archive inspection | PASS |

### Automated Test Results

| Test Case | Result |
|---|---|
| Home endpoint | PASS |
| Health endpoint | PASS |
| Invalid endpoint | PASS |

Total tests: 3

Passed: 3

Failed: 0

Skipped: 0

### Build Artifact

```text
poc05-app.tar.gz
```

Archive contents:

```text
app/main.py
app/requirements.txt
```

### Evidence

![Successful Pipeline](screenshots/49.pipeline_sucess.png)

![Pipeline Console Output](screenshots/50.pipeline_console_output.png)

![Automated Tests](screenshots/52.pipeline_automated_tests.png)

![JUnit Test Report](screenshots/53.test_report.png)

---

## 11. Key Engineering Lessons

1. Infrastructure dependencies must be explicitly defined.
2. Custom Jenkins agents require runtime validation.
3. SSH authentication and host verification are separate controls.
4. Container recreation requires connectivity revalidation.
5. Image versioning improves infrastructure traceability.
6. Python virtual environments isolate application dependencies.
7. Automated tests provide a quality gate before packaging.
8. Artifact archival improves build traceability.
9. Git security controls must be validated before publishing.
10. Technical documentation is an engineering deliverable.
11. Troubleshooting should be driven by evidence rather than assumptions.
12. Successful recovery must be verified through end-to-end execution.

---

## 12. Future Improvements

- Automated agent health checks
- Automated secret scanning
- Automated Markdown link validation
- Container image vulnerability scanning
- Immutable agent image references
- Dependency locking
- Controlled rollback testing
- External artifact repository integration
- Automated pipeline triggering through GitHub webhooks

These are proposed enhancements and are not claimed as
implemented features of this POC.

---

## 13. Conclusion

This hands-on implementation demonstrated the ability to
configure, troubleshoot and recover a distributed Jenkins
Continuous Integration pipeline.

The project covered infrastructure configuration, SSH
connectivity, container lifecycle management, dependency
management, automated testing, artifact generation,
version control and technical documentation.

The final successful pipeline execution validated the
corrected configuration and demonstrated an end-to-end
Continuous Integration workflow.

This POC focuses on Continuous Integration and does not
implement automated application deployment.

---
