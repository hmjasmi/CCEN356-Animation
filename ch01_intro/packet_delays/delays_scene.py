"""
delays_scene.py — Chapter 1: Introduction
Packet delay: four sources (Section 1.4.1 · CCEN 356)

100% grounded in Hamad Yahya's Chapter 1 slides:
- Lecture 3, slide 3  (Ch 1 · 3/37): How do packet delay and loss occur?
    packets queue in router buffers, waiting for turn for transmission
- Lecture 3, slide 4  (Ch 1 · 4/37): Packet delay: four sources
    d_nodal = d_proc + d_queue + d_trans + d_prop
    d_proc : nodal processing — check bit errors · determine output link · typically < microsecs
    d_queue : queuing delay — time waiting at output link for transmission · depends on congestion level of router
- Lecture 3, slide 5  (Ch 1 · 5/37): Packet delay: four sources
    d_trans : transmission delay:  L: packet length (bits) · R: link transmission rate (bps) · d_trans = L/R
    d_prop : propagation delay:   d: length of physical link · s: propagation speed (~2x10^8 m/sec) · d_prop = d/s
    d_trans and d_prop very different
- Lecture 2, slide 34 (1-37): takes L/R seconds to transmit (push out) L-bit packet into link at R bps

9:16 vertical (1080x1920), 30 fps, exact 24.0 s seamless loop.
Manim Community v0.22.1. Text-only (Inter + JetBrains Mono), zero LaTeX,
strict sequential FadeOut -> FadeIn transitions (zero Transform).
"""
import numpy as np
from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_rate = 30
config.frame_width = 9.0
config.frame_height = 16.0
config.background_color = "#070f1d"

BG = "#070f1d"
PANEL_FILL = "#0b1526"
AMBER = "#fcbe06"
CORAL = "#f45f44"
BLUE = "#36a8f0"
TEAL = "#2da99f"
GREEN = "#2ecc71"
MINT = "#34d399"
MUTED = "#a4acbf"
TEXT = "#f1f5f9"
SLATE = "#243550"
LINK = "#1e324d"
DIM = "#4b5872"

SANS = "Inter"
MONO = "JetBrains Mono"

TOTAL_DURATION = 24.0

Z_WIRE = 2
Z_BOX = 5
Z_HL = 8
Z_PKT = 14
Z_LBL = 18
Z_BADGE = 22

TERMS = ["proc", "queue", "trans", "prop"]
TERM_COLOR = {"proc": AMBER, "queue": CORAL, "trans": BLUE, "prop": TEAL}

# Diagram geometry (mirrors Lecture 3 slides 4-5: hosts A, B -> router -> link -> router)
HOST_X = -3.78
RA_X = -2.15
RB_X = 3.15
ROW_Y = 3.95
HOST_A_Y = 4.52
HOST_B_Y = 3.38
LINK_X0 = RA_X + 0.90
LINK_X1 = RB_X - 0.90
PW = 0.22

EQ_Y = 1.68
BAR_Y = 0.60
BAR_W = 7.6
BAR_H = 0.50
CARD_W = 8.20
CARD_H = 3.10
CARD_Y = -5.62


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


def dsym(sub, size=26, color=TEXT, weight=BOLD):
    """Italic d with subscript, Text only (no LaTeX)."""
    base = Text("d", font=SANS, font_size=size, color=color, weight=weight, slant=ITALIC)
    s = Text(sub, font=SANS, font_size=size * 0.58, color=color, weight=weight, slant=ITALIC)
    s.next_to(base, RIGHT, buff=0.012)
    s.align_to(base, DOWN).shift(DOWN * base.height * 0.28)
    g = VGroup(base, s)
    return g


def laptop_icon(stroke, fill, scale=0.5):
    screen = RoundedRectangle(
        corner_radius=0.07, width=0.98, height=0.62,
        stroke_color=stroke, stroke_width=2.3,
        fill_color=fill, fill_opacity=1.0,
    )
    inner = Rectangle(
        width=0.76, height=0.40, stroke_width=0,
        fill_color="#071a2f", fill_opacity=0.85,
    ).move_to(screen)
    base = Polygon(
        [-0.54, -0.31, 0], [0.54, -0.31, 0],
        [0.68, -0.43, 0], [-0.68, -0.43, 0],
        stroke_color=stroke, stroke_width=2.0,
        fill_color="#2a557c", fill_opacity=1.0,
    )
    base.next_to(screen, DOWN, buff=-0.005)
    icon = VGroup(base, screen, inner).scale(scale)
    icon.set_z_index(Z_LBL)
    return icon


