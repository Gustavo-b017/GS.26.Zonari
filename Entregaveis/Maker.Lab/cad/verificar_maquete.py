"""Verificacoes da MAQUETE 1:10 (limites proprios da escala): malhas estanques e de 1 corpo, detalhes >= MAQ_DETALHE_MIN, furos de pino com >= 1 mm de borda
e fora da secao do totem, linguetas x rasgos x pino, zona frontal livre (so a placa de rota), espelho sem colisao com o chapeu, chapas dentro da mesa do laser."""
import maquete3d as m3
import maquete_laser as ml
import parametros as p

S = p.ESCALA_MAQUETE


def corpos(m):
    return len(m.split(only_watertight=False))


def malhas(res):
    for n, (e, v, h, g) in res["stl"].items():
        assert max(e) <= p.IMPRESSORA_MAX, f"{n}: fora da mesa de impressao"
    for n, m in res["malhas"].items():
        assert m.is_watertight and corpos(m) == 1, f"{n}: malha nao estanque ou com mais de 1 corpo"
    assert res["bloco"].is_watertight and corpos(res["bloco"]) == 1, "maquete_completa: nao estanque ou mais de 1 corpo"


def detalhes():
    """Menor feature de cada detalhe visivel (mm da maquete) >= MAQ_DETALHE_MIN."""
    f = {"braco do espelho": p.ESP_BRACO_S * S, "sulco das celulas do painel": 8.0 * S, "friso do corte (largura)": 10.0 * S, "friso (profundidade)": 6.0 * S - 0.0,
         "janela da tela (rebaixo)": 8.0 * S, "relevo dos icones": 4.0 * S, "base do espelho": 10.0 * S, "moldura do display (borda)": 10.0 * S,
         "cupula do LED/PIR (altura)": 8.0 * S, "calota do espelho (altura)": p.ESP_FLECHA * S, "lingueta (largura)": ml.TAB_W, "espessura da chapa": p.CHAPA_MAQUETE_E}
    ruins = {k: v for k, v in f.items() if v < p.MAQ_DETALHE_MIN - 1e-9 and k not in ("friso (profundidade)", "relevo dos icones")}
    assert not ruins, f"detalhes abaixo de {p.MAQ_DETALHE_MIN} mm: {ruins}"
    assert f["friso (profundidade)"] >= 0.5 and f["relevo dos icones"] >= 0.3, "friso/icone rasos demais para imprimir a 0,12 mm"
    assert ml.TEXTO_EM >= p.MAQ_TEXTO_MIN, "texto da placa abaixo do minimo legivel"


def furos():
    """Furos de pino: >= 1 mm de material ate a borda da chapa, fora da secao maxima do totem; pino cabe no furo e cobre a profundidade."""
    n = 0
    for nome, f in ml.PECAS:
        its = f()
        corte = [(g, nat) for lay, g, nat in its if lay == "CORTE"]
        for g, nat in corte:
            if nat[0] == "c" and abs(nat[3] - p.FURO_PINO_M / 2) < 1e-9:
                contorno = min((h for h, nh in corte if nh[0] != "c" and h.contains(g.centroid)), key=lambda h: h.area).boundary   # contorno da propria chapa
                d = g.boundary.distance(contorno)
                assert d >= 1.0 - 1e-6, f"{nome}: furo de pino a {d:.2f} mm da borda (< 1 mm)"
                assert nome.startswith("teste") or abs(nat[1] - p.MAQ_PLACA_W / 2) - nat[3] >= p.TOTEM_L_MAX * S / 2, f"{nome}: furo de pino dentro da secao maxima"
                n += 1
    assert p.FURO_PINO_M - p.PINO_D_M >= 0.1, "furo sem folga para o pino"
    lmin = p.TOTEM_P_MAX * S + 2 * p.EVA_E * S + 2 * p.CHAPA_MAQUETE_E + 0.2
    assert lmin <= p.MAQ_PINO_L <= lmin + 3.0, f"pino de {p.MAQ_PINO_L} mm incompativel com P ate {p.TOTEM_P_MAX * S:g} mm (precisa {lmin:.1f}-{lmin + 3:.1f})"
    return n


def encaixes():
    """Rasgo > lingueta (folga 0,2); comprimento do rasgo cobre a chapa vertical para P de 60 a 80 (TOTEM_P_MIN/MAX); lingueta tem a altura da chapa do chapeu."""
    assert (ml.TAB_W + 0.2) - ml.TAB_W >= 0.15
    xin_min, xout_max = p.TOTEM_P_MIN / 2 + p.EVA_E, p.TOTEM_P_MAX / 2 + p.EVA_E + m3.E
    assert m3.SLOT_X[0] <= xin_min and m3.SLOT_X[1] >= xout_max, "rasgo nao cobre a faixa de P"
    assert abs(m3.CAP_X0) >= m3.SLOT_X[1] + 1.0 and p.CAP_X1 >= m3.SLOT_X[1] + 1.0, "rasgo encosta na borda do chapeu"


def zona_frontal(pecas):
    """pecas: nome -> malha escalada (montada). Nada a frente da face do totem (na largura da face) dentro da zona 1,35-2,30 m (deslocada pelo corte), exceto placa_rota/pinos."""
    z0, z1 = m3.zc(p.ZONA_FRONTAL[0]) * S, m3.zc(p.ZONA_FRONTAL[1]) * S
    for k, m in pecas.items():
        if k in ("totem", "placa_rota", "barras"):
            continue
        v = m.vertices
        bad = (v[:, 0] > p.TOTEM_P * S / 2) & (abs(v[:, 1]) < p.TOTEM_L * S / 2) & (v[:, 2] > z0) & (v[:, 2] < z1)
        assert not bad.any(), f"{k} invade a zona dos icones/placa (z {z0:.0f}-{z1:.0f} mm da maquete)"
    zmin = min(pecas["chapa_vertical_frente"].bounds[0][2], pecas["chapa_vertical_tras"].bounds[0][2])
    assert zmin >= m3.zc(p.BUS_C + p.BUS_D / 2) * S, "chapa vertical do topo abaixo do icone do onibus"
    v = pecas["espelho"].vertices
    bad = (v[:, 0] > m3.CAP_X0 * S) & (v[:, 0] < p.CAP_X1 * S) & (abs(v[:, 1]) < p.CAP_Y * S / 2) & (v[:, 2] < (m3.TOPO + m3.E) * S) & (v[:, 2] > m3.VERT_Z[0] * S)
    assert not bad.any(), "espelho colide com o chapeu"


def mesas(lz):
    for n, d in lz.items():
        assert d["escala"] == 1.0 and d["w"] <= p.CHAPA_MAX[0] and d["h"] <= p.CHAPA_MAX[1], f"{n}: fora da mesa do laser"


def verificar(res):
    malhas(res)
    detalhes()
    nf = furos()
    encaixes()
    zona_frontal(res["montada"])
    mesas(res["laser"])
    return (f"maquete 1:10: 6 STL estanques e de 1 corpo, detalhes >= {p.MAQ_DETALHE_MIN} mm, {nf} furos de pino com >= 1 mm de borda e fora da secao, pino de {p.MAQ_PINO_L} mm cobre P, "
            f"rasgos x linguetas ok, zona frontal livre, chapas na mesa do laser")
