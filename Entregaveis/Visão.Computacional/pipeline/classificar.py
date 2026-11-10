"""Identifica a empresa/tipo do documento por palavras-chave no texto OCR (com tolerância a erro de OCR)."""
from difflib import SequenceMatcher

from pipeline.texto import norm

# (palavra-chave, peso). Nome da marca pesa mais; termos do domínio desempatam quando a marca é mal lida.
EMPRESAS = {
    "enel": {"tipo": "energia elétrica",
             "chaves": [("ENEL", 5), ("KWH", 2), ("UNIDADE CONSUMIDORA", 2), ("ENERGIA ELETRICA", 2),
                        ("DISTRIBUICAO", 1), ("INSTALACAO", 1), ("BANDEIRA TARIFARIA", 1)]},
    "sabesp": {"tipo": "água e esgoto",
               "chaves": [("SABESP", 5), ("AGUA E ESGOTO", 2), ("HIDROMETRO", 2), ("SANEAMENTO", 2),
                          ("LOCAL DE CONSUMO", 1), ("M3", 1), ("RGI", 1)]},
    "claro": {"tipo": "telecomunicações",
              "chaves": [("CLARO", 5), ("INTERNET", 1), ("FIBRA", 1), ("FATURA DIGITAL", 2),
                         ("DADOS DE COBRANCA", 1), ("SAC", 1), ("TV", 1)]},
}
LIMIAR = 3


def _presente(chave, texto, tokens):
    if chave in texto:
        return True
    if " " in chave or len(chave) < 4:
        return False
    return any(SequenceMatcher(None, chave, t).ratio() >= 0.8 for t in tokens)  # erro de 1 letra do OCR


def classificar(texto_ocr: str) -> dict:
    """Retorna {'empresa': chave|'desconhecida', 'tipo', 'confianca': 0-1, 'pontos': {empresa: pts}}."""
    t = norm(texto_ocr)
    tokens = set(t.replace(":", " ").replace(",", " ").split())
    pontos = {e: sum(p for k, p in cfg["chaves"] if _presente(k, t, tokens)) for e, cfg in EMPRESAS.items()}
    ordem = sorted(pontos.values(), reverse=True)
    melhor = max(pontos, key=pontos.get)
    if ordem[0] < LIMIAR:
        return {"empresa": "desconhecida", "tipo": None, "confianca": 0.0, "pontos": pontos}
    conf = min(1.0, ordem[0] / 8) * (1.0 if ordem[0] - ordem[1] >= 3 else 0.5)
    return {"empresa": melhor, "tipo": EMPRESAS[melhor]["tipo"], "confianca": round(conf, 2), "pontos": pontos}
