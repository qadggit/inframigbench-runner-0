import sys
import os
from pathlib import Path


current_file = Path(__file__).resolve()
plugin_hooks_path = current_file.parent.parent.parent.parent / "plugins" / "oh-my-claude" / "hooks"

if str(plugin_hooks_path) not in sys.path:
    sys.path.insert(0, str(plugin_hooks_path))

import io
import pytest
import time
from unittest.mock import patch
from hook_utils import read_stdin_safe, StdinSizeError


def test_read_stdin_success():
    input_text = "hello world"
    with patch("sys.stdin", io.StringIO(input_text)):
        result = read_stdin_safe(timeout=1, max_bytes=100)
        assert result == input_text

def test_read_stdin_exceed_size():
    input_text = "very long input"
    with patch("sys.stdin", io.StringIO(input_text)):
        with pytest.raises(StdinSizeError):
            read_stdin_safe(timeout=1, max_bytes=5)

def test_read_stdin_timeout_behavior():
    def slow_read(size):
        time.sleep(2)
        return "too late"

    with patch("sys.stdin.read", side_effect=slow_read):
        result = read_stdin_safe(timeout=1, max_bytes=100)
        
        assert result == ""

@pytest.mark.skipif(sys.platform != "win32", reason="only test on Windows.")
def test_windows_compatibility_check():
    try:
        with patch("sys.stdin", io.StringIO("")):
            read_stdin_safe(timeout=1)
    except AttributeError as e:
        pytest.fail(f"Exception: {e}")