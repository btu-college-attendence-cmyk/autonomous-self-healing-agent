# 🛡️ Day 2: Autonomous Self-Healing CI/CD & Bug-Fixing Agent

A closed-loop autonomous engineering agent that detects test suite failures, reads error logs, analyzes the codebase, generates precise code patches using **Google Gemini (`gemini-2.5-pro`)**, verifies the fix locally via `pytest`, and opens a Pull Request on GitHub.

---

## 🚀 Features
- **Closed-Loop Verification**: Automatically runs `pytest`, analyzes stdout/stderr error logs, applies fixes, and re-runs tests until success.
- **Structured AI Patches**: Enforces Pydantic schema validation (`SelfHealingReport` & `BugPatch`) for precise code replacement.
- **Streamlit Control Center**: Interactive UI to trigger test suites and monitor self-healing cycles.
- **GitHub Automation**: Commits fixes and opens PRs automatically via PyGithub.
