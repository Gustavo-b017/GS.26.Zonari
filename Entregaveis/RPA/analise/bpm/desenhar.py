"""Gera .bpmn (BPMN 2.0 + bpmndi) e .png (matplotlib) a partir de modelos.py.

Uso: python desenhar.py   (requer matplotlib)
"""
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

from modelos import AS_IS, TO_BE

AQUI = Path(__file__).parent
X0, COLW, TW, TH, EV, GW = 70, 118, 106, 70, 34, 46  # x inicial, coluna, tarefa, evento, gateway
TOP = 34  # espaço do título dentro da pool


def lane_de(m, n):
    if n[1] == "errb":
        return lane_de(m, next(x for x in m["nos"] if x[0] == n[3]))
    return n[3]


def geometria(m):
    """dict id -> (x, y, w, h) topo-esquerdo; faixas y das lanes; largura e altura da pool."""
    ys, y = [], TOP
    for _, h in m["lanes"]:
        ys.append(y)
        y += h
    g = {}
    for n in m["nos"]:
        if n[1] == "errb":
            continue
        i, k, _, lane, col, dy = n
        w, h = {"task": (TW, TH), "xor": (GW, GW), "and": (GW, GW)}.get(k, (EV, EV))
        cx, cy = X0 + col * COLW + TW / 2, ys[lane] + m["lanes"][lane][1] / 2 + dy
        g[i] = (cx - w / 2, cy - h / 2, w, h)
    for n in m["nos"]:
        if n[1] == "errb":  # evento de limite na borda inferior da tarefa
            bx, by, bw, bh = g[n[3]]
            g[n[0]] = (bx + bw / 2 - EV / 2, by + bh - EV / 2, EV, EV)
    ncol = max(n[4] for n in m["nos"] if n[1] != "errb") + 1
    return g, ys, X0 + ncol * COLW + 10, y


def ponto(b, lado):
    x, y, w, h = b
    return {"r": (x + w, y + h / 2), "l": (x, y + h / 2), "t": (x + w / 2, y), "b": (x + w / 2, y + h)}[lado]


def caminho(g, a):
    o, d, _, so, en = a[:5]
    lift = a[5] if len(a) > 5 else 0
    (sx, sy), (tx, ty) = ponto(g[o], so), ponto(g[d], en)
    if so + en == "rl":
        mx = (sx + tx) / 2
        return [(sx, sy), (tx, ty)] if abs(sy - ty) < 1 else [(sx, sy), (mx, sy), (mx, ty), (tx, ty)]
    if so + en in ("rt", "rb"):
        return [(sx, sy), (tx, sy), (tx, ty)]
    if so + en in ("bl", "tl"):
        return [(sx, sy), (sx, ty), (tx, ty)]
    if so + en in ("bt", "tb"):
        my = (sy + ty) / 2
        return [(sx, sy), (tx, ty)] if abs(sx - tx) < 1 else [(sx, sy), (sx, my), (tx, my), (tx, ty)]
    if so + en == "tt":
        yy = min(sy, ty) - lift
        return [(sx, sy), (sx, yy), (tx, yy), (tx, ty)]
    raise ValueError(so + en)


def validar(m):
    ids = {n[0] for n in m["nos"]}
    ent, sai = {i: 0 for i in ids}, {i: 0 for i in ids}
    for a in m["arestas"]:
        assert a[0] in ids and a[1] in ids, a
        sai[a[0]] += 1
        ent[a[1]] += 1
    for n in m["nos"]:
        i, k = n[0], n[1]
        if k in ("start", "errb"):
            assert ent[i] == 0 and sai[i] == 1, i
        elif k == "end":
            assert sai[i] == 0 and ent[i] >= 1, i  # todo caminho termina em evento de fim
        else:
            assert ent[i] >= 1 and sai[i] >= 1, i
        if k == "xor" and sai[i] > 1:
            assert all(a[2] for a in m["arestas"] if a[0] == i), f"saída sem rótulo em {i}"


