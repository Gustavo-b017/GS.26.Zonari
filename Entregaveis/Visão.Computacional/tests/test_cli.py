import json
from pathlib import Path

from pipeline import cli

RAIZ = Path(__file__).resolve().parent.parent


def test_cli_imprime_json_valido(monkeypatch, capsys):
    monkeypatch.chdir(RAIZ)  # cv2.imread não abre caminho absoluto com acento no Windows
    monkeypatch.setattr("sys.argv", ["cli", "dataset/amostra/enel_00_leve.jpg"])
    cli.main()
    j = json.loads(capsys.readouterr().out)
    assert j["empresa"] == "enel" and "intermediarios" not in j and "texto_bruto" not in j
