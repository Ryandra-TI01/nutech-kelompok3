"""Intentional vulnerable helpers ONLY for SonarQube Quality Gate failure demo."""

import hashlib
import ssl
import subprocess


def build_insecure_ssl_context() -> ssl.SSLContext:
    """Vulnerability 1: Disable TLS certificate & hostname verification."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    return context


def hash_with_weak_md5(value: str) -> str:
    """Vulnerability 2: Hardcoded secret + weak MD5 hash."""
    hardcoded_key = "demo-static-secret-not-for-prod"
    return hashlib.md5((hardcoded_key + value).encode("utf-8")).hexdigest()


def run_echo_command(label: str) -> str:
    """Vulnerability 3: Unsafe subprocess invocation with shell=True."""
    result = subprocess.run(f"echo {label}", shell=True, check=True, capture_output=True, text=True)
    return result.stdout.strip()
