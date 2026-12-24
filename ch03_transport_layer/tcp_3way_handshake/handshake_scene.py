"""
handshake_scene.py — Chapter 3: Transport Layer
TCP 3-Way Handshake (3.5.6 Connection-oriented transport: TCP · CCEN 356)

100% grounded in Hamad Yahya's Chapter 3 slides (Lecture 11), no outside RFC terms:
- Lecture 11, slide 14 (3-109): TCP connection management — before exchanging data,
  sender/receiver "handshake": agree to establish connection (TCP Header SYN bit = 1);
  agree on connection parameters (e.g., starting seq #s)
- Lecture 11, slide 19 (3-114): TCP 3-way handshake — Client state LISTEN -> SYNSENT -> ESTAB,
  Server state LISTEN -> SYN RCVD -> ESTAB;
  SYNbit=1, Seq=x ; SYNbit=1, Seq=y + ACKbit=1; ACKnum=x+1 ; ACKbit=1, ACKnum=y+1;
  "choose init seq num, x / send TCP SYN msg", "choose init seq num, y / send TCP SYNACK msg,
  acking SYN", "received SYNACK(x) indicates server is live; send ACK for SYNACK; this segment
  may contain client-to-server data", "received ACK(y) indicates client is live";
  "The first two segments do not carry any data payload. The third segment may carry data"
- Lecture 11, slide 20 (3-115): Practice: handshake numbers — SYN: Seq = 1000;
  SYNACK: Seq = 5000, ACKnum = 1001; ACK: Seq = 1001, ACKnum = 5001

9:16 vertical (1080x1920), 30 fps, exact 24.0 s seamless loop.
Manim Community v0.22.1. Text-only (Inter + JetBrains Mono), zero LaTeX,
strict sequential FadeOut -> FadeIn transitions (zero Transform on text).
"""
import numpy as np
from manim import *

# ----------------------------------------------------------------------------
# Canvas & Series Visual Palette (matching Ch 1-8)
# ----------------------------------------------------------------------------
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
DIM = "#5d6a85"

SANS = "Inter"
MONO = "JetBrains Mono"

TOTAL_DURATION = 24.0

WIRE_Z = 2
BOX_Z = 5
WIRE_HL_Z = 8
PACKET_Z = 14
LABEL_Z = 18
BADGE_Z = 22

CLIENT_X = -1.95
SERVER_X = 1.95
NODE_Y = 4.72

STATE_CX = -3.72
STATE_SX = 3.72
STATE_W = 1.34
STATE_H = 0.62
STATE_YS = [2.55, 0.45, -1.65]

LANE1_Y = 2.55   # TCP SYN msg
LANE2_Y = 0.45   # TCP SYNACK msg
LANE3_Y = -1.65  # ACK for SYNACK
NOTE_Y = -2.95

CARD_W = 8.20
CARD_H = 3.40
CARD_Y = -5.62


# ----------------------------------------------------------------------------
# Typography helpers (Text only — zero LaTeX)
# ----------------------------------------------------------------------------
def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


# ----------------------------------------------------------------------------
# Icons (series components)
# ----------------------------------------------------------------------------
def laptop_icon(stroke=BLUE, fill="#0b4670", scale=0.78):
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
    icon.set_z_index(LABEL_Z)
    return icon


def server_rack_icon(stroke=AMBER, fill="#231c0b", scale=0.80):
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


def state_chip(lines, x, y, mode="dim", color=BLUE):
    """Connection-state chip. mode: dim | active | estab."""
    if mode == "dim":
        stroke, sw, fill, tcol = SLATE, 1.5, "#0a1424", DIM
    elif mode == "estab":
        stroke, sw, fill, tcol = CORAL, 2.4, "#2a1210", CORAL
    else:
        stroke, sw, fill, tcol = color, 2.4, "#0e1c31", color
    bg = RoundedRectangle(
        corner_radius=0.12, width=STATE_W, height=STATE_H,
        stroke_color=stroke, stroke_width=sw,
        fill_color=fill, fill_opacity=0.98,
    ).move_to([x, y, 0])
    txt = VGroup(*[mono(s, 12.5, tcol, BOLD) for s in lines]).arrange(DOWN, buff=0.02)
    fit_width(txt, STATE_W - 0.18)
    txt.move_to(bg)
    grp = VGroup(bg, txt)
    grp.set_z_index(BADGE_Z)
    return grp