def router_icon(cx, cy, stroke="#5b7fb0", w=1.80, h=1.10):
    body = Ellipse(width=w, height=h, stroke_color=stroke, stroke_width=2.4,
                   fill_color="#0d1d33", fill_opacity=1.0).move_to([cx, cy, 0])
    arrows = VGroup()
    specs = [(RIGHT, [0.27, 0.0]), (LEFT, [-0.27, 0.0]), (UP, [0.0, 0.17]), (DOWN, [0.0, -0.17])]
    for direction, (dx, dy) in specs:
        a = Arrow(-direction * 0.22, direction * 0.22, buff=0, stroke_width=3.0, color="#6f86ad",
                  max_tip_length_to_length_ratio=0.38, tip_length=0.11)
        a.move_to([cx + dx, cy + dy, 0])
        arrows.add(a)
    g = VGroup(body, arrows)
    g.set_z_index(Z_BOX)
    return g


def pkt(color=BLUE, w=PW, h=PW):
    r = RoundedRectangle(corner_radius=0.035, width=w, height=h, stroke_color=color,
                         stroke_width=1.4, fill_color=color, fill_opacity=1.0)
    r.set_z_index(Z_PKT)
    return r


class DelaysScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    # -------- swappable text: strict sequential FadeOut -> FadeIn --------
    def swap_phase(self, text, color):
        new_txt = sans(text, 13.5, color, BOLD).move_to(self.phase_box)
        fit_width(new_txt, 5.7)
        new_txt.set_z_index(Z_BADGE + 1)
        self.play(FadeOut(self.phase_txt, run_time=0.08))
        self.phase_box.set_stroke(color=color, width=1.7)
        self.play(FadeIn(new_txt, run_time=0.10))
        self.phase_txt = new_txt

    def swap_inspector(self, content):
        self.play(FadeOut(self.inspector, run_time=0.08))
        self.play(FadeIn(content, run_time=0.10))
        self.inspector = content

    def light_diagram_label(self, key, color):
        """Swap a dim diagram label for a lit copy (sequential fade)."""
        old = self.diag[key]
        new = old.copy().set_color(color)
        self.play(FadeOut(old, run_time=0.08))
        self.play(FadeIn(new, run_time=0.10))
        self.diag[key] = new
        self.lit_labels.append(new)
        self.dim_labels[key] = old

    # -------- inspector card contents --------
    def inspector_header(self, title_parts, tag, color):
        top = CARD_Y + CARD_H / 2 - 0.40
        hdr = title_parts
        hdr.move_to([-CARD_W / 2 + 0.38 + hdr.width / 2, top, 0]).set_z_index(Z_LBL + 1)
        p_txt = tag
        p_bg = RoundedRectangle(corner_radius=0.12, width=p_txt.width + 0.34, height=0.34,
                                stroke_width=0, fill_color=color if color != MUTED else SLATE,
                                fill_opacity=1.0)
        p_txt.move_to(p_bg)
        pill = VGroup(p_bg, p_txt)
        pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, top, 0]).set_z_index(Z_LBL + 1)
        return VGroup(hdr, pill)

    def tag_text(self, s, color):
        return mono(s, 11.5, BG if color != MUTED else TEXT, BOLD)

    def inner_box(self, color):
        return RoundedRectangle(
            corner_radius=0.12, width=7.55, height=1.10,
            stroke_color=color, stroke_width=1.6,
            fill_color="#0e1b30", fill_opacity=1.0,
        ).move_to([0, CARD_Y + 0.02, 0]).set_z_index(Z_BOX + 2)

    def caption(self, mob):
        fit_width(mob, CARD_W - 0.64)
        mob.move_to([0, CARD_Y - CARD_H / 2 + 0.38, 0]).set_z_index(Z_LBL + 1)
        return mob

    def bullet(self, mob):
        sq = Square(side_length=0.09, stroke_width=0, fill_color=BLUE, fill_opacity=1.0)
        return VGroup(sq, mob).arrange(RIGHT, buff=0.16)

    def equation_row(self, size, colors, base_color=TEXT):
        parts = [dsym("nodal", size, base_color), mono("=", size, base_color, BOLD)]
        syms = {}
        for i, k in enumerate(TERMS):
            if i:
                parts.append(mono("+", size, MUTED, BOLD))
            s = dsym(k, size, colors[k])
            syms[k] = s
            parts.append(s)
        row = VGroup(*parts).arrange(RIGHT, buff=0.17)
        return row, syms

    def build_idle_inspector(self):
        g = self.inspector_header(sans("Packet Delay: Four Sources", 17, TEXT, BOLD),
                                  self.tag_text("1.4.1", MUTED), MUTED)
        box = self.inner_box(SLATE)
        eq, _ = self.equation_row(28, {k: MUTED for k in TERMS})
        eq.move_to(box).set_z_index(Z_LBL + 2)
        cap = self.caption(sans("nodal processing · queuing · transmission · propagation", 13.0, TEXT))
        return VGroup(g, box, eq, cap)

    def build_delay_inspector(self, k, name, bullets, caption_mob):
        color = TERM_COLOR[k]
        title = VGroup(dsym(k, 19, color), sans(": " + name, 17, color, BOLD)).arrange(RIGHT, buff=0.06)
        g = self.inspector_header(title, self.tag_text(f"{TERMS.index(k) + 1} / 4", color), color)
        box = self.inner_box(color)
        rows = VGroup(*[self.bullet(b) for b in bullets]).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        fit_width(rows, 7.0)
        rows.move_to(box).set_z_index(Z_LBL + 2)
        cap = self.caption(caption_mob)
        return VGroup(g, box, rows, cap)

    def build_sum_inspector(self):
        title = VGroup(dsym("nodal", 19, MINT), sans("= four sources of packet delay", 17, MINT, BOLD)).arrange(RIGHT, buff=0.08)
        g = self.inspector_header(title, self.tag_text("4 / 4", MINT), MINT)
        box = self.inner_box(MINT)
        eq, _ = self.equation_row(28, TERM_COLOR)
        eq.move_to(box).set_z_index(Z_LBL + 2)
        capm = VGroup(dsym("trans", 15, TEXT), sans("and", 13, TEXT), dsym("prop", 15, TEXT),
                      sans("very different", 13, TEXT)).arrange(RIGHT, buff=0.10)
        cap = self.caption(capm)
        return VGroup(g, box, eq, cap)

    # -------- static layout --------
    # -------- summary rows: slide definitions of the four sources --------
    def summary_row_content(self, k, active):
        color = TERM_COLOR[k] if active else DIM
        tcol = TEXT if active else DIM
        y = self.row_y[k]
        names = {"proc": "nodal processing", "queue": "queuing delay",
                 "trans": "transmission delay", "prop": "propagation delay"}
        sym = dsym(k, 19, color)
        name = sans(names[k], 15.5, color, BOLD)
        head = VGroup(sym, sans(":", 15.5, color, BOLD), name).arrange(RIGHT, buff=0.05)
        if k == "proc":
            det = sans("check bit errors · determine output link · typically < microsecs", 13.0, tcol)
        elif k == "queue":
            det = sans("time waiting at output link for transmission · depends on congestion level of router", 13.0, tcol)
        elif k == "trans":
            det = VGroup(sans("L: packet length (bits) · R: link transmission rate (bps) ·", 13.0, tcol),
                         dsym("trans", 15, color), mono("= L/R", 14, color, BOLD)).arrange(RIGHT, buff=0.08)
        else:
            det = VGroup(sans("d: length of physical link · s: propagation speed ·", 13.0, tcol),
                         dsym("prop", 15, color), mono("= d/s", 14, color, BOLD)).arrange(RIGHT, buff=0.08)
        fit_width(det, 7.3)
        head.move_to([-3.75 + head.width / 2, y + 0.17, 0]).set_z_index(Z_LBL + 1)
        det.move_to([-3.75 + det.width / 2, y - 0.18, 0]).set_z_index(Z_LBL + 1)
        box = RoundedRectangle(corner_radius=0.12, width=8.20, height=0.74,
                               stroke_color=TERM_COLOR[k] if active else SLATE,
                               stroke_width=1.8 if active else 1.3,
                               fill_color="#0e1b30" if active else PANEL_FILL,
                               fill_opacity=0.96).move_to([0, y, 0]).set_z_index(Z_BOX + 1)
        return VGroup(box, head, det)

    def set_row(self, k, active):
        new = self.summary_row_content(k, active)
        self.play(FadeOut(self.rows[k], run_time=0.08))
        self.play(FadeIn(new, run_time=0.10))
        self.rows[k] = new

    def build_static(self):
        self.title = sans("PACKET DELAY: FOUR SOURCES", 36, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("Chapter 1 · 1.4.1 · how do packet delay and loss occur?", 14.0, MUTED)
        self.subtitle.move_to([0, 6.64, 0])

        self.phase_box = RoundedRectangle(
            corner_radius=0.23, width=6.20, height=0.46,
            stroke_color=MUTED, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, 5.98, 0]).set_z_index(Z_BADGE)

        self.host_a = laptop_icon(BLUE, "#0b4670", 0.50).move_to([HOST_X, HOST_A_Y, 0])
        self.host_b = laptop_icon(GREEN, "#0d3a2a", 0.50).move_to([HOST_X, HOST_B_Y, 0])
        self.lbl_a = sans("A", 17, TEXT, BOLD).next_to(self.host_a, LEFT, buff=0.10)
        self.lbl_b = sans("B", 17, TEXT, BOLD).next_to(self.host_b, LEFT, buff=0.10)
        self.wire_a = Line(self.host_a.get_right() + RIGHT * 0.05, [RA_X - 0.70, ROW_Y + 0.14, 0],
                           color=LINK, stroke_width=3).set_z_index(Z_WIRE)
        self.wire_b = Line(self.host_b.get_right() + RIGHT * 0.05, [RA_X - 0.70, ROW_Y - 0.14, 0],
                           color=LINK, stroke_width=3).set_z_index(Z_WIRE)

        self.router_a = router_icon(RA_X, ROW_Y)
        self.router_b = router_icon(RB_X, ROW_Y)
        self.link = Line([LINK_X0, ROW_Y, 0], [LINK_X1, ROW_Y, 0], color=LINK, stroke_width=4).set_z_index(Z_WIRE)

        self.mid_link = (LINK_X0 + LINK_X1) / 2
        lab_trans = sans("transmission", 14, DIM, BOLD).move_to([RA_X + 0.62, ROW_Y + 1.12, 0])
        lab_trans_ln = Line([RA_X + 0.62, ROW_Y + 0.96, 0], [LINK_X0 + 0.02, ROW_Y + 0.18, 0],
                            color=DIM, stroke_width=1.4)
        lab_prop = sans("propagation", 14, DIM, BOLD).move_to([self.mid_link + 0.15, ROW_Y + 0.50, 0])
        lab_proc = VGroup(sans("nodal", 14, DIM, BOLD), sans("processing", 14, DIM, BOLD)).arrange(DOWN, buff=0.03)
        lab_proc.move_to([RA_X - 0.62, ROW_Y - 1.42, 0])
        lab_proc_ln = Line([RA_X - 0.50, ROW_Y - 1.14, 0], [RA_X - 0.30, ROW_Y - 0.42, 0], color=DIM, stroke_width=1.4)
        lab_queue = sans("queuing", 14, DIM, BOLD).move_to([RA_X + 0.62, ROW_Y - 1.42, 0])
        lab_queue_ln = Line([RA_X + 0.58, ROW_Y - 1.28, 0], [RA_X + 0.42, ROW_Y - 0.44, 0], color=DIM, stroke_width=1.4)
        self.diag = {"trans": lab_trans, "trans_ln": lab_trans_ln, "prop": lab_prop,
                     "proc": lab_proc, "proc_ln": lab_proc_ln, "queue": lab_queue, "queue_ln": lab_queue_ln}
        self.diagram_labels = VGroup(*self.diag.values()).set_z_index(Z_LBL)
        self.lit_labels = []
        self.dim_labels = {}

        self.eq, self.eq_syms = self.equation_row(30, {k: DIM for k in TERMS})
        self.eq.move_to([0, EQ_Y, 0]).set_z_index(Z_LBL)

        slot_w = BAR_W / 4
        self.bar_bg = RoundedRectangle(corner_radius=0.08, width=BAR_W + 0.08, height=BAR_H + 0.08,
                                       stroke_color=SLATE, stroke_width=1.6, fill_color="#0a1424",
                                       fill_opacity=1).move_to([0, BAR_Y, 0]).set_z_index(Z_BOX)
        self.bar_slots = {}
        self.slot_labels = {}
        for i, k in enumerate(TERMS):
            x = -BAR_W / 2 + slot_w * (i + 0.5)
            outline = Rectangle(width=slot_w - 0.06, height=BAR_H - 0.06, stroke_color=SLATE, stroke_width=1.2,
                                fill_opacity=0).move_to([x, BAR_Y, 0]).set_z_index(Z_BOX + 1)
            self.bar_slots[k] = outline
            self.slot_labels[k] = dsym(k, 17, DIM).move_to([x, BAR_Y - 0.50, 0]).set_z_index(Z_LBL)
        self.bar_title = sans("nodal delay", 12.5, MUTED, BOLD).move_to([0, BAR_Y + 0.50, 0])

        self.row_y = {"proc": -1.25, "queue": -2.07, "trans": -2.89, "prop": -3.71}
        self.rows = {k: self.summary_row_content(k, False) for k in TERMS}

        self.card = RoundedRectangle(
            corner_radius=0.18, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, CARD_Y, 0]).set_z_index(Z_BOX)

        self.prog_bg = Rectangle(width=9.0, height=0.09, stroke_width=0, fill_color="#111d30",
                                 fill_opacity=1.0).move_to([0, -7.82, 0]).set_z_index(Z_BADGE)
        self.prog_tracker = ValueTracker(0.0)
        self.prog_bar = always_redraw(lambda: Rectangle(
            width=max(0.001, 9.0 * self.prog_tracker.get_value()), height=0.09, stroke_width=0,
            fill_color=AMBER, fill_opacity=1.0,
        ).move_to([-4.5 + 4.5 * self.prog_tracker.get_value(), -7.82, 0]).set_z_index(Z_BADGE + 1))

        self.phase_txt = sans("READY · PACKET DELAY: FOUR SOURCES", 13.5, MUTED, BOLD).move_to(self.phase_box)
        self.phase_txt.set_z_index(Z_BADGE + 1)
        self.inspector = self.build_idle_inspector()

        self.p_a = pkt(BLUE).move_to([HOST_X + 0.66, HOST_A_Y - 0.24, 0])
        self.p_b = pkt(GREEN).move_to([HOST_X + 0.66, HOST_B_Y + 0.24, 0])

        self.add(
            self.title, self.subtitle, self.phase_box, self.phase_txt,
            self.wire_a, self.wire_b, self.link, self.router_a, self.router_b,
            self.host_a, self.host_b, self.lbl_a, self.lbl_b, self.diagram_labels,
            self.eq, self.bar_bg, *self.bar_slots.values(), *self.slot_labels.values(), self.bar_title,
            *self.rows.values(),
            self.card, self.inspector, self.p_a, self.p_b,
            self.prog_bg, self.prog_bar,
        )

        def _upd_prog(mob, dt):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0)
            self.prog_tracker.set_value(frac)
        self.prog_bg.add_updater(_upd_prog)

    def fill_slot(self, k):
        color = TERM_COLOR[k]
        slot = self.bar_slots[k]
        fill = Rectangle(width=slot.width, height=slot.height, stroke_width=0,
                         fill_color=color, fill_opacity=0.92).move_to(slot).set_z_index(Z_BOX + 2)
        new_sym = dsym(k, 30, color).move_to(self.eq_syms[k]).set_z_index(Z_LBL)
        new_lbl = dsym(k, 17, color).move_to(self.slot_labels[k]).set_z_index(Z_LBL)
        self.play(FadeIn(fill, run_time=0.25), FadeOut(self.eq_syms[k], run_time=0.12),
                  FadeOut(self.slot_labels[k], run_time=0.12))
        self.play(FadeIn(new_sym, run_time=0.12), FadeIn(new_lbl, run_time=0.12))
        self.eq_syms[k] = new_sym
        self.slot_labels[k] = new_lbl
        self.fills[k] = fill

    def construct(self):
        self.build_static()
        self.fills = {}
        dyn = []   # dynamic objects removed at reset

        # 0.00 - 1.30 s : idle
        self.wait_until(1.30)

        # ---------------- 1 : nodal processing ----------------
        self.swap_phase("1 · NODAL PROCESSING", AMBER)
        proc_pos = np.array([RA_X - 0.40, ROW_Y + 0.02, 0])
        self.play(self.p_a.animate.move_to(proc_pos), run_time=0.55, rate_func=smooth)
        self.light_diagram_label("proc", AMBER)
        self.set_row("proc", True)
        self.light_diagram_label("proc_ln", AMBER)
        chk_box = RoundedRectangle(corner_radius=0.06, width=0.40, height=0.40, stroke_color=AMBER,
                                   stroke_width=2.2, fill_opacity=0).move_to(proc_pos).set_z_index(Z_HL + 2)
        self.play(FadeIn(chk_box, run_time=0.15))
        b1 = sans("check bit errors", 12.5, AMBER, BOLD).move_to([RA_X - 0.38, ROW_Y + 0.80, 0]).set_z_index(Z_LBL + 2)
        self.play(FadeIn(b1, shift=UP * 0.08, run_time=0.25))
        self.wait_until(3.20)
        b2 = sans("determine output link", 13, AMBER, BOLD).move_to([LINK_X0 + 1.15, ROW_Y - 0.50, 0]).set_z_index(Z_LBL + 2)
        self.play(FadeIn(b2, shift=DOWN * 0.08, run_time=0.25))
        self.swap_inspector(self.build_delay_inspector(
            "proc", "nodal processing",
            [sans("check bit errors", 14.5, TEXT), sans("determine output link", 14.5, TEXT),
             sans("typically < microsecs", 14.5, TEXT)],
            sans("typically < microsecs", 13.0, TEXT)))
        self.wait_until(4.90)
        self.play(FadeOut(b1, run_time=0.15), FadeOut(b2, run_time=0.15), FadeOut(chk_box, run_time=0.15))
        self.fill_slot("proc")

        # ---------------- 2 : queuing delay ----------------
        self.wait_until(5.70)
        self.swap_phase("2 · QUEUING DELAY", CORAL)
        self.light_diagram_label("queue", CORAL)
        self.set_row("queue", True)
        self.light_diagram_label("queue_ln", CORAL)
        # packets from host B already in the queue (buffers) waiting for the output link
        qx = [RA_X + 0.10, RA_X + 0.38, RA_X + 0.66]
        self.play(self.p_b.animate.move_to([qx[0], ROW_Y, 0]), run_time=0.50, rate_func=smooth)
        qb = pkt(GREEN).move_to([qx[1], ROW_Y, 0])
        self.play(FadeIn(qb, run_time=0.18))
        self.play(self.p_a.animate.move_to([qx[2], ROW_Y, 0]), run_time=0.40, rate_func=smooth)
        self.swap_inspector(self.build_delay_inspector(
            "queue", "queuing delay",
            [sans("time waiting at output link for transmission", 14.5, TEXT),
             sans("depends on congestion level of router", 14.5, TEXT)],
            sans("packets queue in router buffers, waiting for turn for transmission", 13.0, TEXT)))
        buf_lbl = sans("packets in buffers (queuing delay)", 12.5, CORAL, BOLD)
        buf_lbl.move_to([self.mid_link + 0.15, ROW_Y - 0.55, 0]).set_z_index(Z_LBL + 2)
        self.play(FadeIn(buf_lbl, run_time=0.20))
        # waiting pulse: highlight around the queued packet
        wait_box = RoundedRectangle(corner_radius=0.06, width=(qx[2] - qx[0]) + PW + 0.16, height=PW + 0.16,
                                            stroke_color=CORAL, stroke_width=1.8, fill_opacity=0
                                            ).move_to([(qx[0] + qx[2]) / 2, ROW_Y, 0]).set_z_index(Z_HL)
        self.play(FadeIn(wait_box, run_time=0.20))
        self.wait_until(8.30)
        # packets ahead get their turn for transmission and leave; ours advances
        self.play(FadeOut(self.p_b, run_time=0.18))
        self.play(qb.animate.move_to([qx[0], ROW_Y, 0]), self.p_a.animate.move_to([qx[1], ROW_Y, 0]), run_time=0.30)
        self.play(FadeOut(qb, run_time=0.18))
        self.play(self.p_a.animate.move_to([qx[0], ROW_Y, 0]), run_time=0.30)
        self.play(FadeOut(wait_box, run_time=0.15), FadeOut(buf_lbl, run_time=0.15))
        self.fill_slot("queue")

        # ---------------- 3 : transmission delay ----------------
        self.wait_until(9.90)
        self.swap_phase("3 · TRANSMISSION DELAY", BLUE)
        self.light_diagram_label("trans", BLUE)
        self.set_row("trans", True)
        self.light_diagram_label("trans_ln", BLUE)
        nbits = 8
        bw = 0.17
        bits = VGroup()
        for i in range(nbits):
            bits.add(pkt(BLUE, bw, 0.20).move_to([LINK_X0 + bw / 2 + 0.02 + i * (bw + 0.015), ROW_Y, 0]))
        L_lbl = VGroup(mono("L", 15, BLUE, BOLD), sans("bits", 12.5, BLUE, BOLD)).arrange(RIGHT, buff=0.06)
        span_x0 = bits.get_left()[0]
        span_x1 = bits.get_right()[0]
        L_lbl.move_to([(span_x0 + span_x1) / 2, ROW_Y - 0.36, 0]).set_z_index(Z_LBL + 2)
        R_lbl = VGroup(mono("R", 15, BLUE, BOLD), sans("bps", 12.5, BLUE, BOLD)).arrange(RIGHT, buff=0.06)
        R_lbl.move_to([LINK_X0 + 0.30, ROW_Y + 0.52, 0]).set_z_index(Z_LBL + 2)
        push_lbl = sans("(push out)", 12.5, MUTED).move_to([RA_X - 0.42, ROW_Y + 0.84, 0]).set_z_index(Z_LBL + 2)
        self.play(FadeIn(R_lbl, run_time=0.15), FadeIn(push_lbl, run_time=0.15))
        # push the L bits onto the link one by one at rate R; packet shrinks as it is pushed out
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.10) for b in bits], lag_ratio=0.55),
                  self.p_a.animate.scale(0.35), run_time=1.60, rate_func=linear)
        self.remove(self.p_a)
        self.play(FadeIn(L_lbl, run_time=0.15))
        self.swap_inspector(self.build_delay_inspector(
            "trans", "transmission delay",
            [VGroup(mono("L", 15, TEXT, BOLD), sans(": packet length (bits)", 14.5, TEXT)).arrange(RIGHT, buff=0.06),
             VGroup(mono("R", 15, TEXT, BOLD), sans(": link transmission rate (bps)", 14.5, TEXT)).arrange(RIGHT, buff=0.06),
             VGroup(dsym("trans", 17, BLUE), mono("= L/R", 16, BLUE, BOLD)).arrange(RIGHT, buff=0.08)],
            sans("takes L/R seconds to transmit (push out) L-bit packet into link at R bps", 13.0, TEXT)))
        self.wait_until(13.00)
        self.play(FadeOut(R_lbl, run_time=0.15), FadeOut(push_lbl, run_time=0.15))
        self.fill_slot("trans")

        # ---------------- 4 : propagation delay ----------------
        self.wait_until(14.00)
        self.swap_phase("4 · PROPAGATION DELAY", TEAL)
        self.light_diagram_label("prop", TEAL)
        self.set_row("prop", True)
        d_arrow = DoubleArrow([LINK_X0, ROW_Y - 0.92, 0], [LINK_X1, ROW_Y - 0.92, 0], buff=0, color=TEAL,
                              stroke_width=2.4, tip_length=0.16).set_z_index(Z_HL)
        d_lbl = VGroup(mono("d", 15, TEAL, BOLD), sans(": length of physical link", 12.5, TEAL)).arrange(RIGHT, buff=0.06)
        d_lbl.move_to([self.mid_link, ROW_Y - 1.24, 0]).set_z_index(Z_LBL + 2)
        s_lbl = VGroup(mono("s", 15, TEAL, BOLD), sans(": propagation speed", 12.5, TEAL)).arrange(RIGHT, buff=0.06)
        s_lbl.move_to([self.mid_link + 0.15, ROW_Y - 0.40, 0]).set_z_index(Z_LBL + 2)
        self.play(FadeOut(L_lbl, run_time=0.12))
        self.play(FadeIn(d_arrow, run_time=0.20), FadeIn(d_lbl, run_time=0.20), FadeIn(s_lbl, run_time=0.20))
        shift = (LINK_X1 - 0.02) - bits.get_right()[0]
        self.play(bits.animate.shift(RIGHT * shift), run_time=1.70, rate_func=linear)
        self.swap_inspector(self.build_delay_inspector(
            "prop", "propagation delay",
            [VGroup(mono("d", 15, TEXT, BOLD), sans(": length of physical link", 14.5, TEXT)).arrange(RIGHT, buff=0.06),
             VGroup(mono("s", 15, TEXT, BOLD), sans(": propagation speed (~2x10", 14.5, TEXT),
                    Text("8", font=SANS, font_size=9.5, color=TEXT).shift(UP * 0.08),
                    sans("m/sec)", 14.5, TEXT)).arrange(RIGHT, buff=0.04),
             VGroup(dsym("prop", 17, TEAL), mono("= d/s", 16, TEAL, BOLD)).arrange(RIGHT, buff=0.08)],
            VGroup(dsym("trans", 15, TEXT), sans("and", 13, TEXT), dsym("prop", 15, TEXT),
                   sans("very different", 13, TEXT)).arrange(RIGHT, buff=0.10)))
        self.wait_until(17.40)
        # arrives at router B
        self.play(bits.animate.shift(RIGHT * (RB_X - bits.get_center()[0])).scale(0.6), run_time=0.35)
        self.play(FadeOut(bits, run_time=0.15), FadeOut(d_arrow, run_time=0.15), FadeOut(d_lbl, run_time=0.15),
                  FadeOut(s_lbl, run_time=0.15))
        self.fill_slot("prop")

        # ---------------- total : nodal delay ----------------
        self.wait_until(18.60)
        self.swap_phase("NODAL DELAY · FOUR SOURCES", MINT)
        self.swap_inspector(self.build_sum_inspector())
        glow = SurroundingRectangle(self.bar_bg, color=MINT, buff=0.06, stroke_width=2.2).set_z_index(Z_HL)
        self.play(FadeIn(glow, run_time=0.30))
        self.wait_until(22.20)

        # ---------------- reset: sequential FadeOut -> FadeIn ----------------
        reset_out = [self.inspector, self.phase_txt, glow] + list(self.fills.values())
        reset_out += [self.eq_syms[k] for k in TERMS] + [self.slot_labels[k] for k in TERMS]
        reset_out += self.lit_labels
        reset_out += [self.rows[k] for k in TERMS]
        self.play(*[FadeOut(m) for m in reset_out], run_time=0.40)

        # restore dim equation symbols & slot labels & diagram labels
        _, fresh_syms = self.equation_row(30, {k: DIM for k in TERMS})
        fresh_eq, fresh_syms = self.equation_row(30, {k: DIM for k in TERMS})
        fresh_eq.move_to([0, EQ_Y, 0])
        fade_in = []
        for k in TERMS:
            s = fresh_syms[k].set_z_index(Z_LBL)
            fade_in.append(s)
            self.eq_syms[k] = s
            lb = dsym(k, 17, DIM).move_to(self.slot_labels[k]).set_z_index(Z_LBL)
            fade_in.append(lb)
            self.slot_labels[k] = lb
        for key, old in self.dim_labels.items():
            self.diag[key] = old
            fade_in.append(old)
        for k in TERMS:
            self.rows[k] = self.summary_row_content(k, False)
            fade_in.append(self.rows[k])
        self.phase_box.set_stroke(color=MUTED, width=1.6)
        self.phase_txt = sans("READY · PACKET DELAY: FOUR SOURCES", 13.5, MUTED, BOLD).move_to(self.phase_box)
        self.phase_txt.set_z_index(Z_BADGE + 1)
        self.inspector = self.build_idle_inspector()
        p_a = pkt(BLUE).move_to([HOST_X + 0.66, HOST_A_Y - 0.24, 0])
        p_b = pkt(GREEN).move_to([HOST_X + 0.66, HOST_B_Y + 0.24, 0])
        self.play(*[FadeIn(m) for m in fade_in], FadeIn(self.phase_txt), FadeIn(self.inspector),
                  FadeIn(p_a), FadeIn(p_b), run_time=0.40)
        self.p_a, self.p_b = p_a, p_b
        self.wait_until(TOTAL_DURATION)
