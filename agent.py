import os
import subprocess
from google import genai
from google.genai import types
from github import Github
from models import SelfHealingReport

def run_local_tests() -> tuple[int, str]:
    """Runs pytest locally and returns exit code and output."""
    result = subprocess.run(["pytest"], capture_output=True, text=True)
    return result.returncode, result.stdout + "\n" + result.stderr

def analyze_and_fix_bug(error_logs: str, codebase_files: dict[str, str], gemini_api_key: str) -> SelfHealingReport:
    """Uses Gemini AI to analyze pytest error logs and generate code patches."""
    client = genai.Client(api_key=gemini_api_key)

    context_prompt = f"""
You are an Autonomous Self-Healing CI/CD Agent & Expert Debugger.
The test suite failed with the following error logs:

{error_logs}

Here are the contents of the project codebase files:
"""
    for path, content in codebase_files.items():
        context_prompt += f"\n--- File: {path} ---\n{content}\n"

    context_prompt += "\nAnalyze the root cause of the test failure and provide exact code patches to fix the bug."

    response = client.models.generate_content(
        model="gemini-2.5-pro",
        contents=context_prompt,
        config=types.GenerateContentConfig(
            system_instruction="You are a closed-loop autonomous debugging agent that writes precise, robust code fixes.",
            temperature=0.1,
            response_mime_type="application/json",
            response_schema=SelfHealingReport,
        ),
    )

    return SelfHealingReport.model_validate_json(response.text)

def apply_patches_and_verify(patches) -> bool:
    """Applies patches to local files and verifies with pytest."""
    for patch in patches:
        if not os.path.exists(patch.file_path):
            continue
        with open(patch.file_path, "r", encoding="utf-8") as f:
            content = f.read()

        if patch.original_code_snippet in content:
            new_content = content.replace(patch.original_code_snippet, patch.fixed_code_snippet)
            with open(patch.file_path, "w", encoding="utf-8") as f:
                f.write(new_content)
        else:
            # Fallback or direct rewrite if snippet exact match fails
            pass

    # Re-run pytest
    exit_code, _ = run_local_tests()
    return exit_code == 0

def create_github_pull_request(repo_name: str, branch_name: str, commit_message: str, github_token: str):
    """Creates a git branch, commits changes, pushes, and opens a Pull Request on GitHub."""
    subprocess.run(["git", "checkout", "-b", branch_name], capture_output=True)
    subprocess.run(["git", "add", "."], capture_output=True)
    subprocess.run(["git", "commit", "-m", commit_message], capture_output=True)
    subprocess.run(["git", "push", "origin", branch_name], capture_output=True)

    g = Github(github_token)
    repo = g.get_repo(repo_name)
    pr = repo.create_pull(
        title=f"🤖 Self-Healing Agent Fix: {commit_message}",
        body="This Pull Request was automatically generated and verified by the Self-Healing CI/CD Agent.",
        head=branch_name,
        base="main"
    )
    return pr.html_url
