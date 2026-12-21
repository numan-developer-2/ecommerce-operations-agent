import os
import re
import pytest

# Regexes from the brief:
# AQ\.[0-9A-Za-z_-]{20,}
# AIza[0-9A-Za-z_-]{20,}

SECRET_PATTERNS = [
    re.compile(r"AQ\.[0-9A-Za-z_-]{20,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}")
]

def test_no_secrets_in_codebase():
    """Scan tracked text files for secret patterns."""
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    exclude_dirs = {".git", ".venv", "__pycache__", ".pytest_cache", "outputs"}
    
    found_secrets = []
    
    for root, dirs, files in os.walk(root_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for file in files:
            # Skip binary files and this test file itself
            if file.endswith((".py", ".json", ".csv", ".md", ".txt", ".yml")) and file != "test_no_secrets.py":
                file_path = os.path.join(root, file)
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                    for pattern in SECRET_PATTERNS:
                        if pattern.search(content):
                            found_secrets.append(file_path)
                            break
                            
    if found_secrets:
        pytest.fail(f"Potential secrets found in files: {found_secrets}")
