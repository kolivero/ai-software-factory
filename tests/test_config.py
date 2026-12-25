from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from factory.config import Settings, load_settings

ENV_EXAMPLE = Path(__file__).parent.parent / ".env.example"

VALID = {
    "TEMPORAL_ADDRESS": "temporal:7233",
    "LITELLM_URL": "http://litellm:4000",
    "GITHUB_ORG": "example-org",
    "GITHUB_APP_ID": "12345",
    "TICKET_BUDGET_USD": "0.50",
    "JOB_DEADLINE_SECONDS": "900",
}


@pytest.fixture(autouse=True)
def valid_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in VALID.items():
        monkeypatch.setenv(name, value)


def test_reads_and_converts_every_setting() -> None:
    settings = load_settings()

    assert settings.temporal_address == "temporal:7233"
    assert str(settings.litellm_url) == "http://litellm:4000/"
    assert settings.github_org == "example-org"
    assert settings.github_app_id == 12345
    assert settings.ticket_budget_usd == Decimal("0.50")
    assert settings.job_deadline_seconds == 900


@pytest.mark.parametrize("name", VALID)
def test_missing_setting_is_an_error(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    monkeypatch.delenv(name)

    with pytest.raises(ValidationError, match=name.lower()):
        load_settings()


@pytest.mark.parametrize("name", VALID)
def test_empty_setting_is_an_error(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    monkeypatch.setenv(name, "")

    with pytest.raises(ValidationError, match=name.lower()):
        load_settings()


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("LITELLM_URL", "litellm:4000"),
        ("GITHUB_APP_ID", "my-app"),
        ("TICKET_BUDGET_USD", "0"),
        ("TICKET_BUDGET_USD", "inf"),
        ("JOB_DEADLINE_SECONDS", "-1"),
    ],
)
def test_invalid_value_is_an_error(monkeypatch: pytest.MonkeyPatch, name: str, value: str) -> None:
    monkeypatch.setenv(name, value)

    with pytest.raises(ValidationError, match=name.lower()):
        load_settings()


def test_env_example_lists_every_setting_and_holds_no_values() -> None:
    lines = ENV_EXAMPLE.read_text().splitlines()
    entries = dict(line.split("=", 1) for line in lines if line and not line.startswith("#"))

    assert {name.upper() for name in Settings.model_fields} <= entries.keys()
    assert not any(entries.values())
