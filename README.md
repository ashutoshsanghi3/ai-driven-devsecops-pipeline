# AI-Driven Policy-as-Code & Infrastructure Governance Gate

An intelligent Shift-Left security pipeline built on modern cloud-native principles. This project replaces a legacy Jenkins workflow with a modern **GitHub Actions CI/CD pipeline** featuring an automated, AI-powered security gate driven by the **Gemini API**.

---

## Project Objective
The pipeline secures container deployments on AWS EC2 by checking code modifications and configurations *before* any builds occur. A custom Python script (`review.py`) sends changes to Gemini to semantically check for vulnerabilities. If a breach is found, the pipeline exits with error status `1`, blocking the build/deploy workflow.

---

## Directory Structure
```
.
├── .github/
│   └── workflows/
│       └── deploy.yml          # Combined GitHub Actions pipeline
├── src/                        # Spring Boot 2.x Java Application source
├── Dockerfile                  # Container blueprint (Intentionally insecure)
├── review.py                   # Python automation script calling the Gemini API
├── pom.xml                     # Maven project configuration
├── PROJECT_SUMMARY.md          # Technical overview & interview preparation guide
└── README.md                   # Project documentation (This file)
```

---

## CI/CD Pipeline Workflow (Step-by-Step)

The GitHub Actions workflow (`.github/workflows/deploy.yml`) is split into three sequential, dependent jobs:

```mermaid
graph TD
    A[Code Push / PR] --> B[Job 1: AI Security Gate]
    B -->|Scan Dockerfile & git diff| C{Breaches Found?}
    C -->|Yes: CRITICAL_SECURITY_BREACH| D[Fail Pipeline & Block Deploy]
    C -->|No: SAFE| E[Job 2: Maven Build & Docker Push]
    E -->|Build Jar & Docker Image| F[Push to Docker Hub]
    F --> G[Job 3: SSH Deploy to EC2]
    G -->|Pull Container & Restart| H[Live App Updated]
```

1. **AI Security Gate (`security-gate`):** Runs on push/PR events. It checks out repository files with a fetch depth of 2 (to enable `git diff` checking against the previous commit), and runs `review.py` which audits the code changes using the Gemini `gemini-3.5-flash` model.
2. **Build and Push (`build-and-push`):** Only executes if the security scan passes (`SAFE`). It compiles the application (`mvn clean package`) using JDK 8, builds the Docker container, and publishes it to Docker Hub.
3. **EC2 Deployment (`deploy`):** SSHs into your AWS EC2 instance, dynamically installs Docker if missing, pulls the fresh image from Docker Hub, and recycles the container.

---

## Configuration & Prerequisites

### 1. GitHub Repository Secrets
Add the following secrets to your GitHub repository under **Settings > Secrets and variables > Actions > Repository secrets**:

* `GEMINI_API_KEY`: API Key for Google Gemini.
* `DOCKER_HUB_USERNAME`: Your Docker Hub username.
* `DOCKER_HUB_TOKEN`: Docker Hub Personal Access Token (PAT).
* `EC2_HOST_IP`: Public IP of your EC2 instance.
* `EC2_SSH_USER`: The username for SSH (e.g. `ec2-user` or `ubuntu`).
* `EC2_SSH_KEY`: The private SSH Key to connect to the EC2 instance.

### 2. Local Testing (Optional)
To test the security gate locally:
```bash
# Set your Gemini API Key
export GEMINI_API_KEY="your-api-key"

# Install dependencies
pip install google-genai

# Run the review script
python review.py
```

---

## Visual Proof & Pipeline Runs

### Phase 1: Security Gate Blocks Vulnerable Commit (Failure State)
Here is the AI Security Gate in action, catching the intentional vulnerabilities and blocking the CI/CD pipeline:

1. **Vulnerable Configurations Introduced:**
   * **Vulnerable Java Application Code (AWS Keys Leak):**
     ![Vulnerable Code with Credentials Leak](assets/app_code_with_breach.png)
   * **Vulnerable Docker Container Configuration (Root Privilege):**
     ![Vulnerable Dockerfile Configurations](assets/dockerfile_vulnerable.png)

2. **Pipeline Blocked (Job Failed):**
   The `AI Security Gate Scan` failed, preventing the subsequent build, push, and deploy jobs from executing:
   ![Pipeline Blocked](assets/pipeline_failed.png)

3. **Gemini Security Audit Report Logs:**
   The logs show Gemini detecting the exposed AWS credentials and the insecure Docker container:
   ![Gemini Security Audit Report Page 1](assets/security_report1.png)
   ![Gemini Security Audit Report Page 2](assets/security_report2.png)

4. **Pipeline Failure Summary:**
   In a test run, the pipeline successfully blocked deployment when the following issues were introduced:
   * **AWS Credentials Exposure:** Hardcoded dummy AWS Access Key ID (`AKIAIOSFODNN8EXAMPLE`) and Secret Access Key detected in `HelloWorldController.java`.
   * **Insecure Container Privileges:** The `Dockerfile` omitted the `USER` instruction, running the application container as `root`.
   * **Deprecated Base Image:** The base image used `openjdk:8-jre-alpine` which is deprecated and unpatched.

   The AI printed `CRITICAL_SECURITY_BREACH` and terminated the execution with exit code `1`, halting the rest of the jobs.

### Phase 2: Secure Code Passes Pipeline (Success State)
Once the vulnerabilities were resolved:

1. **Security Fixes Applied:**
   * **Secure Java Application Code (Credentials Removed):**
     ![Secure Java Code (Credentials Removed)](assets/app_code_safe.png)
   * **Secure Docker Container Configuration (Non-Root User & Temurin Base):**
     ![Secure Dockerfile Configuration](assets/dockerfile_safe.png)

2. **Pipeline Runs Successfully:**
   The pipeline executes successfully through all stages (AI Security Gate, Maven Build, Docker Build & Push, and EC2 Deployment):
   ![Pipeline Working](assets/pipeline_working.png)

3. **Container Running Securely on Target EC2 Host:**
   `docker ps` and `docker logs` showing the application context successfully initialized and running on the target server under the secure `appuser` (non-root) context:
   ![Container Running Securely](assets/container_started.png)

---

## Future Scopes & Extensions

### 1. Pre-Compile Code Verification & Syntax Scanning
Currently, the pipeline detects configuration issues and credential leaks. A highly valuable future scope is using the Gemini API to scan Java source code changes for **syntax errors, compiler breaks, or obvious logic bugs** before running Maven.
* *Benefit:* Starting a Maven runner and building a container is computationally expensive and slow (taking several minutes). Running a lightweight Python task to verify syntax with Gemini takes under 3 seconds. Catching code issues here dramatically reduces runner costs and speeds up developer feedback loops.

### 2. Self-Healing CI/CD Pipelines
Expand `review.py` to not only detect breaches but also generate corrective code suggestions (e.g., generating the secure non-root `Dockerfile`). The pipeline could automatically create a new branch or commit the fixes back to the PR branch using a Git bot, streamlining remediation.

### 3. Comprehensive Infrastructure-as-Code (IaC) Audits
Introduce scanning for Terraform, CloudFormation, or Kubernetes manifests, letting Gemini perform risk assessments on open network ports, default credentials, or over-privileged IAM roles before provisioning cloud infrastructure.

