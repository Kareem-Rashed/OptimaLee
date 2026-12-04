from parse import tokenize, parse_tokens


PALETTE = [
    "#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4",
    "#42d4f4", "#f032e6", "#9a6324", "#469990", "#800000",
    "#808000", "#000075", "#bfef45", "#fabed4", "#dcbeff",
]

LAYER_NAMES = {1: "M1 (east-west)", 2: "M2 (north-south)", 3: "M3 (east-west)"}


def esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def read_routes(path):
    routes = {}
    stats = {}
    current = None
    branch = None

    with open(path, "r") as file:
        for raw in file:
            parts = raw.split()
            if not parts:
                continue
            if parts[0] == "NET":
                current = parts[1]
                routes[current] = []
                branch = None
            elif parts[0] == "BRANCH":
                branch = []
                routes[current].append(branch)
            elif parts[0] == "END":
                branch = None
            elif parts[0] == "WL":
                stats[current] = (int(parts[1]), int(parts[3]))
            elif branch is not None and len(parts) == 3:
                branch.append((int(parts[0]), int(parts[1]), int(parts[2])))

    return routes, stats


def count_stats(branches):
    wl = 0
    vias = 0
    for branch in branches:
        for i in range(1, len(branch)):
            if branch[i][2] != branch[i - 1][2]:
                vias += 1
            else:
                wl += 1
    return wl, vias


