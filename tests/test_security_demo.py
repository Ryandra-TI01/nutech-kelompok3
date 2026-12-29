from app.security_demo import (
    build_insecure_ssl_context,
    hash_with_weak_md5,
    run_echo_command,
)


def test_build_insecure_ssl_context() -> None:
    assert build_insecure_ssl_context() is not None


def test_hash_with_weak_md5() -> None:
    assert len(hash_with_weak_md5("demo")) == 32


def test_run_echo_command() -> None:
    assert run_echo_command("nutech-demo") == "nutech-demo"
