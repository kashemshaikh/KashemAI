"""Explicit opt-in runner for trusted Python snippets; not a security sandbox."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


class CodeExecutionSandbox:
    """Run trusted snippets only after explicit unsafe-execution opt-in.

    This helper does not isolate filesystem, network, syscalls, or child
    processes. It is a convenience runner, NOT a boundary for untrusted code.
    Use a disposable unprivileged container/VM with OS-enforced policies for
    untrusted programs.
    """

    def __init__(self, timeout_seconds: int = 3, max_output_chars: int = 12_000,
                 allow_unsafe_execution: bool = False):
        if timeout_seconds <= 0 or max_output_chars <= 0:
            raise ValueError("timeout_seconds and max_output_chars must be positive")
        self.timeout = timeout_seconds
        self.max_output = max_output_chars
        self.allow_unsafe_execution = allow_unsafe_execution

    def run_python(self, source: str):
        if not self.allow_unsafe_execution:
            raise PermissionError(
                "Python execution is disabled by default; set allow_unsafe_execution=True "
                "only for code you trust"
            )
        if not isinstance(source, str):
            raise TypeError("source must be a string")
        if len(source) > 20_000:
            raise ValueError("source too large")

        with tempfile.TemporaryDirectory(prefix="kashem-runner-") as td:
            root = Path(td)
            script = root / "main.py"
            stdout_path = root / "stdout.txt"
            stderr_path = root / "stderr.txt"
            script.write_text(source, encoding="utf-8")
            env = {
                "PATH": os.environ.get("PATH", ""),
                "PYTHONIOENCODING": "utf-8",
                "PYTHONDONTWRITEBYTECODE": "1",
            }
            preexec_fn = None
            if os.name == "posix":
                # Best-effort resource caps; this remains non-portable and is
                # not a replacement for a real namespace/container boundary.
                def set_limits():
                    import resource
                    resource.setrlimit(resource.RLIMIT_CPU, (self.timeout + 1, self.timeout + 1))
                    max_file = 1_048_576
                    resource.setrlimit(resource.RLIMIT_FSIZE, (max_file, max_file))
                    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
                    if hasattr(resource, "RLIMIT_NPROC"):
                        resource.setrlimit(resource.RLIMIT_NPROC, (16, 16))
                preexec_fn = set_limits

            timed_out = False
            returncode = None
            try:
                with stdout_path.open("wb") as stdout_file, stderr_path.open("wb") as stderr_file:
                    completed = subprocess.run(
                        [sys.executable, "-I", str(script)], cwd=td, env=env,
                        stdout=stdout_file, stderr=stderr_file, timeout=self.timeout,
                        check=False, preexec_fn=preexec_fn,
                    )
                    returncode = completed.returncode
            except subprocess.TimeoutExpired:
                timed_out = True

            def read_capped(path: Path) -> str:
                if not path.exists():
                    return ""
                with path.open("rb") as stream:
                    data = stream.read(self.max_output * 4 + 4)
                decoded = data.decode("utf-8", errors="replace")
                if len(decoded) > self.max_output:
                    return decoded[:self.max_output] + "…[truncated]"
                return decoded

            return {
                "returncode": returncode,
                "stdout": read_capped(stdout_path),
                "stderr": "execution timed out" if timed_out else read_capped(stderr_path),
                "timed_out": timed_out,
                "security_boundary": False,
                "unsafe_execution_enabled": True,
            }
