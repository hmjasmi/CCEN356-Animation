"""
Dijkstra's Link-State (LS) Routing Algorithm - Manim Community animation
for Hamad Yahya's CCEN 356 Computer Networks course (Chapter 5, Lecture 15,
Section 5.2.1, slides 15-27: 6-node topology u,v,w,x,y,z, exact link costs,
iterative N'/D(v),p(v) table, least-cost-path tree, and forwarding table at u).

Visually consistent with /workspace/encap-manim/encap_scene.py,
/workspace/ch2-dns-manim/dns_scene.py, and /workspace/ch3-tcp-udp-manim/tcp_udp_scene.py
(9:16 vertical, 1080x1920, 30 fps, dark #070f1d palette, Inter + JetBrains Mono,
strict sequential FadeOut/FadeIn transitions - zero Transform/ReplacementTransform).

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 routing_scene.py DijkstraRoutingScene
"""

from manim import *
import numpy as np

# ----------------------------------------------------------------------------
# Output configuration (exact CCEN 356 series match)
# ----------------------------------------------------------------------------
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_color = "#070f1d"

# ----------------------------------------------------------------------------
# Palette (exact CCEN 356 series palette)
# ----------------------------------------------------------------------------
BG = "#070f1d"
AMBER = "#fcbe06"        # title, source node u, key callouts
AMBER_SOFT = "#f3bd20"
CORAL = "#f45f44"        # min-cost selection circle / highlight
BLUE = "#36a8f0"         # probed edges, relaxed/updated distance cells
TEAL = "#2da99f"         # secondary accents
GREEN = "#2ecc71"        # completion
MINT = "#34d399"         # settled N' nodes & shortest-path tree edges
MUTED = "#a4acbf"        # secondary labels
SLATE = "#253650"        # panel borders & dividers
TEXT = "#f1f5f9"         # primary text
PANEL_FILL = "#0b1526"   # panel / card fill
NODE_FILL = "#102038"    # idle router node fill
LINK_IDLE = "#334766"    # idle topology link
PILL_DARK = "#0f1c32"    # subtle dark chip fill

SANS = "Inter"
MONO = "JetBrains Mono"

# Z-indices (strict layering)
PANEL_Z = 1
WIRE_Z = 4
WIRE_HL_Z = 10
COST_Z = 16
NODE_Z = 22
LABEL_Z = 30
OVERLAY_Z = 45
PROGRESS_Z = 80

TOTAL_DURATION = 24.0

# ----------------------------------------------------------------------------
# Layout coordinates (9.0 x 16.0 Manim units)
# ----------------------------------------------------------------------------
GRAPH_Y = 3.55
GRAPH_W = 8.30
GRAPH_H = 4.35

TABLE_Y = -1.10
TABLE_W = 8.30
TABLE_H = 4.15

CARD_Y = -5.55
CARD_W = 8.30
CARD_H = 3.55

NODE_R = 0.34

# Exact 6-node topology from Lecture 15 slides 16-27
NODE_POS = {
    "u": np.array([-3.20, 3.15, 0.0]),
    "v": np.array([-1.30, 4.18, 0.0]),
    "x": np.array([-1.30, 2.08, 0.0]),
    "w": np.array([ 1.25, 4.18, 0.0]),
    "y": np.array([ 1.25, 2.08, 0.0]),
    "z": np.array([ 3.20, 3.15, 0.0]),
}

# Exact 10 undirected edges & costs from Lecture 15 slides 16-27
EDGES = [
    ("u", "v", 2, np.array([-2.40, 3.84, 0.0]), False),
    ("u", "w", 5, np.array([-0.95, 4.97, 0.0]), True),   # curved arc over top
    ("u", "x", 1, np.array([-2.40, 2.44, 0.0]), False),
    ("v", "x", 2, np.array([-1.63, 3.13, 0.0]), False),
    ("v", "w", 3, np.array([-0.02, 4.44, 0.0]), False),
    ("x", "w", 3, np.array([-0.02, 3.13, 0.0]), False),
    ("x", "y", 1, np.array([-0.02, 1.80, 0.0]), False),
    ("w", "y", 1, np.array([ 1.58, 3.13, 0.0]), False),
    ("w", "z", 5, np.array([ 2.40, 3.84, 0.0]), False),
    ("y", "z", 2, np.array([ 2.40, 2.44, 0.0]), False),
]

# Table column x-positions
COL_X = {
    "step": -3.72,
    "nset": -2.62,
    "v":    -1.32,
    "w":    -0.14,
    "x":     1.04,
    "y":     2.22,
    "z":     3.40,
}

