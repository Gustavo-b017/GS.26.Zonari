"""Regras de triagem de relatos (referência em Python, espelho exato do robô UiPath).

Cada função tem um equivalente em Workflows/*.xaml; manter os dois em sincronia.
"""
import csv
import re
import unicodedata
from datetime import datetime

COLUNAS_SAIDA = ["relato_id", "bairro", "latitude", "longitude", "categoria", "data", "texto", "confirmacoes"]
COLUNAS_ENTRADA = ["carimbo_data_hora", "nome", "telefone", "cpf", "bairro", "categoria", "latitude", "longitude", "texto"]

CPF_RE = r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}"
TEL_RE = r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}"
CPF_MASK = "***.***.***-**"
TEL_MASK = "(**) *****-****"
NUM_RE = r"-?[0-9]+(\.[0-9]+)?"

CONFIG = {  # espelha Data/Config/Config.csv
    "min_caracteres": "15",
    "lat_min": "-24.01", "lat_max": "-23.35",
    "lon_min": "-46.83", "lon_max": "-46.36",
    "tentativas_leitura": "3",
}

BAIRROS = ["BARRA FUNDA", "BELA VISTA", "BOM RETIRE", "BRAS", "CAMPO LIMPO", "CAPAO REDONDO", "CONSOLACAO",
           "GRAJAU", "IPIRANGA", "ITAIM BIBI", "ITAQUERA", "JABAQUARA", "JARDIM PAULISTA", "LAPA", "LIBERDADE",
           "MOOCA", "MORUMBI", "PERDIZES", "PINHEIROS", "REPUBLICA", "SANTA CECILIA", "SANTANA", "SANTO AMARO",
           "SE", "TATUAPE", "VILA MARIANA"]
CATEGORIAS = ["furto", "golpe digital", "iluminação", "outro", "perturbação", "roubo"]
ALERTA = ["bandido", "matar", "matou", "assassino", "traficante", "vagabundo", "ladrao", "linchar"]


def sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def mascarar(texto: str) -> str:
    """LGPD: colapsa espaços, mascara CPF e depois telefone."""
    t = re.sub(r"\s+", " ", texto or "").strip()
    t = re.sub(CPF_RE, CPF_MASK, t)
    return re.sub(TEL_RE, TEL_MASK, t)


def normalizar_bairro(b: str) -> str:
    return re.sub(r"\s+", " ", sem_acento((b or "").strip())).upper()


def normalizar_texto(t: str) -> str:
    """Chave de duplicidade: sem acento, minúsculo, só [a-z0-9] separados por 1 espaço."""
    return re.sub(r"[^a-z0-9]+", " ", sem_acento(t).lower()).strip()


def dentro_de_sp(lat: float, lon: float, cfg=CONFIG) -> bool:
    return (float(cfg["lat_min"]) <= lat <= float(cfg["lat_max"])
            and float(cfg["lon_min"]) <= lon <= float(cfg["lon_max"]))


def triar(carimbo, bairro, categoria, lat, lon, texto_mascarado, cfg=CONFIG, bairros=BAIRROS,
          categorias=CATEGORIAS, alerta=ALERTA) -> dict:
    """Retorna campos normalizados + motivo ('' = aprovado). Carimbo inválido levanta ValueError."""
    r = {"texto": texto_mascarado}
    r["bairro"] = normalizar_bairro(bairro)
    r["categoria"] = (categoria or "").strip().lower()
    r["latitude"] = (lat or "").strip().replace(",", ".")
    r["longitude"] = (lon or "").strip().replace(",", ".")
    r["data"] = datetime.strptime((carimbo or "").strip(), "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d")
    tn = normalizar_texto(texto_mascarado)
    r["chave"] = r["bairro"] + "|" + tn
    motivo = ""
    coord_ok = all(re.fullmatch(NUM_RE, v) for v in (r["latitude"], r["longitude"]))  # igual ao robô: só -?dígitos[.dígitos]
    if coord_ok:
        la, lo = float(r["latitude"]), float(r["longitude"])
    if len(texto_mascarado) < int(cfg["min_caracteres"]):
        motivo = "texto vazio ou curto"
    elif r["bairro"] not in bairros:
        motivo = "bairro invalido"
    elif r["categoria"] not in categorias:
        motivo = "categoria invalida"
    elif not coord_ok:
        motivo = "coordenada invalida"
    elif not dentro_de_sp(la, lo, cfg):
        motivo = "coordenada fora de sao paulo"
    elif any(p in tn for p in alerta):
        motivo = "palavra de alerta"
    r["motivo"] = motivo
    return r


def processar(linhas: list[dict], cfg=CONFIG):
    """linhas = dicts com COLUNAS_ENTRADA. Retorna (aprovados, revisao, lidos); dicts com COLUNAS_SAIDA (+motivo)."""
    aprovados, revisao, indice = [], [], {}
    for l in linhas:
        texto = mascarar(l.get("texto"))  # LerRelatos: nome/telefone/cpf nunca passam daqui
        try:
            r = triar(l.get("carimbo_data_hora"), l.get("bairro"), l.get("categoria"),
                      l.get("latitude"), l.get("longitude"), texto, cfg)
            ok, motivo = r["motivo"] == "", r["motivo"]
        except Exception:
            r = {"bairro": (l.get("bairro") or "").strip(), "categoria": (l.get("categoria") or "").strip(),
                 "latitude": (l.get("latitude") or "").strip(), "longitude": (l.get("longitude") or "").strip(),
                 "data": "", "texto": texto, "chave": ""}
            ok, motivo = False, "erro de processamento"
        if ok and r["chave"] in indice:
            aprovados[indice[r["chave"]]]["confirmacoes"] += 1
        elif ok:
            indice[r["chave"]] = len(aprovados)
            aprovados.append({"relato_id": f"rpa-{len(aprovados) + 1:04d}", **{k: r[k] for k in COLUNAS_SAIDA[1:7]},
                              "confirmacoes": 1})
        else:
            revisao.append({"relato_id": f"rev-{len(revisao) + 1:04d}", **{k: r[k] for k in COLUNAS_SAIDA[1:7]},
                            "confirmacoes": 1, "motivo": motivo})
    return aprovados, revisao, len(linhas)


def escrever_csv(caminho, linhas, colunas):
    """Só o texto e o motivo vão entre aspas (igual ao robô); separador vírgula, LF, UTF-8 sem BOM."""
    def q(v):
        return '"' + str(v).replace('"', '""') + '"'
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write(",".join(colunas) + "\n")
        for l in linhas:
            f.write(",".join(q(l[c]) if c in ("texto", "motivo") else str(l[c]) for c in colunas) + "\n")


def montar_resumo(lidos, aprovados, revisao, cabecalho=()):
    por_motivo = {}
    for r in revisao:
        por_motivo[r["motivo"]] = por_motivo.get(r["motivo"], 0) + 1
    total_conf = sum(a["confirmacoes"] for a in aprovados)
    linhas = ["ZONARI - TRIAGEM DE RELATOS (RPA)", *cabecalho, "Status: OK",
              f"Relatos lidos: {lidos}",
              f"Relatos aprovados (unicos): {len(aprovados)}",
              f"Duplicados agrupados: {total_conf - len(aprovados)}",
              f"Total de confirmacoes: {total_conf}",
              f"Enviados para revisao: {len(revisao)}",
              "Revisao por motivo:",
              *[f"  - {m}: {n}" for m, n in sorted(por_motivo.items())],
              f"Erros de processamento: {por_motivo.get('erro de processamento', 0)}"]
    return "\n".join(linhas) + "\n"


def ler_csv(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