def bpmn_xml(m):
    g, ys, W, H = geometria(m)
    P, pool, E = m["processo"], m["pool"], "Err_" + m["arquivo"]
    inc, out = {}, {}
    for k, a in enumerate(m["arestas"]):
        out.setdefault(a[0], []).append(f"F{k}")
        inc.setdefault(a[1], []).append(f"F{k}")
    tag = {"start": "startEvent", "end": "endEvent", "task": "task", "xor": "exclusiveGateway",
           "and": "parallelGateway", "timer": "intermediateCatchEvent", "errb": "boundaryEvent"}
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL" '
         'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
         'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         f'id="Defs_{m["arquivo"]}" targetNamespace="http://zonari/rpa" exporter="desenhar.py" exporterVersion="1">',
         *([f'  <error id="{E}" name="Falha na leitura da planilha" errorCode="READ_FAIL"/>'] if any(n[1] == "errb" for n in m["nos"]) else []),
         f'  <collaboration id="Collab_{m["arquivo"]}">',
         f'    <participant id="{pool}" name="{escape(m["nome"])}" processRef="{P}"/>', '  </collaboration>',
         f'  <process id="{P}" isExecutable="false">', '    <laneSet id="Lanes">']
    for li, (nome, _) in enumerate(m["lanes"]):
        L.append(f'      <lane id="Lane{li}" name="{escape(nome)}">')
        L += [f'        <flowNodeRef>{n[0]}</flowNodeRef>' for n in m["nos"] if lane_de(m, n) == li]
        L.append('      </lane>')
    L.append('    </laneSet>')
    for n in m["nos"]:
        i, k, nome = n[0], n[1], escape(n[2])
        extra = ' gatewayDirection="Diverging"' if k in ("xor", "and") else ""
        extra += f' attachedToRef="{n[3]}" cancelActivity="true"' if k == "errb" else ""
        L.append(f'    <{tag[k]} id="{i}" name="{nome}"{extra}>')
        L += [f'      <incoming>{f}</incoming>' for f in inc.get(i, [])]
        L += [f'      <outgoing>{f}</outgoing>' for f in out.get(i, [])]
        if k == "timer":
            L.append('      <timerEventDefinition id="Timer_1"><timeCycle xsi:type="tFormalExpression">R/P1D</timeCycle></timerEventDefinition>')
        if k == "errb":
            L.append(f'      <errorEventDefinition id="ErrDef_1" errorRef="{E}"/>')
        L.append(f'    </{tag[k]}>')
    for k, a in enumerate(m["arestas"]):
        nm = f' name="{escape(a[2])}"' if a[2] else ""
        L.append(f'    <sequenceFlow id="F{k}"{nm} sourceRef="{a[0]}" targetRef="{a[1]}"/>')
    L += ['  </process>', '  <bpmndi:BPMNDiagram id="Diagram_1">',
          f'    <bpmndi:BPMNPlane id="Plane_1" bpmnElement="Collab_{m["arquivo"]}">',
          f'      <bpmndi:BPMNShape id="S_{pool}" bpmnElement="{pool}" isHorizontal="true"><dc:Bounds x="0" y="0" width="{W}" height="{H}"/></bpmndi:BPMNShape>']
    for li, (_, h) in enumerate(m["lanes"]):
        L.append(f'      <bpmndi:BPMNShape id="S_Lane{li}" bpmnElement="Lane{li}" isHorizontal="true"><dc:Bounds x="30" y="{ys[li]}" width="{W - 30}" height="{h}"/></bpmndi:BPMNShape>')
    for n in m["nos"]:
        x, y, w, h = g[n[0]]
        mk = ' isMarkerVisible="true"' if n[1] == "xor" else ""
        lab = "" if n[1] == "task" else f'<bpmndi:BPMNLabel><dc:Bounds x="{x - 30:.0f}" y="{y + h + 2:.0f}" width="{w + 60:.0f}" height="28"/></bpmndi:BPMNLabel>'
        L.append(f'      <bpmndi:BPMNShape id="S_{n[0]}" bpmnElement="{n[0]}"{mk}><dc:Bounds x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}"/>{lab}</bpmndi:BPMNShape>')
    for k, a in enumerate(m["arestas"]):
        pts = "".join(f'<di:waypoint x="{px:.0f}" y="{py:.0f}"/>' for px, py in caminho(g, a))
        L.append(f'      <bpmndi:BPMNEdge id="E_F{k}" bpmnElement="F{k}">{pts}</bpmndi:BPMNEdge>')
    L += ['    </bpmndi:BPMNPlane>', '  </bpmndi:BPMNDiagram>', '</definitions>']
    return "\n".join(L) + "\n"


