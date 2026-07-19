# Project Summary: AI-Driven Policy-as-Code & Shift-Left Security Pipeline

This document provides a comprehensive technical overview of the **AI-Driven Policy-as-Code & Infrastructure Governance Gate** project. It is structured to help you confidently explain the project's architecture, tool choices, implementation steps, and security concepts during technical interviews.

---

## 1. Project Overview & Objective
The goal of this project is to implement a modern **Shift-Left security pipeline** that migrates a legacy Java Spring Boot workflow into a modern, cloud-native CI/CD ecosystem on GitHub Actions. 

Rather than relying solely on static signature scanners, the pipeline integrates **Google Gemini API** via a custom Python gate (`review.py`). The AI reviews both container configurations (`Dockerfile`) and live codebase changes (`git diff`) on every commit. If the AI detects any critical security breach (such as hardcoded API keys or containers running as root), it outputs `CRITICAL_SECURITY_BREACH` and fails the pipeline, blocking compilation and deployment.

---

## 2. Key Architecture Concepts to Mention

* **Shift-Left Security:** The practice of moving security checks and audits early into the development lifecycle (i.e., in the CI pipeline on commit) rather than discovering them in production or during runtime.
* **Policy-as-Code (PaC) via GenAI:** Standard PaC tools (like OPA/Rego, Trivy, or Hadolint) use rigid, regex-based signature matchers. Integrating Generative AI allows for a context-aware semantic analysis of configurations, catching logical security bugs and obfuscated secrets that standard signature tools miss.
* **Automated Quality Gate:** An automated gate that blocks bad changes before they build or deploy, ensuring only verified and secure packages are pushed to Docker Hub and deployed to AWS.

---

## 3. Technology Stack & Tools Used

| Tool / Technology | Role in Project | Why We Chose It |
| :--- | :--- | :--- |
| **Java Spring Boot 2.x** | Application Code | Represents a typical enterprise microservice. |
| **Docker** | Containerization | Packages the Java application into a portable, isolated image. |
| **GitHub Actions** | CI/CD Platform | A modern, developer-centric, cloud-native pipeline builder (migrated away from Jenkins). |
| **Python & Google GenAI SDK** | Automation & AI Integration | Lightweight and highly extensible scripting language using Google's official SDK to interface with Gemini. |
| **Gemini 3.5 Flash** | AI Security Engine | Extremely fast, low-latency, and cost-effective LLM with a deep understanding of code structure and DevSecOps best practices. |
| **AWS EC2** | Deployment Target | Standard cloud virtual server hosting our live application container. |

---

## 4. CI/CD Pipeline Workflow (Step-by-Step)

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

1. **AI Security Gate (`security-gate`):**
   - Checks out repository files with a fetch depth of 2 (to enable `git diff` checking against the previous commit).
   - Runs `review.py` which interfaces with Gemini.
   - Evaluates the LLM output for `CRITICAL_SECURITY_BREACH`. If found, exits with `1` to fail the pipeline.
2. **Maven Build & Push (`build-and-push`):**
   - Compiles the application (`mvn clean package`) using JDK 8.
   - Builds the Docker container and pushes it to Docker Hub.
3. **Deploy (`deploy`):**
   - SSHs into the target AWS EC2 instance.
   - Dynamically installs Docker on the host if missing.
   - Logs into Docker Hub, pulls the new image, kills the old container, and spins up the new application securely.

---

## 5. Security Breaches Simulated & Resolved

To prove the pipeline works, three intentional security breaches were simulated:

* **Breach 1: Hardcoded AWS Key ID & Secret Access Key**
  - *Location:* [HelloWorldController.java](src/main/java/com/example/helloworld/controller/HelloWorldController.java)
  - *Code snippet:*
    ```java
    private static final String AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE";
    ```
  - *AI Reaction:* Gemini detected the `AKIA` pattern and classified it as a critical credentials leak.

* **Breach 2: Container Running as Root**
  - *Location:* [Dockerfile](Dockerfile)
  - *Code snippet:* Left out the `USER` instruction.
  - *AI Reaction:* Gemini flagged the absence of a non-root user constraint as a container breakout vulnerability.

