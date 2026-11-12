"""REDESIGN (2/2): cunha do painel solar (23 graus), painel solar, aro/braco do espelho convexo, espelho.
Unidade superior; mesmas coordenadas locais de pecas_superior.py."""
import numpy as np
import trimesh
from trimesh import transformations as tf
import parametros as p
from geom import U, D, I, box, cyl, prisma_xz, transformar

XF = p.XF_SUP
from pecas_superior import Z_EL as Z_CX

A = np.radians(p.SOL_ANG)
LS = p.SOL_C + 2 * p.SOL_MARG                  # comprimento total da rampa
X1 = p.SOL_X1                                 # profundidade da cunha em X
W = p.SOL_L + 2 * p.SOL_MARG                   # largura da cunha em Y
ZB = p.SOL_ZB                                 # altura da borda de tras


def _roof(x):
    return p.SOL_HF + (X1 - x) * np.tan(A)


def _na_rampa(m, s):
    """Gira m (centrado na origem, x na rampa, z normal) e leva ao ponto s da rampa (coords da cunha)."""
    m = transformar(m, tf.rotation_matrix(A, [0, 1, 0]))
    m.apply_translation((s * np.cos(A), 0, ZB - s * np.sin(A)))
    return m


def cunha_solar():
    """Cunha oca (aberta embaixo) com bolsao do painel, janela passante e 2 pinos de parafuso. Origem local = (XF, 0, Z_CX)."""
    t = p.SOL_PAREDE
    ext = prisma_xz([(0, 0), (X1, 0), (X1, p.SOL_HF), (0, ZB)], -W / 2, W / 2)
    ri = lambda x: _roof(x) - p.SOL_TETO / np.cos(A)
    inner = prisma_xz([(t, -1), (X1 - t, -1), (X1 - t, ri(X1 - t)), (t, ri(t))], -W / 2 + t, W / 2 - t)
    pinos = [I(cyl(4, 100, c=(p.SOL_BOSS_X, sy * p.SOL_BOSS_Y, 50), n=24), ext) for sy in (-1, 1)]
    m = U(D(ext, inner), *pinos)
    s = LS / 2
    bolsao = _na_rampa(box((p.SOL_C + 2 * p.FOLGA, p.SOL_L + 2 * p.FOLGA, 2 * (p.SOL_E + 0.3))), s)
    janela = _na_rampa(box((p.SOL_C - 10, p.SOL_L - 10, 40)), s)
    pilotos = [cyl(p.M3_PILOTO / 2, 15, c=(p.SOL_BOSS_X, sy * p.SOL_BOSS_Y, 7), n=16) for sy in (-1, 1)]
    return D(m, bolsao, janela, *pilotos)


def painel_solar():
    """Volume do painel (3 W / 6 V) assentado no bolsao, rente ao topo da cunha."""
    return _na_rampa(box((p.SOL_C, p.SOL_L, p.SOL_E), c=(0, 0, -p.SOL_E / 2)), LS / 2)


# ---------------- espelho ----------------
S = p.ESP_LADO
YAW = np.radians(p.ESP_YAW)
RO = p.ESP_D / 2 + p.FOLGA + p.ESP_ARO_PAREDE
RI = p.ESP_D / 2 + p.FOLGA
U_DIR = np.array([np.sin(YAW), -S * np.cos(YAW), 0.0])      # do centro do aro para a parede
TIP = np.array([XF + 20.0, S * (p.EL_L / 2 + p.ESP_BASE_E + p.ESP_BRACO_L), p.ESP_DZ])
CENTRO = TIP - (RO - p.ESP_ARO_PAREDE / 2) * U_DIR
# eixo do aro: +X girado S*YAW em Z (para fora) e PITCH para baixo (rotacao em Y no referencial local, antes do yaw)
T_ARO = (tf.translation_matrix(CENTRO) @ tf.rotation_matrix(S * YAW, [0, 0, 1])
         @ tf.rotation_matrix(np.pi / 2 + np.radians(p.ESP_PITCH), [0, 1, 0]))
PROF = p.ESP_ARO_PROF


def espelho_moldura():
    """Aro (assento por tras + labio frontal) + braco + placa de base com 2 furos M3 na parede da caixa."""
    z0 = -PROF / 2
    aro = D(cyl(RO, PROF, n=48), cyl(RI, p.ESP_SEDE + 1, c=(0, 0, z0 - 1 + (p.ESP_SEDE + 1) / 2), n=48),
            cyl(p.ESP_D / 2 - 4, PROF + 2, n=48))
    aro = transformar(aro, T_ARO)
    yb = S * (p.EL_L / 2 + p.ESP_BASE_E / 2)
    base = box((30, p.ESP_BASE_E, 50), c=(XF + 20, yb, p.ESP_DZ))
    y0, y1 = S * (p.EL_L / 2 + p.ESP_BASE_E - 1), TIP[1]
    braco = box((p.ESP_BRACO_S, abs(y1 - y0), p.ESP_BRACO_S), c=(TIP[0], (y0 + y1) / 2, p.ESP_DZ))
    furos = [cyl(p.M3_FURO / 2, p.ESP_BASE_E + 2, c=(XF + dx, yb, dz + p.ESP_DZ), axis="y", n=16) for dx, dz in p.ESP_FUROS]
    return D(U(aro, base, braco), *furos)


def espelho():
    """Disco de acrilico espelhado convexo (calota) no assento do aro."""
    zf = p.ESP_SEDE - PROF / 2                          # plano do labio (coords do aro)
    r = p.ESP_D / 2
    rs = (r * r + p.ESP_FLECHA ** 2) / (2 * p.ESP_FLECHA)
    esfera = trimesh.creation.icosphere(subdivisions=4, radius=rs)
    esfera.apply_translation((0, 0, zf + p.ESP_FLECHA - rs))
    calota = I(esfera, cyl(r - 0.05, p.ESP_FLECHA + 1, c=(0, 0, zf + (p.ESP_FLECHA + 1) / 2 - 0.01)))
    disco = cyl(r - 0.05, p.ESP_DISCO_E, c=(0, 0, zf - p.ESP_DISCO_E / 2))
    return transformar(U(disco, calota), T_ARO)


def espelho_para_impressao():
    """Orientacao de impressao: placa de base na mesa (suportes sob o aro)."""
    return tf.rotation_matrix(-S * np.pi / 2, [1, 0, 0])
