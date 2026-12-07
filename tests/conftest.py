from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def mini_text() -> str:
    return (FIXTURES / "mini.mm").read_text(encoding="utf-8")


@pytest.fixture
def mini_bytes() -> bytes:
    return (FIXTURES / "mini.mm").read_bytes()
