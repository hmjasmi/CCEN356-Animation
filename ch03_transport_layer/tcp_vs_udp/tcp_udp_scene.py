"""
Chapter 3 — TCP vs UDP (9:16 Manim animation, 1080x1920 @ 30 fps, 24.0 s loop)

Aligned with Hamad Yahya's CCEN 356 Chapter 3 slides (Kurose & Ross 9th ed.):
- Lecture 9, s03-s04 (Section 3.3 UDP): connectionless, best-effort, no handshake,
  no ACKs, no retransmission; segments may be lost or out-of-order (DNS, streaming, HTTP/3).
- Lecture 10, s06, s08, s16, s22-s24 (Section 3.5.1-3.5.4 TCP) & Lecture 11, s13, s18 (3.5.6):
  connection-oriented 3-way handshake (SYN, SYNACK, ACK -> ESTAB), pipelined segments,
  out-of-order buffering, cumulative ACKs (ACK n = expecting #n next), and
  3 duplicate ACKs -> fast retransmit.

Series-consistent palette and layout matching /workspace/encap-manim/encap_scene.py.
"""

from manim import *

# ----------------------------------------------------------------------------
# Config: 1080x1920 @ 30 fps (9:16 vertical, 9.0 x 16.0 Manim units)
# ----------------------------------------------------------------------------
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_color = "#070f1d"

# ----------------------------------------------------------------------------
# Series Palette
# ----------------------------------------------------------------------------
BG = "#070f1d"
AMBER = "#fcbe06"        # UDP accent, fast retransmit callout
AMBER_DIM = "#8a6b14"
BLUE = "#36a8f0"         # TCP accent, devices
BLUE_DIM = "#1b5882"
TEAL = "#2da99f"         # SYNACK / cumulative ACK accent
CORAL = "#f45f44"        # Lost segments
GREEN = "#2ecc71"        # ACK return / handshake
MINT = "#34d399"         # Delivered / ESTAB / success
MUTED = "#a4acbf"        # Secondary text
SLATE = "#253650"        # Subtle panel borders
TEXT = "#f1f5f9"         # Primary text
PANEL_FILL = "#0b1526"   # Card & lane fills
SLOT_EMPTY = "#0e1a2e"   # Empty receiver slot fill
SLOT_BUF = "#0d253d"     # Buffered out-of-order slot fill
SLOT_LOST = "#2c1216"    # Lost slot fill
LINK = "#2b3c55"         # Idle wire color

# Z-indices
PANEL_Z = 5
WIRE_Z = 10
WIRE_HL_Z = 14
BOX_Z = 18
LABEL_Z = 24
PACKET_Z = 50
BADGE_Z = 65

SANS = "Inter"
MONO = "JetBrains Mono"

# ----------------------------------------------------------------------------
# Layout Coordinates (9.0 x 16.0 Manim units)
# ----------------------------------------------------------------------------
PANEL_W = 8.30

# UDP lane (top)
UDP_Y = 3.40
UDP_H = 3.45
UDP_WIRE_Y = 3.74
UDP_SLOT_Y = 2.54
UDP_STATUS_Y = 1.94

# TCP lane (middle)
TCP_Y = -0.82
TCP_H = 4.25
TCP_DATA_Y = -0.02
TCP_ACK_Y = -0.52
TCP_EVENT_Y = 0.56
TCP_SLOT_Y = -1.68
TCP_STATUS_Y = -2.36

# Endpoints X
SRC_X = -3.32
DST_X = 3.32
WIRE_L = -2.52
WIRE_R = 2.52

# Receiver 8 slots X positions
SLOT_W = 0.72
SLOT_H = 0.62
SLOT_XS = [-3.01 + i * 0.86 for i in range(8)]

# Bottom Inspector Card
CARD_Y = -5.38
CARD_W = 8.30
CARD_H = 3.25

TOTAL_DURATION = 24.0


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


# ----------------------------------------------------------------------------
# Icon & Component Builders (matching Chapter 1 Encapsulation)
# ----------------------------------------------------------------------------
def laptop_icon(scale=0.68):
    screen = RoundedRectangle(
        corner_radius=0.06, width=0.92, height=0.58,
        stroke_color="#8fd0fb", stroke_width=2.2,
        fill_color="#0b5f8f", fill_opacity=1.0,
    )
    base = Polygon(
        [-0.50, -0.29, 0], [0.50, -0.29, 0],
        [0.64, -0.40, 0], [-0.64, -0.40, 0],
        stroke_color="#8fd0fb", stroke_width=2.0,
        fill_color="#3b6f9c", fill_opacity=1.0,
    )
    base.next_to(screen, DOWN, buff=-0.005)
    icon = VGroup(base, screen).scale(scale)
    icon.set_z_index(LABEL_Z)
    return icon


def monitor_icon(scale=0.68):
    screen = RoundedRectangle(
        corner_radius=0.06, width=0.92, height=0.58,
        stroke_color="#8fd0fb", stroke_width=2.2,
        fill_color="#0b5f8f", fill_opacity=1.0,
    )
    neck = Rectangle(
        width=0.18, height=0.12, stroke_width=0,
        fill_color="#3b6f9c", fill_opacity=1.0,
    ).next_to(screen, DOWN, buff=0)
    stand = RoundedRectangle(
        corner_radius=0.03, width=0.52, height=0.08,
        stroke_color="#8fd0fb", stroke_width=1.6,
        fill_color="#3b6f9c", fill_opacity=1.0,
    ).next_to(neck, DOWN, buff=-0.01)
    icon = VGroup(neck, stand, screen).scale(scale)
    icon.set_z_index(LABEL_Z)
    return icon


def phase_badge(text, color):
    t = sans(text, 14, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.22, width=max(2.90, t.width + 0.62), height=0.44,
        stroke_color=color, stroke_width=1.6,
        fill_color=PANEL_FILL, fill_opacity=0.96,
    )
    t.move_to(bg)
    bg.set_z_index(BADGE_Z)
    t.set_z_index(BADGE_Z + 1)
    return VGroup(bg, t)


