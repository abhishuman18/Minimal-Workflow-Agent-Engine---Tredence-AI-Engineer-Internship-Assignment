# tests/test_tools.py
import pytest
from app.tools import detect_smells

def test_detect_smells_counts_issues():
    state = {'code': "# TODO: one\n# TODO: two\nprint('hello')\neval('2+2')\n"}
    new_state = detect_smells(state, {})
    assert 'issues' in new_state
    # 2 TODOs + 1 eval -> issues == 3
    assert new_state['issues'] == 3
