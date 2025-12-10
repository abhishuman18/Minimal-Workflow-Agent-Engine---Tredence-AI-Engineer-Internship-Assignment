# tests/conftest.py
# Ensure the project root is added to sys.path so tests can import the `app` package
import sys
from pathlib import Path

# Insert the repository root (parent of the directory containing tests/) into sys.path
repo_root = Path(__file__).resolve().parents[1]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))
