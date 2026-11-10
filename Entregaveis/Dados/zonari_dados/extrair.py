"""Extração: resolve o arquivo da SSP-SP pelo índice oficial e baixa com cache idempotente."""
import json
import shutil
import urllib.request
from pathlib import Path

from . import config

UA = {"User-Agent": "zonari-pipeline-academico"}


def _req(url: str, method: str = "GET"):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=method), timeout=120)


def url_do_ano(ano: int) -> str:
    with _req(config.INDICE_SSP) as r:
        dados = json.loads(r.read().decode("utf-8-sig"))
    for grupo in dados["data"]:
        for item in grupo["lista"]:
            if item["periodo"] == str(ano):
                return config.HOST_SSP + item["arquivo"]
    raise ValueError(f"ano {ano} não existe no índice da SSP")


def baixar(ano: int) -> Path:
    """Baixa SPDadosCriminais_<ano>.xlsx; pula se tamanho e Last-Modified locais batem com o servidor."""
    config.DOWNLOADS.mkdir(parents=True, exist_ok=True)
    url = url_do_ano(ano)
    destino = config.DOWNLOADS / Path(url).name
    meta = destino.with_suffix(".meta.json")
    with _req(url, "HEAD") as h:
        remoto = {"size": int(h.headers["Content-Length"]), "last_modified": h.headers.get("Last-Modified")}
    if destino.exists() and meta.exists() and json.loads(meta.read_text(encoding="utf-8")) == remoto \
            and destino.stat().st_size == remoto["size"]:
        print(f"[extrair] cache válido: {destino.name} ({remoto['size']} bytes)")
        return destino
    parcial = destino.with_suffix(".part")
    with _req(url) as r, open(parcial, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    parcial.replace(destino)
    meta.write_text(json.dumps(remoto), encoding="utf-8")
    print(f"[extrair] baixado: {destino.name} ({remoto['size']} bytes)")
    return destino


def arquivos_fonte() -> list[Path]:
    if config.fonte() == "amostra":
        return [config.AMOSTRAS / "ssp_amostra.xlsx"]
    return [baixar(a) for a in config.anos()]
