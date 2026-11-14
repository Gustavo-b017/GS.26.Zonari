"""Gera docs/dicionario_de_dados.md (+ um arquivo por camada) a partir do DuckDB REAL (DESCRIBE, contagens, exemplos).
Uso, em Entregaveis/Dados:  python relatorio/dicionario.py   (lê data/zonari.duckdb e data/relatorios/qualidade.json)"""
import json
import sys
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from descricoes import D, GRAO  # noqa: E402

DOCS = RAIZ / "docs"
CAMADAS = ("raw", "bronze", "silver", "gold")
ASCII = r"'^[ -~]+$'"  # exemplo sem caractere corrompido da fonte


def n(x) -> str:
    return f"{x:,}".replace(",", ".")


def exemplo(con, tabela: str, col: str, tipo: str) -> str:
    ordem = "_row_id" if "_row_id" in [c[0] for c in con.execute(f"DESCRIBE {tabela}").fetchall()] else col
    if tabela == "raw.ingest_log":
        ordem = "rowid"  # exemplos de uma mesma linha (senão cada coluna viria de uma aba diferente)
    filtro = f"AND regexp_matches({col}::VARCHAR, {ASCII})" if tipo == "VARCHAR" else ""
    r = con.execute(f"SELECT {col} FROM {tabela} WHERE {col} IS NOT NULL {filtro} ORDER BY {ordem} LIMIT 1 OFFSET 7").fetchone()
    if r is None:
        return "-"
    v = r[0]
    if col in ("latitude", "longitude") and tipo == "DOUBLE":
        v = f"{round(v, 1)} (arredondado)"  # nunca o ponto exato
    return str(v).replace("|", "\u00a6").replace("\n", " ")[:46 if col == "bo_id" else 34]  # | quebra tabela markdown: exibido como ¦


def tabela_md(con, t: str) -> str:
    desc = D[t]
    linhas = ["| coluna | tipo | descrição | origem / regra | exemplo |", "|---|---|---|---|---|"]
    for col, tipo, *_ in con.execute(f"DESCRIBE {t}").fetchall():
        d, o = desc[col]  # KeyError = coluna nova sem descrição (falha de propósito)
        linhas.append(f"| `{col}` | {tipo} | {d} | {o} | {exemplo(con, t, col, tipo)} |")
    cnt = con.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
    return f"### `{t}`\n\nLinhas na execução real: **{n(cnt)}**. Grão e chave: {GRAO[t]}\n\n" + "\n".join(linhas) + "\n"


def camada_md(con, camada: str, intro: str) -> str:
    ts = [r[0] for r in con.execute("SELECT table_schema||'.'||table_name FROM information_schema.tables "
                                    f"WHERE table_schema='{camada}' ORDER BY 1").fetchall()]
    return f"## Camada {camada}\n\n{intro}\n\n" + "\n".join(tabela_md(con, t) for t in ts)


INTRO = {
    "raw": "Dado como veio da fonte: tudo VARCHAR mais linhagem. Só a capital (`NOME_MUNICIPIO = 'S.PAULO'`). `LOGRADOURO` e `NUMERO_LOGRADOURO` nunca são lidos.",
    "bronze": "Tipagem, flags de qualidade (sinalizam, não resolvem) e dedup técnica (linha idêntica). Única camada com latitude e longitude.",
    "silver": "Dado confiável: dedup de negócio, sem linhas com flag bloqueante (data), sem coordenada, com categoria, período e célula H3 res 9.",
    "gold": "Pronta para uso do MVP e da IA: atenção por hexágono (estado atual), série mensal e nível por trimestre. Vocabulário de atenção, nunca de perigo.",
}


DOMINIOS = [("raw.ssp_bo", "desc_periodo", "período como a SSP informa (opcional)"), ("silver.ssp_bo", "categoria", "categoria do Zonari"),
            ("silver.ssp_bo", "periodo", "período derivado da hora"),
            ("gold.atencao_hexagono", "nivel_atencao", "estado atual: ver faixas abaixo"),
            ("gold.atencao_trimestral_hexagono", "nivel_atencao", "por trimestre, mesma regra")]


def dominios(con) -> str:
    linhas = ["| tabela.coluna | valores (linhas) | significado |", "|---|---|---|"]
    for t, c, sig in DOMINIOS:
        v = con.execute(f"SELECT coalesce({c}, '(nulo)'), count(*) FROM {t} GROUP BY 1 ORDER BY 2 DESC").fetchall()
        v = [(a, k) for a, k in v if a.isascii()] if len(v) > 12 else v  # texto corrompido da fonte não entra no dicionário
        linhas.append(f"| `{t}.{c}` | " + ", ".join(f"`{a}` ({n(k)})" for a, k in v) + f" | {sig} |")
    return "\n".join(linhas)


