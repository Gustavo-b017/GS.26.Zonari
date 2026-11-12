"""Exporta STL e valida (watertight/manifold, caixa limite). LEIA-ME: leiame.py. Estimativas de tempo/peso aqui."""
import parametros as p

# material / impressao / suporte / precisa suporte, por peca (chave = dict de impressao)
INFO = {
    "abracadeira_frente": ("PETG (ou ASA, externa)", "4 paredes, 30%", "sem suporte (orelhas apoiadas na mesa)", False),
    "abracadeira_tras": ("PETG (ou ASA, externa)", "4 paredes, 30%", "sem suporte; bolsos sextavados de porca em ponte curta", False),
    "calco_poste": ("TPU 95A (ou borracha EPDM cortada a gabarito)", "3 paredes, 15% gyroid", "sem suporte; 1 STL = 1 meia-casca", False),
    "caixa_display": ("PETG (ou ASA, externa)", "4 paredes, 25% (reforcada)", "sem suporte (frente para cima); passagem do cabo flat em ponte curta", False),
    "moldura_display": ("PETG preto fosco", "3 paredes, 25%", "sem suporte (piso frontal na mesa, aro para cima)", False),
    "teste_encaixe": ("PETG preto fosco (o mesmo da moldura)", "3 paredes, 25%", "sem suporte (piso frontal na mesa)", False),
    "caixa_eletronica": ("PETG (ou ASA, externa)", "3 paredes, 20%", "sem suporte (frente para cima)", False),
    "suporte_solar_inclinado": ("PETG (ou ASA, externa)", "3 paredes, 20%", "SUPORTE sob o teto inclinado de 23 graus (arvore, so toca a peca)", True),
    "alojamento_led_pir": ("PETG (ou ASA, externa)", "3 paredes, 20%", "SUPORTE sob a aba de fixacao (ou imprimir de ponta-cabeca)", True),
    "moldura_espelho": ("PETG (ou ASA, externa)", "4 paredes, 30%", "SUPORTE sob o aro e o braco (aro inclinado 18 graus + giro 25 graus)", True),
}
DENS = {"calco_poste": 1.21}
CM3_H = 25.0   # vazao media efetiva (cm3/h de volume depositado) em FDM 0,2 mm, perfil padrao Bambu; +15% com suporte, +5% trajetos


def exportar_stl(pecas, pasta):
    linhas = []
    for nome, m in pecas.items():
        m.export(pasta / f"{nome}.stl")
        ok = m.is_watertight and m.is_winding_consistent and m.volume > 0
        ext = m.extents
        assert ok, f"{nome}: malha nao estanque"
        assert bool((ext <= p.IMPRESSORA_MAX).all()), f"{nome}: {ext.round(1)} excede {p.IMPRESSORA_MAX} mm (Bambu)"
        linhas.append((nome, ext, m.volume / 1000))
    return linhas


def horas(v, nome):
    return v / CM3_H * (1.15 if INFO[nome][3] else 1.05)


def gramas(v, nome):
    return v * DENS.get(nome, 1.27) * 0.85


def fmt_tempo(h):
    return f"{int(h)} h {int(round((h % 1) * 60)):02d} min"


def laser_min(d):
    """Estimativa MDF/acrilico 3 mm, laser 40 W: corte ~10 mm/s, gravacao raster ~10 mm2/s, +5 min de preparo."""
    return (d["corte_mm"] / 10 + d["grav_mm2"] / 10) / 60 + 5