ROW_Y = [0.04, -0.50, -1.04, -1.58, -2.12, -2.66]

# Verified Dijkstra rows (Lecture 15 slides 16-26)
# Each row: (step_str, n_prime_str, {col: (text, highlight_mode)})
# highlight_mode: "normal" | "improved" | "inf"
DIJKSTRA_ROWS = [
    ("0", "u",      {"v": ("2,u", "normal"), "w": ("5,u", "normal"), "x": ("1,u", "normal"), "y": ("∞", "inf"),      "z": ("∞", "inf")}),
    ("1", "ux",     {"v": ("2,u", "normal"), "w": ("4,x", "improved"),                        "y": ("2,x", "improved"), "z": ("∞", "inf")}),
    ("2", "uxy",    {"v": ("2,u", "normal"), "w": ("3,y", "improved"),                                                   "z": ("4,y", "improved")}),
    ("3", "uxyv",   {                        "w": ("3,y", "normal"),                                                     "z": ("4,y", "normal")}),
    ("4", "uxyvw",  {                                                                                                    "z": ("4,y", "normal")}),
    ("5", "uxyvwz", {}),
]


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def edge_key(a, b):
    return tuple(sorted((a, b)))


def make_edge_mobject(a, b, curved=False, color=LINK_IDLE, stroke_width=2.6, opacity=1.0):
    pa = NODE_POS[a]
    pb = NODE_POS[b]
    if curved:
        p0 = pa + np.array([0.05, NODE_R - 0.01, 0.0])
        p3 = pb + np.array([-0.08, NODE_R - 0.01, 0.0])
        p1 = np.array([-2.35, 5.20, 0.0])
        p2 = np.array([0.30, 5.20, 0.0])
        mob = CubicBezier(p0, p1, p2, p3, stroke_color=color, stroke_width=stroke_width, stroke_opacity=opacity)
    else:
        vec = pb - pa
        unit = vec / np.linalg.norm(vec)
        start = pa + unit * (NODE_R + 0.02)
        end = pb - unit * (NODE_R + 0.02)
        mob = Line(start, end, stroke_color=color, stroke_width=stroke_width, stroke_opacity=opacity)
    mob.set_z_index(WIRE_Z)
    return mob


def make_tree_arrow(src, dst, color=MINT):
    """Directional shortest-path tree edge with crisp arrowhead."""
    pa = NODE_POS[src]
    pb = NODE_POS[dst]
    vec = pb - pa
    unit = vec / np.linalg.norm(vec)
    start = pa + unit * (NODE_R + 0.03)
    end = pb - unit * (NODE_R + 0.04)
    arr = Arrow(
        start, end,
        buff=0.0,
        color=color,
        stroke_width=4.4,
        max_tip_length_to_length_ratio=0.16,
        tip_length=0.20,
    )
    arr.set_z_index(WIRE_HL_Z + 2)
    return arr


def make_cost_badge(cost, pos, color=TEXT, border=SLATE):
    bg = RoundedRectangle(
        corner_radius=0.09, width=0.34, height=0.28,
        stroke_color=border, stroke_width=1.1,
        fill_color=PANEL_FILL, fill_opacity=0.96,
    ).move_to(pos)
    txt = mono(str(cost), 13, color, BOLD).move_to(bg)
    bg.set_z_index(COST_Z)
    txt.set_z_index(COST_Z + 1)
    return VGroup(bg, txt)


def make_router_node(name, pos, stroke_color=BLUE, fill_color=NODE_FILL, text_color=TEXT, glow=False):
    parts = []
    if glow:
        halo = Circle(
            radius=NODE_R + 0.09,
            stroke_color=stroke_color, stroke_width=2.0, stroke_opacity=0.45,
            fill_color=stroke_color, fill_opacity=0.14,
        ).move_to(pos).set_z_index(NODE_Z - 1)
        parts.append(halo)
    circ = Circle(
        radius=NODE_R,
        stroke_color=stroke_color, stroke_width=2.8 if glow else 2.2,
        fill_color=fill_color, fill_opacity=1.0,
    ).move_to(pos).set_z_index(NODE_Z)
    lbl = mono(name, 20, text_color, BOLD).move_to(circ).set_z_index(NODE_Z + 1)
    parts.extend([circ, lbl])
    return VGroup(*parts)


