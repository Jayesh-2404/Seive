from sieve.redact import redact_text


def test_redacts_common_secret_shapes():
    text = (
        "AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE\n"
        "GITHUB_TOKEN=ghp_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n"
        "OPENAI_API_KEY=sk-proj-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n"
        "password = \"hunter2hunter2\"\n"
        "Authorization: Bearer abcdefghijklmnopqrstuvwxyz\n"
        "https://user:secret@example.com/path\n"
        "-----BEGIN RSA PRIVATE KEY-----\n"
        "abc\n"
        "-----END RSA PRIVATE KEY-----\n"
    )
    out = redact_text(text)
    assert "AKIAIOSFODNN7EXAMPLE" not in out
    assert "ghp_" not in out
    assert "sk-proj-" not in out
    assert "hunter2hunter2" not in out
    assert "abcdefghijklmnopqrstuvwxyz" not in out
    assert "secret@" not in out
    assert "BEGIN RSA PRIVATE KEY" not in out
    assert "[REDACTED" in out


def test_leaves_normal_code_alone():
    text = "def login(user):\n    return user.token is not None\n"
    assert redact_text(text) == text