def png(m, destino):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

    g, ys, W, H = geometria(m)
    fig = plt.figure(figsize=(W / 100, H / 100))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    C = dict(linha="#1f2937", lane="#f1f5f9", tarefa="#e0f2fe", gw="#fef3c7", fim="#fee2e2", ini="#dcfce7")
    ax.add_patch(Rectangle((0, 0), W, H, fc="white", ec=C["linha"], lw=1.6))
    ax.add_patch(Rectangle((0, 0), 30, H, fc="#e2e8f0", ec=C["linha"], lw=1.2))
    ax.text(15, H / 2, "Pool: " + m["nome"].split(":")[0], rotation=90, ha="center", va="center", fontsize=9, weight="bold")
    ax.text(W / 2 + 15, 17, m["nome"], ha="center", va="center", fontsize=13, weight="bold")
    for li, (nome, h) in enumerate(m["lanes"]):
        ax.add_patch(Rectangle((30, ys[li]), W - 30, h, fc=C["lane"] if li % 2 == 0 else "white", ec=C["linha"], lw=1))
        ax.text(46, ys[li] + h / 2, textwrap.fill(nome, 18 if h < 150 else 30), rotation=90, ha="center", va="center", fontsize=8.5, weight="bold")
    for a in m["arestas"]:
        p = caminho(g, a)
        for (x1, y1), (x2, y2) in zip(p[:-2], p[1:-1]):
            ax.plot([x1, x2], [y1, y2], color=C["linha"], lw=1.3, solid_capstyle="round")
        (x1, y1), (x2, y2) = p[-2], p[-1]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=C["linha"], lw=1.3, shrinkA=0, shrinkB=0))
        if a[2]:
            (x1, y1), (x2, y2) = p[0], p[1]
            horiz = abs(x2 - x1) >= abs(y2 - y1)
            lx, ly = (x1 + 6, y1 - 7) if horiz else (x1 + 6, y1 + (14 if y2 > y1 else -6))
            ax.text(lx, ly, a[2], fontsize=8.5, weight="bold", color="#b45309", ha="left", va="center")
    for n in m["nos"]:
        i, k, nome = n[0], n[1], n[2]
        x, y, w, h = g[i]
        cx, cy = x + w / 2, y + h / 2
        if k == "task":
            ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=7", fc=C["tarefa"], ec=C["linha"], lw=1.4))
            ax.text(cx, cy, "\n".join(textwrap.wrap(nome, 17, break_long_words=False)), ha="center", va="center", fontsize=7.8, linespacing=1.15)
            continue
        if k in ("xor", "and"):
            ax.add_patch(Polygon([(cx, y), (x + w, cy), (cx, y + h), (x, cy)], fc=C["gw"], ec=C["linha"], lw=1.4))
            d = 9
            if k == "xor":
                ax.plot([cx - d, cx + d], [cy - d, cy + d], color=C["linha"], lw=2)
                ax.plot([cx - d, cx + d], [cy + d, cy - d], color=C["linha"], lw=2)
            else:
                ax.plot([cx - d - 2, cx + d + 2], [cy, cy], color=C["linha"], lw=2.2)
                ax.plot([cx, cx], [cy - d - 2, cy + d + 2], color=C["linha"], lw=2.2)
            txt = "\n".join(textwrap.wrap(nome, 18))
            if any(a[0] == i and a[3] == "t" for a in m["arestas"]):  # topo ocupado pelo laço
                ax.text(cx - 6, y + h + 14, chr(10).join(textwrap.wrap(nome, 12)), ha="right", va="center", fontsize=8.2, weight="bold")
            else:
                ax.text(cx, y - 4, txt, ha="center", va="bottom", fontsize=8.2, weight="bold")
            continue
        ax.add_patch(Circle((cx, cy), w / 2, fc={"start": C["ini"], "end": C["fim"]}.get(k, "white"),
                            ec=C["linha"], lw=3.4 if k == "end" else 1.5))
        if k in ("timer", "errb"):
            ax.add_patch(Circle((cx, cy), w / 2 - 3.5, fc="none", ec=C["linha"], lw=1.1))
        if k == "timer":
            ax.add_patch(Circle((cx, cy), 8, fc="none", ec=C["linha"], lw=1))
            ax.plot([cx, cx, cx + 5], [cy - 6, cy, cy + 2], color=C["linha"], lw=1)
        if k == "errb":
            ax.add_patch(Polygon([(cx - 4, cy + 8), (cx - 1, cy - 1), (cx + 2, cy + 2), (cx + 5, cy - 9),
                                  (cx + 1, cy + 1), (cx - 2, cy - 2)], fc=C["linha"], ec=C["linha"]))
            ax.text(cx + EV / 2 + 4, cy + 4, "\n".join(textwrap.wrap(nome, 18)), ha="left", va="center", fontsize=8.2)
        else:
            ax.text(cx, cy + h / 2 + 3, "\n".join(textwrap.wrap(nome, 18)), ha="center", va="top", fontsize=8.2)
    fig.savefig(destino, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    for mod in (AS_IS, TO_BE):
        validar(mod)
        xml = bpmn_xml(mod)
        ET.fromstring(xml)  # bem-formado
        (AQUI / f"{mod['arquivo']}.bpmn").write_text(xml, encoding="utf-8")
        png(mod, AQUI / f"{mod['arquivo']}.png")
        print("ok", mod["arquivo"])