def state_arrow(x, y_from, y_to):
    a = Arrow([x, y_from, 0], [x, y_to, 0], buff=0, color=LINK, stroke_width=2.4,
              max_tip_length_to_length_ratio=0.25, tip_length=0.16)
    a.set_z_index(WIRE_Z + 1)
    return a


def packet_pill(text, color, text_color=BG, font_size=12.5):
    t = mono(text, font_size, text_color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.15, width=t.width + 0.36, height=0.36,
        stroke_color=color, stroke_width=1.8,
        fill_color=color, fill_opacity=1.0,
    )
    t.move_to(bg)
    bg.set_z_index(PACKET_Z)
    t.set_z_index(PACKET_Z + 1)
    return VGroup(bg, t)


def segment_arrow(y, direction, lines, color):
    """Sequence-diagram segment arrow slanting downward (as on the slide), labels centred."""
    x0 = CLIENT_X + 0.10
    x1 = SERVER_X - 0.10
    dy = 0.30
    if direction == "R":
        arr = Arrow([x0, y + dy / 2, 0], [x1, y - dy / 2, 0], buff=0, color=color,
                    stroke_width=3.2, max_tip_length_to_length_ratio=0.06, tip_length=0.22)
    else:
        arr = Arrow([x1, y + dy / 2, 0], [x0, y - dy / 2, 0], buff=0, color=color,
                    stroke_width=3.2, max_tip_length_to_length_ratio=0.06, tip_length=0.22)
    arr.set_z_index(WIRE_HL_Z)
    lbl = VGroup(*[mono(s, 12.5, color, BOLD) for s in lines]).arrange(DOWN, buff=0.05)
    fit_width(lbl, 3.45)
    lbl.move_to([0, y + 0.50, 0]).set_z_index(LABEL_Z)
    return VGroup(arr, lbl)


def side_note(lines, x, y, color=MUTED, align="left"):
    grp = VGroup(*[sans(s, 11.5, color) for s in lines]).arrange(
        DOWN, buff=0.05, aligned_edge=LEFT if align == "left" else RIGHT)
    fit_width(grp, 3.55)
    if align == "left":
        grp.move_to([x + grp.width / 2, y, 0])
    else:
        grp.move_to([x - grp.width / 2, y, 0])
    grp.set_z_index(LABEL_Z)
    return grp


def practice_row(name, name_color, fields, dim=False):
    n = mono(name, 13.5, DIM if dim else name_color, BOLD)
    parts = [n]
    for k, v in fields:
        parts.append(mono(k, 13.0, DIM if dim else MUTED))
        parts.append(mono(v, 13.5, DIM if dim else TEXT, BOLD))
    row = VGroup(*parts).arrange(RIGHT, buff=0.12)
    return row


