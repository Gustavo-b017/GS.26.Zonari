"""Regras de triagem (referência em Python). Espelho exato do Main.xaml: 2 regras + registrar, mesma ordem. Toda execução começa do zero (portal limpo, status regravado).

Se mudar uma regra aqui, mude o If / Else If do For Each Excel Row no Main.xaml e vice-versa.
"""
import csv
import io

COLUNAS_SAIDA = ["relato_id", "bairro", "latitude", "longitude", "categoria", "data", "texto", "confirmacoes"]
COLUNAS_ENTRADA = ["data", "bairro", "categoria", "latitude", "longitude", "texto", "status", "protocolo"]

MIN_TEXTO = 15
DADO_PESSOAL = ["cpf", "telefone", "whats", "onze nove"]  # heurística: citação de dado pessoal, inclusive fone por extenso


def triar(linha: dict) -> str:
    """Decisão para uma linha, na ordem do robô (a primeira regra que bate vence).

    'REGISTRAR' = segue para o portal. Status/protocolo antigos da linha são ignorados.
    """
    texto = (linha.get("texto") or "").strip()
    if len(texto) < MIN_TEXTO:
        return "REVISAO: texto curto"
    if any(p in texto.lower() for p in DADO_PESSOAL):
        return "REVISAO: dado pessoal"
    return "REGISTRAR"


def processar(linhas: list[dict]):
    """Roda o robô sobre as linhas (dicts com COLUNAS_ENTRADA; status/protocolo vazios = limpo).

    O protocolo é ZN-NNNN sequencial a partir de 1 (o robô limpa o portal no início). Devolve (linhas, aprovados, contadores).
    """
    saida, aprovados = [], []
    cont = dict(lidos=0, aprovados=0, revisao=0)
    prox = 1
    for l in linhas:
        l = dict(l)
        cont["lidos"] += 1
        st = triar(l)
        if st == "REGISTRAR":
            reg = {c: (l[c] or "").strip() for c in ("bairro", "categoria", "data", "latitude", "longitude", "texto")}
            reg["relato_id"], reg["confirmacoes"] = f"ZN-{prox:04d}", 1
            prox += 1
            aprovados.append(reg)
            l["protocolo"], l["status"] = reg["relato_id"], "APROVADO"
            cont["aprovados"] += 1
        else:
            l["status"] = st
            cont["revisao"] += 1
        saida.append(l)
    return saida, aprovados, cont


def csv_texto(aprovados: list[dict]) -> str:
    """Mesmo CSV do botão exportar do portal: UTF-8 sem BOM, vírgula, LF, aspas só quando preciso."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUNAS_SAIDA)
    for a in aprovados:
        w.writerow([a[c] for c in COLUNAS_SAIDA])
    return buf.getvalue()


def resumo(cont: dict, saida: list[dict]) -> str:
    por = {}
    for l in saida:
        if l["status"].startswith("REVISAO"):
            por[l["status"]] = por.get(l["status"], 0) + 1
    linhas = [f"Lidos: {cont['lidos']}", f"Aprovados: {cont['aprovados']}", f"Revisao: {cont['revisao']}",
              "Revisao por motivo:", *[f"  - {m}: {n}" for m, n in sorted(por.items())]]
    return "\n".join(linhas) + "\n"
