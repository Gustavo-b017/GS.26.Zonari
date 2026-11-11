"""Regras de triagem (referência em Python). Espelho exato do Main.xaml: mesmas regras, mesma ordem.

Se mudar uma regra aqui, mude a expressão correspondente no Main.xaml (sequence "Triar relatos") e vice-versa.
"""
import csv
import re

COLUNAS_SAIDA = ["relato_id", "bairro", "latitude", "longitude", "categoria", "data", "texto", "confirmacoes"]
COLUNAS_ENTRADA = ["carimbo_data_hora", "nome", "telefone", "cpf", "bairro", "categoria", "latitude", "longitude",
                   "texto", "status", "protocolo"]

MIN_TEXTO = 15
LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = -24.01, -23.35, -46.83, -46.36
FALHA = "FALHA NO ENVIO"

BAIRROS = ["BARRA FUNDA", "BELA VISTA", "BOM RETIRO", "BRAS", "CAMPO LIMPO", "CAPAO REDONDO", "CONSOLACAO",
           "GRAJAU", "IPIRANGA", "ITAIM BIBI", "ITAQUERA", "JABAQUARA", "JARDIM PAULISTA", "LAPA", "LIBERDADE",
           "MOOCA", "MORUMBI", "PERDIZES", "PINHEIROS", "REPUBLICA", "SANTA CECILIA", "SANTANA", "SANTO AMARO",
           "SE", "TATUAPE", "VILA MARIANA"]
CATEGORIAS = ["furto", "golpe digital", "iluminação", "outro", "perturbação", "roubo"]

ACENTOS = [("Á", "A"), ("À", "A"), ("Â", "A"), ("Ã", "A"), ("É", "E"), ("Ê", "E"), ("Í", "I"),
           ("Ó", "O"), ("Ô", "O"), ("Õ", "O"), ("Ú", "U"), ("Ç", "C")]
DADO_PESSOAL = ["cpf", "telefone", "whats", "onze nove"]  # heurística: citação de dado pessoal, inclusive fone por extenso
ALERTA = ["bandido", "matar", "matou", "assassino", "traficante", "vagabundo", "linchar", "ladrão"]
NUM_RE = r"[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?"  # o que Double.TryParse(Float, InvariantCulture) aceita (sem NaN/Infinity)


def norm_bairro(b) -> str:
    s = (b or "").strip().upper()
    for de, para in ACENTOS:
        s = s.replace(de, para)
    return s


def numero(s):
    """Retorna float ou None (mesmo critério do TryParse do robô)."""
    return float(s) if re.fullmatch(NUM_RE, s) else None


def triar(linha: dict, vistas: set) -> str:
    """Status de uma linha ainda não processada, na ordem do robô. 'REGISTRAR' = segue para o portal."""
    texto = (linha.get("texto") or "").strip()
    bairro = norm_bairro(linha.get("bairro"))
    categoria = (linha.get("categoria") or "").strip().lower()
    lat, lon = numero((linha.get("latitude") or "").strip()), numero((linha.get("longitude") or "").strip())
    baixo = texto.lower()
    if len(texto) < MIN_TEXTO:
        return "REVISAO: texto curto"
    if bairro not in BAIRROS:
        return "REVISAO: bairro invalido"
    if categoria not in CATEGORIAS:
        return "REVISAO: categoria invalida"
    if lat is None or lon is None or not (LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX):
        return "REVISAO: coordenada invalida"
    if any(p in baixo for p in DADO_PESSOAL):
        return "REVISAO: possivel dado pessoal"
    if any(p in baixo for p in ALERTA):
        return "REVISAO: palavra de alerta"
    if chave(linha) in vistas:
        return "DUPLICADO"
    return "REGISTRAR"


def chave(linha: dict) -> str:
    return norm_bairro(linha.get("bairro")) + "|" + (linha.get("texto") or "").strip().lower()


def processar(linhas: list[dict], enviar=lambda registro: True):
    """Roda o robô sobre as linhas (dicts com COLUNAS_ENTRADA; status/protocolo vazios = limpo).

    `enviar(registro)` simula o portal: devolve True/False (False = falha de envio). O protocolo é ZN-NNNN
    sequencial, começando depois do maior já gravado nas linhas (reexecução). Devolve (linhas atualizadas,
    registros aprovados, contadores).
    """
    saida, aprovados, vistas = [], [], set()
    cont = dict(lidos=0, aprovados=0, revisao=0, duplicados=0, falhas=0, pulados=0)
    prox = 1 + max([int(l["protocolo"][3:]) for l in linhas if (l.get("protocolo") or "").startswith("ZN-")] or [0])
    for l in linhas:
        l = dict(l)
        cont["lidos"] += 1
        atual = (l.get("status") or "").strip()
        if atual and atual != FALHA:
            cont["pulados"] += 1
            if atual == "APROVADO":
                vistas.add(chave(l))
            saida.append(l)
            continue
        st = triar(l, vistas)
        if st == "REGISTRAR":
            reg = dict(bairro=norm_bairro(l["bairro"]), categoria=l["categoria"].strip().lower(),
                       data=(l["carimbo_data_hora"] or "").strip().ljust(10)[:10].strip(),
                       latitude=l["latitude"].strip(), longitude=l["longitude"].strip(), texto=l["texto"].strip())
            if enviar(reg):
                reg["relato_id"], reg["confirmacoes"] = f"ZN-{prox:04d}", 1
                prox += 1
                aprovados.append(reg)
                l["protocolo"], st = reg["relato_id"], "APROVADO"
                vistas.add(chave(l))
                cont["aprovados"] += 1
            else:
                st = FALHA
                cont["falhas"] += 1
        elif st == "DUPLICADO":
            cont["duplicados"] += 1
        else:
            cont["revisao"] += 1
        l["status"] = st
        saida.append(l)
    return saida, aprovados, cont


def csv_texto(aprovados: list[dict]) -> str:
    """Mesmo CSV do botão exportar do portal: UTF-8 sem BOM, vírgula, LF, aspas só quando preciso."""
    import io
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
              f"Duplicados: {cont['duplicados']}", f"Falhas: {cont['falhas']}", f"Pulados: {cont['pulados']}",
              "Revisao por motivo:", *[f"  - {m}: {n}" for m, n in sorted(por.items())]]
    return "\n".join(linhas) + "\n"