def build_inspector(step_title, tag_text, tag_color, box_label, rows, caption, box_stroke=None):
    """Inner content of the bottom inspector card (outer card stays static).
    rows: list of (name, color, [(key, value), ...], dim)"""
    hdr = sans(step_title, 17, tag_color if tag_color != MUTED else TEXT, BOLD)
    hdr.move_to([-CARD_W / 2 + 0.38 + hdr.width / 2, CARD_Y + CARD_H / 2 - 0.40, 0])
    hdr.set_z_index(LABEL_Z + 1)

    p_txt = mono(tag_text, 11.5, BG if tag_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(
        corner_radius=0.12, width=p_txt.width + 0.34, height=0.34,
        stroke_width=0, fill_color=tag_color if tag_color != MUTED else SLATE, fill_opacity=1.0,
    )
    p_txt.move_to(p_bg)
    pill = VGroup(p_bg, p_txt)
    pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, CARD_Y + CARD_H / 2 - 0.40, 0])
    pill.set_z_index(LABEL_Z + 1)

    mid_y = CARD_Y - 0.05
    in_box = RoundedRectangle(
        corner_radius=0.12, width=7.55, height=1.78,
        stroke_color=box_stroke or SLATE, stroke_width=1.6,
        fill_color="#0e1b30", fill_opacity=1.0,
    ).move_to([0, mid_y, 0]).set_z_index(BOX_Z + 2)

    lbl_t = sans(box_label, 11.2, MUTED, BOLD)
    fit_width(lbl_t, 7.10)
    lbl_t.move_to([0, mid_y + 0.62, 0]).set_z_index(LABEL_Z + 2)

    row_mobs = VGroup(*[practice_row(*r) for r in rows]).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
    # align '=' columns: make names same width by left-aligning rows (aligned_edge LEFT)
    fit_width(row_mobs, 7.0)
    row_mobs.move_to([0, mid_y - 0.20, 0]).set_z_index(LABEL_Z + 2)

    cap = sans(caption, 13.0, TEXT)
    fit_width(cap, CARD_W - 0.64)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.34, 0]).set_z_index(LABEL_Z + 1)

    return VGroup(hdr, pill, in_box, lbl_t, row_mobs, cap)


PR_SYN = ("SYN:", BLUE, [("Seq =", "1000")], False)
PR_SYNACK = ("SYNACK:", AMBER, [("Seq =", "5000,"), ("ACKnum =", "1001")], False)
PR_ACK = ("ACK:", MINT, [("Seq =", "1001,"), ("ACKnum =", "5001")], False)