def make_phase_pill(text, color):
    t = mono(text, 12.5, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.18, width=max(4.6, t.width + 0.54), height=0.38,
        stroke_color=color, stroke_width=1.5,
        fill_color=PANEL_FILL, fill_opacity=0.96,
    )
    bg.move_to([0.0, 6.14, 0.0])
    t.move_to(bg)
    bg.set_z_index(LABEL_Z)
    t.set_z_index(LABEL_Z + 1)
    return VGroup(bg, t)


def make_nset_badge(text, color=MINT):
    t = mono(text, 11.5, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.10, width=max(1.55, t.width + 0.28), height=0.30,
        stroke_color=color, stroke_width=1.2,
        fill_color=PILL_DARK, fill_opacity=0.96,
    )
    bg.move_to([GRAPH_W / 2 - 0.24, GRAPH_Y + GRAPH_H / 2 - 0.30, 0.0], aligned_edge=RIGHT)
    t.move_to(bg)
    bg.set_z_index(LABEL_Z)
    t.set_z_index(LABEL_Z + 1)
    return VGroup(bg, t)


def make_min_circle(col_key, row_idx, color=CORAL):
    box = RoundedRectangle(
        corner_radius=0.14, width=0.88, height=0.38,
        stroke_color=color, stroke_width=2.4,
        fill_color=color, fill_opacity=0.14,
    ).move_to([COL_X[col_key], ROW_Y[row_idx], 0.0])
    box.set_z_index(OVERLAY_Z)
    return box


def build_table_row(row_idx):
    step_s, nset_s, cells = DIJKSTRA_ROWS[row_idx]
    y = ROW_Y[row_idx]
    row_g = VGroup()

    st = mono(step_s, 14, MUTED, BOLD).move_to([COL_X["step"], y, 0.0]).set_z_index(LABEL_Z)
    ns = mono(nset_s, 14, MINT if row_idx > 0 else AMBER, BOLD).move_to([COL_X["nset"], y, 0.0]).set_z_index(LABEL_Z)
    row_g.add(st, ns)

    for col_k, (val_str, mode) in cells.items():
        if mode == "improved":
            pill = RoundedRectangle(
                corner_radius=0.09, width=0.82, height=0.34,
                stroke_color=BLUE, stroke_width=1.1,
                fill_color=BLUE, fill_opacity=0.16,
            ).move_to([COL_X[col_k], y, 0.0]).set_z_index(LABEL_Z - 1)
            txt = mono(val_str, 14.5, BLUE, BOLD).move_to([COL_X[col_k], y, 0.0]).set_z_index(LABEL_Z)
            row_g.add(pill, txt)
        elif mode == "inf":
            txt = mono(val_str, 15, "#60708c", NORMAL).move_to([COL_X[col_k], y, 0.0]).set_z_index(LABEL_Z)
            row_g.add(txt)
        else:
            txt = mono(val_str, 14.5, TEXT, NORMAL).move_to([COL_X[col_k], y, 0.0]).set_z_index(LABEL_Z)
            row_g.add(txt)

    return row_g


