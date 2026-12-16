import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent


@pytest.fixture
def server_env():
    return {
        **os.environ,
        "MCP_AUTH_TOKEN": secrets.token_urlsafe(32),
        "TENANT_A_TOKEN": secrets.token_urlsafe(32),
        "TENANT_B_TOKEN": secrets.token_urlsafe(32),
    }


@pytest.mark.parametrize(
    "server_file,port,test_files",
    [
        ("server_http.py", 8000, ["test_http.py"]),
        ("server_auth.py", 8001,
         ["test_auth.py", "test_auth_negative.py"]),
        ("server_multitenant.py", 8002,
         ["test_multitenant.py"]),
        ("server_ratelimit.py", 8003,
         ["test_ratelimit.py"]),
    ],
)
def test_deployment(server_file, port, test_files, server_env):
    with socket.socket() as sock:
        sock.settimeout(1)
        assert sock.connect_ex(("127.0.0.1", port)) != 0, (
            f"Port {port} is already in use"
        )

    process = subprocess.Popen(
        [sys.executable, server_file],
        cwd=ROOT,
        env=server_env,
    )

    try:
        deadline = time.monotonic() + 30

        while time.monotonic() < deadline:
            if process.poll() is not None:
                pytest.fail(f"{server_file} exited unexpectedly")

            try:
                with socket.create_connection(
                    ("127.0.0.1", port), timeout=1
                ):
                    break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail(f"{server_file} failed to start")

        for test_file in test_files:
            subprocess.run(
                [sys.executable, test_file],
                cwd=ROOT,
                env=server_env,
                check=True,
                timeout=120,
            )

    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
