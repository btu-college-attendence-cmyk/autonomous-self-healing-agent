import streamlit as st
import os
from dotenv import load_dotenv
from agent import run_local_tests, analyze_and_fix_bug, apply_patches_and_verify

load_dotenv()

st.set_page_config(page_title="Self-Healing CI/CD Agent", page_icon="🛡️", layout="wide")

st.title("🛡️ Autonomous Self-Healing CI/CD & Bug-Fixing Agent")
st.caption("Closed-loop agentic debugging: detects test failures, analyzes error logs, applies AI code patches, and verifies via pytest.")

with st.sidebar:
    st.header("🔑 Configuration")
    gemini_key = st.text_input("Gemini API Key", value=os.getenv("GEMINI_API_KEY", ""), type="password")
    github_token = st.text_input("GitHub Token", value=os.getenv("GITHUB_TOKEN", ""), type="password")

st.subheader("1. Run Test Suite")
if st.button("🧪 Run `pytest`", type="primary"):
    with st.spinner("Running tests..."):
        exit_code, logs = run_local_tests()
        if exit_code == 0:
            st.success("All tests passed! No healing required.")
            st.code(logs)
        else:
            st.error(f"Tests failed with exit code {exit_code}!")
            st.code(logs)
            st.session_state["error_logs"] = logs

if "error_logs" in st.session_state:
    st.subheader("2. Autonomous Self-Healing Pipeline")
    if st.button("🤖 Trigger Self-Healing Agent"):
        if not gemini_key:
            st.error("Please provide Gemini API Key.")
        else:
            with st.spinner("Agent is analyzing error logs and generating code fix..."):
                # Example codebase files scan (scanning current directory python files)
                codebase_files = {}
                for root, _, files in os.walk("."):
                    if ".venv" in root or "__pycache__" in root or ".git" in root:
                        continue
                    for file in files:
                        if file.endswith(".py"):
                            path = os.path.join(root, file)
                            try:
                                with open(path, "r", encoding="utf-8") as f:
                                    codebase_files[path] = f.read()
                            except Exception:
                                pass

                report = analyze_and_fix_bug(st.session_state["error_logs"], codebase_files, gemini_key)

                st.info(f"**Error Analysis:** {report.error_analysis}")

                st.subheader("Generated Patches:")
                for patch in report.patches:
                    st.markdown(f"**File:** `{patch.file_path}`")
                    st.markdown(f"**Explanation:** {patch.explanation}")
                    st.code(patch.fixed_code_snippet, language="python")

                # Apply and verify
                success = apply_patches_and_verify(report.patches)
                if success:
                    st.balloons()
                    st.success("✅ Self-Healing Successful! All tests passed after applying AI patch.")
                else:
                    st.warning("⚠️ Tests still failing after initial patch. Further iteration needed.")
