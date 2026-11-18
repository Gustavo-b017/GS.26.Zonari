"""MAQUETE 1:10: gera fabricacao/maquete/. A UNICA peca fabricada e maquete_completa.stl; kit 3D, chapas a laser e teste de encaixe sao arquivos opcionais de reproducao, LEIA-ME."""
import numpy as np
from trimesh import transformations as tf

import maquete3d as m3
import maquete_laser as ml
import parametros as p
from exportar import laser_min
from geom import para_mesa
from laser_io import salvar

CM3_H, DENS = p.MAQ_CM3_H, 1.27 * 0.85
# peca do kit -> (chave em m3.pecas, matriz de orientacao para imprimir, precisa suporte)
KIT_3D = {"totem_maq": ("totem", None, False),
          "display_maq": ("display", tf.rotation_matrix(np.pi / 2, [0, 1, 0]), False),      # moldura (janela) para cima, costas na mesa
          "eletronica_maq": ("eletronica", None, True),                                      # suporte sob as abas da cunha solar
          "led_pir_maq": ("led", tf.rotation_matrix(np.pi, [1, 0, 0]), False),               # cupula para cima, face colada ao chapeu na mesa
          "espelho_maq": ("espelho", tf.rotation_matrix(np.pi / 2, [1, 0, 0]), True)}        # base na mesa, suporte sob o aro
MULT = {}


def horas(v, suporte):
    return v / CM3_H * (1.15 if suporte else 1.05)


def gramas(v):
    return v * DENS


def fmt(h):
    return f"{int(h)} h {int(round((h % 1) * 60)):02d} min"


def gerar(raiz):
    """-> dict com 'pasta', 'stl' (nome -> (extents, cm3, h, g)), 'laser' (nome -> metricas), 'bloco', 'pecas' (mundo, escalado, p/ render)."""
    pasta = raiz / "fabricacao" / "maquete"
    pasta.mkdir(parents=True, exist_ok=True)
    for f in pasta.iterdir():   # limpa so os arquivos gerados; subpastas (ex.: Prints.3D do dono) ficam intactas
        if f.is_file():
            f.unlink()
    kit = m3.pecas("kit")
    stl, malhas = {}, {}
    for nome, (k, T, sup) in KIT_3D.items():
        m = para_mesa(m3.escalar(kit[k]), T)
        assert m.is_watertight and m.volume > 0 and (m.extents <= p.IMPRESSORA_MAX).all(), f"{nome}: malha invalida"
        m.export(pasta / f"{nome}.stl")
        v = m.volume / 1000
        stl[nome] = (m.extents, v, horas(v, sup), gramas(v))
        malhas[nome] = m
    b = m3.monobloco()
    assert b.is_watertight and b.volume > 0 and (b.extents <= p.IMPRESSORA_MAX).all(), "monobloco invalido"
    bp = para_mesa(b)
    bp.export(pasta / "maquete_completa.stl")
    vb = bp.volume / 1000
    stl["maquete_completa"] = (bp.extents, vb, horas(vb, True), gramas(vb))
    lz = {n: salvar(n, f(), pasta, esp=p.CHAPA_MAQUETE_E) for n, f in ml.PECAS}
    res = {"pasta": pasta, "stl": stl, "laser": lz, "bloco": bp, "malhas": malhas, "montada": {k: m3.escalar(v) for k, v in kit.items()}}
    (pasta / "LEIA-ME.txt").write_text(leia_me(res), encoding="utf-8")
    return res


def _l3d(n, e, v, h, g):
    return f"  {n}.stl: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm | {v:.1f} cm3 | ~{fmt(h)}, ~{g:.0f} g (ESTIMATIVA +-40%)"


def tempos(res):
    """(horas do kit 3D, gramas do kit, horas do monobloco, gramas, minutos de laser com 2x das verticais)."""
    kit = [v for n, v in res["stl"].items() if n != "maquete_completa"]
    lz = sum(laser_min(d) * (2 if n.startswith("chapa_vertical") else 1) for n, d in res["laser"].items() if not n.startswith("teste"))
    return sum(v[2] for v in kit), sum(v[3] for v in kit), res["stl"]["maquete_completa"][2], res["stl"]["maquete_completa"][3], lz