def principal(con, q: dict) -> str:
    cont = "\n".join(f"| `{t}` | {n(v)} |" for t, v in q["contagens"].items())
    flags = "\n".join(f"| `{f}` | {str(p).replace('.', ',')}% |" for f, p in q["flags_pct"]["bronze.ssp_bo"].items())
    sil = {r[0]: r[1] for r in con.execute("SELECT categoria, count(*) FROM silver.ssp_bo GROUP BY 1").fetchall()}
    per = {r[0]: r[1] for r in con.execute("SELECT periodo, count(*) FROM silver.ssp_bo GROUP BY 1").fetchall()}
    niv = con.execute("SELECT nivel_atencao, count(*), min(indice_atencao), max(indice_atencao) FROM gold.atencao_hexagono "
                      "GROUP BY 1 ORDER BY 3").fetchall()
    niv_md = "\n".join(f"| `{a}` | {n(b)} | {c} a {d} |" for a, b, c, d in niv)
    ing = '; '.join(f"{r['arquivo'].replace('SPDadosCriminais_', '').replace('.xlsx', '')}/{r['aba'].split('_')[0]} {n(r['linhas_lidas'])} lidas / {n(r['linhas_capital'])} da capital / {n(r['linhas_sem_localizacao'])} sem localização"
                    + ("" if r['status'] == 'ok' else f" (IGNORADA: {r['motivo']})") for r in q['raw_ingest_log'])
    dom = dominios(con)
    cob, rm = q['cobertura_silver'], q['removidos']['ssp_bo']
    por_ano = con.execute("SELECT year(data_ocorrencia), count(*) FROM silver.ssp_bo GROUP BY 1 ORDER BY 1").fetchall()
    bo_b = con.execute("SELECT count(DISTINCT bo_id) FROM bronze.ssp_bo").fetchone()[0]
    bo_rep = con.execute("SELECT count(*) FROM (SELECT bo_id FROM bronze.ssp_bo GROUP BY 1 HAVING count(*) > 1)").fetchone()[0]
    bo_max = con.execute("SELECT max(n) FROM (SELECT count(*) n FROM bronze.ssp_bo GROUP BY bo_id)").fetchone()[0]
    return f"""# Dicionário de dados: Zonari, pipeline de dados

Gerado por `relatorio/dicionario.py` a partir do DuckDB real (`DESCRIBE`, contagens e exemplos); nada vem do plano. Um arquivo DuckDB, um schema por camada. Execução de referência: SSP-SP, todos os anos do índice (capital) + 150 relatos FICTÍCIOS.

Detalhe por camada: [raw](dicionario_raw.md), [bronze](dicionario_bronze.md), [silver](dicionario_silver.md), [gold](dicionario_gold.md).

## Contagens reais (`qualidade.json`)

| tabela | linhas |
|---|---|
{cont}

`raw.ingest_log`: {ing}. Removidos: dedup técnica na bronze = {n(rm['dedup_tecnica_bronze'])} linhas; dedup de negócio na silver = {n(rm['dedup_negocio_silver'])}; descartados na silver por flag bloqueante de data = {n(rm['descartados_flags_silver'])}. Sem localização (descartados na raw, só contados): {n(q['sem_localizacao']['descartadas_raw'])} de {n(q['sem_localizacao']['capital'])} da capital. `bo_id` (delegacia, `num_bo` e `ano_bo` unidos por barra vertical) distintos na bronze: {n(bo_b)} BOs em {n(q['contagens']['bronze.ssp_bo'])} linhas; a linha é BO x natureza, então {n(bo_rep)} BOs aparecem em mais de uma linha (máximo {bo_max}).

## Cobertura temporal e deduplicação

`silver.ssp_bo.data_ocorrencia`: de {cob['min']} a {cob['max']} (data do fato, não do registro; BO registrado depois traz fato antigo). Linhas na silver por ano do fato: {', '.join(f"{a} = {n(c)}" for a, c in por_ano)}. A série mensal da gold começa em jan do ano do arquivo mais antigo; fato anterior a isso fica fora da linha do tempo (mas conta em `atencao_hexagono`).

Layouts entre anos (harmonizados em `raw.py`, mapa `ALIAS`): 2022 usa `CIDADE` e `DESCR_PERIODO`; 2023 em diante usa `NOME_MUNICIPIO` e `DESC_PERIODO`; 2022 vem com texto preenchido com espaços à direita (removidos). Aba sem coluna essencial é ignorada e registrada em `raw.ingest_log` (`status`, `motivo`).

Dedup técnica (bronze): linha idêntica (delegacia, `num_bo`, `ano_bo`, rubrica, natureza, data, hora, lat, lon, comparadas como texto) fica uma, a do arquivo mais recente. Dedup de negócio (silver, BO x natureza): o mesmo (delegacia, `num_bo`, `ano_bo`, rubrica, natureza) em mais de um arquivo fica só no arquivo mais recente (versão atualizada do BO); repetições dentro de um mesmo arquivo continuam.

## Flags de qualidade (`bronze.ssp_bo`, % das linhas)

BO sem localização utilizável (lat/lon nulos, zero, não numéricos ou fora da caixa de SP) nem entra: é descartado na raw e contado em `raw.ingest_log.linhas_sem_localizacao`. Bloqueantes (a linha não passa para a silver): `flag_data_ausente`, `flag_data_fora_intervalo` (antes de 2000 ou depois do fim do ano do arquivo; não depende do dia da execução). `flag_hora_ausente` não bloqueia (período `indefinido`). Relatos: `flag_data_ausente`, `flag_coord_ausente`, `flag_categoria_invalida`, `flag_texto_curto`, todas 0% (relatos gerados limpos).

| flag | % |
|---|---|
{flags}

## Categorias (`silver.ssp_bo.categoria`)

Regra em `zonari_dados/silver.py`, sobre `natureza_apurada` e `rubrica` sem acento e em minúsculas, na ordem:

| categoria | regra | linhas na silver |
|---|---|---|
| `furto` | natureza ou rubrica começa com `furto` | {n(sil.get('furto', 0))} |
| `roubo` | começa com `roubo`, ou natureza começa com `latroc` | {n(sil.get('roubo', 0))} |
| `contra_pessoa` | natureza em: lesao corporal dolosa, homicidio doloso, tentativa de homicidio, estupro, estupro de vulneravel, extorsao mediante sequestro, lesao corporal seguida de morte | {n(sil.get('contra_pessoa', 0))} |
| `outros` | todo o resto | {n(sil.get('outros', 0))} |

Export para a IA Generativa: só `furto`, `roubo` e `outro` (`contra_pessoa` e `outros` viram `outro`).

Períodos (`silver.ssp_bo.periodo`): {', '.join(f"{k} {n(v)}" for k, v in sorted(per.items()))}.

## Domínio dos campos categóricos (valores reais e linhas)

{dom}

## Regra do `nivel_atencao` (`gold.atencao_hexagono`)

`indice_atencao = bos_90d + relatos_90d`, janelas relativas à maior `data_ocorrencia` da silver (não a hoje). Nível:

- `baixo` se `indice_atencao = 0`, ou se `percent_rank` do índice < 0,5;
- `moderado` se `percent_rank` >= 0,5 e < 0,9;
- `elevado` se `percent_rank` >= 0,9 (top 10%).

| nível | hexágonos | faixa do índice |
|---|---|---|
{niv_md}

O nível é relativo (quantil), não absoluto: indica onde há mais registros, não prevê crime.

## Semente do MVP (`exportar_app`)

`score` = `percent_rank` de `indice_atencao_12m` (BOs + relatos em 365 dias) sobre todos os hexágonos, 4 casas; `nivel_atencao` pelos mesmos cortes (0,9 e 0,5) sobre o `score`; só hexágonos com `indice_atencao_12m` maior que 0. Colunas: `h3`, `score`, `nivel_atencao`, `bos_12m`, `bos_furto`, `bos_roubo`, `bos_contra_pessoa`, `bos_outros`, `total_relatos`, `bairro`.

## LGPD por coluna

`LOGRADOURO` e `NUMERO_LOGRADOURO` não existem em nenhuma tabela. `latitude`/`longitude` existem só em `raw.*` (texto) e `bronze.*`; da silver em diante só `h3_r9`. `bairro` é rótulo de região. Os relatos são fictícios, sem dado pessoal.
"""


def main():
    con = duckdb.connect(str(RAIZ / "data" / "zonari.duckdb"), read_only=True)
    q = json.loads((RAIZ / "data" / "relatorios" / "qualidade.json").read_text(encoding="utf-8"))
    DOCS.mkdir(exist_ok=True)
    (DOCS / "dicionario_de_dados.md").write_text(principal(con, q), encoding="utf-8")
    for c in CAMADAS:
        txt = camada_md(con, c, INTRO[c])
        (DOCS / f"dicionario_{c}.md").write_text(f"# Dicionário de dados: camada {c}\n\nVoltar: [índice](dicionario_de_dados.md).\n\n" + txt.split("\n", 1)[1], encoding="utf-8")
        print(c, "ok")


if __name__ == "__main__":
    main()