def dim_row(r):
    return (r[0], r[1], r[2], True)


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class TCPHandshakeScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_phase(self, text, color):
        """Strict sequential FadeOut -> FadeIn (ZERO Transform on text!)."""
        new_txt = sans(text, 13.5, color, BOLD).move_to(self.phase_box)
        fit_width(new_txt, 5.6)
        new_txt.set_z_index(BADGE_Z + 1)
        self.play(FadeOut(self.phase_txt, run_time=0.08))
        self.phase_box.set_stroke(color=color, width=1.7)
        self.play(FadeIn(new_txt, run_time=0.10))
        self.phase_txt = new_txt

    def swap_inspector(self, *args, **kw):
        new_ins = build_inspector(*args, **kw)
        self.play(FadeOut(self.inspector, run_time=0.08))
        self.play(FadeIn(new_ins, run_time=0.10))
        self.inspector = new_ins

    def swap_state(self, side, idx, mode, color=BLUE):
        chips = self.c_chips if side == "c" else self.s_chips
        lines = (self.c_lines if side == "c" else self.s_lines)[idx]
        x = STATE_CX if side == "c" else STATE_SX
        new = state_chip(lines, x, STATE_YS[idx], mode, color)
        self.play(FadeOut(chips[idx], run_time=0.08))
        self.play(FadeIn(new, run_time=0.12))
        chips[idx] = new

    def fly_pill(self, y, direction, text, color, rt=0.80):
        x0 = CLIENT_X + 0.14
        x1 = SERVER_X - 0.14
        dy = 0.30
        if direction == "R":
            start, end = np.array([x0, y + dy / 2, 0.0]), np.array([x1, y - dy / 2, 0.0])
        else:
            start, end = np.array([x1, y + dy / 2, 0.0]), np.array([x0, y - dy / 2, 0.0])
        hl = Line(start, end, color=color, stroke_width=4.0).set_z_index(WIRE_HL_Z)
        pill = packet_pill(text, color).move_to(start)
        self.add(hl, pill)
        self.play(pill.animate.move_to(end), run_time=rt, rate_func=smooth)
        self.play(FadeOut(pill, run_time=0.12), FadeOut(hl, run_time=0.14))

    def pulse(self, mob_center, color):
        ring = Circle(radius=0.42, stroke_color=color, stroke_width=3.0).move_to(mob_center)
        ring.set_z_index(BADGE_Z + 2)
        self.play(Create(ring, run_time=0.18))
        self.play(FadeOut(ring, run_time=0.20))

    # ------------------------------------------------------------------
    def initial_states(self):
        self.c_lines = [["LISTEN"], ["SYNSENT"], ["ESTAB"]]
        self.s_lines = [["LISTEN"], ["SYN", "RCVD"], ["ESTAB"]]
        self.c_chips = [state_chip(self.c_lines[i], STATE_CX, STATE_YS[i],
                                   "active" if i == 0 else "dim", BLUE) for i in range(3)]
        self.s_chips = [state_chip(self.s_lines[i], STATE_SX, STATE_YS[i],
                                   "active" if i == 0 else "dim", AMBER) for i in range(3)]

    def build_static(self):
        self.title = sans("TCP 3-WAY HANDSHAKE", 38, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("3.5.6 TCP connection management · agree to establish connection", 14.0, MUTED)
        fit_width(self.subtitle, 8.2)
        self.subtitle.move_to([0, 6.64, 0])

        self.phase_box = RoundedRectangle(
            corner_radius=0.23, width=6.0, height=0.46,
            stroke_color=MUTED, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, 5.98, 0]).set_z_index(BADGE_Z)
        self.phase_txt = sans("READY · BEFORE EXCHANGING DATA", 13.5, MUTED, BOLD)
        self.phase_txt.move_to(self.phase_box).set_z_index(BADGE_Z + 1)

        self.client_ico = laptop_icon(BLUE, "#0b4670", 0.80).move_to([CLIENT_X, NODE_Y, 0])
        self.client_lbl = sans("Client", 15.5, BLUE, BOLD).next_to(self.client_ico, DOWN, buff=0.12)
        self.server_ico = server_rack_icon(AMBER, "#231c0b", 0.80).move_to([SERVER_X, NODE_Y, 0])
        self.server_lbl = sans("Server", 15.5, AMBER, BOLD).next_to(self.server_ico, DOWN, buff=0.12)

        self.c_state_hdr = sans("Client state", 13.0, BLUE, BOLD).move_to([STATE_CX, 4.05, 0])
        self.s_state_hdr = sans("Server state", 13.0, AMBER, BOLD).move_to([STATE_SX, 4.05, 0])
        fit_width(self.c_state_hdr, 1.5)
        fit_width(self.s_state_hdr, 1.5)

        self.initial_states()
        self.state_arrows = VGroup(
            *[state_arrow(x, STATE_YS[i] - STATE_H / 2 - 0.06, STATE_YS[i + 1] + STATE_H / 2 + 0.06)
              for x in (STATE_CX, STATE_SX) for i in (0, 1)]
        )

        self.line_c = DashedLine(
            [CLIENT_X, 3.95, 0], [CLIENT_X, -3.62, 0],
            color=LINK, stroke_width=2.2, dash_length=0.16,
        ).set_z_index(WIRE_Z)
        self.line_s = DashedLine(
            [SERVER_X, 3.95, 0], [SERVER_X, -3.62, 0],
            color=LINK, stroke_width=2.2, dash_length=0.16,
        ).set_z_index(WIRE_Z)

        self.card = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.8,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)

        self.inspector = build_inspector(
            "Practice: handshake numbers", "TCP · SYN bit = 1", MUTED,
            "AGREE ON CONNECTION PARAMETERS (STARTING SEQ #S)",
            [dim_row(PR_SYN), dim_row(PR_SYNACK), dim_row(PR_ACK)],
            "A client picks initial sequence number 1000 and the server picks 5000",
        )

        self.prog_bg = Rectangle(
            width=9.0, height=0.09, stroke_width=0,
            fill_color="#111d30", fill_opacity=1.0,
        ).move_to([0, -7.82, 0]).set_z_index(BADGE_Z)
        self.prog_tracker = ValueTracker(0.0)
        self.prog_bar = always_redraw(lambda: Rectangle(
            width=max(0.001, 9.0 * self.prog_tracker.get_value()),
            height=0.09, stroke_width=0,
            fill_color=AMBER, fill_opacity=1.0,
        ).move_to([-4.5 + 4.5 * self.prog_tracker.get_value(), -7.82, 0]).set_z_index(BADGE_Z + 1))

        self.add(
            self.title, self.subtitle, self.phase_box, self.phase_txt,
            self.line_c, self.line_s,
            self.client_ico, self.client_lbl, self.server_ico, self.server_lbl,
            self.c_state_hdr, self.s_state_hdr, self.state_arrows,
            *self.c_chips, *self.s_chips,
            self.card, self.inspector,
            self.prog_bg, self.prog_bar,
        )

        def _upd_prog(mob, dt):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0)
            self.prog_tracker.set_value(frac)
        self.prog_bg.add_updater(_upd_prog)

    def construct(self):
        self.build_static()
        dyn = []

        # 0.00 - 1.40 s : idle — both LISTEN
        self.wait_until(1.40)

        # ------------------------------------------------------------------
        # 1.40 - 7.20 s : TCP SYN msg (Client -> Server)
        # ------------------------------------------------------------------
        self.swap_phase("1 · TCP SYN MSG · CLIENT → SERVER", BLUE)
        self.swap_inspector(
            "1 · TCP SYN msg", "Client → Server", BLUE,
            "PRACTICE: HANDSHAKE NUMBERS (LECTURE 11 · 3-115)",
            [PR_SYN, dim_row(PR_SYNACK), dim_row(PR_ACK)],
            "Agree to establish connection: TCP Header SYN bit = 1",
            box_stroke=BLUE,
        )
        note1 = side_note(["choose init seq num, x", "send TCP SYN msg"], CLIENT_X + 0.18, LANE1_Y - 0.52, BLUE)
        self.play(FadeIn(note1, run_time=0.25))
        dyn.append(note1)
        self.wait_until(3.00)
        self.swap_state("c", 0, "dim")
        self.swap_state("c", 1, "active", BLUE)
        self.fly_pill(LANE1_Y, "R", "SYNbit=1, Seq=x", BLUE, rt=0.85)
        seg1 = segment_arrow(LANE1_Y, "R", ["SYNbit=1, Seq=x"], BLUE)
        self.play(FadeIn(seg1, run_time=0.20))
        dyn.append(seg1)
        self.wait_until(7.20)

        # ------------------------------------------------------------------
        # 7.20 - 12.80 s : TCP SYNACK msg (Server -> Client)
        # ------------------------------------------------------------------
        self.swap_phase("2 · TCP SYNACK MSG · SERVER → CLIENT", AMBER)
        self.swap_inspector(
            "2 · TCP SYNACK msg, acking SYN", "Server → Client", AMBER,
            "PRACTICE: HANDSHAKE NUMBERS (LECTURE 11 · 3-115)",
            [PR_SYN, PR_SYNACK, dim_row(PR_ACK)],
            "A SYN uses one sequence number, even though it carries no data",
            box_stroke=AMBER,
        )
        self.swap_state("s", 0, "dim")
        self.swap_state("s", 1, "active", AMBER)
        note2 = side_note(["choose init seq num, y", "send TCP SYNACK", "msg, acking SYN"],
                          SERVER_X - 0.18, LANE2_Y - 0.72, AMBER, align="right")
        self.play(FadeIn(note2, run_time=0.22))
        dyn.append(note2)
        self.fly_pill(LANE2_Y, "L", "SYNbit=1, Seq=y · ACKnum=x+1", AMBER, rt=0.85)
        seg2 = segment_arrow(LANE2_Y, "L", ["SYNbit=1, Seq=y", "ACKbit=1; ACKnum=x+1"], AMBER)
        self.play(FadeIn(seg2, run_time=0.20))
        dyn.append(seg2)
        self.wait_until(12.80)

        # ------------------------------------------------------------------
        # 12.80 - 18.00 s : ACK for SYNACK (Client -> Server), client ESTAB
        # ------------------------------------------------------------------
        self.swap_phase("3 · ACK FOR SYNACK · CLIENT → SERVER", MINT)
        self.swap_inspector(
            "3 · ACK for SYNACK", "Client → Server", MINT,
            "PRACTICE: HANDSHAKE NUMBERS (LECTURE 11 · 3-115)",
            [PR_SYN, PR_SYNACK, PR_ACK],
            "This segment may contain client-to-server data",
            box_stroke=MINT,
        )
        note3 = side_note(["received SYNACK(x)", "indicates server is live;", "send ACK for SYNACK;",
                           "this segment may contain", "client-to-server data"],
                          CLIENT_X + 0.18, LANE3_Y - 0.88, MINT)
        self.play(FadeIn(note3, run_time=0.22))
        dyn.append(note3)
        self.swap_state("c", 1, "dim")
        self.swap_state("c", 2, "estab")
        self.fly_pill(LANE3_Y, "R", "ACKbit=1, ACKnum=y+1", MINT, rt=0.85)
        seg3 = segment_arrow(LANE3_Y, "R", ["ACKbit=1, ACKnum=y+1"], MINT)
        self.play(FadeIn(seg3, run_time=0.20))
        dyn.append(seg3)
        self.wait_until(18.00)

        # ------------------------------------------------------------------
        # 18.00 - 22.40 s : Server ESTAB — connection established
        # ------------------------------------------------------------------
        self.swap_state("s", 1, "dim")
        self.swap_state("s", 2, "estab")
        note4 = side_note(["received ACK(y)", "indicates client is live"],
                          SERVER_X - 0.18, LANE3_Y - 0.62, CORAL, align="right")
        self.play(FadeIn(note4, run_time=0.22))
        dyn.append(note4)
        self.pulse([STATE_SX, STATE_YS[2], 0], CORAL)
        self.pulse([STATE_CX, STATE_YS[2], 0], CORAL)
        self.swap_phase("CONNECTION STATE: ESTAB · CLIENT & SERVER", CORAL)
        self.swap_inspector(
            "Connection state: ESTAB", "Client · Server", CORAL,
            "PRACTICE: HANDSHAKE NUMBERS (LECTURE 11 · 3-115)",
            [PR_SYN, PR_SYNACK, PR_ACK],
            "The first two segments do not carry any data payload",
            box_stroke=CORAL,
        )
        note5 = VGroup(
            sans("The first two segments do not carry any data payload.", 12.0, MUTED),
            sans("The third segment may carry data", 12.0, TEXT),
        ).arrange(DOWN, buff=0.08)
        fit_width(note5, 8.0)
        note5.move_to([0, NOTE_Y - 0.38, 0]).set_z_index(LABEL_Z)
        self.play(FadeIn(note5, run_time=0.25))
        dyn.append(note5)
        self.wait_until(22.40)

        # ------------------------------------------------------------------
        # 22.40 - 24.00 s : seamless loop reset (strict sequential fade)
        # ------------------------------------------------------------------
        self.play(
            *[FadeOut(m) for m in dyn],
            *[FadeOut(c) for c in self.c_chips + self.s_chips],
            FadeOut(self.phase_txt),
            FadeOut(self.inspector),
            run_time=0.35,
        )
        self.phase_box.set_stroke(color=MUTED, width=1.6)
        self.initial_states()
        self.phase_txt = sans("READY · BEFORE EXCHANGING DATA", 13.5, MUTED, BOLD)
        self.phase_txt.move_to(self.phase_box).set_z_index(BADGE_Z + 1)
        self.inspector = build_inspector(
            "Practice: handshake numbers", "TCP · SYN bit = 1", MUTED,
            "AGREE ON CONNECTION PARAMETERS (STARTING SEQ #S)",
            [dim_row(PR_SYN), dim_row(PR_SYNACK), dim_row(PR_ACK)],
            "A client picks initial sequence number 1000 and the server picks 5000",
        )
        self.play(
            *[FadeIn(c) for c in self.c_chips + self.s_chips],
            FadeIn(self.phase_txt),
            FadeIn(self.inspector),
            run_time=0.35,
        )
        self.wait_until(TOTAL_DURATION)
