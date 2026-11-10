"""Validação de formato do endereço (CEP, UF, número, campos obrigatórios). Sem acesso a rede."""
import re

UFS = {"AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA", "PB", "PR", "PE",
       "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO"}
CEP_RE = re.compile(r"\b(\d{5})\s?-?\s?(\d{3})\b")
OBRIGATORIOS = ("logradouro", "numero", "cidade", "uf", "cep")


def normalizar_cep(cep: str) -> str:
    m = CEP_RE.fullmatch(cep.strip()) if cep else None
    return f"{m.group(1)}-{m.group(2)}" if m else ""


def validar(e: dict) -> list:
    """Lista de erros (vazia = válido). Mensagens em PT-BR, prontas para exibir ao usuário."""
    erros = []
    for k in OBRIGATORIOS:
        if not str(e.get(k, "")).strip():
            erros.append(f"campo obrigatório ausente: {k}")
    if e.get("cep") and not normalizar_cep(e["cep"]):
        erros.append("CEP inválido (use 00000-000)")
    if e.get("uf") and e["uf"].upper() not in UFS:
        erros.append("UF inválida")
    if e.get("numero") and not re.fullmatch(r"\d{1,5}|S/N", str(e["numero"]).strip().upper()):
        erros.append("número inválido (use dígitos ou S/N)")
    return erros