def draw(file_path, routes_path):
    W, H, via_cost, blocked, nets = parse_tokens(tokenize(file_path))
    routes, stats = read_routes(routes_path)

    cell = max(14, min(32, 420 // max(W, 1)))
    margin = 30
    gap = 40
    title_h = 30
    panel_w = W * cell
    panel_h = H * cell

    legend_top = title_h + panel_h + 2 * margin
    legend_row = 20
    legend_h = (len(nets) + 3) * legend_row + 20

    total_w = margin + 3 * panel_w + 2 * gap + margin
    total_w = max(total_w, 520)
    total_h = legend_top + legend_h

    color = {}
    for i, (name, pins) in enumerate(nets):
        color[name] = PALETTE[i % len(PALETTE)]

    def panel_x(layer):
        return margin + (layer - 1) * (panel_w + gap)

    def cx(layer, x):
        return panel_x(layer) + x * cell + cell / 2

    def cy(y):
        return title_h + margin + (H - 1 - y) * cell + cell / 2

    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="{total_h}" '
               f'viewBox="0 0 {total_w} {total_h}" font-family="Helvetica, Arial, sans-serif">')
    out.append(f'<rect x="0" y="0" width="{total_w}" height="{total_h}" fill="white"/>')
    out.append(f'<text x="{margin}" y="20" font-size="15" font-weight="bold">'
               f'{esc(file_path.split("/")[-1])}: {W} x {H} grid, via cost {via_cost}</text>')

    for layer in (1, 2, 3):
        px = panel_x(layer)
        py = title_h + margin

        out.append(f'<text x="{px}" y="{py - 8}" font-size="13" font-weight="bold">'
                   f'{LAYER_NAMES[layer]}</text>')
        out.append(f'<rect x="{px}" y="{py}" width="{panel_w}" height="{panel_h}" '
                   f'fill="#fafafa" stroke="#333" stroke-width="1"/>')

        for x in range(W):
            out.append(f'<line x1="{cx(layer, x)}" y1="{py}" x2="{cx(layer, x)}" y2="{py + panel_h}" '
                       f'stroke="#e2e2e2" stroke-width="1"/>')
        for y in range(H):
            out.append(f'<line x1="{px}" y1="{cy(y)}" x2="{px + panel_w}" y2="{cy(y)}" '
                       f'stroke="#e2e2e2" stroke-width="1"/>')

        for x in range(W):
            out.append(f'<text x="{cx(layer, x)}" y="{py + panel_h + 12}" font-size="8" '
                       f'text-anchor="middle" fill="#888">{x}</text>')
        for y in range(H):
            out.append(f'<text x="{px - 4}" y="{cy(y) + 3}" font-size="8" '
                       f'text-anchor="end" fill="#888">{y}</text>')

        for (bx, by, bl) in sorted(blocked):
            if bl == layer:
                out.append(f'<rect x="{px + bx * cell}" y="{py + (H - 1 - by) * cell}" '
                           f'width="{cell}" height="{cell}" fill="#9e9e9e" stroke="#666" '
                           f'stroke-width="0.5"/>')

    wire_w = max(3, cell // 4)
    via_r = max(4, cell // 3)

    for name, pins in nets:
        c = color[name]
        for branch in routes.get(name, []):
            for i in range(1, len(branch)):
                ax, ay, al = branch[i - 1]
                bx, by, bl = branch[i]
                if al == bl:
                    out.append(f'<line x1="{cx(al, ax)}" y1="{cy(ay)}" x2="{cx(bl, bx)}" y2="{cy(by)}" '
                               f'stroke="{c}" stroke-width="{wire_w}" stroke-linecap="round"/>')

        for branch in routes.get(name, []):
            for i in range(1, len(branch)):
                ax, ay, al = branch[i - 1]
                bx, by, bl = branch[i]
                if al != bl:
                    for layer in (al, bl):
                        x0 = cx(layer, ax) - via_r
                        y0 = cy(ay) - via_r
                        out.append(f'<rect x="{x0}" y="{y0}" width="{2 * via_r}" height="{2 * via_r}" '
                                   f'fill="{c}" stroke="black" stroke-width="2"/>')

    pin_r = max(6, cell // 2 - 2)
    for name, pins in nets:
        c = color[name]
        for (x, y) in pins:
            out.append(f'<circle cx="{cx(1, x)}" cy="{cy(y)}" r="{pin_r}" fill="none" '
                       f'stroke="{c}" stroke-width="3"/>')
            out.append(f'<text x="{cx(1, x) + pin_r + 1}" y="{cy(y) - pin_r}" font-size="9" '
                       f'font-weight="bold" fill="{c}">{esc(name)}</text>')

    ly = legend_top
    lx = margin
    out.append(f'<text x="{lx}" y="{ly}" font-size="13" font-weight="bold">Nets</text>')
    ly += legend_row

    total_wl = 0
    total_vias = 0
    for name, pins in nets:
        branches = routes.get(name, [])
        if name in stats:
            wl, vias = stats[name]
        else:
            wl, vias = count_stats(branches)
        total_wl += wl
        total_vias += vias
        routed = "" if branches or len(pins) < 2 else "  (not routed)"
        out.append(f'<rect x="{lx}" y="{ly - 10}" width="14" height="10" fill="{color[name]}"/>')
        out.append(f'<text x="{lx + 20}" y="{ly}" font-size="11">'
                   f'<tspan font-weight="bold">{esc(name)}</tspan>'
                   f' | pins {len(pins)} | WL {wl} | vias {vias}{routed}</text>')
        ly += legend_row

    cost = total_wl + via_cost * total_vias
    out.append(f'<text x="{lx}" y="{ly}" font-size="11" font-weight="bold">'
               f'Total: WL {total_wl} | vias {total_vias} | cost {cost} (WL + {via_cost} x vias)</text>')
    ly += legend_row + 6

    out.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" fill="#9e9e9e" stroke="#666"/>')
    out.append(f'<text x="{lx + 18}" y="{ly}" font-size="11">block</text>')
    out.append(f'<rect x="{lx + 70}" y="{ly - 10}" width="12" height="12" fill="#ccc" '
               f'stroke="black" stroke-width="2"/>')
    out.append(f'<text x="{lx + 88}" y="{ly}" font-size="11">via (drawn on both layers it joins)</text>')
    out.append(f'<circle cx="{lx + 310}" cy="{ly - 4}" r="6" fill="white" stroke="#333" stroke-width="3"/>')
    out.append(f'<text x="{lx + 322}" y="{ly}" font-size="11">pin (M1)</text>')

    out.append('</svg>')
    return "\n".join(out)