def status_pill(text, color, fill_col=None, font_size=12):
    t = mono(text, font_size, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.14, width=max(1.25, t.width + 0.34), height=0.32,
        stroke_color=color, stroke_width=1.4,
        fill_color=fill_col if fill_col else PANEL_FILL, fill_opacity=0.95,
    )
    t.move_to(bg)
    bg.set_z_index(LABEL_Z)
    t.set_z_index(LABEL_Z + 1)
    return VGroup(bg, t)


def seg_pill(num_str, fill_color, text_color=BG, ring_color=None, w=0.58, h=0.38):
    box = RoundedRectangle(
        corner_radius=0.12, width=w, height=h,
        stroke_color=ring_color if ring_color else fill_color,
        stroke_width=2.6 if ring_color else 0,
        fill_color=fill_color, fill_opacity=1.0,
    )
    txt = mono(str(num_str), 15, text_color, BOLD).move_to(box)
    box.set_z_index(PACKET_Z)
    txt.set_z_index(PACKET_Z + 1)
    return VGroup(box, txt)


def ctrl_pill(label, fill_color, text_color=BG, w=None, h=0.34, font_size=12):
    txt = mono(label, font_size, text_color, BOLD)
    width = w if w else max(0.86, txt.width + 0.30)
    box = RoundedRectangle(
        corner_radius=0.11, width=width, height=h,
        stroke_width=0, fill_color=fill_color, fill_opacity=1.0,
    )
    txt.move_to(box)
    box.set_z_index(PACKET_Z)
    txt.set_z_index(PACKET_Z + 1)
    return VGroup(box, txt)


def loss_burst(pos):
    """Crisp coral-red X + ring burst for a dropped segment."""
    ring = Circle(radius=0.28, stroke_color=CORAL, stroke_width=2.8, fill_color=SLOT_LOST, fill_opacity=0.9)
    l1 = Line([-0.13, -0.13, 0], [0.13, 0.13, 0], stroke_color=CORAL, stroke_width=3.2)
    l2 = Line([-0.13, 0.13, 0], [0.13, -0.13, 0], stroke_color=CORAL, stroke_width=3.2)
    lbl = mono("LOST", 11, CORAL, BOLD).next_to(ring, UP, buff=0.07)
    g = VGroup(ring, l1, l2, lbl).move_to(pos)
    g.set_z_index(BADGE_Z)
    return g


def make_slot(num, x, y, border_col=SLATE):
    box = RoundedRectangle(
        corner_radius=0.11, width=SLOT_W, height=SLOT_H,
        stroke_color=border_col, stroke_width=1.6,
        fill_color=SLOT_EMPTY, fill_opacity=1.0,
    ).move_to([x, y, 0]).set_z_index(BOX_Z)
    txt = mono(str(num), 16, "#495a74", BOLD).move_to(box).set_z_index(LABEL_Z)
    return VGroup(box, txt)


def slot_state(num, x, y, mode, accent=BLUE):
    """Return a replacement VGroup for a receiver slot in a given state."""
    if mode == "empty":
        return make_slot(num, x, y)
    elif mode == "delivered":
        box = RoundedRectangle(
            corner_radius=0.11, width=SLOT_W, height=SLOT_H,
            stroke_color=accent, stroke_width=1.8,
            fill_color=accent, fill_opacity=1.0,
        ).move_to([x, y, 0]).set_z_index(BOX_Z)
        txt = mono(str(num), 16, BG, BOLD).move_to(box).set_z_index(LABEL_Z)
        return VGroup(box, txt)
    elif mode == "buffered":
        box = RoundedRectangle(
            corner_radius=0.11, width=SLOT_W, height=SLOT_H,
            stroke_color=BLUE, stroke_width=2.4,
            fill_color=SLOT_BUF, fill_opacity=1.0,
        ).move_to([x, y, 0]).set_z_index(BOX_Z)
        txt = mono(str(num), 16, BLUE, BOLD).move_to(box).set_z_index(LABEL_Z)
        return VGroup(box, txt)
    elif mode == "lost":
        box = RoundedRectangle(
            corner_radius=0.11, width=SLOT_W, height=SLOT_H,
            stroke_color=CORAL, stroke_width=2.2,
            fill_color=SLOT_LOST, fill_opacity=1.0,
        ).move_to([x, y, 0]).set_z_index(BOX_Z)
        txt = mono("?", 17, CORAL, BOLD).move_to(box).set_z_index(LABEL_Z)
        return VGroup(box, txt)
    return make_slot(num, x, y)


