"""Checagens baratas do redesign no totem (sanduiche de chapas): furos das barras fora da secao maxima, barras e chapas cobrem a faixa de secao suportada,
zona frontal (folha + icones) livre exceto a placa de rota, chapeu sem colisao com o espelho, chapas dentro das mesas (laser e impressora)."""
import laser
import parametros as p


def furos_fora_da_secao():
    """Todo furo M6 (barra) das chapas fica a |y| > TOTEM_L_MAX/2 + raio + 1 mm do eixo do totem, e a mais de 5 mm da borda da chapa."""
    n = 0
    for nome, f in (("placa_rota", laser.placa_rota), ("chapa_traseira", laser.chapa_traseira), ("chapa_vertical_topo", laser.chapa_vertical_topo)):
        for lay, g, nat in f():
            if nat[0] == "c" and abs(nat[3] - p.M6_FURO / 2) < 1e-6:
                d = abs(nat[1] - p.PLACA_W / 2)
                assert d - nat[3] - 1.0 >= p.TOTEM_L_MAX / 2, f"{nome}: furo da barra a {d:.1f} mm do eixo entra na secao maxima"
                assert p.PLACA_W / 2 - d - nat[3] >= 5.0, f"{nome}: furo da barra a menos de 5 mm da borda"
                n += 1
    return n


def zona_frontal(partes):
    """Nenhum vertice das unidades a frente da face do totem (x > P/2, na largura da face) dentro de ZONA_FRONTAL; so a placa de rota entra (e as barras, fora da largura da face)."""
    z0, z1 = p.ZONA_FRONTAL
    for k, (m, _) in partes.items():
        if not k.startswith(("leit/", "sup/")) or k.startswith("leit/placa_"):
            continue
        v = m.vertices
        bad = (v[:, 0] > p.TOTEM_P / 2) & (abs(v[:, 1]) < p.TOTEM_L / 2) & (v[:, 2] > z0) & (v[:, 2] < z1)
        assert not bad.any(), f"{k} invade a zona dos icones/folha na face frontal ({z0:.0f}-{z1:.0f} mm): z {v[bad, 2].min():.0f}-{v[bad, 2].max():.0f}"
    for k in ("sup/chapa_vertical_frente", "sup/chapa_vertical_tras"):
        zmin = partes[k][0].bounds[0][2]
        assert zmin >= p.BUS_C + p.BUS_D / 2, f"{k} desce a {zmin:.0f} mm: abaixo do topo do circulo do onibus"


def placa_e_chapeu(red):
    """Placa de rota na face frontal dentro de PLACA_Z0..Z1 e da largura da mesa; o espelho nao encosta no chapeu nem nas chapas verticais."""
    b = red["leit/placa_rota"][0].bounds
    assert b[0][2] >= p.PLACA_Z0 - 0.01 and b[1][2] <= p.FOLHA_Z1 and b[0][0] >= p.TOTEM_P / 2, "placa de rota fora da zona permitida"
    for k in ("sup/espelho_moldura", "sup/espelho"):
        v = red[k][0].vertices
        bad = (v[:, 0] > p.CAP_X0) & (v[:, 0] < p.CAP_X1) & (abs(v[:, 1]) < p.CAP_Y / 2) & (v[:, 2] > p.VERT_Z0) & (v[:, 2] < p.TOTEM_A + p.CAP_E + 0.5)
        assert not bad.any(), f"{k} colide com o chapeu/chapas verticais"


def mesas(lz):
    """Chapas de laser sem reducao de escala e dentro da mesa; cada STL ja e conferido contra IMPRESSORA_MAX em exportar."""
    for n, d in lz.items():
        assert d["escala"] == 1.0 and d["w"] <= p.CHAPA_MAX[0] + 1e-6 and d["h"] <= p.CHAPA_MAX[1] + 1e-6, f"{n}: nao cabe na mesa do laser {p.CHAPA_MAX}"


def verificar(red, lz):
    n = furos_fora_da_secao()
    zona_frontal(red)
    placa_e_chapeu(red)
    mesas(lz)
    return (f"sanduiche: {n} furos M6 fora da secao maxima (|y| >= {p.BARRA_Y - p.M6_FURO / 2:.1f} mm), barras M6x{p.BARRA_L:.0f} cobrem P {p.TOTEM_P_MIN:.0f}-{p.TOTEM_P_MAX:.0f} e chapas de {p.PLACA_W:.0f} mm "
            f"cobrem L {p.TOTEM_L_MIN:.0f}-{p.TOTEM_L_MAX:.0f}; zona frontal {p.ZONA_FRONTAL[0]:.0f}-{p.ZONA_FRONTAL[1]:.0f} mm livre (so a placa de rota); chapas dentro das mesas")