def leia_me(res):
    S, E, st = p.ESCALA_MAQUETE, p.CHAPA_MAQUETE_E, res["stl"]
    hk, gk, hb, gb, lm = tempos(res)
    alt = (m3.Z_CAIXA_SUP + p.EL_A / 2 + p.SOL_ZB) * S
    t = ["MAQUETE 1:10 - Zonari (Maker Lab): a PECA FABRICADA e maquete_completa.stl (peca unica impressa em 3D). Gerado por cad/gerar.py; NAO editar a mao.", "",
         f"ESCALA {S:g} (1:10). Medidas e espacamentos reais x {S:g}. TOTEM ENCURTADO: removido o trecho {p.MAQUETE_CORTE_Z0 / 1000:.2f} a {p.MAQUETE_CORTE_Z1 / 1000:.2f} m "
         f"({(p.MAQUETE_CORTE_Z1 - p.MAQUETE_CORTE_Z0) * S:.0f} mm na maquete); sobra um toco de {p.MAQUETE_CORTE_Z0 * S:.0f} mm marcado por um FRISO (ranhura) e a base plana {p.MAQ_BASE[0]:.0f} x {p.MAQ_BASE[1]:.0f} x {p.MAQ_BASE[2]:.0f} mm.",
         f"Do sanduiche para cima tudo em escala e com as distancias reais. Altura final da maquete: ~{alt:.0f} mm (totem {m3.TOPO * S:.0f} mm + conjunto superior). Totem macico, icones (onibus, cadeirante) em relevo de 0,4 mm.", "",
         "PECA FABRICADA (unica): MAQUETE_COMPLETA.STL, impressa em 3D (versao totalmente 3D do totem finalizado, tudo fundido, chapas inclusas; imprimir com SUPORTE):",
         _l3d("maquete_completa", *st["maquete_completa"]),
         "A atividade aceita um unico processo de fabricacao (impressao 3D ou laser); a equipe usa so a impressao 3D.", "",
         "ARQUIVOS OPCIONAIS (publicados para reproducao/montagem; NAO sao fabricados nesta entrega):",
         "  Kit de pecas 3D (PETG/PLA, 0,12 mm, bico 0,4, 2 perimetros; detalhe minimo 0,8 mm):"]
    t += [_l3d(n, *v) for n, v in st.items() if n != "maquete_completa"]
    t += ["  Orientacao ja nos STL: display_maq com a janela para cima (sem suporte); eletronica_maq e espelho_maq com SUPORTE (cunha solar; aro do espelho); led_pir_maq com a cupula para cima.",
          f"  Chapas a laser opcionais, espessura {E:g} mm (acrilico, MDF ou papelao ~1-1,5 mm; area util {p.CHAPA_MAX[0]:.0f}x{p.CHAPA_MAX[1]:.0f}; gravar primeiro, cortar depois):"]
    for n, d in res["laser"].items():
        q = " | CORTAR 2x (frente e tras)" if n.startswith("chapa_vertical") else ""
        t.append(f"    {n}.dxf/.svg: {d['w']:.1f} x {d['h']:.1f} mm | corte {d['corte_mm']:.0f} mm, gravacao {d['grav_mm2']:.1f} mm2 | ~{laser_min(d):.0f} min{q}")
    t += ["", f"TEMPOS (ESTIMATIVAS): FABRICADO: maquete_completa ~{fmt(hb)} (~{gb:.0f} g). Opcionais, nao fabricados: kit 3D ~{fmt(hk)} (~{gk:.0f} g) | chapas a laser ~{lm:.0f} min (com 2 chapas verticais e 5 min de preparo por arquivo).",
          "", f"PINOS: 8x arame/clipe de O{p.PINO_D_M:g} mm cortado a {p.MAQ_PINO_L:g} mm (substitui as barras M6x{p.BARRA_L:g}); furos O{p.FURO_PINO_M:g} mm a +-{p.BARRA_Y * S:g} mm do eixo, FORA da secao do totem (+-{p.TOTEM_L_MAX * S / 2:g} mm), a {p.MAQ_PLACA_W / 2 - p.BARRA_Y * S - p.FURO_PINO_M / 2:.1f} mm da borda da chapa. Dobrar as pontas com alicate ou usar uma gota de cola.",
          f"Chapas: a maquete usa {p.MAQ_PLACA_W:g} mm de largura (real 300 mm x 1:10 = 30 mm, alargada para o pino ficar com >= 1 mm de borda). Texto da placa de rota: altura >= {p.MAQ_TEXTO_MIN:g} mm (o real escalado ficaria em ~1,05-1,4 mm; aumentado e empilhado numero/destino).",
          f"Folga de EVA ({p.EVA_E * S:g} mm) entre chapas e totem ja esta no CAD; na maquete e a folga do pino. Linguetas e rasgos derivam da espessura da chapa.", "",
          "MONTAGEM DO KIT (opcional, so para quem reproduzir; a peca fabricada ja vem montada):",
          "  1) Cortar teste_encaixe_maq: a lingueta deve entrar no rasgo sem forcar e o arame passar no furo; ajustar CHAPA_MAQUETE_E se preciso.",
          "  2) Imprimir o kit e cortar as chapas; colar display, led_pir, eletronica e espelho; encaixar as chapas verticais no chapeu, vestir no totem_maq e passar os pinos.",
          f"  3) Conferir: icones livres, placa de rota na zona da folha, conjunto superior acima dos icones, centro da tela a {m3.Z_TELA * S:.0f} mm da base da maquete (1,50 m real menos o trecho removido).", "",
          "FOTOS (salvar em campo/prototipo/, opcionais: a impressao pelo aluno foi dispensada): maquete_completa.jpg (a peca fabricada), no_totem.jpg (maquete ao lado da foto do totem).", "",
          "PROTOTIPO VIRTUAL [DECIDIDO 2026-11-17]: A impressao pelo aluno foi dispensada pelo professor (2026-11-17): a entrega e o arquivo maquete_completa.stl; o Maker Lab imprime conforme a disponibilidade. A mesma maquete, colorida e com simulacao do display, fica em prototipo_virtual/prototipo_virtual.html (abre por duplo clique, offline).", ""]
    return "\n".join(t)
