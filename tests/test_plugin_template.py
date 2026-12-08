import shutil
import subprocess

import pytest

from sieve.install import PLUGIN


def test_template_compresses_shell_output_and_keeps_a_recovery_path() -> None:
    source = PLUGIN.read_text(encoding="utf-8")
    assert 'ctx.tool.hook("execute.after"' in source
    assert "sieve original" in source
    assert "shell,bash" in source
    assert "127.0.0.1:43117" in source
    assert 'original.includes("[sieve] ")' in source
    assert "SIEVE_DAEMON_START_TIMEOUT_MS" in source
    assert "daemon.starting" in source
    assert "SIEVE_PYTHON" in source


def test_template_is_valid_javascript() -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    source = PLUGIN.read_text(encoding="utf-8")
    subprocess.run([node, "--input-type=module", "--check", "-"], input=source,
                   text=True, check=True, capture_output=True)
