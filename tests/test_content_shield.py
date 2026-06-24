import pytest
import json
from content_shield import ContentShield, ContentCheckResult

def test_check_content_valid():
    content_shield = ContentShield({})
    result = content_shield.check_content("Hello World")
    assert result.success
    assert result.message == "Content is valid"

def test_check_content_empty():
    content_shield = ContentShield({})
    result = content_shield.check_content("")
    assert not result.success
    assert result.message == "Content is empty"

def test_check_content_prohibited_word():
    content_shield = ContentShield({})
    result = content_shield.check_content("Hello prohibited_word World")
    assert not result.success
    assert result.message == "Prohibited word found"

def test_integrate_with_vscode_enabled():
    content_shield = ContentShield({})
    with open("vscode_config.json", "w") as f:
        json.dump({"content_shield_enabled": True}, f)
    assert content_shield.integrate_with_vscode()

def test_integrate_with_vscode_disabled():
    content_shield = ContentShield({})
    with open("vscode_config.json", "w") as f:
        json.dump({"content_shield_enabled": False}, f)
    assert not content_shield.integrate_with_vscode()

def test_integrate_with_github_enabled():
    content_shield = ContentShield({})
    with open("test_repo_github_config.json", "w") as f:
        json.dump({"content_shield_enabled": True}, f)
    assert content_shield.integrate_with_github("test_repo")

def test_integrate_with_github_disabled():
    content_shield = ContentShield({})
    with open("test_repo_github_config.json", "w") as f:
        json.dump({"content_shield_enabled": False}, f)
    assert not content_shield.integrate_with_github("test_repo")