def build_inspector(step_title, title_color, badge_text, badge_color, mid_mode, mid_data, caption):
    """Build interior contents of the bottom Protocol Inspector card."""
    card_top = CARD_Y + CARD_H / 2
    card_left = -CARD_W / 2
    card_right = CARD_W / 2

    hdr = sans(step_title, 16, title_color, BOLD)
    hdr.move_to([card_left + 0.32, card_top - 0.40, 0], aligned_edge=LEFT)
    hdr.set_z_index(LABEL_Z + 1)

    p_lab = sans(badge_text, 12, BG if badge_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(
        corner_radius=0.14, width=max(1.30, p_lab.width + 0.36), height=0.32,
        stroke_width=0, fill_color=badge_color if badge_color != MUTED else SLATE, fill_opacity=1.0,
    )
    p_bg.move_to([card_right - 0.32, card_top - 0.40, 0], aligned_edge=RIGHT)
    p_lab.move_to(p_bg)
    p_bg.set_z_index(LABEL_Z)
    p_lab.set_z_index(LABEL_Z + 1)
    pill = VGroup(p_bg, p_lab)

    mid_y = CARD_Y - 0.04
    if mid_mode == "idle":
        mid = sans("Sending 8 segments across the same lossy link ...", 15, "#78859e").move_to([0, mid_y, 0])
        mid.set_z_index(LABEL_Z + 1)
    elif mid_mode == "chips":
        # mid_data = list of (text, fill_col, txt_col, sublabel)
        items = VGroup()
        for label, fc, tc, sub in mid_data:
            b = RoundedRectangle(
                corner_radius=0.12, width=max(1.25, len(label) * 0.14 + 0.44), height=0.56,
                stroke_color=fc, stroke_width=1.8 if tc != BG else 0,
                fill_color=fc if tc == BG else PANEL_FILL, fill_opacity=1.0,
            )
            t = mono(label, 14, tc, BOLD).move_to(b)
            s = sans(sub, 10, MUTED).next_to(b, DOWN, buff=0.08)
            g = VGroup(b, t, s)
            g.set_z_index(LABEL_Z + 1)
            items.add(g)
        items.arrange(RIGHT, buff=0.22).move_to([0, mid_y, 0])
        mid = items
    elif mid_mode == "dup_acks":
        # mid_data = count of dup ACKs received (1, 2, or 3)
        cnt = mid_data
        items = VGroup()
        for k in range(1, 4):
            lit = k <= cnt
            b = RoundedRectangle(
                corner_radius=0.12, width=1.48, height=0.56,
                stroke_color=AMBER if lit else SLATE, stroke_width=2.0,
                fill_color=AMBER if lit else SLOT_EMPTY, fill_opacity=1.0,
            )
            t = mono(f"ACK 3", 14, BG if lit else "#4a5b75", BOLD).move_to(b)
            s = sans(f"dup #{k}", 10, AMBER if lit else "#4a5b75", BOLD if lit else NORMAL).next_to(b, DOWN, buff=0.08)
            items.add(VGroup(b, t, s))
        arr = sans("→", 22, AMBER if cnt == 3 else "#4a5b75", BOLD)
        rb = RoundedRectangle(
            corner_radius=0.12, width=1.74, height=0.56,
            stroke_color=BLUE if cnt == 3 else SLATE, stroke_width=2.0,
            fill_color=BLUE if cnt == 3 else SLOT_EMPTY, fill_opacity=1.0,
        )
        rt = mono("RESEND #3", 13, BG if cnt == 3 else "#4a5b75", BOLD).move_to(rb)
        rs = sans("fast retransmit", 10, BLUE if cnt == 3 else "#4a5b75", BOLD if cnt == 3 else NORMAL).next_to(rb, DOWN, buff=0.08)
        items.add(arr, VGroup(rb, rt, rs))
        items.arrange(RIGHT, buff=0.16).move_to([0, mid_y, 0])
        items.set_z_index(LABEL_Z + 1)
        mid = items
    elif mid_mode == "summary":
        # Two crisp side-by-side summary cards inside the inspector
        u_box = RoundedRectangle(
            corner_radius=0.12, width=3.65, height=1.18,
            stroke_color=AMBER, stroke_width=1.6,
            fill_color="#1b180e", fill_opacity=1.0,
        )
        u_t = sans("UDP · 6/8 received", 14, AMBER, BOLD).move_to(u_box.get_top() + DOWN * 0.28)
        u_b = VGroup(sans("No handshake · no ACKs", 11, TEXT), sans("DNS · streaming · HTTP/3", 11, MUTED)).arrange(DOWN, buff=0.06).move_to(u_box.get_center() + DOWN * 0.16)
        u_grp = VGroup(u_box, u_t, u_b)

        t_box = RoundedRectangle(
            corner_radius=0.12, width=3.65, height=1.18,
            stroke_color=BLUE, stroke_width=1.6,
            fill_color="#0b1d30", fill_opacity=1.0,
        )
        t_t = sans("TCP · 8/8 in order ✓", 14, MINT, BOLD).move_to(t_box.get_top() + DOWN * 0.28)
        t_b = VGroup(sans("3-way + cumulative ACKs", 11, TEXT), sans("HTTP · SMTP · SSH", 11, MUTED)).arrange(DOWN, buff=0.06).move_to(t_box.get_center() + DOWN * 0.16)
        t_grp = VGroup(t_box, t_t, t_b)

        mid = VGroup(u_grp, t_grp).arrange(RIGHT, buff=0.30).move_to([0, mid_y + 0.04, 0])
        mid.set_z_index(LABEL_Z + 1)
    else:
        mid = VGroup()

    cap = sans(caption, 13, MUTED)
    if cap.width > CARD_W - 0.64:
        cap.scale((CARD_W - 0.64) / cap.width)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, pill, mid, cap)


