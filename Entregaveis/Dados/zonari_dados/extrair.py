"""Extração: resolve o arquivo da SSP-SP pelo índice oficial e baixa com cache idempotente."""
import json
import shutil
import time
import urllib.request
from pathlib import Path

from . import config

UA = {"User-Agent": "zonari-pipeline-academico"}


def _req(url: str, method: str = "GET"):
    for tentativa in range(4):  # o portal da SSP derruba a conexão de vez em quando (SSL EOF)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA, method=method), timeout=120)
        except OSError as e:
            if tentativa == 3:
                raise
            print(f"[extrair] {method} {url}: {e}; nova tentativa em {2 ** tentativa * 3}s")
            time.sleep(2 ** tentativa * 3)


def anos_disponiveis() -> dict[int, str]:
    """Anos do grupo 'Dados criminais' do índice oficial -> URL do xlsx (descobertos a cada execução, sem lista fixa)."""
    with _req(config.INDICE_SSP) as r:
        dados = json.loads(r.read().decode("utf-8-sig"))
    return {int(i["periodo"]): config.HOST_SSP + i["arquivo"]
            for g in dados["data"] if g["nome"] == "Dados criminais" for i in g["lista"] if i["periodo"].isdigit()}


def url_do_ano(ano: int) -> str:
    disp = anos_disponiveis()
    if ano not in disp:
        raise ValueError(f"ano {ano} não existe no índice da SSP (disponíveis: {sorted(disp)})")
    return disp[ano]


def baixar(ano: int, url: str | None = None) -> Path:
    """Baixa SPDadosCriminais_<ano>.xlsx; pula se tamanho e Last-Modified locais batem com o servidor."""
    config.DOWNLOADS.mkdir(parents=True, exist_ok=True)
    url = url or url_do_ano(ano)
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
        return sorted(config.AMOSTRAS.glob("ssp_amostra_*.xlsx"))  # um arquivo por ano/layout
    disp = anos_disponiveis()
    anos = config.anos() or sorted(disp)
    faltam = [a for a in anos if a not in disp]
    if faltam:
        raise ValueError(f"anos {faltam} não existem no índice da SSP (disponíveis: {sorted(disp)})")
    print(f"[extrair] anos: {anos}")
    return [baixar(a, disp[a]) for a in anos]
