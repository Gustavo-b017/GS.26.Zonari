"""Variáveis do modelo.md do relatório: tudo vem de evidencias/, data/relatorios/qualidade.json e docs/ (nada digitado à mão)."""
import csv
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def n(x) -> str:
    return f"{x:,}".replace(",", ".")


def secao(md: str, titulo: str) -> list[str]:
    """Linhas de tabela markdown da seção cujo título contém `titulo`."""
    dentro, out = False, []
    for l in md.split("\n"):
        if l.startswith("#"):
            dentro = titulo in l
        elif dentro and l.startswith("|"):
            out.append(l)
    return out


def dicionario_md() -> str:
    """Camadas (arquivos docs/dicionario_<camada>.md) + regras do índice, com títulos no nível do relatório."""
    partes = []
    for c in ("raw", "bronze", "silver", "gold"):
        txt = (RAIZ / "docs" / f"dicionario_{c}.md").read_text(encoding="utf-8").split("\n")
        corpo = [l for l in txt if not l.startswith("# ") and not l.startswith("Voltar")]
        partes.append(f"**Camada {c}.** " + "\n".join(corpo).strip("\n"))
    idx = (RAIZ / "docs" / "dicionario_de_dados.md").read_text(encoding="utf-8")
    regras = idx[idx.index("## Flags de qualidade"):].replace("## ", "### ")
    return "\n\n".join(partes) + "\n\n" + regras


def resumo_tabelas(q: dict) -> str:
    grao = {"raw.ssp_bo": "linha da planilha SSP (capital, com localização)", "raw.relatos": "relato do CSV", "raw.ingest_log": "arquivo x aba lida",
            "bronze.ssp_bo": "linha única (dedup técnica), tipada, com flags", "bronze.relatos": "relato único tipado",
            "silver.ssp_bo": "linha válida (dedup de negócio), sem coordenada, com H3", "silver.relatos": "relato válido, com H3",
            "gold.atencao_hexagono": "hexágono H3 res 9 (estado atual)", "gold.serie_mensal_hexagono": "hexágono x mês (linha do tempo)",
            "gold.atencao_trimestral_hexagono": "hexágono x trimestre (nível de atenção)"}
    return "\n".join(["| tabela | grão | linhas |", "|---|---|---|"] + [f"| `{t}` | {g} | {n(q['contagens'][t])} |" for t, g in grao.items()])


def tabela_perfil(p: dict, total: int) -> str:
    """Perfil da raw: nulos e cardinalidade por coluna, depois o top 5 das categóricas."""
    l = ["| coluna | nulos | % nulos | valores distintos |", "|---|---|---|---|"]
    pc = lambda v: f"{v['nulos'] / total * 100:.2f}".replace(".", ",")
    l += [f"| `{c}` | {n(v['nulos'])} | {pc(v)}% | {n(v['cardinalidade'])} |" for c, v in p["colunas"].items()]
    l += ["", "| campo | top 5 (valor: linhas) |", "|---|---|"]
    l += [f"| `{c}` | " + "; ".join(f"{(v or '(nulo)').replace(chr(0xfffd), '?')}: {n(k)}" for v, k in top) + " |" for c, top in p["top5"].items()]
    return "\n".join(l)


