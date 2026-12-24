"""
protocol_scene.py — Chapter 1: Introduction
What's a protocol? (Section 1.1.3 · CCEN 356)

100% grounded in Hamad Yahya's Chapter 1 slides (Lecture 1):
- Lecture 1, slide 11 (Introduction: 1-11): What's a protocol?
    Human protocols: "what's the time?" · "I have a question" · introductions
    Network protocols: computers (devices) rather than humans ·
        all communication activity in Internet governed by protocols
    Protocols define the format, order of messages sent and received among
        network entities, and actions taken on message transmission, receipt
    Rules for: ... specific messages sent · ... specific actions taken when
        message received, or other events
- Lecture 1, slide 12 (Introduction: 1-12): What's a protocol?
    A human protocol and a computer network protocol:
    Hi / Hi / Got the time? / 2:00  |  TCP connection request /
    TCP connection response / GET http://gaia.cs.umass.edu/kurose_ross / <file>
    time (going down) · Q: other human protocols?
- Lecture 1, slide 13 (Introduction: 1-13): Practice: what does a protocol define?
    a protocol defines the format and order of messages, and the actions taken
        when they are sent or received
    example: a server that receives a TCP connection request must reply with a
        TCP connection response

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
INNER = "#0e1b30"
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

# ---- dual ladder geometry ----
HL, HR = -3.85, -1.05          # human protocol lifelines
NL, NR = 1.05, 3.85            # network protocol lifelines
ICON_Y = 4.62
LIFE_TOP = 4.02
LIFE_BOT = -1.90
ROWS = [(3.50, 3.00), (2.10, 1.60), (0.70, 0.20), (-0.70, -1.20)]   # (start y, end y)

CARD_W = 8.20
CARD_H = 4.50
CARD_Y = -4.75


def sans(text, size, color=TEXT, weight=NORMAL, slant=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight, slant=slant)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


def person_icon(stroke, fill, hair):
    """Simple person bust (head + shoulders), series palette."""
    head = Circle(radius=0.25, stroke_color=stroke, stroke_width=2.2,
                  fill_color=fill, fill_opacity=1.0).move_to([0, 0.22, 0])
    hair_arc = Arc(radius=0.25, start_angle=0.15 * PI, angle=0.70 * PI, stroke_color=hair,
                   stroke_width=5.0).move_arc_center_to([0, 0.22, 0])
    shoulders = Arc(radius=0.40, start_angle=0, angle=PI, stroke_color=stroke, stroke_width=2.2,
                    fill_color=fill, fill_opacity=1.0).move_arc_center_to([0, -0.42, 0])
    base = Line([-0.40, -0.42, 0], [0.40, -0.42, 0], stroke_color=stroke, stroke_width=2.2)
    g = VGroup(shoulders, base, head, hair_arc)
    g.set_z_index(Z_LBL)
    return g


def laptop_icon(stroke, fill, scale=0.62):
    screen = RoundedRectangle(
        corner_radius=0.07, width=0.98, height=0.62,
        stroke_color=stroke, stroke_width=2.3,
        fill_color=fill, fill_opacity=1.0,
    )
    inner = Rectangle(width=0.76, height=0.40, stroke_width=0,
                      fill_color="#071a2f", fill_opacity=0.85).move_to(screen)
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


def server_icon(stroke, fill):
    body = RoundedRectangle(corner_radius=0.06, width=0.50, height=0.92,
                            stroke_color=stroke, stroke_width=2.2,
                            fill_color=fill, fill_opacity=1.0)
    slots = VGroup()
    for dy in (0.28, 0.08, -0.12):
        slots.add(Line([-0.16, dy, 0], [0.08, dy, 0], stroke_color=stroke, stroke_width=1.8))
        slots.add(Dot([0.16, dy, 0], radius=0.025, color=GREEN))
    g = VGroup(body, slots).move_to([0, 0.02, 0])
    g.set_z_index(Z_LBL)
    return g


def msg_arrow(x0, y0, x1, y1, color):
    a = Arrow([x0, y0, 0], [x1, y1, 0], buff=0.0, color=color, stroke_width=4.0,
              max_tip_length_to_length_ratio=0.12, tip_length=0.18,
              max_stroke_width_to_length_ratio=10)
    a.set_z_index(Z_HL)
    return a


class ProtocolScene(Scene):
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

    def swap_card(self, content):
        self.play(FadeOut(self.card_content, run_time=0.10))
        self.play(FadeIn(content, run_time=0.12))
        self.card_content = content

    # -------- card helpers --------
    def card_header(self, title, tag, color):
        top = CARD_Y + CARD_H / 2 - 0.42
        title = title.copy()
        fit_width(title, 5.9)
        title.move_to([-CARD_W / 2 + 0.38 + title.width / 2, top, 0]).set_z_index(Z_LBL + 1)
        p_txt = mono(tag, 11.5, BG if color != MUTED else TEXT, BOLD)
        p_bg = RoundedRectangle(corner_radius=0.12, width=p_txt.width + 0.34, height=0.34,
                                stroke_width=0, fill_color=color if color != MUTED else SLATE,
                                fill_opacity=1.0)
        p_txt.move_to(p_bg)
        pill = VGroup(p_bg, p_txt)
        pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, top, 0]).set_z_index(Z_LBL + 1)
        return VGroup(title, pill)

    def inner_box(self, color, h=2.55, y=None):
        if y is None:
            y = CARD_Y - 0.05
        return RoundedRectangle(
            corner_radius=0.12, width=7.55, height=h,
            stroke_color=color, stroke_width=1.6,
            fill_color=INNER, fill_opacity=1.0,
        ).move_to([0, y, 0]).set_z_index(Z_BOX + 2)

    def card_caption(self, mob):
        fit_width(mob, CARD_W - 0.64)
        mob.move_to([0, CARD_Y - CARD_H / 2 + 0.40, 0]).set_z_index(Z_LBL + 1)
        return mob

    def bullet(self, mob, color=BLUE):
        sq = Square(side_length=0.10, stroke_width=0, fill_color=color, fill_opacity=1.0)
        sq.align_to(mob, UP).shift(DOWN * 0.10) if mob.height > 0.45 else None
        return VGroup(sq, mob).arrange(RIGHT, buff=0.18, aligned_edge=UP if mob.height > 0.45 else ORIGIN)

    # -------- card contents --------
    def build_idle_card(self):
        g = self.card_header(sans("What\u2019s a protocol?", 18, TEXT, BOLD), "1.1.3", MUTED)
        box = self.inner_box(SLATE, h=2.70)
        col_l_x, col_r_x = -3.45, 0.25
        top = box.get_top()[1] - 0.40
        h1 = sans("Human protocols:", 16, CORAL, BOLD, ITALIC)
        h2 = sans("Network protocols:", 16, CORAL, BOLD, ITALIC)
        h1.move_to([col_l_x + h1.width / 2, top, 0])
        h2.move_to([col_r_x + h2.width / 2, top, 0])
        left_items = ["\u201cwhat\u2019s the time?\u201d", "\u201cI have a question\u201d", "introductions"]
        left = VGroup(*[self.bullet(sans(s, 14.5, TEXT)) for s in left_items]).arrange(DOWN, buff=0.26, aligned_edge=LEFT)
        left.next_to(h1, DOWN, buff=0.30).align_to(h1, LEFT).shift(RIGHT * 0.05)
        r1 = sans("computers (devices) rather than humans", 14.0, TEXT)
        r2 = VGroup(sans("all communication activity in Internet", 14.0, TEXT),
                    sans("governed by protocols", 14.0, TEXT)).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        right = VGroup(self.bullet(r1), self.bullet(r2)).arrange(DOWN, buff=0.26, aligned_edge=LEFT)
        right.next_to(h2, DOWN, buff=0.30).align_to(h2, LEFT).shift(RIGHT * 0.05)
        content = VGroup(h1, h2, left, right).set_z_index(Z_LBL + 2)
        cap = self.card_caption(sans("A human protocol and a computer network protocol:", 14.0, MUTED))
        return VGroup(g, box, content, cap)

    def msg_chip(self, label, color, font=SANS):
        t = Text(label, font=font, font_size=15, color=color, weight=BOLD)
        fit_width(t, 3.2)
        b = RoundedRectangle(corner_radius=0.12, width=t.width + 0.40, height=0.50,
                             stroke_color=color, stroke_width=1.6, fill_color=INNER, fill_opacity=1.0)
        t.move_to(b)
        return VGroup(b, t)

    def build_msg_card(self, i, h_label, n_label, n_font, action_lines, caption):
        color = BLUE if i in (0, 2) else GREEN
        g = self.card_header(sans("Rules for:", 18, TEXT, BOLD), f"{i + 1} / 4", color)
        box = self.inner_box(color, h=2.70)
        bt, bb = box.get_top()[1], box.get_bottom()[1]
        rule = sans("… specific messages sent", 16, color, BOLD)
        rule.move_to([0, bt - 0.36, 0])
        ch = self.msg_chip(h_label, AMBER)
        cn = self.msg_chip(n_label, color, n_font)
        fit_width(cn, 3.45)
        y_chip = bt - 0.98
        ch.move_to([-1.85, y_chip, 0]); cn.move_to([1.85, y_chip, 0])
        act_hdr = sans("… specific actions taken when message received, or other events", 14.0, MUTED)
        fit_width(act_hdr, 7.0)
        act_hdr.move_to([0, y_chip - 0.62, 0])
        parts = [rule, ch, cn, act_hdr]
        if action_lines:
            act = VGroup(*[sans(t, 14.5, TEXT) for t in action_lines]).arrange(DOWN, buff=0.08)
            fit_width(act, 7.0)
            act.next_to(act_hdr, DOWN, buff=0.18)
            if act.get_bottom()[1] < bb + 0.14:
                act.shift(UP * (bb + 0.14 - act.get_bottom()[1]))
            parts.append(act)
        content = VGroup(*parts).set_z_index(Z_LBL + 2)
        cap = self.card_caption(caption)
        return VGroup(g, box, content, cap)

    def build_def_card(self):
        g = self.card_header(sans("What\u2019s a protocol?", 18, TEXT, BOLD), "1.1.3", AMBER)
        box = self.inner_box(AMBER, h=2.70)
        L = 15.5
        lines = [
            VGroup(sans("Protocols",  L, TEXT), sans("define", L, TEXT), sans("the", L, TEXT),
                   sans("format,", L, CORAL, BOLD, ITALIC), sans("order of", L, CORAL, BOLD, ITALIC)).arrange(RIGHT, buff=0.11),
            VGroup(sans("messages sent and received", L, CORAL, BOLD, ITALIC),
                   sans("among", L, TEXT)).arrange(RIGHT, buff=0.11),
            VGroup(sans("network entities,", L, TEXT), sans("and", L, TEXT),
                   sans("actions taken", L, CORAL, BOLD, ITALIC)).arrange(RIGHT, buff=0.11),
            sans("on message transmission, receipt", L, CORAL, BOLD, ITALIC),
        ]
        defin = VGroup(*lines).arrange(DOWN, buff=0.20)
        fit_width(defin, 7.0)
        defin.move_to(box).set_z_index(Z_LBL + 2)
        cap = self.card_caption(sans("Rules for: \u2026 specific messages sent \u00b7 \u2026 specific actions taken", 13.0, MUTED))
        return VGroup(g, box, defin, cap)

    def build_practice_card(self):
        g = self.card_header(sans("Practice: what does a protocol define?", 18, TEXT, BOLD), "1 / 1", MINT)
        box = self.inner_box(MINT, h=2.70)
        q = sans("True or false?", 15.5, CORAL, BOLD)
        stmt = VGroup(
            sans("\u201cA protocol only specifies what messages look like. What a device", 13.5, TEXT),
            sans("does when it sends or receives a message is not part of the protocol.\u201d", 13.5, TEXT),
        ).arrange(DOWN, buff=0.08)
        ans = VGroup(sans("Answer:", 15.5, TEXT, BOLD), sans("false", 15.5, CORAL, BOLD)).arrange(RIGHT, buff=0.14)
        ex = VGroup(
            sans("a protocol defines the format and order of messages, and the actions taken", 12.5, MUTED),
            sans("when they are sent or received", 12.5, MUTED),
        ).arrange(DOWN, buff=0.06)
        body = VGroup(q, stmt, ans, ex).arrange(DOWN, buff=0.26)
        fit_width(body, 7.1)
        body.move_to(box).set_z_index(Z_LBL + 2)
        cap = self.card_caption(sans("example: a server that receives a TCP connection request must reply with a TCP connection response", 11.5, MUTED))
        return VGroup(g, box, body, cap)

    def build_q_card(self):
        g = self.card_header(VGroup(sans("Q:", 18, CORAL, BOLD), sans("other human protocols?", 18, TEXT, BOLD)).arrange(RIGHT, buff=0.14),
                             "1.1.3", CORAL)
        box = self.inner_box(CORAL, h=2.70)
        h1 = sans("Human protocols:", 17, CORAL, BOLD, ITALIC)
        items = ["\u201cwhat\u2019s the time?\u201d", "\u201cI have a question\u201d", "introductions"]
        lst = VGroup(*[self.bullet(sans(s, 16, TEXT), CORAL) for s in items]).arrange(DOWN, buff=0.30, aligned_edge=LEFT)
        body = VGroup(h1, lst).arrange(DOWN, buff=0.34, aligned_edge=LEFT)
        body.move_to(box).set_z_index(Z_LBL + 2)
        cap = self.card_caption(sans("all communication activity in Internet governed by protocols", 13.5, MUTED))
        return VGroup(g, box, body, cap)

    # -------- static layout --------
    def build_static(self):
        self.title = sans("WHAT\u2019S A PROTOCOL?", 40, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("Chapter 1 \u00b7 1.1.3 \u00b7 A human protocol and a computer network protocol", 14.0, MUTED)
        fit_width(self.subtitle, 8.2)
        self.subtitle.move_to([0, 6.64, 0])

        self.phase_box = RoundedRectangle(
            corner_radius=0.23, width=6.20, height=0.46,
            stroke_color=MUTED, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, 5.98, 0]).set_z_index(Z_BADGE)

        self.lab_h = sans("A human protocol", 17, TEXT, BOLD).move_to([(HL + HR) / 2, 5.32, 0])
        self.lab_n = sans("a computer network protocol", 17, TEXT, BOLD).move_to([(NL + NR) / 2, 5.32, 0])
        fit_width(self.lab_n, 3.6)

        self.p1 = person_icon(CORAL, "#3a1d2a", "#f7a08c").move_to([HL, ICON_Y, 0])
        self.p2 = person_icon(AMBER, "#3a3112", "#fcd66b").move_to([HR, ICON_Y, 0])
        self.laptop = laptop_icon(BLUE, "#0b4670", 0.62).move_to([NL, ICON_Y - 0.02, 0])
        self.server = server_icon("#5b7fb0", "#0d1d33").move_to([NR, ICON_Y, 0])

        self.lifelines = VGroup(*[
            DashedLine([x, LIFE_TOP, 0], [x, LIFE_BOT, 0], dash_length=0.12, dashed_ratio=0.55,
                       color="#2c4266", stroke_width=2.2)
            for x in (HL, HR, NL, NR)
        ]).set_z_index(Z_WIRE)

        self.time_line = Line([0, 4.05, 0], [0, -1.30, 0], color=MUTED, stroke_width=2.4).set_z_index(Z_WIRE)
        self.time_arrow = Arrow([0, -1.30, 0], [0, -1.75, 0], buff=0, color=MUTED, stroke_width=3.0,
                                tip_length=0.18, max_tip_length_to_length_ratio=0.5).set_z_index(Z_WIRE)
        self.time_lbl = sans("time", 15, MUTED).move_to([0, -2.10, 0]).set_z_index(Z_LBL)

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

        self.phase_txt = sans("READY \u00b7 WHAT\u2019S A PROTOCOL?", 13.5, MUTED, BOLD).move_to(self.phase_box)
        self.phase_txt.set_z_index(Z_BADGE + 1)
        self.card_content = self.build_idle_card()

        self.add(
            self.title, self.subtitle, self.phase_box, self.phase_txt,
            self.lab_h, self.lab_n, self.lifelines,
            self.p1, self.p2, self.laptop, self.server,
            self.time_line, self.time_arrow, self.time_lbl,
            self.card, self.card_content,
            self.prog_bg, self.prog_bar,
        )

        def _upd_prog(mob, dt):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0)
            self.prog_tracker.set_value(frac)
        self.prog_bg.add_updater(_upd_prog)

    # -------- message labels --------
    def label_above(self, mob, x0, y0, x1, y1, frac=0.5, gap=0.12):
        # place label centered horizontally in its column, sitting just above the arrow line
        cx = (x0 + x1) / 2
        y_line = max(y0, y1)
        mob.move_to([cx, y_line + gap + mob.height / 2 + 0.02, 0])
        mob.set_z_index(Z_LBL + 2)
        return mob

    def construct(self):
        self.build_static()
        drawn = []

        self.wait_until(1.30)
        self.swap_phase("A HUMAN PROTOCOL AND A COMPUTER NETWORK PROTOCOL", BLUE)

        steps = [
            # (human label mob, network label mob(s), direction, colors)
            dict(h=lambda: sans("Hi", 19, AMBER, BOLD),
                 n=lambda: VGroup(sans("TCP connection", 15.5, BLUE, BOLD),
                                  sans("request", 15.5, BLUE, BOLD)).arrange(DOWN, buff=0.05),
                 d=+1, hc=AMBER, nc=BLUE, hchip="Hi", nchip="TCP connection request", nf=SANS,
                 act=["example: a server that receives a TCP connection request", "must reply with a TCP connection response"],
                 cap=sans("Network protocols: computers (devices) rather than humans", 13.5, MUTED)),
            dict(h=lambda: sans("Hi", 19, AMBER, BOLD),
                 n=lambda: VGroup(sans("TCP connection", 15.5, GREEN, BOLD),
                                  sans("response", 15.5, GREEN, BOLD)).arrange(DOWN, buff=0.05),
                 d=-1, hc=AMBER, nc=GREEN, hchip="Hi", nchip="TCP connection response", nf=SANS,
                 act=[],
                 cap=sans("Network protocols: all communication activity in Internet governed by protocols", 13.5, MUTED)),
            dict(h=lambda: VGroup(sans("Got the", 18, AMBER, BOLD),
                                  sans("time?", 18, AMBER, BOLD)).arrange(DOWN, buff=0.05),
                 n=lambda: mono("GET http://gaia.cs.umass.edu/kurose_ross", 12.5, BLUE, BOLD),
                 d=+1, hc=AMBER, nc=BLUE, hchip="Got the time?", nchip="GET http://gaia.cs.umass.edu/kurose_ross", nf=MONO,
                 act=[],
                 cap=sans("A human protocol and a computer network protocol:", 13.5, MUTED)),
            dict(h=lambda: sans("2:00", 19, AMBER, BOLD),
                 n=lambda: mono("<file>", 17, GREEN, BOLD),
                 d=-1, hc=AMBER, nc=GREEN, hchip="2:00", nchip="<file>", nf=MONO,
                 act=[],
                 cap=sans("A human protocol and a computer network protocol:", 13.5, MUTED)),
        ]
        starts = [2.00, 4.60, 7.20, 10.00]
        ends = [4.40, 7.00, 9.80, 12.40]

        for i, st in enumerate(steps):
            self.wait_until(starts[i])
            y0, y1 = ROWS[i]
            if st["d"] > 0:
                hx0, hx1, nx0, nx1 = HL, HR, NL, NR
            else:
                hx0, hx1, nx0, nx1 = HR, HL, NR, NL
            ha = msg_arrow(hx0, y0, hx1, y1, st["hc"])
            na = msg_arrow(nx0, y0, nx1, y1, st["nc"])
            hl = st["h"]()
            nl = st["n"]()
            if i == 2:
                # GET label: one line, centered over the network column, above arrow start
                nl.move_to([(NL + NR) / 2, y0 + 0.24 + nl.height / 2, 0]).set_z_index(Z_LBL + 2)
                fit_width(nl, 3.55)
                self.label_above(hl, hx0, y0, hx1, y1)
            elif i == 0 or i == 1:
                # two-line TCP labels: sit above the higher end of the slanted arrow
                self.label_above(hl, hx0, y0, hx1, y1)
                nl.move_to([(NL + NR) / 2, y0 + 0.12 + nl.height / 2, 0]).set_z_index(Z_LBL + 2)
            else:
                self.label_above(hl, hx0, y0, hx1, y1)
                self.label_above(nl, nx0, y0, nx1, y1)
            self.play(Create(ha, run_time=0.55), Create(na, run_time=0.55))
            self.play(FadeIn(hl, shift=UP * 0.06, run_time=0.25), FadeIn(nl, shift=UP * 0.06, run_time=0.25))
            drawn += [ha, na, hl, nl]
            self.swap_card(self.build_msg_card(i, st["hchip"], st["nchip"], st["nf"], st["act"], st["cap"]))
            self.wait_until(ends[i])

        # ---------------- definition ----------------
        self.wait_until(12.60)
        self.swap_phase("PROTOCOLS DEFINE \u00b7 FORMAT, ORDER, ACTIONS", AMBER)
        self.swap_card(self.build_def_card())
        self.wait_until(16.40)

        # ---------------- practice ----------------
        self.swap_phase("PRACTICE: WHAT DOES A PROTOCOL DEFINE?", MINT)
        self.swap_card(self.build_practice_card())
        self.wait_until(19.60)

        # ---------------- Q: other human protocols? ----------------
        self.swap_phase("Q: OTHER HUMAN PROTOCOLS?", CORAL)
        self.swap_card(self.build_q_card())
        self.wait_until(22.20)

        # ---------------- reset: sequential FadeOut -> FadeIn ----------------
        self.play(*[FadeOut(m) for m in drawn], FadeOut(self.card_content), FadeOut(self.phase_txt), run_time=0.45)
        self.phase_box.set_stroke(color=MUTED, width=1.6)
        self.phase_txt = sans("READY \u00b7 WHAT\u2019S A PROTOCOL?", 13.5, MUTED, BOLD).move_to(self.phase_box)
        self.phase_txt.set_z_index(Z_BADGE + 1)
        self.card_content = self.build_idle_card()
        self.play(FadeIn(self.phase_txt), FadeIn(self.card_content), run_time=0.45)
        self.wait_until(TOTAL_DURATION)
