"""Simula foto de celular: perspectiva + rotação, fundo de mesa, sombra, iluminação desigual, blur, ruído, JPEG."""
import cv2
import numpy as np

# nível -> (jitter dos cantos, rotação máx graus, intensidade da sombra, blur sigma, ruído sigma, qualidade jpeg)
NIVEIS = {
    "leve": (0.02, 3, 0.10, 0.6, 3, 90),
    "media": (0.05, 8, 0.25, 1.0, 6, 75),
    "forte": (0.07, 12, 0.40, 1.5, 10, 60),
}
CW, CH = 1500, 1950  # canvas da foto


def _fundo(rng):
    base = np.array(rng.choice([(70, 100, 140), (90, 90, 95), (60, 80, 110), (120, 150, 170)]), np.float32)
    ruido = cv2.GaussianBlur(rng.normal(0, 12, (CH, CW)).astype(np.float32), (0, 0), 6)[..., None]
    return np.clip(base + ruido * 3, 0, 255)


def fotografar(doc_bgr: np.ndarray, rng: np.random.Generator, nivel: str):
    """Devolve (jpeg_bytes, cantos_reais [4x2: sup-esq, sup-dir, inf-dir, inf-esq])."""
    jit, rot, sombra, blur, ruido, q = NIVEIS[nivel]
    h, w = doc_bgr.shape[:2]
    escala = rng.uniform(0.80, 0.88) * min(CW / w, CH / h)
    cx, cy = CW / 2 + rng.uniform(-30, 30), CH / 2 + rng.uniform(-30, 30)
    dw, dh = w * escala, h * escala
    ang = np.deg2rad(rng.uniform(-rot, rot))
    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
    base = np.array([[-dw, -dh], [dw, -dh], [dw, dh], [-dw, dh]]) / 2
    dst = (base @ R.T) + [cx, cy] + rng.uniform(-jit, jit, (4, 2)) * [dw, dh]
    dst = dst.astype(np.float32)
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    M = cv2.getPerspectiveTransform(src, dst)

    fundo = _fundo(rng)
    mask = cv2.warpPerspective(np.full((h, w), 255, np.uint8), M, (CW, CH))
    # sombra projetada do papel na mesa
    sm = cv2.GaussianBlur(np.roll(mask, (14, 18), (0, 1)), (0, 0), 14).astype(np.float32) / 255
    fundo *= (1 - 0.45 * sm)[..., None]
    papel = cv2.warpPerspective(doc_bgr, M, (CW, CH), flags=cv2.INTER_CUBIC).astype(np.float32)
    m = (cv2.GaussianBlur(mask, (0, 0), 1.0).astype(np.float32) / 255)[..., None]
    img = papel * m + fundo * (1 - m)

    # iluminação desigual: gradiente linear + mancha de sombra suave
    gx, gy = np.meshgrid(np.linspace(0, 1, CW), np.linspace(0, 1, CH))
    a = rng.uniform(0, 2 * np.pi)
    luz = 1 - sombra * (np.cos(a) * gx + np.sin(a) * gy + 1) / 2
    bx, by = rng.uniform(0.2, 0.8) * CW, rng.uniform(0.2, 0.8) * CH
    blob = np.exp(-(((np.arange(CW) - bx) ** 2)[None, :] + ((np.arange(CH) - by) ** 2)[:, None]) / (2 * 350 ** 2))
    luz *= 1 - sombra * 0.8 * blob
    img *= luz[..., None]

    img = cv2.GaussianBlur(img, (0, 0), blur)
    img += rng.normal(0, ruido, img.shape)
    img = np.clip(img, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q])
    return buf.tobytes(), dst