def build_inspector(title, title_color, badge_text, badge_color, mode, payload, caption):
    """Build interior content of bottom Inspector Card (static outer box stays fixed)."""
    card_top = CARD_Y + CARD_H / 2
    card_bot = CARD_Y - CARD_H / 2
    card_left = -CARD_W / 2
    card_right = CARD_W / 2

    hdr = sans(title, 16, title_color, BOLD)
    hdr.move_to([card_left + 0.30, card_top - 0.38, 0.0], aligned_edge=LEFT).set_z_index(LABEL_Z + 1)

    p_lab = sans(badge_text, 11.5, BG if badge_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(
        corner_radius=0.14, width=max(1.30, p_lab.width + 0.34), height=0.32,
        stroke_width=0, fill_color=badge_color if badge_color != MUTED else SLATE, fill_opacity=1.0,
    )
    p_bg.move_to([card_right - 0.30, card_top - 0.38, 0.0], aligned_edge=RIGHT)
    p_lab.move_to(p_bg)
    p_bg.set_z_index(LABEL_Z)
    p_lab.set_z_index(LABEL_Z + 1)
    pill = VGroup(p_bg, p_lab)

    mid_y = CARD_Y - 0.02
    if mode == "idle":
        l1 = mono("D(v) = min( D(v),  D(w) + c(w,v) )", 15, BLUE, BOLD).move_to([0.0, mid_y + 0.24, 0.0])
        l2 = sans("Global link-state topology known to all routers  ·  Compute shortest paths from u", 12.5, MUTED).move_to([0.0, mid_y - 0.26, 0.0])
        mid = VGroup(l1, l2).set_z_index(LABEL_Z + 1)
    elif mode == "formulas":
        # payload = list of (formula_str, color)
        rows = VGroup()
        for fstr, col in payload:
            t = mono(fstr, 13.5, col, BOLD if col in (BLUE, MINT, AMBER, CORAL) else NORMAL)
            bg = RoundedRectangle(
                corner_radius=0.11, width=min(7.65, max(5.6, t.width + 0.44)), height=0.46,
                stroke_color=col, stroke_width=1.2,
                fill_color=PILL_DARK, fill_opacity=0.95,
            )
            t.move_to(bg)
            rows.add(VGroup(bg, t))
        rows.arrange(DOWN, buff=0.14).move_to([0.0, mid_y, 0.0]).set_z_index(LABEL_Z + 1)
        mid = rows
    elif mode == "init_chips":
        # payload = list of (top_str, bot_str, col)
        chips = VGroup()
        for top_s, bot_s, col in payload:
            bg = RoundedRectangle(
                corner_radius=0.12, width=2.25, height=0.86,
                stroke_color=col, stroke_width=1.6,
                fill_color=PILL_DARK, fill_opacity=0.96,
            )
            t1 = mono(top_s, 14.5, col, BOLD).move_to(bg.get_center() + UP * 0.16)
            t2 = sans(bot_s, 10.5, MUTED).move_to(bg.get_center() + DOWN * 0.18)
            chips.add(VGroup(bg, t1, t2))
        chips.arrange(RIGHT, buff=0.22).move_to([0.0, mid_y, 0.0]).set_z_index(LABEL_Z + 1)
        mid = chips
    elif mode == "fwd_table":
        # Forwarding table at router u (Slide 27): dst -> outgoing link
        entries = [
            ("v", "(u, v)", MINT,  "direct"),
            ("x", "(u, x)", AMBER, "direct"),
            ("y", "(u, x)", BLUE,  "via x"),
            ("w", "(u, x)", BLUE,  "via x"),
            ("z", "(u, x)", BLUE,  "via x"),
        ]
        chips = VGroup()
        for dst, link_s, col, note in entries:
            bg = RoundedRectangle(
                corner_radius=0.12, width=1.42, height=1.18,
                stroke_color=col, stroke_width=1.8,
                fill_color=PILL_DARK, fill_opacity=0.98,
            )
            d_txt = mono(f"dst {dst}", 12, MUTED, BOLD).move_to(bg.get_center() + UP * 0.34)
            l_txt = mono(link_s, 15, col, BOLD).move_to(bg.get_center() + DOWN * 0.02)
            n_txt = sans(note, 10, TEXT if col == MINT else MUTED).move_to(bg.get_center() + DOWN * 0.36)
            chips.add(VGroup(bg, d_txt, l_txt, n_txt))
        chips.arrange(RIGHT, buff=0.15).move_to([0.0, mid_y, 0.0]).set_z_index(LABEL_Z + 1)
        mid = chips
    else:
        mid = VGroup()

    cap = sans(caption, 12.5, MUTED).move_to([0.0, card_bot + 0.34, 0.0]).set_z_index(LABEL_Z + 1)
    return VGroup(hdr, pill, mid, cap)


class DijkstraRoutingScene(Scene):
    def construct(self):
        def now():
            return float(self.renderer.time)

        def hold_until(target_t):
            dt = target_t - now()
            if dt >= (1.0 / 30.0) - 1e-4:
                # Round to exact frame count so total duration lands on 24.000s
                frames = max(1, int(round(dt * 30.0)))
                self.wait(frames / 30.0)

        def swap_many(pairs, fo=3/30, fi=3/30):
            """Strict sequential FadeOut -> FadeIn across UI elements (zero Transform!)."""
            olds = [o for o, _ in pairs]
            news = [n for _, n in pairs]
            self.play(*[FadeOut(o) for o in olds], run_time=fo)
            for o in olds:
                self.remove(o)
            self.play(*[FadeIn(n) for n in news], run_time=fi)
            return news

        # --------------------------------------------------------------------
        # 1. Static Header
        # --------------------------------------------------------------------
        title = sans("DIJKSTRA'S LINK-STATE ROUTING", 25, AMBER, BOLD).move_to([0.0, 7.22, 0.0]).set_z_index(LABEL_Z)
        subtitle = sans("Ch. 5 Control Plane  ·  Least-Cost Path from Router u", 14, MUTED).move_to([0.0, 6.72, 0.0]).set_z_index(LABEL_Z)
        self.add(title, subtitle)

        phase_pill = make_phase_pill("LINK-STATE ROUTING  ·  DIJKSTRA'S ALGORITHM", AMBER)
        self.add(phase_pill)

        # --------------------------------------------------------------------
        # 2. Central Network Graph Panel (Lecture 15 slides 16-27)
        # --------------------------------------------------------------------
        graph_panel = RoundedRectangle(
            corner_radius=0.22, width=GRAPH_W, height=GRAPH_H,
            stroke_color=SLATE, stroke_width=1.5,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0.0, GRAPH_Y, 0.0]).set_z_index(PANEL_Z)

        graph_lbl = mono("NETWORK TOPOLOGY  ·  6 ROUTERS, 10 LINKS", 10.5, MUTED).move_to(
            [-GRAPH_W / 2 + 0.28, GRAPH_Y + GRAPH_H / 2 - 0.30, 0.0], aligned_edge=LEFT
        ).set_z_index(LABEL_Z)

        nset_badge = make_nset_badge("N' = { }", MUTED)
        self.add(graph_panel, graph_lbl, nset_badge)

        edge_mobs = {}
        cost_mobs = {}
        for a, b, cost, cpos, curved in EDGES:
            k = edge_key(a, b)
            em = make_edge_mobject(a, b, curved=curved, color=LINK_IDLE, stroke_width=2.6)
            cb = make_cost_badge(cost, cpos)
            edge_mobs[k] = em
            cost_mobs[k] = cb
            self.add(em, cb)

        node_mobs = {}
        for name, pos in NODE_POS.items():
            if name == "u":
                nm = make_router_node(name, pos, stroke_color=AMBER, fill_color="#1d2418", text_color=AMBER, glow=True)
            else:
                nm = make_router_node(name, pos, stroke_color="#4a6388", fill_color=NODE_FILL, text_color=TEXT, glow=False)
            node_mobs[name] = nm
            self.add(nm)

        # --------------------------------------------------------------------
        # 3. Live Dijkstra Distance Table Panel
        # --------------------------------------------------------------------
        table_panel = RoundedRectangle(
            corner_radius=0.20, width=TABLE_W, height=TABLE_H,
            stroke_color=SLATE, stroke_width=1.5,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0.0, TABLE_Y, 0.0]).set_z_index(PANEL_Z)

        hdr_y = 0.64
        headers = [
            ("Step",      COL_X["step"], MUTED),
            ("N'",        COL_X["nset"], AMBER),
            ("D(v),p(v)", COL_X["v"],    TEXT),
            ("D(w),p(w)", COL_X["w"],    TEXT),
            ("D(x),p(x)", COL_X["x"],    TEXT),
            ("D(y),p(y)", COL_X["y"],    TEXT),
            ("D(z),p(z)", COL_X["z"],    TEXT),
        ]
        hdr_group = VGroup()
        for htxt, hx, hcol in headers:
            hdr_group.add(mono(htxt, 12.2, hcol, BOLD).move_to([hx, hdr_y, 0.0]).set_z_index(LABEL_Z))

        hdr_line = Line(
            [-TABLE_W / 2 + 0.22, 0.36, 0.0],
            [ TABLE_W / 2 - 0.22, 0.36, 0.0],
            stroke_color=BLUE, stroke_width=1.6, stroke_opacity=0.85,
        ).set_z_index(PANEL_Z + 1)

        row_dividers = VGroup()
        for idx in range(5):
            dy = (ROW_Y[idx] + ROW_Y[idx + 1]) / 2.0
            row_dividers.add(Line(
                [-TABLE_W / 2 + 0.24, dy, 0.0],
                [ TABLE_W / 2 - 0.24, dy, 0.0],
                stroke_color=SLATE, stroke_width=0.9, stroke_opacity=0.55,
            ).set_z_index(PANEL_Z + 1))

        self.add(table_panel, hdr_group, hdr_line, row_dividers)

        # --------------------------------------------------------------------
        # 4. Bottom Inspector Card (static frame + swappable interior)
        # --------------------------------------------------------------------
        card_box = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.97,
        ).move_to([0.0, CARD_Y, 0.0]).set_z_index(PANEL_Z)
        self.add(card_box)

        inspector = build_inspector(
            "Link-State Shortest-Path Computation", AMBER,
            "Section 5.2.1", BLUE,
            "idle", None,
            "Lecture 15  ·  Kurose & Ross 9th ed.  ·  Iterative greedy relaxation",
        )
        self.add(inspector)

        # --------------------------------------------------------------------
        # 5. Bottom Flat Rectangle Progress Bar (exact 0 -> 24.0 s)
        # --------------------------------------------------------------------
        prog_bg = Rectangle(
            width=9.0, height=0.09, stroke_width=0,
            fill_color=SLATE, fill_opacity=0.85,
        ).move_to([0.0, -7.955, 0.0]).set_z_index(PROGRESS_Z)

        def make_prog_fill():
            frac = np.clip(now() / TOTAL_DURATION, 0.0005, 1.0)
            w = 9.0 * frac
            r = Rectangle(
                width=w, height=0.09, stroke_width=0,
                fill_color=AMBER, fill_opacity=1.0,
            )
            r.move_to([-4.5 + w / 2.0, -7.955, 0.0])
            r.set_z_index(PROGRESS_Z + 1)
            return r

        prog_fill = always_redraw(make_prog_fill)
        self.add(prog_bg, prog_fill)

        # Track dynamic overlays for crisp loop reset
        dynamic_rows = []
        dynamic_circles = []
        dynamic_arrows = []
        settled_nodes = {}

        def settle_node(name):
            ov = make_router_node(name, NODE_POS[name], stroke_color=MINT, fill_color="#0e2c26", text_color=MINT, glow=True)
            ov.set_z_index(NODE_Z + 4)
            settled_nodes[name] = ov
            return ov

        def probe_edges(pairs, color=BLUE):
            flashes = []
            for a, b in pairs:
                curved = (edge_key(a, b) == ("u", "w"))
                fl = make_edge_mobject(a, b, curved=curved, color=color, stroke_width=4.2, opacity=0.95)
                fl.set_z_index(WIRE_HL_Z)
                flashes.append(fl)
            self.play(*[FadeIn(f) for f in flashes], run_time=6/30)
            self.wait(3/30)
            self.play(*[FadeOut(f) for f in flashes], run_time=5/30)
            for f in flashes:
                self.remove(f)

        # ====================================================================
        # IDLE HOLD: 0.00 -> 1.20 s
        # ====================================================================
        hold_until(1.20)

        # ====================================================================
        # STEP 0: INITIALIZATION FROM SOURCE u (1.20 -> 4.20 s)
        # ====================================================================
        phase_pill, nset_badge, inspector = swap_many([
            (phase_pill, make_phase_pill("STEP 0  ·  INITIALIZE FROM SOURCE u", AMBER)),
            (nset_badge, make_nset_badge("N' = { u }", AMBER)),
            (inspector, build_inspector(
                "Step 0 — Initialize Direct Neighbors of u", AMBER,
                "N' = {u}", AMBER,
                "init_chips",
                [
                    ("D(v) = 2, u", "direct link (u,v)", BLUE),
                    ("D(w) = 5, u", "direct link (u,w)", BLUE),
                    ("D(x) = 1, u", "minimum cost!",     CORAL),
                ],
                "Non-neighbors y and z start at ∞  ·  Pick minimum D(x) = 1",
            )),
        ])
        probe_edges([("u", "v"), ("u", "w"), ("u", "x")], color=BLUE)

        row0 = build_table_row(0)
        dynamic_rows.append(row0)
        self.play(FadeIn(row0), run_time=9/30)
        hold_until(3.45)

        c0 = make_min_circle("x", 0, CORAL)
        dynamic_circles.append(c0)
        self.play(FadeIn(c0), run_time=7/30)
        hold_until(4.20)

        # ====================================================================
        # STEP 1: ADD x TO N' (ux) — RELAX v, w, y (4.20 -> 7.40 s)
        # ====================================================================
        phase_pill, nset_badge, inspector = swap_many([
            (phase_pill, make_phase_pill("STEP 1  ·  ADD MIN NODE x  (D = 1)", MINT)),
            (nset_badge, make_nset_badge("N' = { u, x }", MINT)),
            (inspector, build_inspector(
                "Step 1 — Relax Neighbors of x  (v, w, y)", BLUE,
                "add x → N'", MINT,
                "formulas",
                [
                    ("D(w) = min(5, 1 + 3) = 4, x   (improved!)", BLUE),
                    ("D(y) = min(∞, 1 + 1) = 2, x   (improved!)", BLUE),
                ],
                "D(v) = min(2, 1+2) = 2 stays 2,u  ·  Tie at 2: pick y (slide 19)",
            )),
        ])
        arr_ux = make_tree_arrow("u", "x", MINT)
        ov_x = settle_node("x")
        dynamic_arrows.append(arr_ux)
        self.play(GrowArrow(arr_ux), FadeIn(ov_x), run_time=11/30)
        probe_edges([("x", "v"), ("x", "w"), ("x", "y")], color=BLUE)

        row1 = build_table_row(1)
        dynamic_rows.append(row1)
        self.play(FadeIn(row1), run_time=9/30)
        hold_until(6.65)

        c1 = make_min_circle("y", 1, CORAL)
        dynamic_circles.append(c1)
        self.play(FadeIn(c1), run_time=7/30)
        hold_until(7.40)

        # ====================================================================
        # STEP 2: ADD y TO N' (uxy) — RELAX w, z (7.40 -> 10.60 s)
        # ====================================================================
        phase_pill, nset_badge, inspector = swap_many([
            (phase_pill, make_phase_pill("STEP 2  ·  ADD MIN NODE y  (D = 2)", MINT)),
            (nset_badge, make_nset_badge("N' = { u, x, y }", MINT)),
            (inspector, build_inspector(
                "Step 2 — Relax Neighbors of y  (w, z)", BLUE,
                "add y → N'", MINT,
                "formulas",
                [
                    ("D(w) = min(4, 2 + 1) = 3, y   (improved!)", BLUE),
                    ("D(z) = min(∞, 2 + 2) = 4, y   (improved!)", BLUE),
                ],
                "Cheaper 3-hop path u→x→y→w beats direct link (cost 5)! Pick min v (2,u)",
            )),
        ])
        arr_xy = make_tree_arrow("x", "y", MINT)
        ov_y = settle_node("y")
        dynamic_arrows.append(arr_xy)
        self.play(GrowArrow(arr_xy), FadeIn(ov_y), run_time=11/30)
        probe_edges([("y", "w"), ("y", "z")], color=BLUE)

        row2 = build_table_row(2)
        dynamic_rows.append(row2)
        self.play(FadeIn(row2), run_time=9/30)
        hold_until(9.85)

        c2 = make_min_circle("v", 2, CORAL)
        dynamic_circles.append(c2)
        self.play(FadeIn(c2), run_time=7/30)
        hold_until(10.60)

        # ====================================================================
        # STEP 3: ADD v TO N' (uxyv) — CHECK w (10.60 -> 13.20 s)
        # ====================================================================
        phase_pill, nset_badge, inspector = swap_many([
            (phase_pill, make_phase_pill("STEP 3  ·  ADD MIN NODE v  (D = 2)", MINT)),
            (nset_badge, make_nset_badge("N' = { u, x, y, v }", MINT)),
            (inspector, build_inspector(
                "Step 3 — Check Neighbor of v  (w)", TEAL,
                "add v → N'", MINT,
                "formulas",
                [
                    ("D(w) = min(3, 2 + 3) = 3   (no change, keep 3,y)", MUTED),
                ],
                "Remaining minimums: D(w) = 3,y vs D(z) = 4,y  ·  Pick w next",
            )),
        ])
        arr_uv = make_tree_arrow("u", "v", MINT)
        ov_v = settle_node("v")
        dynamic_arrows.append(arr_uv)
        self.play(GrowArrow(arr_uv), FadeIn(ov_v), run_time=10/30)
        probe_edges([("v", "w")], color=TEAL)

        row3 = build_table_row(3)
        dynamic_rows.append(row3)
        self.play(FadeIn(row3), run_time=8/30)
        hold_until(12.45)

        c3 = make_min_circle("w", 3, CORAL)
        dynamic_circles.append(c3)
        self.play(FadeIn(c3), run_time=7/30)
        hold_until(13.20)

        # ====================================================================
        # STEP 4: ADD w TO N' (uxyvw) — CHECK z (13.20 -> 15.60 s)
        # ====================================================================
        phase_pill, nset_badge, inspector = swap_many([
            (phase_pill, make_phase_pill("STEP 4  ·  ADD MIN NODE w  (D = 3)", MINT)),
            (nset_badge, make_nset_badge("N' = { u, x, y, v, w }", MINT)),
            (inspector, build_inspector(
                "Step 4 — Check Neighbor of w  (z)", TEAL,
                "add w → N'", MINT,
                "formulas",
                [
                    ("D(z) = min(4, 3 + 5) = 4   (no change, keep 4,y)", MUTED),
                ],
                "Only z remains outside N'  ·  Pick z with least cost D(z) = 4",
            )),
        ])
        arr_yw = make_tree_arrow("y", "w", MINT)
        ov_w = settle_node("w")
        dynamic_arrows.append(arr_yw)
        self.play(GrowArrow(arr_yw), FadeIn(ov_w), run_time=10/30)
        probe_edges([("w", "z")], color=TEAL)

        row4 = build_table_row(4)
        dynamic_rows.append(row4)
        self.play(FadeIn(row4), run_time=8/30)
        hold_until(14.85)

        c4 = make_min_circle("z", 4, CORAL)
        dynamic_circles.append(c4)
        self.play(FadeIn(c4), run_time=7/30)
        hold_until(15.60)

        # ====================================================================
        # STEP 5: ADD z TO N' (uxyvwz) — TREE COMPLETE! (15.60 -> 18.00 s)
        # ====================================================================
        phase_pill, nset_badge, inspector = swap_many([
            (phase_pill, make_phase_pill("STEP 5  ·  ALL 6 NODES IN N'  (COMPLETE)", GREEN)),
            (nset_badge, make_nset_badge("N' = { u,x,y,v,w,z }", GREEN)),
            (inspector, build_inspector(
                "Step 5 — Least-Cost-Path Tree Complete!", GREEN,
                "All 6 in N'", GREEN,
                "formulas",
                [
                    ("Tree:  u→v (2)  ·  u→x (1)→y (2)→w (3), z (4)", MINT),
                ],
                "Every node now has its definitive least-cost path from source u",
            )),
        ])
        arr_yz = make_tree_arrow("y", "z", MINT)
        ov_z = settle_node("z")
        dynamic_arrows.append(arr_yz)
        self.play(GrowArrow(arr_yz), FadeIn(ov_z), run_time=11/30)

        row5 = build_table_row(5)
        dynamic_rows.append(row5)
        self.play(FadeIn(row5), run_time=8/30)
        hold_until(18.00)

        # ====================================================================
        # RESULT BEAT: FORWARDING TABLE AT ROUTER u (18.00 -> 22.40 s)
        # ====================================================================
        phase_pill, inspector = swap_many([
            (phase_pill, make_phase_pill("RESULT  ·  FORWARDING TABLE AT ROUTER u", AMBER)),
            (inspector, build_inspector(
                "Resulting Forwarding Table in Router u", AMBER,
                "Slide 5-27", MINT,
                "fwd_table", None,
                "Route to v directly via (u,v)  ·  Route x, y, w, z via first hop (u,x)",
            )),
        ])

        tree_keys = {
            edge_key("u", "v"),
            edge_key("u", "x"),
            edge_key("x", "y"),
            edge_key("y", "w"),
            edge_key("y", "z"),
        }
        non_tree_edges = [em for k, em in edge_mobs.items() if k not in tree_keys]
        non_tree_costs = [cb for k, cb in cost_mobs.items() if k not in tree_keys]

        self.play(
            *[em.animate.set_stroke(opacity=0.18) for em in non_tree_edges],
            *[cb.animate.set_opacity(0.22) for cb in non_tree_costs],
            run_time=12/30,
        )
        hold_until(22.40)

        # ====================================================================
        # SEAMLESS LOOP RESET (22.40 -> 24.00 s)
        # 22.40-22.77s: FadeOut ALL dynamic overlays cleanly
        # 22.77-23.13s: FadeIn exact clean frame-0 idle state
        # 23.13-24.00s: Hold clean frame-0 idle state to exact 24.000s!
        # ====================================================================
        fade_out_list = (
            dynamic_rows
            + dynamic_circles
            + dynamic_arrows
            + list(settled_nodes.values())
            + [phase_pill, nset_badge, inspector]
        )
        self.play(
            *[FadeOut(m) for m in fade_out_list],
            *[em.animate.set_stroke(opacity=1.0) for em in non_tree_edges],
            *[cb.animate.set_opacity(1.0) for cb in non_tree_costs],
            run_time=11/30,
        )
        for m in fade_out_list:
            self.remove(m)

        idle_phase = make_phase_pill("LINK-STATE ROUTING  ·  DIJKSTRA'S ALGORITHM", AMBER)
        idle_nset = make_nset_badge("N' = { }", MUTED)
        idle_insp = build_inspector(
            "Link-State Shortest-Path Computation", AMBER,
            "Section 5.2.1", BLUE,
            "idle", None,
            "Lecture 15  ·  Kurose & Ross 9th ed.  ·  Iterative greedy relaxation",
        )
        self.play(FadeIn(idle_phase), FadeIn(idle_nset), FadeIn(idle_insp), run_time=11/30)

        hold_until(TOTAL_DURATION)
