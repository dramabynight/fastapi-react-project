from __future__ import annotations

import json
import os
import random
import socket
import subprocess
import time
from contextlib import closing

import pytest
import urllib.request


def _find_free_port() -> int:
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as s:
        s.bind(("127.0.0.1", 0))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        return int(s.getsockname()[1])


def _docker_available() -> bool:
    try:
        subprocess.run(
            ["docker", "--version"],
            check=True,
            capture_output=True,
        )
        subprocess.run(
            ["docker", "info"],
            check=True,
            capture_output=True,
        )
        return True
    except Exception:
        return False


skip_reason = "Docker tests disabled (set RUN_DOCKER_TESTS=1 to enable) or Docker unavailable"
skip_docker = pytest.mark.skipif(
    not (os.environ.get("RUN_DOCKER_TESTS") == "1" and _docker_available()), reason=skip_reason
)


@skip_docker
def test_build_and_run_container_serves_health() -> None:
    image_tag = f"fastapi-template:test-{random.randint(1000, 9999)}"
    container_id: str | None = None
    host_port = _find_free_port()

    try:
        # Build image
        build = subprocess.run(
            ["docker", "build", "-t", image_tag, "."],
            check=True,
            capture_output=True,
            text=True,
        )
        print("docker-build-stdout:", build.stdout)
        print("docker-build-stderr:", build.stderr)

        # Run container
        run_args = [
            "docker",
            "run",
            "-d",
            "-p",
            f"{host_port}:8000",
        ]
        if os.path.exists(".env"):
            run_args.extend(["--env-file", ".env"])
        run_args.append(image_tag)

        run = subprocess.run(
            run_args,
            check=True,
            capture_output=True,
            text=True,
        )
        container_id = run.stdout.strip()
        print("container-id:", container_id)

        # Poll health endpoint
        url = f"http://127.0.0.1:{host_port}/api/v1/health"
        deadline = time.time() + 60
        last_exc: Exception | None = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(url, timeout=2) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode("utf-8"))
                        assert data.get("status") == "healthy"
                        assert data.get("service") == "fastapi-template"
                        return
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                time.sleep(1)

        raise AssertionError(f"Health endpoint not healthy before timeout: {last_exc}")
    finally:
        # Cleanup container and image
        if container_id:
            subprocess.run(["docker", "logs", container_id], check=False)
            subprocess.run(["docker", "rm", "-f", container_id], check=False)
        subprocess.run(["docker", "rmi", "-f", image_tag], check=False)