def seq_swap(old, new, out_frac=0.45):
    """Crisp sequential swap: fade old out fully, then fade new in (no text morphing)."""
    fo = FadeOut(old)
    fi = FadeIn(new)
    fo.run_time = out_frac
    fi.run_time = 1.0 - out_frac
    return Succession(fo, fi)


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class TcpVsUdpScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def build_static(self):
        # Title: TCP vs UDP
        t_tcp = sans("TCP", 40, BLUE, BOLD)
        t_vs = sans("vs", 26, MUTED, BOLD)
        t_udp = sans("UDP", 40, AMBER, BOLD)
        self.title = VGroup(t_tcp, t_vs, t_udp).arrange(RIGHT, buff=0.22, aligned_edge=DOWN).move_to([0, 7.22, 0])
        t_vs.shift(UP * 0.04)

        self.subtitle = sans("same 8 segments · connectionless vs reliable", 16, MUTED).move_to([0, 6.62, 0])
        self.phase = phase_badge("COMPARE PROTOCOLS", MUTED).move_to([0, 6.00, 0])

        # ---------------- UDP LANE ----------------
        self.udp_panel = RoundedRectangle(
            corner_radius=0.18, width=PANEL_W, height=UDP_H,
            stroke_color=SLATE, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, UDP_Y, 0]).set_z_index(PANEL_Z)

        udp_top = UDP_Y + UDP_H / 2
        self.udp_title = sans("UDP", 21, AMBER, BOLD).move_to([-PANEL_W / 2 + 0.34, udp_top - 0.38, 0], aligned_edge=LEFT).set_z_index(LABEL_Z)
        self.udp_sub = sans("connectionless · best-effort · no ACKs", 12, MUTED).next_to(self.udp_title, RIGHT, buff=0.18).set_z_index(LABEL_Z)
        self.udp_counter = status_pill("0 / 8", MUTED).move_to([PANEL_W / 2 - 0.30, udp_top - 0.38, 0], aligned_edge=RIGHT)

        self.udp_src_ico = laptop_icon(0.64).move_to([SRC_X, UDP_WIRE_Y - 0.02, 0])
        self.udp_src_lbl = sans("sender", 11, MUTED).next_to(self.udp_src_ico, DOWN, buff=0.06).set_z_index(LABEL_Z)
        self.udp_dst_ico = monitor_icon(0.64).move_to([DST_X, UDP_WIRE_Y - 0.02, 0])
        self.udp_dst_lbl = sans("receiver", 11, MUTED).next_to(self.udp_dst_ico, DOWN, buff=0.06).set_z_index(LABEL_Z)

        self.udp_wire = Line([WIRE_L, UDP_WIRE_Y, 0], [WIRE_R, UDP_WIRE_Y, 0], stroke_color=LINK, stroke_width=3.0).set_z_index(WIRE_Z)
        self.udp_slots = [make_slot(i + 1, SLOT_XS[i], UDP_SLOT_Y) for i in range(8)]
        self.udp_status = sans("waiting to send ...", 12, "#596882").move_to([0, UDP_STATUS_Y, 0]).set_z_index(LABEL_Z)

        self.udp_lane_items = VGroup(
            self.udp_panel, self.udp_title, self.udp_sub,
            self.udp_src_ico, self.udp_src_lbl, self.udp_dst_ico, self.udp_dst_lbl,
            self.udp_wire,
        )

        # ---------------- TCP LANE ----------------
        self.tcp_panel = RoundedRectangle(
            corner_radius=0.18, width=PANEL_W, height=TCP_H,
            stroke_color=SLATE, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, TCP_Y, 0]).set_z_index(PANEL_Z)

        tcp_top = TCP_Y + TCP_H / 2
        self.tcp_title = sans("TCP", 21, BLUE, BOLD).move_to([-PANEL_W / 2 + 0.34, tcp_top - 0.38, 0], aligned_edge=LEFT).set_z_index(LABEL_Z)
        self.tcp_sub = sans("connection-oriented · cumulative ACKs", 12, MUTED).next_to(self.tcp_title, RIGHT, buff=0.18).set_z_index(LABEL_Z)
        self.tcp_counter = status_pill("idle", MUTED).move_to([PANEL_W / 2 - 0.30, tcp_top - 0.38, 0], aligned_edge=RIGHT)

        self.tcp_src_ico = laptop_icon(0.64).move_to([SRC_X, -0.26, 0])
        self.tcp_src_lbl = sans("sender", 11, MUTED).next_to(self.tcp_src_ico, DOWN, buff=0.06).set_z_index(LABEL_Z)
        self.tcp_dst_ico = monitor_icon(0.64).move_to([DST_X, -0.26, 0])
        self.tcp_dst_lbl = sans("receiver", 11, MUTED).next_to(self.tcp_dst_ico, DOWN, buff=0.06).set_z_index(LABEL_Z)

        self.tcp_data_wire = Line([WIRE_L, TCP_DATA_Y, 0], [WIRE_R, TCP_DATA_Y, 0], stroke_color=LINK, stroke_width=3.0).set_z_index(WIRE_Z)
        self.tcp_ack_wire = Line([WIRE_L, TCP_ACK_Y, 0], [WIRE_R, TCP_ACK_Y, 0], stroke_color=LINK, stroke_width=2.4).set_z_index(WIRE_Z)
        self.tcp_data_lbl = mono("data →", 10, "#4c6280").move_to([0, TCP_DATA_Y + 0.28, 0]).set_z_index(LABEL_Z)
        self.tcp_ack_lbl = mono("← ACK", 10, "#3d6b66").move_to([0, TCP_ACK_Y - 0.28, 0]).set_z_index(LABEL_Z)

        self.tcp_event = sans("", 13, AMBER, BOLD).move_to([0, TCP_EVENT_Y, 0]).set_z_index(BADGE_Z)
        self.tcp_slots = [make_slot(i + 1, SLOT_XS[i], TCP_SLOT_Y) for i in range(8)]
        self.tcp_status = sans("waiting for connection ...", 12, "#596882").move_to([0, TCP_STATUS_Y, 0]).set_z_index(LABEL_Z)

        # ---------------- BOTTOM INSPECTOR ----------------
        self.card = RoundedRectangle(
            corner_radius=0.18, width=CARD_W, height=CARD_H,
            stroke_color="#31425c", stroke_width=2.2,
            fill_color=PANEL_FILL, fill_opacity=1.0,
        ).move_to([0, CARD_Y, 0]).set_z_index(PANEL_Z)
        self.card_rule = Line(
            [-CARD_W / 2 + 0.24, CARD_Y + CARD_H / 2 - 0.74, 0],
            [CARD_W / 2 - 0.24, CARD_Y + CARD_H / 2 - 0.74, 0],
            stroke_color="#1f2d44", stroke_width=2.0,
        ).set_z_index(LABEL_Z)
        self.inspector = build_inspector(
            "Protocol inspector", MUTED, "ready", MUTED,
            "idle", None,
            "Compare UDP best-effort delivery against TCP reliable data transfer",
        )

        # ---------------- PROGRESS BAR ----------------
        self.prog_bg = Rectangle(
            width=CARD_W, height=0.055,
            stroke_width=0, fill_color="#162236", fill_opacity=1.0,
        ).move_to([0, -7.48, 0]).set_z_index(BOX_Z)
        self.prog_fill = Rectangle(
            width=0.055, height=0.055,
            stroke_width=0, fill_color=BLUE, fill_opacity=0.90,
        ).move_to([-CARD_W / 2 + 0.0275, -7.48, 0]).set_z_index(BOX_Z + 1)

        def update_prog(m):
            frac = min(1.0, max(0.008, self.renderer.time / TOTAL_DURATION))
            w = CARD_W * frac
            m.stretch_to_fit_width(w)
            m.move_to([-CARD_W / 2 + w / 2, -7.48, 0])

        self.prog_fill.add_updater(update_prog)

        self.add(
            self.title, self.subtitle, self.phase,
            self.udp_panel, self.udp_title, self.udp_sub, self.udp_counter,
            self.udp_src_ico, self.udp_src_lbl, self.udp_dst_ico, self.udp_dst_lbl,
            self.udp_wire, *self.udp_slots, self.udp_status,
            self.tcp_panel, self.tcp_title, self.tcp_sub, self.tcp_counter,
            self.tcp_src_ico, self.tcp_src_lbl, self.tcp_dst_ico, self.tcp_dst_lbl,
            self.tcp_data_wire, self.tcp_ack_wire, self.tcp_data_lbl, self.tcp_ack_lbl,
            self.tcp_event, *self.tcp_slots, self.tcp_status,
            self.card, self.card_rule, self.inspector,
            self.prog_bg, self.prog_fill,
        )

    def swap_phase(self, text, color, run_time=0.25):
        new_p = phase_badge(text, color).move_to([0, 6.00, 0])
        old = self.phase
        self.phase = new_p
        return seq_swap(old, new_p)

    def swap_counter(self, target_attr, text, color, fill_col=None, y_pos=0):
        old = getattr(self, target_attr)
        new_c = status_pill(text, color, fill_col).move_to([PANEL_W / 2 - 0.30, y_pos, 0], aligned_edge=RIGHT)
        setattr(self, target_attr, new_c)
        return seq_swap(old, new_c)

    def swap_status(self, target_attr, text, color, y_pos):
        old = getattr(self, target_attr)
        new_s = sans(text, 12, color, BOLD if color in (CORAL, MINT, AMBER, BLUE) else NORMAL).move_to([0, y_pos, 0]).set_z_index(LABEL_Z)
        setattr(self, target_attr, new_s)
        return seq_swap(old, new_s)

    def swap_event(self, text, color=AMBER):
        old = self.tcp_event
        new_e = sans(text, 13, color, BOLD).move_to([0, TCP_EVENT_Y, 0]).set_z_index(BADGE_Z)
        self.tcp_event = new_e
        return seq_swap(old, new_e)

    def swap_inspector(self, step_title, title_color, badge_text, badge_color, mid_mode, mid_data, caption):
        new_ins = build_inspector(step_title, title_color, badge_text, badge_color, mid_mode, mid_data, caption)
        old = self.inspector
        self.inspector = new_ins
        return seq_swap(old, new_ins)

    def set_udp_slot(self, idx, mode):
        old = self.udp_slots[idx]
        new_s = slot_state(idx + 1, SLOT_XS[idx], UDP_SLOT_Y, mode, AMBER)
        self.udp_slots[idx] = new_s
        return seq_swap(old, new_s)

    def set_tcp_slot(self, idx, mode):
        old = self.tcp_slots[idx]
        new_s = slot_state(idx + 1, SLOT_XS[idx], TCP_SLOT_Y, mode, BLUE)
        self.tcp_slots[idx] = new_s
        return seq_swap(old, new_s)

    def reset_text_targets(self, udp_top_y, tcp_top_y):
        """Build the frame-0 idle versions of every swapping element (does not add them)."""
        pairs = []
        new_phase = phase_badge("COMPARE PROTOCOLS", MUTED).move_to([0, 6.00, 0])
        pairs.append((self.phase, new_phase)); self.phase = new_phase
        for attr, text, y in (("udp_counter", "0 / 8", udp_top_y), ("tcp_counter", "idle", tcp_top_y)):
            old = getattr(self, attr)
            new_c = status_pill(text, MUTED).move_to([PANEL_W / 2 - 0.30, y, 0], aligned_edge=RIGHT)
            setattr(self, attr, new_c); pairs.append((old, new_c))
        for attr, text, y in (("udp_status", "waiting to send ...", UDP_STATUS_Y),
                              ("tcp_status", "waiting for connection ...", TCP_STATUS_Y)):
            old = getattr(self, attr)
            new_s = sans(text, 12, "#596882").move_to([0, y, 0]).set_z_index(LABEL_Z)
            setattr(self, attr, new_s); pairs.append((old, new_s))
        new_e = sans("", 13, AMBER, BOLD).move_to([0, TCP_EVENT_Y, 0]).set_z_index(BADGE_Z)
        pairs.append((self.tcp_event, new_e)); self.tcp_event = new_e
        new_ins = build_inspector(
            "Protocol inspector", MUTED, "ready", MUTED,
            "idle", None,
            "Compare UDP best-effort delivery against TCP reliable data transfer",
        )
        pairs.append((self.inspector, new_ins)); self.inspector = new_ins
        for i in range(8):
            nu = slot_state(i + 1, SLOT_XS[i], UDP_SLOT_Y, "empty", AMBER)
            pairs.append((self.udp_slots[i], nu)); self.udp_slots[i] = nu
            nt = slot_state(i + 1, SLOT_XS[i], TCP_SLOT_Y, "empty", BLUE)
            pairs.append((self.tcp_slots[i], nt)); self.tcp_slots[i] = nt
        return pairs

    def construct(self):
        self.build_static()
        udp_top_y = UDP_Y + UDP_H / 2 - 0.38
        tcp_top_y = TCP_Y + TCP_H / 2 - 0.38

        # ====================================================================
        # 0.0 - 0.6 s: Clean opening idle frame
        # ====================================================================
        self.wait_until(0.6)

        # ====================================================================
        # 0.6 - 6.2 s: PHASE 1 — UDP (Connectionless, Best-Effort, No ACKs)
        # ====================================================================
        self.play(
            self.swap_phase("UDP · BEST-EFFORT", AMBER, run_time=0.28),
            self.udp_panel.animate.set_stroke(AMBER, width=2.4),
            self.udp_wire.animate.set_stroke(AMBER, width=3.2, opacity=0.75),
            self.tcp_panel.animate.set_stroke(SLATE, width=1.4, opacity=0.55),
            self.swap_status("udp_status", "sending immediately · no handshake", AMBER, UDP_STATUS_Y),
            self.swap_inspector(
                "1 · UDP: connectionless & best-effort", AMBER, "no ACKs", AMBER,
                "chips", [
                    ("NO HANDSHAKE", AMBER, BG, "0 RTT setup"),
                    ("NO ACKS", CORAL, CORAL, "fire & forget"),
                    ("NO RETRY", CORAL, CORAL, "losses stay lost"),
                ],
                "UDP sends datagrams immediately without connection state or recovery",
            ),
            run_time=0.45,
        )

        # Stream 8 UDP segments (#3 and #6 are lost mid-wire)
        udp_lost = {3, 6}
        udp_received = 0
        for seg in range(1, 9):
            p = seg_pill(seg, AMBER, BG).move_to([WIRE_L + 0.32, UDP_WIRE_Y, 0])
            self.add(p)
            if seg in udp_lost:
                mid_x = 0.0 if seg == 3 else 0.15
                self.play(p.animate.move_to([mid_x, UDP_WIRE_Y, 0]), run_time=0.30, rate_func=linear)
                burst = loss_burst([mid_x, UDP_WIRE_Y, 0])
                self.play(
                    FadeOut(p, scale=0.4, run_time=0.14),
                    FadeIn(burst, scale=1.15, run_time=0.14),
                    self.set_udp_slot(seg - 1, "lost"),
                    run_time=0.22,
                )
                self.play(FadeOut(burst, run_time=0.16), run_time=0.16)
            else:
                self.play(p.animate.move_to([WIRE_R - 0.32, UDP_WIRE_Y, 0]), run_time=0.42, rate_func=linear)
                udp_received += 1
                self.play(
                    FadeOut(p, scale=0.6, run_time=0.12),
                    self.set_udp_slot(seg - 1, "delivered"),
                    self.swap_counter("udp_counter", f"{udp_received} / 8", AMBER, None, udp_top_y),
                    run_time=0.18,
                )

        # UDP finishes at ~5.6 s
        self.play(
            self.swap_counter("udp_counter", "6 / 8 · 2 lost", CORAL, "#2a1216", udp_top_y),
            self.swap_status("udp_status", "2 of 8 lost · no retransmission", CORAL, UDP_STATUS_Y),
            run_time=0.35,
        )
        self.wait_until(6.2)

        # ====================================================================
        # 6.2 - 9.6 s: PHASE 2 — TCP 3-Way Handshake (SYN -> SYNACK -> ACK)
        # ====================================================================
        self.play(
            self.swap_phase("TCP · 3-WAY HANDSHAKE", BLUE, run_time=0.28),
            self.udp_panel.animate.set_stroke(SLATE, width=1.6, opacity=0.60),
            self.udp_wire.animate.set_stroke(LINK, width=2.4, opacity=0.60),
            self.tcp_panel.animate.set_stroke(BLUE, width=2.4, opacity=1.0),
            self.tcp_data_wire.animate.set_stroke(BLUE, width=3.2, opacity=0.80),
            self.tcp_ack_wire.animate.set_stroke(TEAL, width=2.8, opacity=0.80),
            self.swap_event("3-WAY HANDSHAKE", BLUE),
            self.swap_counter("tcp_counter", "connecting", BLUE, None, tcp_top_y),
            self.swap_status("tcp_status", "establishing connection before data ...", BLUE, TCP_STATUS_Y),
            self.swap_inspector(
                "2 · TCP: 3-way handshake", BLUE, "connection", BLUE,
                "chips", [
                    ("SYN", BLUE, BG, "Seq=x"),
                    ("SYNACK", TEAL, BG, "Seq=y, ACK=x+1"),
                    ("ACK", MINT, BG, "ACK=y+1 → ESTAB"),
                ],
                "Sender & receiver agree on initial sequence numbers before sending data",
            ),
            run_time=0.45,
        )

        # SYN (left -> right)
        syn = ctrl_pill("SYN", BLUE, BG, w=0.92).move_to([WIRE_L + 0.46, TCP_DATA_Y, 0])
        self.add(syn)
        self.play(syn.animate.move_to([WIRE_R - 0.46, TCP_DATA_Y, 0]), run_time=0.68, rate_func=smooth)
        self.play(FadeOut(syn, scale=0.7), run_time=0.12)

        # SYNACK (right -> left)
        synack = ctrl_pill("SYNACK", TEAL, BG, w=1.18).move_to([WIRE_R - 0.59, TCP_ACK_Y, 0])
        self.add(synack)
        self.play(synack.animate.move_to([WIRE_L + 0.59, TCP_ACK_Y, 0]), run_time=0.68, rate_func=smooth)
        self.play(FadeOut(synack, scale=0.7), run_time=0.12)

        # ACK (left -> right) -> ESTAB
        hs_ack = ctrl_pill("ACK", MINT, BG, w=0.92).move_to([WIRE_L + 0.46, TCP_DATA_Y, 0])
        self.add(hs_ack)
        self.play(hs_ack.animate.move_to([WIRE_R - 0.46, TCP_DATA_Y, 0]), run_time=0.60, rate_func=smooth)
        self.play(
            FadeOut(hs_ack, scale=0.7),
            self.swap_counter("tcp_counter", "ESTAB ✓", MINT, "#09241b", tcp_top_y),
            self.swap_event("CONNECTED · ESTAB ✓", MINT),
            self.swap_status("tcp_status", "connection established · sending segments", MINT, TCP_STATUS_Y),
            run_time=0.25,
        )
        self.wait_until(9.6)

        # ====================================================================
        # 9.6 - 12.2 s: PHASE 3 — TCP In-Order (#1, #2) + Loss of #3
        # ====================================================================
        self.play(
            self.swap_phase("TCP · CUMULATIVE ACKS", BLUE, run_time=0.25),
            self.swap_event("PIPELINED DATA + CUMULATIVE ACKS", BLUE),
            self.swap_inspector(
                "3 · TCP: cumulative ACKs", BLUE, "ACK n = next", TEAL,
                "chips", [
                    ("#1 → ACK 2", TEAL, BG, "expects #2"),
                    ("#2 → ACK 3", TEAL, BG, "expects #3"),
                    ("#3 LOST", CORAL, CORAL, "gap detected!"),
                ],
                "Each cumulative ACK n confirms all segments < n and requests #n next",
            ),
            run_time=0.35,
        )

        # Segment #1 -> ACK 2
        p1 = seg_pill(1, BLUE, BG).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
        self.add(p1)
        self.play(p1.animate.move_to([WIRE_R - 0.32, TCP_DATA_Y, 0]), run_time=0.42, rate_func=linear)
        a2 = ctrl_pill("ACK 2", TEAL, BG, w=0.96).move_to([WIRE_R - 0.50, TCP_ACK_Y, 0])
        self.add(a2)
        self.play(
            FadeOut(p1, scale=0.6, run_time=0.10),
            self.set_tcp_slot(0, "delivered"),
            self.swap_counter("tcp_counter", "1 / 8", BLUE, None, tcp_top_y),
            a2.animate.move_to([WIRE_L + 0.50, TCP_ACK_Y, 0]),
            run_time=0.42,
            rate_func=linear,
        )
        self.remove(a2)

        # Segment #2 -> ACK 3
        p2 = seg_pill(2, BLUE, BG).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
        self.add(p2)
        self.play(p2.animate.move_to([WIRE_R - 0.32, TCP_DATA_Y, 0]), run_time=0.42, rate_func=linear)
        a3 = ctrl_pill("ACK 3", TEAL, BG, w=0.96).move_to([WIRE_R - 0.50, TCP_ACK_Y, 0])
        self.add(a3)
        self.play(
            FadeOut(p2, scale=0.6, run_time=0.10),
            self.set_tcp_slot(1, "delivered"),
            self.swap_counter("tcp_counter", "2 / 8", BLUE, None, tcp_top_y),
            a3.animate.move_to([WIRE_L + 0.50, TCP_ACK_Y, 0]),
            run_time=0.42,
            rate_func=linear,
        )
        self.remove(a3)

        # Segment #3 LOST mid-wire!
        p3 = seg_pill(3, BLUE, BG).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
        self.add(p3)
        self.play(p3.animate.move_to([0.0, TCP_DATA_Y, 0]), run_time=0.28, rate_func=linear)
        burst3 = loss_burst([0.0, TCP_DATA_Y, 0])
        self.play(
            FadeOut(p3, scale=0.4, run_time=0.14),
            FadeIn(burst3, scale=1.15, run_time=0.14),
            self.swap_event("SEGMENT #3 LOST!", CORAL),
            self.swap_status("tcp_status", "receiver still expecting #3 (gap detected)", CORAL, TCP_STATUS_Y),
            run_time=0.24,
        )
        self.play(FadeOut(burst3, run_time=0.18), run_time=0.18)
        self.wait_until(12.2)

        # ====================================================================
        # 12.2 - 15.6 s: PHASE 4 — Out-of-Order #4, #5, #6 -> 3 Duplicate ACKs
        # ====================================================================
        self.play(
            self.swap_phase("3 DUPLICATE ACKS", AMBER, run_time=0.25),
            self.swap_event("OUT-OF-ORDER BUFFERED → DUP ACK 3", AMBER),
            self.swap_inspector(
                "4 · Out-of-order segments → duplicate ACKs", AMBER, "3 dup ACKs", AMBER,
                "dup_acks", 0,
                "Receiver buffers #4–#6 and repeats ACK 3 for each out-of-order arrival",
            ),
            run_time=0.30,
        )

        for dup_k, seg_num in enumerate([4, 5, 6], start=1):
            pk = seg_pill(seg_num, BLUE, BG).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
            self.add(pk)
            self.play(pk.animate.move_to([WIRE_R - 0.32, TCP_DATA_Y, 0]), run_time=0.40, rate_func=linear)
            dup_ack = ctrl_pill(f"ACK 3", AMBER, BG, w=0.96).move_to([WIRE_R - 0.50, TCP_ACK_Y, 0])
            self.add(dup_ack)
            self.play(
                FadeOut(pk, scale=0.6, run_time=0.10),
                self.set_tcp_slot(seg_num - 1, "buffered"),
                self.swap_status("tcp_status", f"#{seg_num} buffered · dup ACK 3 ({dup_k}/3)", AMBER, TCP_STATUS_Y),
                dup_ack.animate.move_to([WIRE_L + 0.50, TCP_ACK_Y, 0]),
                self.swap_inspector(
                    "4 · Out-of-order segments → duplicate ACKs", AMBER, f"dup {dup_k} / 3", AMBER,
                    "dup_acks", dup_k,
                    "3 duplicate ACKs tell sender #3 is lost — no need to wait for timeout!" if dup_k == 3
                    else "Receiver buffers out-of-order segments and repeats cumulative ACK 3",
                ),
                run_time=0.56,
                rate_func=linear,
            )
            self.remove(dup_ack)

        self.wait_until(15.6)

        # ====================================================================
        # 15.6 - 18.2 s: PHASE 5 — Fast Retransmit #3 -> Cumulative ACK 7
        # ====================================================================
        self.play(
            self.swap_phase("FAST RETRANSMIT", AMBER, run_time=0.25),
            self.swap_event("3 DUP ACKS → FAST RETRANSMIT #3", AMBER),
            self.swap_status("tcp_status", "retransmitting #3 immediately (before timeout)", AMBER, TCP_STATUS_Y),
            self.swap_inspector(
                "5 · Fast retransmit & cumulative ACK 7", BLUE, "fast retry", AMBER,
                "chips", [
                    ("RESEND #3", BLUE, BG, "before timeout"),
                    ("DELIVER #3–#6", MINT, BG, "flush buffer"),
                    ("ACK 7", TEAL, BG, "cumulative!"),
                ],
                "Once #3 arrives, #3–#6 deliver in order and one ACK 7 confirms all four",
            ),
            run_time=0.35,
        )

        # Retransmit #3 (highlighted with bright white/amber ring)
        p3_retry = seg_pill(3, BLUE, BG, ring_color=AMBER, w=0.66, h=0.42).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
        self.add(p3_retry)
        self.play(p3_retry.animate.move_to([WIRE_R - 0.32, TCP_DATA_Y, 0]), run_time=0.68, rate_func=smooth)

        # Flush slots 3, 4, 5, 6 to solid delivered BLUE + send cumulative ACK 7
        ack7 = ctrl_pill("ACK 7", MINT, BG, w=1.02).move_to([WIRE_R - 0.50, TCP_ACK_Y, 0])
        self.add(ack7)
        self.play(
            FadeOut(p3_retry, scale=0.6, run_time=0.14),
            self.set_tcp_slot(2, "delivered"),
            self.set_tcp_slot(3, "delivered"),
            self.set_tcp_slot(4, "delivered"),
            self.set_tcp_slot(5, "delivered"),
            self.swap_counter("tcp_counter", "6 / 8", BLUE, None, tcp_top_y),
            self.swap_event("CUMULATIVE ACK 7 (CONFIRMS #1–#6)", MINT),
            self.swap_status("tcp_status", "#3–#6 delivered in order · sending cumulative ACK 7", MINT, TCP_STATUS_Y),
            ack7.animate.move_to([WIRE_L + 0.50, TCP_ACK_Y, 0]),
            run_time=0.82,
            rate_func=smooth,
        )
        self.remove(ack7)
        self.wait_until(18.2)

        # ====================================================================
        # 18.2 - 20.6 s: PHASE 6 — Segments #7 & #8 -> 8/8 Delivered In Order
        # ====================================================================
        self.play(
            self.swap_phase("TCP · 8 / 8 IN ORDER ✓", MINT, run_time=0.25),
            self.swap_event("COMPLETING IN-ORDER STREAM", BLUE),
            run_time=0.25,
        )

        # #7 -> ACK 8
        p7 = seg_pill(7, BLUE, BG).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
        self.add(p7)
        self.play(p7.animate.move_to([WIRE_R - 0.32, TCP_DATA_Y, 0]), run_time=0.40, rate_func=linear)
        a8 = ctrl_pill("ACK 8", TEAL, BG, w=0.96).move_to([WIRE_R - 0.50, TCP_ACK_Y, 0])
        self.add(a8)
        self.play(
            FadeOut(p7, scale=0.6, run_time=0.10),
            self.set_tcp_slot(6, "delivered"),
            self.swap_counter("tcp_counter", "7 / 8", BLUE, None, tcp_top_y),
            a8.animate.move_to([WIRE_L + 0.50, TCP_ACK_Y, 0]),
            run_time=0.40,
            rate_func=linear,
        )
        self.remove(a8)

        # #8 -> ACK 9
        p8 = seg_pill(8, BLUE, BG).move_to([WIRE_L + 0.32, TCP_DATA_Y, 0])
        self.add(p8)
        self.play(p8.animate.move_to([WIRE_R - 0.32, TCP_DATA_Y, 0]), run_time=0.40, rate_func=linear)
        a9 = ctrl_pill("ACK 9", MINT, BG, w=0.96).move_to([WIRE_R - 0.50, TCP_ACK_Y, 0])
        self.add(a9)
        self.play(
            FadeOut(p8, scale=0.6, run_time=0.10),
            self.set_tcp_slot(7, "delivered"),
            self.swap_counter("tcp_counter", "8 / 8 ✓", MINT, "#09241b", tcp_top_y),
            self.swap_event("ALL 8 SEGMENTS DELIVERED IN ORDER ✓", MINT),
            self.swap_status("tcp_status", "8 of 8 delivered in order ✓ · reliable data transfer", MINT, TCP_STATUS_Y),
            a9.animate.move_to([WIRE_L + 0.50, TCP_ACK_Y, 0]),
            run_time=0.44,
            rate_func=linear,
        )
        self.remove(a9)
        self.wait_until(20.6)

        # ====================================================================
        # 20.6 - 23.1 s: PHASE 7 — Side-by-Side Comparison Summary
        # ====================================================================
        self.play(
            self.swap_phase("UDP 6/8  vs  TCP 8/8", MINT, run_time=0.30),
            self.udp_panel.animate.set_stroke(AMBER, width=2.2, opacity=1.0),
            self.udp_wire.animate.set_stroke(AMBER, width=2.8, opacity=0.75),
            self.tcp_panel.animate.set_stroke(MINT, width=2.2, opacity=1.0),
            self.swap_status("udp_status", "6 of 8 received · fast, loss-tolerant apps", AMBER, UDP_STATUS_Y),
            self.swap_status("tcp_status", "8 of 8 in order ✓ · reliable, ordered apps", MINT, TCP_STATUS_Y),
            self.swap_inspector(
                "Summary · choose the right transport", MINT, "Ch. 3", MINT,
                "summary", None,
                "UDP trades reliability for speed · TCP guarantees ordered delivery via ACKs",
            ),
            run_time=0.45,
        )
        self.wait_until(23.1)

        # ====================================================================
        # 23.1 - 24.0 s: Seamless Loop Reset back to t = 0.0 idle state
        # ====================================================================
        # Clean sequential reset: fade every old label/badge/inspector/slot out first (0.30 s),
        # then fade the frame-0 idle state in (0.30 s), then hold to 24.0 s.
        pairs = self.reset_text_targets(udp_top_y, tcp_top_y)
        self.play(
            *[FadeOut(old) for old, _ in pairs],
            self.udp_panel.animate.set_stroke(SLATE, width=2.0, opacity=1.0),
            self.udp_wire.animate.set_stroke(LINK, width=3.0, opacity=1.0),
            self.tcp_panel.animate.set_stroke(SLATE, width=2.0, opacity=1.0),
            self.tcp_data_wire.animate.set_stroke(LINK, width=3.0, opacity=1.0),
            self.tcp_ack_wire.animate.set_stroke(LINK, width=2.4, opacity=1.0),
            run_time=0.30,
        )
        self.play(*[FadeIn(new) for _, new in pairs], run_time=0.30)
        self.wait_until(TOTAL_DURATION)
