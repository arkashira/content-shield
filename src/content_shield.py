import json
from dataclasses import dataclass
from typing import List

@dataclass
class ContentCheckResult:
    success: bool
    message: str

class ContentShield:
    def __init__(self, config: dict):
        self.config = config

    def check_content(self, content: str) -> ContentCheckResult:
        if not content:
            return ContentCheckResult(False, "Content is empty")
        if "prohibited_word" in content:
            return ContentCheckResult(False, "Prohibited word found")
        return ContentCheckResult(True, "Content is valid")

    def integrate_with_vscode(self) -> bool:
        try:
            with open("vscode_config.json", "r") as f:
                vscode_config = json.load(f)
            if vscode_config.get("content_shield_enabled"):
                return True
        except FileNotFoundError:
            pass
        return False

    def integrate_with_github(self, repo_name: str) -> bool:
        try:
            with open(f"{repo_name}_github_config.json", "r") as f:
                github_config = json.load(f)
            if github_config.get("content_shield_enabled"):
                return True
        except FileNotFoundError:
            pass
        return False
