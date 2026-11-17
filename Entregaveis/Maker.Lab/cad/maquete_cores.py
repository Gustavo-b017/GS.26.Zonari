"""Maquete 1:10 COLORIDA (prototipo virtual): as mesmas pecas de maquete3d.py (modo 'bloco', como no STL fundido) SEPARADAS, cada no com sua cor.
Saida: prototipo_virtual/maquete_colorida.glb (mm da maquete, z para cima, +X = frente/placa de rota). COMPONENTES e a fonte unica de cores, nos e legenda (a pagina le daqui)."""
import trimesh
from trimesh.visual.material import PBRMaterial

import maquete3d as m3
import parametros as p

# (id, nos do GLB, cor, existente?, nome, funcao em 1 linha). Existente = infraestrutura da SPTrans; novo = peca do redesign (cores da marca Zonari).
COMPONENTES = (
    ("totem", ("totem",), "#6b4a3a", True, "Totem SPTrans", "Perfil metálico marrom já existente na R. Cardoso de Almeida, 414."),
    ("base", ("base",), "#9a9a94", True, "Base", "Sapata plana da maquete, no lugar do piso chumbado."),
    ("icones", ("icones",), "#f2c230", True, "Ícones em relevo", "Cadeirante e ônibus do totem original, mantidos livres."),
    ("placa_rota", ("placa_rota",), "#1f6f4a", False, "Placa de rota", "MDF gravado na frente: parada e linhas, no lugar da folha de papel."),
    ("chapa_traseira", ("chapa_traseira",), "#17553a", False, "Chapa traseira", "Segura a caixa do display e prensa o totem junto da placa."),
    ("display", ("display", "tela_display"), "#2f3a36", False, "Display e-ink 7,5\"", "Mostra a previsão de chegada das linhas, a ~1,50 m do chão."),
    ("chapeu", ("chapeu_topo", "chapa_vertical_frente", "chapa_vertical_tras"), "#0f8a8a", False, "Chapéu", "U invertido no topo que sustenta a eletrônica sem furar o totem."),
    ("eletronica", ("eletronica_caixa",), "#6f4bb8", False, "Caixa eletrônica", "ESP32, carregador CN3791 e bateria 18650."),
    ("painel_solar", ("painel_solar",), "#1d3f8f", False, "Painel solar 23°", "Alimenta a eletrônica; inclinado pela latitude de São Paulo."),
    ("led", ("led", "led_ponto"), "#e8891c", False, "LED + PIR", "Luz apagada quase toda a noite; o PIR a acende quando alguém chega."),
    ("espelho", ("espelho",), "#aab7bd", False, "Espelho convexo", "Amplia a visão de quem vem por trás ou pela esquina."),
    ("pinos", ("pinos",), "#e0453a", False, "Pinos", "Arame Ø1 mm que prensa as chapas (barras M6 no tamanho real)."),
)
COR = {n: c[2] for c in COMPONENTES for n in c[1]}
NOS_ESPERADOS = tuple(n for c in COMPONENTES for n in c[1])
GLB = "maquete_colorida.glb"


def _rgba(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1.0]


def partes():
    """nome do no -> malha ja na escala da maquete (mesmas funcoes de maquete3d, modo bloco: folga 0)."""
    ch, d = m3.chapas(0.0, False), m3.mover(m3.transformar(m3.display(0.0), m3.ROT_LEIT), (0, 0, m3.Z_TELA))
    bruto = {"totem": m3.corpo(), "base": m3.base(), "icones": m3.icones(), "placa_rota": ch["placa_rota"], "chapa_traseira": ch["chapa_traseira"],
             "display": d, "tela_display": m3.tela(0.0), "chapeu_topo": ch["chapeu_topo"], "chapa_vertical_frente": ch["chapa_vertical_frente"],
             "chapa_vertical_tras": ch["chapa_vertical_tras"], "eletronica_caixa": m3.eletronica_caixa(), "painel_solar": m3.painel_solar(),
             "led": m3.led_corpo(), "led_ponto": m3.led_ponto(), "espelho": m3.espelho(), "pinos": m3.barras()}
    return {k: m3.escalar(v) for k, v in bruto.items()}


def cena():
    sc = trimesh.Scene()
    for nome, m in partes().items():
        cor = "#e9e8e1" if nome == "tela_display" else COR[nome]
        metal = 0.25 if nome in ("espelho", "pinos") else 0.05   # sem mapa de ambiente: metal alto fica preto
        m.visual = trimesh.visual.TextureVisuals(material=PBRMaterial(baseColorFactor=_rgba(cor), metallicFactor=metal, roughnessFactor=0.4 if metal > 0.2 else 0.75))
        sc.add_geometry(m, node_name=nome, geom_name=nome)
    return sc


def gerar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    cena().export(pasta / GLB)
    return pasta / GLB


def verificar(pasta):
    """GLB existe e traz todos os nos esperados, cada um com malha."""
    sc = trimesh.load(pasta / GLB)
    falta = [n for n in NOS_ESPERADOS if n not in sc.graph.nodes_geometry]
    assert not falta, f"GLB sem os nos: {falta}"
    return f"glb ok: {len(NOS_ESPERADOS)} nos, {(pasta / GLB).stat().st_size // 1024} kB"
