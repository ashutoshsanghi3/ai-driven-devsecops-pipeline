import os
import sys
import subprocess
from google import genai
from google.genai import errors

def get_git_diff():
    # Try getting diff of the last commit (typical for CI build on git commit)
    try:
        result = subprocess.run(
            ["git", "diff", "HEAD~1", "HEAD"],
            capture_output=True,
            text=True,
            check=True
        )
        if result.stdout.strip():
            return result.stdout
    except Exception:
        pass

    # Fallback to local unstaged/staged changes (typical for local testing)
    try:
        result = subprocess.run(
            ["git", "diff", "HEAD"],
            capture_output=True,
            text=True,
            check=True
        )
        if result.stdout.strip():
            return result.stdout
    except Exception as e:
        print(f"Warning: Could not get git diff: {e}")

    return "No recent code changes (git diff) detected."

def main():
    # 1. Verify GEMINI_API_KEY is present
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable is not set.")
        sys.exit(1)

    # Configure Gemini API using the new Client
    client = genai.Client(api_key=api_key)

    # 2. Read Dockerfile
    dockerfile_path = "Dockerfile"
    if os.path.exists(dockerfile_path):
        with open(dockerfile_path, "r") as f:
            dockerfile_content = f.read()
    else:
        dockerfile_content = "Dockerfile not found."

    # 3. Retrieve git diff
    git_diff_content = get_git_diff()

    # 4. Formulate the Security Prompt
    prompt = f"""
    You are an AI DevSecOps Security Auditor. Your task is to perform a security audit of the following files and code changes:

    === DOCKERFILE CONTENT ===
    {dockerfile_content}

    === GIT CODE CHANGES (DIFF) ===
    {git_diff_content}

    === INSTRUCTIONS ===
    Analyze both the Dockerfile and the git code changes for any high or critical severity security breaches, vulnerabilities, or bad practices.
    Specifically check for:
    1. Container security: running a container as root (lack of USER instruction in the Dockerfile), or using obsolete/unsecure base images.
    2. Leaked Secrets: Hardcoded API keys, passwords, database credentials, AWS access keys, or private tokens in the code changes.
    3. Severe application vulnerabilities (e.g., severe XSS, SQL Injection, RCE, insecure deserialization) introduced in the code changes.

    If you detect ANY major security breach, vulnerability, or exposed credential:
    - You MUST output the exact string: CRITICAL_SECURITY_BREACH
    - Provide a detailed report listing each vulnerability, its severity, location, impact, and remediation steps.

    If the files and code changes are completely safe and contain no critical vulnerabilities or leaked secrets:
    - Output: SAFE
    - Provide a brief summary of the security check.
    """

    print("Sending files and code changes to Gemini for security scanning...")
    try:
        # Use the standard gemini-3.5-flash model via the client
        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=prompt
        )
        
        analysis = response.text
        print("\n=== Gemini Security Audit Report ===")
        print(analysis)
        print("====================================\n")

        # 5. Check response for failure string and exit accordingly
        if "CRITICAL_SECURITY_BREACH" in analysis:
            print("Security check FAILED: Critical security breach detected!")
            sys.exit(1)
        else:
            print("Security check PASSED: No critical vulnerabilities detected.")
            sys.exit(0)
            
    except errors.APIError as e:
        print(f"Gemini API Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error during security audit: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
