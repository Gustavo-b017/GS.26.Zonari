import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sintetico.gerar import gerar  # noqa: E402


@pytest.fixture(scope="session")
def mini_dataset(tmp_path_factory):
    """3 faturas sintéticas (1 por empresa, distorção leve), seed fixa."""
    pasta = tmp_path_factory.mktemp("ds")
    gab = gerar(pasta, por_empresa=1, seed=7)
    return pasta, {g["empresa"]: g for g in gab}
