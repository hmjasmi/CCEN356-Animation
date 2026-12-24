"""
throughput_scene.py — Chapter 1: Introduction
Throughput and the bottleneck link (Section 1.4.4 · CCEN 356)

100% grounded in Hamad Yahya's Chapter 1 slides (Lecture 3):
- Lecture 3, slide 13 (Introduction: 1-65): Throughput
    throughput: rate (bits/time unit) at which bits are being sent from sender to receiver
    instantaneous: rate at given point in time · average: rate over longer period of time
    server, with file of F bits to send to client · link capacity Rs bits/sec · link capacity Rc bits/sec
    server sends bits (fluid) into pipe · pipe that can carry fluid at rate (Rs bits/sec) / (Rc bits/sec)
- Lecture 3, slide 14 (Introduction: 1-66): Throughput
    Rs < Rc  What is average end-end throughput?
    Rs > Rc  What is average end-end throughput?
    bottleneck link: link on end-end path that constrains  end-end throughput
- Lecture 3, slide 15 (Introduction: 1-67): Throughput: network scenario
    per-connection end-end throughput: min(Rc,Rs,R/10) · in practice: Rc or Rs is often bottleneck
- Lecture 3, slide 16 (Introduction: 1-68): Practice: bottleneck link
    throughput = min(Rc, Rs, R/10) = min(2, 5, 1) = 1 Mbps
- Lecture 3, slide 3 (queueing): queue length grows when arrival rate to link (temporarily) exceeds output link capacity

9:16 vertical (1080x1920), 30 fps, exact 24.0 s seamless loop.
Manim Community v0.22.1. Text-only (Inter + JetBrains Mono), zero LaTeX,
strict sequential FadeOut -> FadeIn transitions (zero Transform).
Bit flow uses UpdateFromAlphaFunc with pure time-based positions.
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

Z_PIPE_FILL = 1
Z_WALL = 6
Z_BIT = 10
Z_BOX = 5
Z_HL = 12
Z_LBL = 18
Z_BADGE = 22

# ---------------- diagram geometry ----------------
DY = 3.95                 # pipe centre line
SRV_X = -3.86
CLI_X = 3.86
P1_X0, P1_X1 = -3.28, -0.98     # server-side pipe (Rs)
P2_X0, P2_X1 = 0.98, 3.28       # client-side pipe (Rc)
CLOUD_C = (0.0, DY - 0.02)
NARROW = 0.30
WIDE = 0.62
BIT = 0.15
SPACING = 0.21

METER_TITLE_Y = 1.35
BAR_W = 5.0
BAR_H = 0.36
BAR_X0 = -3.30
ROW_RS_Y = 0.72
ROW_RC_Y = 0.06
RES_Y = -0.95

CARD_W = 8.20
CARD_H = 4.30
CARD_Y = -4.45


def sans(text, size, color=TEXT, weight=NORMAL, slant=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight, slant=slant)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


def rsym(sub, size=26, color=TEXT, weight=BOLD, base="R"):
    """Italic R (or other) with subscript, Text only (no LaTeX)."""
    b = Text(base, font=SANS, font_size=size, color=color, weight=weight, slant=ITALIC)
    s = Text(sub, font=SANS, font_size=size * 0.58, color=color, weight=weight, slant=ITALIC)
    s.next_to(b, RIGHT, buff=0.012)
    s.align_to(b, DOWN).shift(DOWN * b.height * 0.30)
    return VGroup(b, s)


def relation(op, size=26, color=TEXT):
    """Rs < Rc / Rs > Rc with slide-style subscripts."""
    g = VGroup(rsym("s", size, color), mono(op, size, color, BOLD), rsym("c", size, color)).arrange(RIGHT, buff=0.12)
    return g


def min_expr(size=24, color=TEXT, args=("c", "s")):
    parts = [mono("min(", size, color, BOLD)]
    for i, a in enumerate(args):
        if i:
            parts.append(mono(",", size, color, BOLD))
        parts.append(rsym(a, size, color))
    parts.append(mono(")", size, color, BOLD))
    return VGroup(*parts).arrange(RIGHT, buff=0.05)


def server_icon(scale=1.0):
    body = RoundedRectangle(corner_radius=0.06, width=0.66, height=1.05, stroke_color=BLUE,
                            stroke_width=2.3, fill_color="#0b2a45", fill_opacity=1.0)
    lines = VGroup()
    for k, yy in enumerate([0.32, 0.08, -0.16]):
        ln = Line([-0.22, yy, 0], [0.10, yy, 0], color="#6fb8ee", stroke_width=2.0)
        led = Dot([0.21, yy, 0], radius=0.03, color=MINT if k != 1 else AMBER)
        lines.add(ln, led)
    foot = Rectangle(width=0.40, height=0.08, stroke_width=0, fill_color="#2a557c", fill_opacity=1)
    foot.next_to(body, DOWN, buff=0.0)
    g = VGroup(body, lines, foot).scale(scale)
    g.set_z_index(Z_LBL)
    return g


def laptop_icon(stroke, fill, scale=0.62):
    screen = RoundedRectangle(corner_radius=0.07, width=0.98, height=0.62, stroke_color=stroke,
                              stroke_width=2.3, fill_color=fill, fill_opacity=1.0)
    inner = Rectangle(width=0.76, height=0.40, stroke_width=0, fill_color="#071a2f", fill_opacity=0.85).move_to(screen)
    base = Polygon([-0.54, -0.31, 0], [0.54, -0.31, 0], [0.68, -0.43, 0], [-0.68, -0.43, 0],
                   stroke_color=stroke, stroke_width=2.0, fill_color="#2a557c", fill_opacity=1.0)
    base.next_to(screen, DOWN, buff=-0.005)
    icon = VGroup(base, screen, inner).scale(scale)
    icon.set_z_index(Z_LBL)
    return icon


def cloud_icon():
    c = BLUE
    parts = VGroup(
        Ellipse(width=1.70, height=0.62, stroke_width=0, fill_color="#0d2340", fill_opacity=1.0),
        Circle(radius=0.36, stroke_width=0, fill_color="#0d2340", fill_opacity=1.0).shift(LEFT * 0.38 + UP * 0.16),
        Circle(radius=0.44, stroke_width=0, fill_color="#0d2340", fill_opacity=1.0).shift(RIGHT * 0.12 + UP * 0.22),
        Circle(radius=0.30, stroke_width=0, fill_color="#0d2340", fill_opacity=1.0).shift(RIGHT * 0.52 + UP * 0.10),
    )
    outline = Union(*[p.copy() for p in parts], color=c).set_stroke(color="#4f8fd0", width=2.2).set_fill("#0d2340", 1.0)
    g = VGroup(outline).move_to([CLOUD_C[0], CLOUD_C[1], 0])
    g.set_z_index(Z_PIPE_FILL + 1)
    return g


def pipe(x0, x1, h, color):
    """Horizontal pipe: filled body + top/bottom walls + open ends."""
    body = Rectangle(width=x1 - x0, height=h, stroke_width=0, fill_color="#0c1a2e", fill_opacity=1.0)
    body.move_to([(x0 + x1) / 2, DY, 0]).set_z_index(Z_PIPE_FILL)
    top = Line([x0, DY + h / 2, 0], [x1, DY + h / 2, 0], color=color, stroke_width=3.2).set_z_index(Z_WALL)
    bot = Line([x0, DY - h / 2, 0], [x1, DY - h / 2, 0], color=color, stroke_width=3.2).set_z_index(Z_WALL)
    e0 = Ellipse(width=0.14, height=h, stroke_color=color, stroke_width=2.2, fill_color="#0c1a2e",
                 fill_opacity=1.0).move_to([x0, DY, 0]).set_z_index(Z_WALL - 1)
    e1 = Ellipse(width=0.14, height=h, stroke_color=color, stroke_width=2.2, fill_color="#0c1a2e",
                 fill_opacity=1.0).move_to([x1, DY, 0]).set_z_index(Z_WALL - 1)
    return VGroup(body, e0, e1, top, bot)


def bit(color=BLUE):
    r = RoundedRectangle(corner_radius=0.03, width=BIT, height=BIT, stroke_color=color, stroke_width=1.2,
                         fill_color=color, fill_opacity=1.0)
    r.set_z_index(Z_BIT)
    return r


# ---------------- bit-flow schedules (pure functions of time) ----------------
SIM_DT = 1.0 / 480.0

# Pipe traversal times (seconds to cross one pipe), chosen so the speed change on
# leaving the network cloud is unmistakable: ~3.5-3.8x.
S1_T_RS, S1_T_RC = 1.60, 0.42     # Rs < Rc : slow narrow Rs, fast wide Rc
S2_T_RS, S2_T_RC = 0.42, 1.45     # Rs > Rc : fast wide Rs, slow narrow Rc
PIPE_LEN = P1_X1 - P1_X0


class Flow:
    """Pre-simulated bit motion, sampled as a pure function of time.

    Bits leave the server every emit_gap seconds and travel at the speed of the
    server-side pipe (length / t_rs).  Once a bit enters the client-side pipe it
    travels at that pipe's speed (length / t_rc), and the client-side pipe accepts
    the next bit only once every dt_c.  A bit never gets closer than SPACING to the
    bit ahead, so when Rs > Rc bits stop before the Rc entrance and the queue grows
    back into the network cloud; when Rs < Rc every bit passes straight through and
    speeds up on entering the wider Rc pipe (gaps between bits stretch).
    """

    def __init__(self, t0, t_stop, emit_gap, dt_c, t_rs, t_rc, t_end=TOTAL_DURATION):
        self.emit_gap = emit_gap
        self.dt_c = dt_c
        self.t_rs, self.t_rc = t_rs, t_rc
        self.v_rs = PIPE_LEN / t_rs
        self.v_rc = PIPE_LEN / t_rc
        self.x_start = SRV_X + 0.40
        self.x_gate = P2_X0 - 0.16          # front-of-queue position, just before Rc pipe
        self.x_end = CLI_X - 0.42
        births = []
        k = 0
        while t0 + k * emit_gap <= t_stop:
            births.append(t0 + k * emit_gap)
            k += 1
        self.n = len(births)
        self.times = []
        self.xs = [[] for _ in births]
        self.active = [[] for _ in births]
        x = [None] * self.n
        released = [False] * self.n
        last_release = -1e9
        t = 0.0
        while t <= t_end + SIM_DT:
            self.times.append(t)
            for i in range(self.n):
                if x[i] is None and t >= births[i]:
                    x[i] = self.x_start
            front = None
            for i in range(self.n):
                if x[i] is None:
                    self.xs[i].append(0.0)
                    self.active[i].append(False)
                    continue
                v = self.v_rc if released[i] else self.v_rs
                nx = x[i] + v * SIM_DT
                if not released[i]:
                    limit = self.x_gate
                    if front is not None:
                        limit = min(limit, x[front] - SPACING)
                    nx = min(nx, limit)
                    at_gate = nx >= self.x_gate - 1e-6
                    head = (front is None) or (released[front] and x[front] - self.x_gate >= SPACING - 1e-6)
                    if at_gate and head and (t - last_release) >= self.dt_c - 1e-9:
                        released[i] = True
                        last_release = t
                x[i] = nx
                self.xs[i].append(nx)
                self.active[i].append(nx <= self.x_end)
                front = i
            t += SIM_DT

    def pos(self, i, t):
        if t <= self.times[0]:
            return 0.0, False
        j = int(t / SIM_DT)
        j = min(max(j, 0), len(self.times) - 2)
        a = (t - self.times[j]) / SIM_DT
        x = self.xs[i][j] * (1 - a) + self.xs[i][j + 1] * a
        vis = self.active[i][j] and self.active[i][j + 1]
        if self.xs[i][j] == 0.0 and not self.active[i][j]:
            vis = False
        return x, vis


class ThroughputScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    # ---------- phase badge ----------
    def phase_label(self, parts_fn, color):
        txt = parts_fn()
        fit_width(txt, 5.7)
        txt.move_to(self.phase_box).set_z_index(Z_BADGE + 1)
        return txt

    def swap_phase(self, parts_fn, color):
        new_txt = self.phase_label(parts_fn, color)
        self.play(FadeOut(self.phase_txt, run_time=0.08))
        self.phase_box.set_stroke(color=color, width=1.7)
        self.play(FadeIn(new_txt, run_time=0.10))
        self.phase_txt = new_txt

    def swap_card(self, content):
        self.play(FadeOut(self.card_content, run_time=0.10))
        self.play(FadeIn(content, run_time=0.12))
        self.card_content = content

    # ---------- cards ----------
    def card_header(self, title, tag, color):
        top = CARD_Y + CARD_H / 2 - 0.40
        title.move_to([-CARD_W / 2 + 0.38 + title.width / 2, top, 0]).set_z_index(Z_LBL + 1)
        p_txt = mono(tag, 11.5, BG if color != MUTED else TEXT, BOLD)
        p_bg = RoundedRectangle(corner_radius=0.12, width=p_txt.width + 0.34, height=0.34, stroke_width=0,
                                fill_color=color if color != MUTED else SLATE, fill_opacity=1.0)
        p_txt.move_to(p_bg)
        pill = VGroup(p_bg, p_txt)
        pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, top, 0]).set_z_index(Z_LBL + 1)
        return VGroup(title, pill)

    def bullet_line(self, mob, color=BLUE):
        sq = Square(side_length=0.10, stroke_width=0, fill_color=color, fill_opacity=1.0)
        return VGroup(sq, mob).arrange(RIGHT, buff=0.18)

    def intro_card(self):
        title = sans("Throughput", 19, TEXT, BOLD)
        hdr = self.card_header(title, "1.4", AMBER)
        l1 = sans("throughput: rate (bits/time unit) at which bits", 16.5, CORAL, slant=ITALIC)
        l2 = sans("are being sent from sender to receiver", 16.5, TEXT)
        d = VGroup(l1, l2).arrange(DOWN, buff=0.10, aligned_edge=LEFT)
        b1 = self.bullet_line(VGroup(sans("instantaneous: ", 16, CORAL, slant=ITALIC),
                                     sans("rate at given point in time", 16, TEXT)).arrange(RIGHT, buff=0.02))
        b2 = self.bullet_line(VGroup(sans("average: ", 16, CORAL, slant=ITALIC),
                                     sans("rate over longer period of time", 16, TEXT)).arrange(RIGHT, buff=0.02))
        bl = VGroup(b1, b2).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        body = VGroup(d, bl).arrange(DOWN, buff=0.30, aligned_edge=LEFT)
        fit_width(body, CARD_W - 0.8)
        body.move_to([0, CARD_Y - 0.02, 0]).set_z_index(Z_LBL + 1)
        cap = sans("server, with file of F bits to send to client", 14, MUTED)
        cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0]).set_z_index(Z_LBL + 1)
        return VGroup(hdr, body, cap)

    def scenario_card(self, op, answer_sub, color, queue_note):
        rel = relation(op, 26, CORAL)
        q = sans("What is average end-end throughput?", 18, TEXT)
        title = VGroup(rel, q).arrange(RIGHT, buff=0.22)
        hdr = self.card_header(title, "1 / 2" if op == "<" else "2 / 2", color)
        ans_l = sans("average end-end throughput = ", 19, TEXT)
        expr = min_expr(20, TEXT)
        ans_r = VGroup(mono("=", 19, TEXT, BOLD), rsym(answer_sub, 20, color)).arrange(RIGHT, buff=0.10)
        ans = VGroup(ans_l, expr, ans_r).arrange(RIGHT, buff=0.14)
        fit_width(ans, CARD_W - 0.8)
        box = RoundedRectangle(corner_radius=0.12, width=7.55, height=0.92, stroke_color=color, stroke_width=1.6,
                               fill_color="#0e1b30", fill_opacity=1.0).set_z_index(Z_BOX + 2)
        ans.move_to(box).set_z_index(Z_LBL + 1)
        grp = VGroup(box, ans).move_to([0, CARD_Y + 0.10, 0])
        note = sans(queue_note, 15, MUTED)
        fit_width(note, CARD_W - 0.8)
        note.move_to([0, CARD_Y - CARD_H / 2 + 0.40, 0]).set_z_index(Z_LBL + 1)
        return VGroup(hdr, grp, note), grp

    def bottleneck_card(self):
        title = sans("bottleneck link", 20, CORAL, BOLD, slant=ITALIC)
        hdr = self.card_header(title, "1.4", CORAL)
        d1 = sans("link on end-end path that constrains", 19, TEXT)
        d2 = sans("end-end throughput", 19, TEXT)
        d = VGroup(d1, d2).arrange(DOWN, buff=0.10)
        box = RoundedRectangle(corner_radius=0.12, width=7.55, height=1.18, stroke_color=CORAL, stroke_width=2.2,
                               fill_color="#0e1b30", fill_opacity=1.0).set_z_index(Z_BOX + 2)
        d.move_to(box).set_z_index(Z_LBL + 1)
        grp = VGroup(box, d).move_to([0, CARD_Y + 0.22, 0])
        n1 = sans("per-connection end-end throughput: ", 15.5, MUTED)
        e2 = VGroup(mono("min(", 16, TEXT, BOLD), rsym("c", 16), mono(",", 16, TEXT, BOLD), rsym("s", 16),
                    mono(",", 16, TEXT, BOLD), VGroup(Text("R", font=SANS, font_size=16, color=TEXT, weight=BOLD, slant=ITALIC)), mono("/10)", 16, TEXT, BOLD)).arrange(RIGHT, buff=0.05)
        note = VGroup(n1, e2).arrange(RIGHT, buff=0.06)
        n2 = sans("in practice: Rc or Rs is often bottleneck", 15, MUTED)
        notes = VGroup(note, n2).arrange(DOWN, buff=0.12)
        notes.move_to([0, CARD_Y - CARD_H / 2 + 0.52, 0]).set_z_index(Z_LBL + 1)
        return VGroup(hdr, grp, notes)

    # ---------- pipes & labels ----------
    def pipe_labels(self, h1, h2):
        """'link capacity  Rs bits/sec' under each pipe."""
        out = VGroup()
        for (x0, x1, h, sub) in [(P1_X0, P1_X1, h1, "s"), (P2_X0, P2_X1, h2, "c")]:
            cx = (x0 + x1) / 2
            a = sans("link capacity", 14, MUTED)
            b = VGroup(rsym(sub, 18, TEXT), sans("bits/sec", 15, TEXT)).arrange(RIGHT, buff=0.10)
            g = VGroup(a, b).arrange(DOWN, buff=0.06).move_to([cx, DY - WIDE / 2 - 0.58, 0]).set_z_index(Z_LBL)
            out.add(g)
        return out

    def build_diagram(self, h1, h2, c1=BLUE, c2=TEAL):
        p1 = pipe(P1_X0, P1_X1, h1, c1)
        p2 = pipe(P2_X0, P2_X1, h2, c2)
        lab = self.pipe_labels(h1, h2)
        return p1, p2, lab

    # ---------- meter ----------
    def meter_row(self, sub, y, frac, color):
        lab = VGroup(rsym(sub, 20, TEXT), sans("bits/sec", 14, MUTED)).arrange(RIGHT, buff=0.08)
        lab.move_to([BAR_X0 - 0.16 - lab.width / 2, y, 0]).set_z_index(Z_LBL)
        bg = RoundedRectangle(corner_radius=0.06, width=BAR_W, height=BAR_H, stroke_color=SLATE, stroke_width=1.4,
                              fill_color="#0a1424", fill_opacity=1).move_to([BAR_X0 + BAR_W / 2, y, 0]).set_z_index(Z_BOX)
        fill = Rectangle(width=BAR_W * frac, height=BAR_H - 0.08, stroke_width=0, fill_color=color,
                         fill_opacity=0.9).move_to([BAR_X0 + BAR_W * frac / 2, y, 0]).set_z_index(Z_BOX + 1)
        return lab, bg, fill

    def result_line(self, answer_sub, color):
        a = sans("average end-end throughput = ", 18, TEXT)
        e = min_expr(19, TEXT)
        c = VGroup(mono("=", 18, TEXT, BOLD), rsym(answer_sub, 19, color)).arrange(RIGHT, buff=0.10)
        g = VGroup(a, e, c).arrange(RIGHT, buff=0.14).move_to([0, RES_Y, 0]).set_z_index(Z_LBL)
        return g

    # ---------- static ----------
    def build_static(self):
        self.title = sans("THROUGHPUT", 38, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("Chapter 1 · 1.4 · Performance: loss, delay, throughput", 14.0, MUTED).move_to([0, 6.64, 0])
        self.phase_box = RoundedRectangle(corner_radius=0.23, width=6.20, height=0.46, stroke_color=MUTED,
                                          stroke_width=1.6, fill_color=PANEL_FILL, fill_opacity=0.96)
        self.phase_box.move_to([0, 5.98, 0]).set_z_index(Z_BADGE)
        self.phase_txt = sans("THROUGHPUT: SENDER TO RECEIVER", 13.5, MUTED, BOLD).move_to(self.phase_box)
        self.phase_txt.set_z_index(Z_BADGE + 1)

        self.server = server_icon().move_to([SRV_X, DY + 0.02, 0])
        self.client = laptop_icon(GREEN, "#0d3a2a", 0.66).move_to([CLI_X, DY, 0])
        self.cloud = cloud_icon()
        self.lbl_srv = VGroup(sans("server", 14, TEXT, BOLD), sans("file of F bits", 12.5, MUTED)).arrange(DOWN, buff=0.04)
        self.lbl_srv.move_to([SRV_X, DY - 0.92, 0]).set_z_index(Z_LBL)
        self.lbl_cli = sans("client", 14, TEXT, BOLD).move_to([CLI_X, DY - 0.92, 0]).set_z_index(Z_LBL)

        # intro diagram: both pipes medium (slide 13 shows equal pipes)
        self.p1, self.p2, self.plab = self.build_diagram(0.46, 0.46)

        # meter
        self.meter_title = sans("average end-end throughput", 15, MUTED, BOLD).move_to([0, METER_TITLE_Y, 0])
        self.rs_lab, self.rs_bg, self.rs_fill = self.meter_row("s", ROW_RS_Y, 0.5, DIM)
        self.rc_lab, self.rc_bg, self.rc_fill = self.meter_row("c", ROW_RC_Y, 0.5, DIM)

        self.card = RoundedRectangle(corner_radius=0.18, width=CARD_W, height=CARD_H, stroke_color=SLATE,
                                     stroke_width=1.6, fill_color=PANEL_FILL, fill_opacity=0.96)
        self.card.move_to([0, CARD_Y, 0]).set_z_index(Z_BOX)
        self.card_content = self.intro_card()

        self.prog_bg = Rectangle(width=9.0, height=0.09, stroke_width=0, fill_color="#111d30",
                                 fill_opacity=1.0).move_to([0, -7.82, 0]).set_z_index(Z_BADGE)
        self.prog_tracker = ValueTracker(0.0)
        self.prog_bar = always_redraw(lambda: Rectangle(
            width=max(0.001, 9.0 * self.prog_tracker.get_value()), height=0.09, stroke_width=0,
            fill_color=AMBER, fill_opacity=1.0,
        ).move_to([-4.5 + 4.5 * self.prog_tracker.get_value(), -7.82, 0]).set_z_index(Z_BADGE + 1))

        def _upd_prog(mob, dt):
            self.prog_tracker.set_value(np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0))
        self.prog_bg.add_updater(_upd_prog)

        self.add(self.title, self.subtitle, self.phase_box, self.phase_txt,
                 self.cloud, self.p1, self.p2, self.plab, self.server, self.client, self.lbl_srv, self.lbl_cli,
                 self.meter_title, self.rs_lab, self.rs_bg, self.rs_fill, self.rc_lab, self.rc_bg, self.rc_fill,
                 self.card, self.card_content, self.prog_bg, self.prog_bar)

    # ---------- flow animation ----------
    def run_flow(self, flow, until, color=BLUE):
        mobs = VGroup(*[bit(color) for _ in range(flow.n)])
        for m in mobs:
            m.set_opacity(0)
        self.add(mobs)

        def make_upd(i):
            b = i

            def _u(mob, alpha):
                t = self.renderer.time
                x, vis = flow.pos(b, t); y = DY
                if vis:
                    mob.move_to([x, y, 0]).set_opacity(1)
                else:
                    mob.set_opacity(0)
            return _u

        rt = max(0.05, until - self.renderer.time)
        self.play(*[UpdateFromAlphaFunc(mobs[i], make_upd(i)) for i in range(len(mobs))],
                  run_time=rt, rate_func=linear)
        return mobs


    # ---------- scenario helpers ----------
    def bn_box(self, which):
        """Crisp coral highlight square around the bottleneck pipe (+ soft glow)."""
        target = self.p1 if which == "s" else self.p2
        # keep the box clear of the cloud: small horizontal buff, generous vertical buff
        w = target.width + 0.08
        glow = RoundedRectangle(corner_radius=0.08, width=w + 0.06, height=WIDE + 0.34 + 0.06,
                                stroke_color=CORAL, stroke_width=9.0, stroke_opacity=0.28,
                                fill_opacity=0).move_to([target.get_center()[0], DY, 0])
        box = RoundedRectangle(corner_radius=0.06, width=w, height=WIDE + 0.34,
                               stroke_color=CORAL, stroke_width=4.2,
                               fill_opacity=0).move_to([target.get_center()[0], DY, 0])
        g = VGroup(glow, box).set_z_index(Z_HL)
        return g

    def bn_tag(self, which):
        """Small 'bottleneck link' tag under the constraining pipe label."""
        x0, x1 = (P1_X0, P1_X1) if which == "s" else (P2_X0, P2_X1)
        t = sans("bottleneck link", 14, CORAL, BOLD, slant=ITALIC)
        t.move_to([(x0 + x1) / 2, DY - WIDE / 2 - 1.22, 0]).set_z_index(Z_LBL)
        return t

    def meter_fills(self, fs, fc, cs, cc):
        a = Rectangle(width=BAR_W * fs, height=BAR_H - 0.08, stroke_width=0, fill_color=cs,
                      fill_opacity=0.9).move_to([BAR_X0 + BAR_W * fs / 2, ROW_RS_Y, 0]).set_z_index(Z_BOX + 1)
        b = Rectangle(width=BAR_W * fc, height=BAR_H - 0.08, stroke_width=0, fill_color=cc,
                      fill_opacity=0.9).move_to([BAR_X0 + BAR_W * fc / 2, ROW_RC_Y, 0]).set_z_index(Z_BOX + 1)
        return a, b

    def set_diagram(self, h1, h2, c1, c2):
        return self.build_diagram(h1, h2, c1, c2)

    def construct(self):
        self.build_static()

        # 0.00 - 2.30 s : intro (Throughput definition, slide 13)
        self.wait_until(2.30)

        # ---- switch to scenario 1: Rs < Rc ----
        n1, n2, nlab = self.set_diagram(NARROW, WIDE, CORAL, TEAL)
        m_rs, m_rc = self.meter_fills(0.42, 0.86, CORAL, TEAL)
        self.play(FadeOut(self.p1), FadeOut(self.p2), FadeOut(self.plab), FadeOut(self.card_content),
                  FadeOut(self.phase_txt), FadeOut(self.rs_fill), FadeOut(self.rc_fill), run_time=0.18)
        ph1 = self.phase_label(lambda: VGroup(relation("<", 15, BLUE),
                                             sans("WHAT IS AVERAGE END-END THROUGHPUT?", 13, BLUE, BOLD)
                                             ).arrange(RIGHT, buff=0.16), BLUE)
        self.phase_box.set_stroke(color=BLUE, width=1.7)
        sc1_card, _ = self.scenario_card("<", "s", BLUE, "server sends bits (fluid) into pipe")
        self.play(FadeIn(n1), FadeIn(n2), FadeIn(nlab), FadeIn(ph1), FadeIn(sc1_card),
                  FadeIn(m_rs), FadeIn(m_rc), run_time=0.20)
        self.phase_txt, self.card_content = ph1, sc1_card
        self.p1, self.p2, self.plab = n1, n2, nlab
        self.rs_fill, self.rc_fill = m_rs, m_rc

        # scenario 1 flow: Rs < Rc -> smooth flow, no queue
        f1 = Flow(t0=self.renderer.time + 0.05, t_stop=7.9, emit_gap=0.80, dt_c=0.40, t_rs=S1_T_RS, t_rc=S1_T_RC)
        bits1 = self.run_flow(f1, 6.30)
        tag1 = self.bn_tag("s")
        box1 = self.bn_box("s")
        res1 = self.result_line("s", BLUE)
        self.play(FadeIn(tag1, run_time=0.25), FadeIn(box1, run_time=0.25), FadeIn(res1, run_time=0.25))
        self.run_flow_continue(f1, bits1, 9.10)
        self.play(FadeOut(bits1, run_time=0.15))
        self.remove(bits1)

        # ---- switch to scenario 2: Rs > Rc ----
        q1, q2, qlab = self.set_diagram(WIDE, NARROW, BLUE, CORAL)
        m_rs2, m_rc2 = self.meter_fills(0.86, 0.42, BLUE, CORAL)
        self.play(FadeOut(self.p1), FadeOut(self.p2), FadeOut(self.plab), FadeOut(self.card_content),
                  FadeOut(self.phase_txt), FadeOut(self.rs_fill), FadeOut(self.rc_fill),
                  FadeOut(tag1), FadeOut(box1), FadeOut(res1), run_time=0.18)
        ph2 = self.phase_label(lambda: VGroup(relation(">", 15, AMBER),
                                             sans("WHAT IS AVERAGE END-END THROUGHPUT?", 13, AMBER, BOLD)
                                             ).arrange(RIGHT, buff=0.16), AMBER)
        self.phase_box.set_stroke(color=AMBER, width=1.7)
        sc2_card, _ = self.scenario_card(">", "c", AMBER,
                                         "queue length grows when arrival rate to link exceeds output link capacity")
        self.play(FadeIn(q1), FadeIn(q2), FadeIn(qlab), FadeIn(ph2), FadeIn(sc2_card),
                  FadeIn(m_rs2), FadeIn(m_rc2), run_time=0.20)
        self.phase_txt, self.card_content = ph2, sc2_card
        self.p1, self.p2, self.plab = q1, q2, qlab
        self.rs_fill, self.rc_fill = m_rs2, m_rc2

        f2 = Flow(t0=self.renderer.time + 0.05, t_stop=15.2, emit_gap=0.50, dt_c=1.00, t_rs=S2_T_RS, t_rc=S2_T_RC)
        bits2 = self.run_flow(f2, 14.40)
        tag2 = self.bn_tag("c")
        box2 = self.bn_box("c")
        res2 = self.result_line("c", AMBER)
        self.play(FadeIn(tag2, run_time=0.25), FadeIn(box2, run_time=0.25), FadeIn(res2, run_time=0.25))
        self.run_flow_continue(f2, bits2, 16.90)
        self.play(FadeOut(bits2, run_time=0.15))
        self.remove(bits2)

        # ---- bottleneck link definition ----
        self.play(FadeOut(self.card_content), FadeOut(self.phase_txt), run_time=0.15)
        ph3 = self.phase_label(lambda: sans("BOTTLENECK LINK", 13.5, CORAL, BOLD), CORAL)
        self.phase_box.set_stroke(color=CORAL, width=1.7)
        bn = self.bottleneck_card()
        self.play(FadeIn(ph3), FadeIn(bn), run_time=0.20)
        self.phase_txt, self.card_content = ph3, bn
        glow = box2
        self.wait(0.30)
        self.wait_until(21.90)

        # ---- reset to intro (sequential FadeOut -> FadeIn) for seamless loop ----
        self.play(FadeOut(self.p1), FadeOut(self.p2), FadeOut(self.plab), FadeOut(self.card_content),
                  FadeOut(self.phase_txt), FadeOut(self.rs_fill), FadeOut(self.rc_fill),
                  FadeOut(tag2), FadeOut(box2), FadeOut(res2), run_time=0.30)
        r1, r2, rlab = self.build_diagram(0.46, 0.46)
        d_rs, d_rc = self.meter_fills(0.5, 0.5, DIM, DIM)
        self.phase_box.set_stroke(color=MUTED, width=1.6)
        ph0 = self.phase_label(lambda: sans("THROUGHPUT: SENDER TO RECEIVER", 13.5, MUTED, BOLD), MUTED)
        c0 = self.intro_card()
        self.play(FadeIn(r1), FadeIn(r2), FadeIn(rlab), FadeIn(ph0), FadeIn(c0),
                  FadeIn(d_rs), FadeIn(d_rc), run_time=0.30)
        self.p1, self.p2, self.plab = r1, r2, rlab
        self.phase_txt, self.card_content = ph0, c0
        self.rs_fill, self.rc_fill = d_rs, d_rc
        self.wait_until(TOTAL_DURATION)

    def run_flow_continue(self, flow, mobs, until):
        def make_upd(i):
            b = i

            def _u(mob, alpha):
                t = self.renderer.time
                x, vis = flow.pos(b, t); y = DY
                if vis:
                    mob.move_to([x, y, 0]).set_opacity(1)
                else:
                    mob.set_opacity(0)
            return _u

        rt = max(0.05, until - self.renderer.time)
        self.play(*[UpdateFromAlphaFunc(mobs[i], make_upd(i)) for i in range(len(mobs))],
                  run_time=rt, rate_func=linear)
