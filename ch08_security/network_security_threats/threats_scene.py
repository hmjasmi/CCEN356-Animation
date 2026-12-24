"""
threats_scene.py — CCEN 356 · Chapter 1 §1.6 / Chapter 8 §8.1
"Bad guys" — Network Security Threats: packet sniffing · IP spoofing · Denial of Service (DoS)

Slide-exact terminology audit (Hamad Yahya's slides only):
- Ch 1 Lecture 3, "1.6  Bad guys: packet interception" (Introduction: 1-85):
    packet "sniffing": broadcast media (shared Ethernet, wireless);
    promiscuous network interface reads/records all packets (e.g., including passwords!) passing by;
    hosts A, B, C; packet fields "src:B dest:A payload";
    Wireshark software used for our end-of-chapter labs is a (free) packet-sniffer
- Ch 1 Lecture 3, "1.6  Bad guys: fake identity" (Introduction: 1-86):
    IP spoofing: injection of packet with false source address; A, B, C; "src:B dest:A payload"
- Ch 1 Lecture 3, "1.6  Bad guys: denial of service" (Introduction: 1-87):
    target; Denial of Service (DoS): attackers make resources (server, bandwidth) unavailable to
    legitimate traffic by overwhelming resource with bogus traffic;
    1. select target  2. break into hosts around the network (see botnet)
    3. send packets to target from compromised hosts
- Ch 1 Lecture 3, "1.6  Practice: match the defense" (Introduction: 1-89): Flooding a server with traffic
- Ch 8 Lecture 24, "8.1  There are bad guys out there!" (Security: 8-9):
    eavesdrop: intercept messages; impersonation: can fake (spoof) source address in packet;
    denial of service: prevent service from being used by others (e.g., by overloading resources)
- Ch 8 Lecture 24, "8.1  Friends and enemies: Alice, Bob, Trudy" (Security: 8-7): Trudy (intruder)
  may intercept, delete, add messages

9:16 vertical (1080x1920), 30 fps, exact 24.0 s seamless loop.
Manim Community v0.22.1. Text-only (Inter + JetBrains Mono), zero LaTeX.
Strict sequential FadeOut -> FadeIn for every swap (zero Transform / ReplacementTransform).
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
PURPLE = "#b48cff"
CYAN = "#22d3ee"
MUTED = "#a4acbf"
TEXT = "#f1f5f9"
SLATE = "#243550"
LINK = "#2a4466"

SANS = "Inter"
MONO = "JetBrains Mono"

TOTAL_DURATION = 24.0

WIRE_Z = 2
BOX_Z = 5
HL_Z = 8
PACKET_Z = 14
LABEL_Z = 18
BADGE_Z = 22

# ---- stage geometry (sniffing / spoofing topology, mirrors Ch 1 L3 slides) ----
A_POS = np.array([-2.95, 2.75, 0.0])
C_POS = np.array([1.10, 2.75, 0.0])
B_POS = np.array([2.95, -0.95, 0.0])
R_POS = np.array([-1.15, 0.55, 0.0])
BUS_Y = 0.55
BUS_L = -2.95
BUS_R = 3.55
LANE_Y = -0.35
REC_Y = -2.20

CARD_W = 8.20
CARD_H = 2.60
CARD_Y = -5.25
CHIP_Y = -6.98

CHIP_NAMES = ["1  packet sniffing", "2  IP spoofing", "3  Denial of Service (DoS)"]
CHIP_COLS = [AMBER, PURPLE, CORAL]
INTRO_PHASE = "§1.6 · §8.1  ·  packet interception · fake identity · denial of service"


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


# ----------------------------------------------------------------------------
# Icons
# ----------------------------------------------------------------------------
def devil_face(color=CORAL):
    """Simple vector 'bad guy' face for the attacker / compromised hosts (as on the slide icons)."""
    g = VGroup()
    for dx in (-0.13, 0.13):
        horn = Triangle(stroke_width=0, fill_color=color, fill_opacity=1).scale(0.07).move_to([dx * 1.9, 0.15, 0])
        g.add(horn)
        g.add(Dot([dx, 0.02, 0], radius=0.04, color=color))
    g.add(Arc(radius=0.11, start_angle=PI * 1.15, angle=PI * 0.7, stroke_color=color, stroke_width=2.2).move_to([0, -0.03, 0]))
    return g


def laptop_icon(stroke=BLUE, fill="#0b4670", scale=0.78, face=None):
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
        fill_color="#2a557c" if stroke == BLUE else "#5a2430",
        fill_opacity=1.0,
    )
    base.next_to(screen, DOWN, buff=-0.005)
    parts = [base, screen, inner]
    if face is not None:
        parts.append(face.move_to(inner))
    icon = VGroup(*parts).scale(scale)
    icon.set_z_index(LABEL_Z)
    return icon


def server_rack_icon(stroke=TEAL, fill="#0a2624", scale=0.80):
    body = RoundedRectangle(
        corner_radius=0.08, width=0.92, height=0.82,
        stroke_color=stroke, stroke_width=2.3,
        fill_color=fill, fill_opacity=1.0,
    )
    slots = VGroup()
    for dy in [0.22, 0.0, -0.22]:
        bar = RoundedRectangle(
            corner_radius=0.02, width=0.68, height=0.12,
            stroke_width=0, fill_color="#0b1526", fill_opacity=0.95,
        ).move_to([0, dy, 0])
        led = Dot([0.24, dy, 0], radius=0.032, color=stroke)
        slots.add(bar, led)
    icon = VGroup(body, slots).scale(scale)
    icon.set_z_index(LABEL_Z)
    return icon


def router_icon(scale=0.72):
    body = Ellipse(width=1.25, height=0.62, stroke_color="#7fa6d6", stroke_width=2.2,
                   fill_color="#12243d", fill_opacity=1.0)
    a1 = Arrow([-0.42, 0.11, 0], [0.36, 0.11, 0], buff=0, stroke_width=3.0, color="#9fc3ee",
               max_tip_length_to_length_ratio=0.3, tip_length=0.14)
    a2 = Arrow([0.42, -0.11, 0], [-0.36, -0.11, 0], buff=0, stroke_width=3.0, color="#9fc3ee",
               max_tip_length_to_length_ratio=0.3, tip_length=0.14)
    g = VGroup(body, a1, a2).scale(scale)
    g.set_z_index(BOX_Z + 2)
    return g


# ----------------------------------------------------------------------------
# Packet with slide-exact fields:  src:B | dest:A | payload
# ----------------------------------------------------------------------------
PW, PH = 0.86, 0.46


def packet(src="B", spoof=False, scale=1.0):
    cells = VGroup()
    specs = [(f"src:{src}", PW), ("dest:A", PW), ("payload", PW * 1.25)]
    x = 0.0
    cell_objs = []
    for i, (txt, w) in enumerate(specs):
        r = Rectangle(width=w, height=PH, stroke_color="#8fb4dc", stroke_width=1.8,
                      fill_color="#e8eef7", fill_opacity=1.0)
        r.move_to([x + w / 2, 0, 0])
        t = mono(txt, 15, "#0b1526", BOLD)
        if spoof and i == 0:
            t.set_color("#d81e1e")
        fit_width(t, w - 0.12)
        t.move_to(r)
        cells.add(r, t)
        cell_objs.append(r)
        x += w
    cells.move_to(ORIGIN)
    cells.scale(scale)
    for m in cells:
        m.set_z_index(PACKET_Z + 1)
    cells.src_rect = cell_objs[0]
    return cells


def bogus_packet():
    bp = RoundedRectangle(corner_radius=0.06, width=0.36, height=0.21, stroke_color="#ffd9d2",
                          stroke_width=1.4, fill_color=CORAL, fill_opacity=1.0)
    bp.set_z_index(PACKET_Z)
    return bp


def chip(text, active_color=None, w=2.56):
    on = active_color is not None
    col = active_color if on else MUTED
    bg = RoundedRectangle(corner_radius=0.16, width=w, height=0.50,
                          stroke_color=col if on else SLATE, stroke_width=2.2 if on else 1.4,
                          fill_color="#101d33" if on else PANEL_FILL, fill_opacity=0.98)
    t = sans(text, 14.5, col, BOLD if on else NORMAL)
    fit_width(t, w - 0.30)
    t.move_to(bg)
    return VGroup(bg, t).set_z_index(BADGE_Z)


def chips_row(active=None):
    row = VGroup(*[chip(n, CHIP_COLS[i] if i == active else None) for i, n in enumerate(CHIP_NAMES)])
    return row.arrange(RIGHT, buff=0.18).move_to([0, CHIP_Y, 0])


def build_card_inner(step_title, tag_text, tag_color, box_label, box_lines, box_color, caption):
    top = CARD_Y + CARD_H / 2
    hdr = sans(step_title, 17, tag_color if tag_color != MUTED else TEXT, BOLD)
    hdr.move_to([-CARD_W / 2 + 0.38 + hdr.width / 2, top - 0.36, 0]).set_z_index(LABEL_Z + 1)

    p_txt = mono(tag_text, 11.5, BG if tag_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(corner_radius=0.12, width=p_txt.width + 0.34, height=0.34,
                            stroke_width=0,
                            fill_color=tag_color if tag_color != MUTED else SLATE, fill_opacity=1.0)
    p_txt.move_to(p_bg)
    pill = VGroup(p_bg, p_txt)
    pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, top - 0.36, 0]).set_z_index(LABEL_Z + 1)

    mid_y = CARD_Y - 0.04
    in_box = RoundedRectangle(corner_radius=0.12, width=7.55, height=1.06,
                              stroke_color=box_color, stroke_width=1.6,
                              fill_color="#0e1b30", fill_opacity=1.0,
                              ).move_to([0, mid_y, 0]).set_z_index(BOX_Z + 2)
    lbl_t = sans(box_label, 11.2, MUTED, BOLD)
    fit_width(lbl_t, 7.10)
    lbl_t.move_to([0, mid_y + 0.31, 0]).set_z_index(LABEL_Z + 2)
    lines = VGroup(*[mono(s, 13.5, box_color, BOLD) for s in box_lines]).arrange(DOWN, buff=0.08)
    fit_width(lines, 7.10)
    lines.move_to([0, mid_y - 0.14, 0]).set_z_index(LABEL_Z + 2)

    cap = sans(caption, 13.0, TEXT)
    fit_width(cap, CARD_W - 0.64)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.30, 0]).set_z_index(LABEL_Z + 1)
    return VGroup(hdr, pill, in_box, lbl_t, lines, cap)


def intro_card():
    return build_card_inner(
        "There are bad guys out there!", "recall §1.6", MUTED,
        "Q: WHAT CAN A “BAD GUY” DO?",
        ["eavesdrop · impersonation (spoof) · denial of service"],
        TEXT,
        "Trudy (intruder) may intercept, delete, add messages",
    )


def intro_phase_txt(box):
    t = sans(INTRO_PHASE, 13.0, MUTED, BOLD)
    fit_width(t, 6.6)
    return t.move_to(box).set_z_index(BADGE_Z + 1)


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class ThreatsScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_phase(self, text, color):
        new_txt = sans(text, 13.5, color, BOLD)
        fit_width(new_txt, 6.6)
        new_txt.move_to(self.phase_box).set_z_index(BADGE_Z + 1)
        self.play(FadeOut(self.phase_txt, run_time=0.08))
        self.phase_box.set_stroke(color=color, width=1.7)
        self.play(FadeIn(new_txt, run_time=0.10))
        self.phase_txt = new_txt

    def swap_card(self, *args):
        new = build_card_inner(*args)
        self.play(FadeOut(self.card_inner, run_time=0.08))
        self.play(FadeIn(new, run_time=0.10))
        self.card_inner = new

    def set_chips(self, active):
        new = chips_row(active)
        self.play(FadeOut(self.chips, run_time=0.08))
        self.play(FadeIn(new, run_time=0.10))
        self.chips = new

    # ---------------------------------------------------------------- static
    def build_static(self):
        self.title = sans("BAD GUYS", 42, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("network security · what can a “bad guy” do?", 15.0, MUTED).move_to([0, 6.62, 0])
        self.phase_box = RoundedRectangle(
            corner_radius=0.23, width=7.10, height=0.46,
            stroke_color=MUTED, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, 5.98, 0]).set_z_index(BADGE_Z)
        self.phase_txt = intro_phase_txt(self.phase_box)

        self.card = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.8,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)
        self.card_inner = intro_card()
        self.chips = chips_row(None)

        self.prog_bg = Rectangle(width=9.0, height=0.09, stroke_width=0,
                                 fill_color="#111d30", fill_opacity=1.0).move_to([0, -7.82, 0]).set_z_index(BADGE_Z)
        self.prog_tracker = ValueTracker(0.0)
        self.prog_bar = always_redraw(lambda: Rectangle(
            width=max(0.001, 9.0 * self.prog_tracker.get_value()), height=0.09, stroke_width=0,
            fill_color=AMBER, fill_opacity=1.0,
        ).move_to([-4.5 + 4.5 * self.prog_tracker.get_value(), -7.82, 0]).set_z_index(BADGE_Z + 1))

        def _upd(mob, dt):
            self.prog_tracker.set_value(np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0))
        self.prog_bg.add_updater(_upd)

        self.add(self.title, self.subtitle, self.phase_box, self.phase_txt,
                 self.card, self.card_inner, self.chips, self.prog_bg, self.prog_bar)

    # ------------------------------------------------------------ topology 1/2
    def abc_topology(self):
        a_ico = server_rack_icon(TEAL, "#0a2624", 0.82).move_to(A_POS)
        a_lbl = sans("A", 22, TEAL, BOLD).next_to(a_ico, LEFT, buff=0.18)
        c_ico = laptop_icon(CORAL, "#3a1416", 0.82, face=devil_face()).move_to(C_POS)
        c_lbl = sans("C", 22, CORAL, BOLD).next_to(c_ico, RIGHT, buff=0.18)
        b_ico = laptop_icon(BLUE, "#0b4670", 0.82).move_to(B_POS)
        b_lbl = sans("B", 22, BLUE, BOLD).next_to(b_ico, RIGHT, buff=0.18)
        rtr = router_icon(0.74).move_to(R_POS)

        bus = Line([BUS_L, BUS_Y, 0], [BUS_R, BUS_Y, 0], color=LINK, stroke_width=4.0)
        drop_a = Line([A_POS[0], A_POS[1] - 0.40, 0], [A_POS[0], BUS_Y, 0], color=LINK, stroke_width=4.0)
        drop_c = Line([C_POS[0], C_POS[1] - 0.42, 0], [C_POS[0], BUS_Y, 0], color=LINK, stroke_width=4.0)
        drop_b = Line([BUS_R, BUS_Y, 0], [BUS_R, B_POS[1], 0], color=LINK, stroke_width=4.0)
        lead_b = Line([BUS_R, B_POS[1], 0], [B_POS[0] + 0.56, B_POS[1], 0], color=LINK, stroke_width=4.0)
        wires = VGroup(bus, drop_a, drop_c, drop_b, lead_b).set_z_index(WIRE_Z)
        return VGroup(wires, rtr, a_ico, a_lbl, c_ico, c_lbl, b_ico, b_lbl)

    # ------------------------------------------------------------ construct
    def construct(self):
        self.build_static()
        stage = []

        # ============ 0.00 – 1.30 s : intro =================================
        self.wait_until(1.30)

        # ============ ACT 1 — packet sniffing ==============================
        topo = self.abc_topology()
        media_lbl = mono("broadcast media (shared Ethernet, wireless)", 13.5, MUTED)
        media_lbl.move_to([0.30, 1.18, 0]).set_z_index(LABEL_Z)
        act1_title = sans("Bad guys: packet interception", 19, TEXT, BOLD).move_to([0, 5.20, 0])

        self.swap_phase("1 · BAD GUYS: PACKET INTERCEPTION", AMBER)
        self.set_chips(0)
        self.swap_card(
            "1 · packet “sniffing”", "broadcast media", AMBER,
            "BROADCAST MEDIA (SHARED ETHERNET, WIRELESS)",
            ["src:B   dest:A   payload"], AMBER,
            "B sends a packet with src:B dest:A toward A",
        )
        self.play(FadeIn(topo, run_time=0.30), FadeIn(media_lbl, run_time=0.30), FadeIn(act1_title, run_time=0.30))
        stage += [topo, media_lbl, act1_title]

        pk = packet("B").move_to([2.55, LANE_Y, 0])
        dir_arrow = Arrow([2.55, LANE_Y - 0.42, 0], [-2.55, LANE_Y - 0.42, 0], buff=0, color=BLUE,
                          stroke_width=2.6, tip_length=0.18).set_z_index(HL_Z)
        self.play(FadeIn(pk, run_time=0.18), FadeIn(dir_arrow, run_time=0.18))
        self.play(pk.animate.move_to([0.10, LANE_Y, 0]), run_time=0.95, rate_func=linear)

        # C's promiscuous network interface reads/records the packet passing by
        sniff_line = DashedLine([C_POS[0], C_POS[1] - 0.42, 0], [0.10, LANE_Y + PH / 2, 0],
                                color=AMBER, stroke_width=3.0, dash_length=0.10).set_z_index(HL_Z)
        rec_bg = RoundedRectangle(corner_radius=0.14, width=4.30, height=1.55,
                                  stroke_color=AMBER, stroke_width=2.0,
                                  fill_color="#1d1708", fill_opacity=0.98).move_to([0.0, REC_Y, 0]).set_z_index(BOX_Z + 3)
        rec_t = sans("reads/records", 14.5, AMBER, BOLD).move_to([0.0, REC_Y + 0.55, 0]).set_z_index(LABEL_Z + 2)
        cp = packet("B", scale=0.90).move_to([0.10, LANE_Y, 0])
        self.play(Create(sniff_line, run_time=0.25))
        self.add(cp)
        self.play(FadeIn(rec_bg, run_time=0.22), FadeIn(rec_t, run_time=0.22),
                  cp.animate.move_to([0.0, REC_Y + 0.06, 0]), run_time=0.70, rate_func=smooth)
        pw_tag = mono("(e.g., including passwords!)", 12.5, CORAL, BOLD).move_to([0.0, REC_Y - 0.50, 0]).set_z_index(LABEL_Z + 2)
        self.play(FadeIn(pw_tag, run_time=0.20))
        rec_grp = VGroup(rec_bg, rec_t, cp, pw_tag)

        self.swap_card(
            "1 · packet “sniffing”", "promiscuous", AMBER,
            "PROMISCUOUS NETWORK INTERFACE · C",
            ["reads/records all packets", "(e.g., including passwords!) passing by"], AMBER,
            "C records the packet even though it is addressed src:B dest:A",
        )
        self.play(pk.animate.move_to([-2.55, LANE_Y, 0]), FadeOut(sniff_line, run_time=0.5),
                  run_time=0.85, rate_func=linear)
        self.play(FadeOut(pk, run_time=0.18), FadeOut(dir_arrow, run_time=0.18))
        ws = sans("Wireshark software used for our end-of-chapter labs is a (free) packet-sniffer", 13.0, CYAN)
        fit_width(ws, 8.0)
        ws.move_to([0, -3.35, 0]).set_z_index(LABEL_Z)
        self.play(FadeIn(ws, run_time=0.22))
        stage += [rec_grp, ws]
        self.wait_until(7.70)

        # ============ ACT 2 — IP spoofing ==================================
        self.play(FadeOut(rec_grp, run_time=0.25), FadeOut(ws, run_time=0.25),
                  FadeOut(act1_title, run_time=0.25), FadeOut(media_lbl, run_time=0.25))
        stage = [topo]
        act2_title = sans("Bad guys: fake identity", 19, TEXT, BOLD).move_to([0, 5.20, 0])
        self.swap_phase("2 · BAD GUYS: FAKE IDENTITY", PURPLE)
        self.set_chips(1)
        self.swap_card(
            "2 · IP spoofing", "fake identity", PURPLE,
            "IP SPOOFING",
            ["injection of packet with false source address"], PURPLE,
            "C injects a packet into the network",
        )
        self.play(FadeIn(act2_title, run_time=0.25))
        stage.append(act2_title)

        fp = packet("B", spoof=True).move_to([C_POS[0], 1.80, 0])
        self.play(FadeIn(fp, run_time=0.22))
        self.play(fp.animate.move_to([C_POS[0], LANE_Y, 0]), run_time=0.55, rate_func=smooth)

        hl = SurroundingRectangle(fp.src_rect, color=CORAL, buff=0.05, stroke_width=3.2).set_z_index(PACKET_Z + 3)
        false_lbl = mono("false source address", 14.5, CORAL, BOLD)
        false_lbl.move_to([-0.30, LANE_Y - 0.72, 0]).set_z_index(LABEL_Z + 2)
        self.play(Create(hl, run_time=0.25), FadeIn(false_lbl, run_time=0.25))
        self.wait_until(10.40)

        self.play(fp.animate.move_to([-2.50, LANE_Y, 0]), hl.animate.shift(LEFT * (C_POS[0] + 2.50)),
                  FadeOut(false_lbl, run_time=0.5), run_time=1.05, rate_func=smooth)
        self.swap_card(
            "2 · IP spoofing", "impersonation", PURPLE,
            "IMPERSONATION · FAKE (SPOOF) SOURCE ADDRESS IN PACKET",
            ["src:B is false: the packet was injected by C"], PURPLE,
            "A receives src:B dest:A, but the packet was injected by C",
        )
        self.wait_until(14.40)

        # ============ ACT 3 — Denial of Service (DoS) ======================
        self.play(*[FadeOut(m, run_time=0.30) for m in [topo, act2_title, fp, hl]])
        stage = []
        act3_title = sans("Bad guys: denial of service", 19, TEXT, BOLD).move_to([0, 5.25, 0])
        self.swap_phase("3 · BAD GUYS: DENIAL OF SERVICE", CORAL)
        self.set_chips(2)
        self.swap_card(
            "3 · Denial of Service (DoS)", "1. select target", CORAL,
            "1. SELECT TARGET",
            ["resources (server, bandwidth)"], CORAL,
            "Denial of Service (DoS): attackers overwhelm the target",
        )

        TGT = np.array([0.0, 0.95, 0.0])
        tgt = server_rack_icon(TEAL, "#0a2624", 1.05).move_to(TGT)
        tgt_lbl = sans("target", 17, TEAL, BOLD).next_to(tgt, DOWN, buff=0.12)
        legit_pos = np.array([-3.15, -2.45, 0.0])
        legit = laptop_icon(BLUE, "#0b4670", 0.78).move_to(legit_pos)
        legit_lbl = sans("legitimate traffic", 13.5, BLUE, BOLD).next_to(legit, DOWN, buff=0.10)

        host_pos = [
            np.array([-3.30, 2.50, 0.0]),
            np.array([-1.75, 3.45, 0.0]),
            np.array([0.00, 3.70, 0.0]),
            np.array([1.75, 3.45, 0.0]),
            np.array([3.30, 2.50, 0.0]),
            np.array([3.35, 0.55, 0.0]),
            np.array([-3.35, 0.55, 0.0]),
        ]
        hosts = VGroup(*[laptop_icon(BLUE, "#0b4670", 0.50).move_to(p) for p in host_pos])
        self.play(FadeIn(act3_title, run_time=0.25), FadeIn(tgt, run_time=0.25), FadeIn(tgt_lbl, run_time=0.25),
                  FadeIn(legit, run_time=0.25), FadeIn(legit_lbl, run_time=0.25))
        ring = Circle(radius=0.80, stroke_color=CORAL, stroke_width=3.0).move_to(TGT).set_z_index(BADGE_Z)
        self.play(Create(ring, run_time=0.35))
        self.play(FadeOut(ring, run_time=0.30))
        self.play(FadeIn(hosts, lag_ratio=0.08, run_time=0.45))
        stage += [act3_title, tgt, tgt_lbl, legit, legit_lbl, hosts]
        self.wait_until(16.30)

        comp = VGroup(*[laptop_icon(CORAL, "#3a1416", 0.50, face=devil_face()).move_to(p) for p in host_pos])
        self.play(FadeOut(hosts, run_time=0.18))
        self.play(FadeIn(comp, run_time=0.22))
        stage.remove(hosts)
        stage.append(comp)
        botnet_lbl = mono("compromised hosts (see botnet)", 13.5, CORAL, BOLD).move_to([0, 4.55, 0]).set_z_index(LABEL_Z)
        self.play(FadeIn(botnet_lbl, run_time=0.20))
        stage.append(botnet_lbl)
        self.swap_card(
            "3 · Denial of Service (DoS)", "2. break into hosts", CORAL,
            "2. BREAK INTO HOSTS AROUND THE NETWORK (SEE BOTNET)",
            ["compromised hosts"], CORAL,
            "Attackers break into hosts around the network",
        )
        self.wait_until(17.60)

        self.swap_card(
            "3 · Denial of Service (DoS)", "3. send packets", CORAL,
            "3. SEND PACKETS TO TARGET FROM COMPROMISED HOSTS",
            ["overwhelming resource with bogus traffic"], CORAL,
            "Flooding a server with traffic: bogus traffic overwhelms the target",
        )
        arrows = VGroup()
        for p in host_pos:
            d = TGT - p
            u = d / np.linalg.norm(d)
            arrows.add(Arrow(p - u * 0.0 + u * 0.45, TGT - u * 0.95, buff=0, color="#7a2a2a", stroke_width=3.0,
                             tip_length=0.16, max_tip_length_to_length_ratio=0.25).set_z_index(WIRE_Z + 1))
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.08), run_time=0.55)
        stage.append(arrows)

        bogus_pk = VGroup()
        for wave in range(3):
            newpk = []
            for p in host_pos:
                d = TGT - p
                u = d / np.linalg.norm(d)
                bp = bogus_packet().move_to(p + u * 0.50)
                newpk.append((bp, TGT - u * 0.92))
                self.add(bp)
            self.play(*[bp.animate.move_to(e) for bp, e in newpk], run_time=0.42, rate_func=linear)
            if wave < 2:
                self.play(*[FadeOut(bp, run_time=0.08) for bp, e in newpk])
            else:
                for bp, e in newpk:
                    bogus_pk.add(bp)
        stage.append(bogus_pk)

        tgt_over = server_rack_icon(CORAL, "#3a1416", 1.05).move_to(TGT)
        tgt_lbl_over = sans("target", 17, CORAL, BOLD).next_to(tgt_over, DOWN, buff=0.12)
        self.play(FadeOut(tgt, run_time=0.10), FadeOut(tgt_lbl, run_time=0.10))
        self.play(FadeIn(tgt_over, run_time=0.14), FadeIn(tgt_lbl_over, run_time=0.14))
        stage.remove(tgt)
        stage.remove(tgt_lbl)
        stage += [tgt_over, tgt_lbl_over]
        over_lbl = sans("overwhelming resource with bogus traffic", 14.0, CORAL, BOLD).move_to([0.55, -1.55, 0]).set_z_index(LABEL_Z)
        self.play(FadeIn(over_lbl, run_time=0.20))
        stage.append(over_lbl)

        # legitimate traffic: resources unavailable
        lp = RoundedRectangle(corner_radius=0.07, width=0.50, height=0.28, stroke_color="#cfeaff",
                              stroke_width=1.6, fill_color=BLUE, fill_opacity=1.0)
        d = TGT - legit_pos
        u = d / np.linalg.norm(d)
        lp.move_to(legit_pos + u * 0.62).set_z_index(PACKET_Z)
        stop = TGT - u * 1.60
        self.add(lp)
        self.play(lp.animate.move_to(stop), run_time=0.60, rate_func=smooth)
        cross = VGroup(Line([-0.15, -0.15, 0], [0.15, 0.15, 0]), Line([-0.15, 0.15, 0], [0.15, -0.15, 0]))
        cross.set_stroke(CORAL, width=5.0).move_to(stop + u * 0.42).set_z_index(PACKET_Z + 2)
        unavail = VGroup(sans("unavailable to", 13.5, BLUE, BOLD), sans("legitimate traffic", 13.5, BLUE, BOLD)).arrange(DOWN, buff=0.08)
        unavail.move_to([2.85, -2.35, 0]).set_z_index(LABEL_Z)
        self.play(Create(cross, run_time=0.22), FadeIn(unavail, run_time=0.22))
        stage += [lp, cross, unavail]
        self.swap_card(
            "3 · Denial of Service (DoS)", "overwhelmed", CORAL,
            "DENIAL OF SERVICE (DOS)",
            ["resources unavailable to legitimate traffic", "by overwhelming resource with bogus traffic"], CORAL,
            "Prevent service from being used by others (e.g., by overloading resources)",
        )
        self.wait_until(22.45)

        # ============ loop reset ===========================================
        self.play(*[FadeOut(m) for m in stage], FadeOut(self.phase_txt), FadeOut(self.card_inner),
                  FadeOut(self.chips), run_time=0.35)
        self.phase_box.set_stroke(color=MUTED, width=1.6)
        self.phase_txt = intro_phase_txt(self.phase_box)
        self.card_inner = intro_card()
        self.chips = chips_row(None)
        self.play(FadeIn(self.phase_txt), FadeIn(self.card_inner), FadeIn(self.chips), run_time=0.35)
        self.wait_until(TOTAL_DURATION)
