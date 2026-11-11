"""Regras puras da casa: área de cobertura (São Paulo), origens, limite da foto e regra de revisão do OCR.
Sem FastAPI/SQLAlchemy."""

# lat_min, lat_max, lng_min, lng_max
BBOX_SP = (-24.01, -23.35, -46.83, -46.36)
ORIGENS_OCR = ("ocr_confirmado", "ocr_corrigido")
ORIGEM_DIGITADO = "digitado"
ORIGENS_CONFIRMAR = (*ORIGENS_OCR, ORIGEM_DIGITADO)  # aceitas em POST /confirmar
ORIGEM_MANUAL = "manual"
ORIGENS = (*ORIGENS_CONFIRMAR, ORIGEM_MANUAL)
LIMITE_IMAGEM_BYTES = 10 * 1024 * 1024
CAMPOS_OBRIGATORIOS = ("logradouro", "numero", "bairro", "cidade", "uf", "cep")
AVISO_OCR = "Endereço sugerido por OCR: exige confirmação ou correção do usuário em /api/casa/confirmar."


class ImagemInvalida(Exception):
    pass


class ImagemGrande(Exception):
    pass


class CoordenadaForaDeSP(ValueError):
    pass


def validar_origem(origem: str, permitidas: tuple[str, ...] = ORIGENS) -> str:
    if origem not in permitidas:
        raise ValueError(f"origem inválida: {origem}")
    return origem


def dentro_de_sp(lat: float, lng: float) -> bool:
    lat_min, lat_max, lng_min, lng_max = BBOX_SP
    return lat_min <= lat <= lat_max and lng_min <= lng <= lng_max


def validar_coordenada(lat: float, lng: float) -> None:
    if not dentro_de_sp(lat, lng):
        raise CoordenadaForaDeSP("Localização fora de São Paulo.")


def revisao(endereco: dict, confianca: float) -> tuple[bool, str]:
    """(revisao_reforcada, aviso): reforçada se confiança < 0,70 ou campo obrigatório vazio (mesma regra da Visão)."""
    vazios = [c for c in CAMPOS_OBRIGATORIOS if not (endereco or {}).get(c)]
    motivos = ([f"campo(s) vazio(s): {', '.join(vazios)}"] if vazios else []) + (["confiança baixa"] if confianca < 0.7 else [])
    return bool(motivos), AVISO_OCR + (f" Revisão reforçada ({'; '.join(motivos)})." if motivos else "")