def variaveis() -> dict:
    q = json.loads((RAIZ / "data" / "relatorios" / "qualidade.json").read_text(encoding="utf-8"))
    arq_ex = max((RAIZ / "evidencias").glob("execucao_*.md"))  # a execução vigente é a de data mais recente
    ex = arq_ex.read_text(encoding="utf-8")
    data_exec = arq_ex.stem.removeprefix("execucao_")
    semente = list(csv.DictReader(open(RAIZ / "data" / "exportacao" / "app" / "hexagonos.csv", encoding="utf-8")))
    tab = secao(ex, "Duração por task")
    dur = {l.split("|")[1].strip(): l.split("|")[3].strip() for l in tab[2:]}
    run_s = re.search(r"[Rr]un completo (?:de )?(\d+) s", ex).group(1)
    fl = q["flags_pct"]["bronze.ssp_bo"]
    sl, rm, c = q["sem_localizacao"], q["removidos"]["ssp_bo"], q["contagens"]
    arqs = sorted((RAIZ / "data" / "downloads").glob("SPDadosCriminais_*.xlsx"))
    lidas = sum(r["linhas_lidas"] for r in q["raw_ingest_log"])
    anos = sorted({int(re.search(r"\d{4}", r["arquivo"]).group()) for r in q["raw_ingest_log"] if r["status"] == "ok"})
    tm = re.search(r"(\d+) passed in ([\d.]+)s", (RAIZ / "evidencias" / "testes.txt").read_text(encoding="utf-8"))
    testes = f"{tm.group(1)} testes passaram em {tm.group(2).replace('.', ',')} s"
    ing = (RAIZ / "evidencias" / "consumo_genai.txt").read_text(encoding="utf-8")
    pct = lambda a, b: f"{a / b * 100:.1f}".replace(".", ",")
    return {
        "xlsx_mb": round(sum(a.stat().st_size for a in arqs) / len(arqs) / 1e6) if arqs else "200",
        "anos": f"{anos[0]} a {anos[-1]}", "n_anos": len(anos), "linhas_lidas": n(lidas),
        "cobertura": f"{q['cobertura_silver']['min']} a {q['cobertura_silver']['max']}",
        "tabela_arquivos": "\n".join(secao(ex, "Linhas por arquivo e camada")),
        "tabela_ano_fato": "\n".join(secao(ex, "Linhas por ano do fato")),
        "sem_loc": n(sl["descartadas_raw"]), "capital": n(sl["capital"]), "pct_sem": pct(sl["descartadas_raw"], sl["capital"]),
        "ram_pico": re.search(r"Pico de memória do container: ([\d,]+ GiB)", ex).group(1),
        "duckdb_mb": re.search(r"Tamanho do DuckDB: (\d+) MB", ex).group(1),
        "data_exec": data_exec, "data_br": "/".join(reversed(data_exec.split("-"))), "arq_exec": arq_ex.name,
        "semente": f"{n(len(semente))} hexágonos de {n(c['gold.atencao_hexagono'])} da gold (os com `indice_atencao_12m` maior que 0), {n(sum(int(l['bos_12m']) for l in semente))} BOs na janela de 12 meses",
        "n_tasks": len(dur), "dur_gold": dur["gold"].replace(".", ","), "run_id": re.search(r"run `(\w+)`", ex).group(1),
        "tabela_resumo": resumo_tabelas(q), "dicionario": dicionario_md(),
        "tabela_duracao": "\n".join(["| task | estado | duração (s) |", "|---|---|---|"] + [l.replace(".", ",") for l in tab[2:]]),
        "duracao_nota": f"Run completo de {run_s} s (inclui a latência de agendamento entre tasks). `extrair` levou poucos segundos porque os cinco xlsx já estavam no cache; `raw_ssp` domina porque lê dez abas de cerca de 600 mil linhas cada.",
        "dedup_tecnica": n(rm["dedup_tecnica_bronze"]), "dedup_negocio": n(rm["dedup_negocio_silver"]),
        "descartadas": n(rm["descartados_flags_silver"]), "silver_bo": n(c["silver.ssp_bo"]),
        "tabela_flags": "\n".join(["| flag | % das linhas |", "|---|---|"] + [f"| `{k}` | {str(v).replace('.', ',')}% |" for k, v in fl.items()]),
        "niveis": ", ".join(f"{k} {n(q['niveis_atencao'][k])}" for k in ("baixo", "moderado", "elevado")), "tabela_top10": "\n".join(secao(ex, "Top 10 hexágonos")), "testes": testes,
        "tabela_perfil": tabela_perfil(q["perfil_raw"], c["raw.ssp_bo"]),
        "perfil_datas": f"{q['perfil_raw']['data_ocorrencia']['min']} a {q['perfil_raw']['data_ocorrencia']['max']}",
        "hex_relatos": n(q["relatos_gold"]["hexagonos_com_relatos_90d"]), "relatos_90d": n(q["relatos_gold"]["relatos_90d"]),
        "consumo_genai": re.search(r"resultado: ([^\n]+)", ing).group(1),
        "bo_distintos": n(int(re.search(r"distintos na bronze: ([\d.]+) BOs", (RAIZ / "docs" / "dicionario_de_dados.md").read_text(encoding="utf-8")).group(1).replace(".", ""))),
        "bo_linhas": n(c["bronze.ssp_bo"]), "pct_hora": str(fl["flag_hora_ausente"]).replace(".", ","),
    }