* **Breach 3: Deprecated Base Image**
  - *Location:* [Dockerfile](Dockerfile)
  - *Code snippet:* `FROM openjdk:8-jre-alpine`
  - *AI Reaction:* Gemini flagged the base image as deprecated, unmaintained, and containing unpatched CVEs.

### How They Were Fixed:
1. Removed hardcoded credentials from Java class.
2. Modified `Dockerfile` to use a modern, actively patched base image:
   ```dockerfile
   FROM eclipse-temurin:8-jre-alpine
   ```
3. Added a dedicated group and user in `Dockerfile` to enforce non-root privileges:
   ```dockerfile
   RUN addgroup -S appgroup && adduser -S appuser -G appgroup
   USER appuser
   ```

---

## 6. Visual Proof & Pipeline Runs

### Phase 1: Security Gate Blocks Vulnerable Commit (Failure State)
Here is the AI Security Gate in action, catching the intentional vulnerabilities and blocking the CI/CD pipeline:

1. **Pipeline Blocked (Job Failed):**
   The `AI Security Gate Scan` failed, preventing the subsequent build, push, and deploy jobs from executing:
   ![Pipeline Blocked](assets/pipeline_failed.png)

2. **Gemini Security Audit Report Logs:**
   The logs show Gemini detecting the exposed AWS credentials and the insecure Docker container:
   ![Gemini Security Audit Report Page 1](assets/security_report1.png)
   ![Gemini Security Audit Report Page 2](assets/security_report2.png)

3. **Pipeline Failure Summary:**
   In a test run, the pipeline successfully blocked deployment when the following issues were introduced:
   * **AWS Credentials Exposure:** Hardcoded dummy AWS Access Key ID (`AKIAIOSFODNN8EXAMPLE`) and Secret Access Key detected in `HelloWorldController.java`.
   * **Insecure Container Privileges:** The `Dockerfile` omitted the `USER` instruction, running the application container as `root`.
   * **Deprecated Base Image:** The base image used `openjdk:8-jre-alpine` which is deprecated and unpatched.

   The AI printed `CRITICAL_SECURITY_BREACH` and terminated the execution with exit code `1`, halting the rest of the jobs.

### Phase 2: Secure Code Passes Pipeline (Success State)
Once the vulnerabilities were resolved (removing the keys and switching the base image & user):

1. **Pipeline Runs Successfully:**
   The pipeline executes successfully through all stages (AI Security Gate, Maven Build, Docker Build & Push, and EC2 Deployment):
   ![Pipeline Working](assets/pipeline_working.png)

2. **Container Running Securely on Target EC2 Host:**
   `docker ps` and `docker logs` showing the application context successfully initialized and running on the target server under the secure `appuser` (non-root) context:
   ![Container Running Securely](assets/container_started.png)


## 7. Common Interview Questions & Answers

### Q1: Why use an LLM (Gemini) for security audits instead of standard scanners like Trivy or GitGuardian?
> **Answer:** Standard static analysis tools use regex rules or database signatures. They are great for known vulnerabilities but struggle with semantic context. For example, if a developer writes an insecure custom authentication logic or hides a database password in an unusual format, regex scanners might miss it. Gemini looks at the code *semantically* (like a security engineer doing a peer review) and understands intent, which catches more logical design flaws and complex vulnerabilities.

### Q2: What are the security risks of putting an LLM directly in the pipeline gate?
> **Answer:** The two main risks are **hallucinations** (false positives/negatives) and **latency/cost**. 
> * *Mitigation:* We run a fast, low-cost model (`gemini-3.5-flash`) that takes less than 3 seconds per run. We structure the prompt strictly so it searches for deterministic patterns and outputs explicit keywords (`SAFE` or `CRITICAL_SECURITY_BREACH`) to keep pipeline exits reliable. We also treat GenAI as a *layered* control alongside standard SAST/DAST tools, not a replacement.

### Q3: How does the pipeline behave if the Gemini API goes down?
> **Answer:** In our `review.py` script, we catch any API connectivity or query exceptions. When an exception occurs, the script prints the error and exits with code `1`. In a production DevSecOps pipeline, we choose to fail-closed (block the build) for high-security environments, or fail-open (log warning and proceed) if developer velocity is the highest priority. Here, we implemented fail-closed to guarantee zero breaches slip into production.

