from pydantic import BaseModel, Field
from typing import List

class BugPatch(BaseModel):
    file_path: str = Field(description="Path of the file that contains the bug and needs fixing")
    original_code_snippet: str = Field(description="The buggy code snippet to replace")
    fixed_code_snippet: str = Field(description="The corrected, robust code snippet")
    explanation: str = Field(description="Explanation of why this fix resolves the test failure")

class SelfHealingReport(BaseModel):
    error_analysis: str = Field(description="Analysis of the test failure / error log")
    patches: List[BugPatch] = Field(default_factory=list, description="List of patches to apply")
    success_verified: bool = Field(description="True if tests passed after applying patch")
