"""
IEEE 802.11 WiFi: Hidden Terminal Problem & CSMA/CA with RTS/CTS
Manim Community v0.22.1 animation for Hamad Yahya's CCEN 356 Computer Networks
course (Chapter 7, Kurose & Ross 9th ed., Khalifa University).

Slide grounding:
- Lecture 21 s25-26 & Lecture 22 s26: Hidden terminals (A, B, C; path loss)
- Lecture 22 s28: IEEE 802.11 MAC Protocol: CSMA/CA (DIFS, entire frame, SIFS, ACK)
- Lecture 22 s31-32: Avoiding collisions using RTS/CTS (RTS, CTS, duration, defer, DATA, ACK)
- Lecture 23 s08: 802.11 frame duration field (duration of reserved transmission time)

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 wireless_scene.py WirelessCSMACAScene
"""

from manim import *
import numpy as np

# ----------------------------------------------------------------------------
# Output configuration (exact match with CCEN 356 series)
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
AMBER = "#fcbe06"        # title, AP, CTS, defer
BLUE = "#36a8f0"         # Host A, RTS, DATA(A)
TEAL = "#2da99f"         # Host C, DATA(C)
CORAL = "#f45f44"        # Collision, NO ACK
GREEN = "#2ecc71"        # Frame received OK
MINT = "#34d399"         # ACK, DELIVERED, CSMA/CA mode
MUTED = "#a4acbf"        # Secondary text
SLATE = "#253650"        # Subtle panel borders
TEXT = "#f1f5f9"         # Primary text
PANEL_FILL = "#0b1526"   # Card & panel fills
TRACK_LINE = "#1e2e46"   # Swimlane baselines

# Z-indices
PANEL_Z = 4
RANGE_Z = 8
WAVE_Z = 14
BOX_Z = 20
LABEL_Z = 28
PACKET_Z = 50
BADGE_Z = 65
PROG_Z = 90

SANS = "Inter"
MONO = "JetBrains Mono"

# ----------------------------------------------------------------------------
# Layout Coordinates (9.0 x 16.0 Manim units)
# ----------------------------------------------------------------------------
PANEL_W = 8.30

# Top Spatial Radio Panel
SPATIAL_Y = 3.38
SPATIAL_H = 4.18
NODE_Y = 3.42
POS_A = np.array([-1.62, NODE_Y, 0.0])
POS_AP = np.array([0.00, NODE_Y, 0.0])
POS_C = np.array([1.62, NODE_Y, 0.0])
RANGE_R = 1.90

# Middle MAC Timeline Panel
TL_Y = -1.18
TL_H = 4.30
TRACK_L = -2.85
TRACK_R = 3.75
ROW_A_Y = -0.14
ROW_AP_Y = -1.24
ROW_C_Y = -2.34
BAR_H = 0.56

# Bottom Inspector Card
CARD_Y = -5.36
CARD_W = 8.30
CARD_H = 3.40

TOTAL_DURATION = 24.0


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


# ----------------------------------------------------------------------------
# Icon & UI Builders
# ----------------------------------------------------------------------------
def laptop_icon(accent=BLUE, fill="#0b5f8f", scale=0.76):
    screen = RoundedRectangle(
        corner_radius=0.06, width=0.96, height=0.60,
        stroke_color=accent, stroke_width=2.2,
        fill_color=fill, fill_opacity=1.0,
    )
    base = Polygon(
        [-0.52, -0.30, 0], [0.52, -0.30, 0],
        [0.66, -0.41, 0], [-0.66, -0.41, 0],
        stroke_color=accent, stroke_width=2.0,
        fill_color="#2a4a6b", fill_opacity=1.0,
    )
    base.next_to(screen, DOWN, buff=-0.005)
    icon = VGroup(base, screen).scale(scale)
    icon.set_z_index(BOX_Z + 1)
    return icon


def ap_icon(accent=AMBER, scale=0.82):
    body = RoundedRectangle(
        corner_radius=0.08, width=0.96, height=0.38,
        stroke_color=accent, stroke_width=2.2,
        fill_color="#1d2436", fill_opacity=1.0,
    )
    leds = VGroup(*[
        Dot(radius=0.036, color=MINT if i == 0 else accent).move_to([-0.24 + i * 0.16, 0.0, 0])
        for i in range(3)
    ])
    ant_l = Line([-0.28, 0.19, 0], [-0.36, 0.56, 0], stroke_color=accent, stroke_width=2.4)
    ant_r = Line([0.28, 0.19, 0], [0.36, 0.56, 0], stroke_color=accent, stroke_width=2.4)
    tip_l = Dot([-0.36, 0.56, 0], radius=0.045, color=accent)
    tip_r = Dot([0.36, 0.56, 0], radius=0.045, color=accent)
    arc1 = Arc(radius=0.22, start_angle=PI / 4, angle=PI / 2, stroke_color=accent, stroke_width=1.8).shift([0, 0.34, 0])
    arc2 = Arc(radius=0.36, start_angle=PI / 4, angle=PI / 2, stroke_color=accent, stroke_width=1.5, stroke_opacity=0.7).shift([0, 0.34, 0])
    grp = VGroup(body, leds, ant_l, ant_r, tip_l, tip_r, arc1, arc2).scale(scale)
    grp.set_z_index(BOX_Z + 1)
    return grp


def phase_badge(text, color):
    t = mono(text, 13, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.18, width=t.width + 0.52, height=0.42,
        stroke_color=color, stroke_width=1.7,
        fill_color=PANEL_FILL, fill_opacity=0.98,
    )
    t.move_to(bg)
    bg.set_z_index(BADGE_Z)
    t.set_z_index(BADGE_Z + 1)
    return VGroup(bg, t)


def mode_pill(text, color):
    t = mono(text, 11, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.12, width=t.width + 0.34, height=0.32,
        stroke_color=color, stroke_width=1.5,
        fill_color=BG, fill_opacity=0.96,
    )
    t.move_to(bg)
    bg.set_z_index(LABEL_Z)
    t.set_z_index(LABEL_Z + 1)
    return VGroup(bg, t)


def packet_pill(text, color, text_color=BG, font_size=12):
    t = mono(text, font_size, text_color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.14, width=t.width + 0.30, height=0.34,
        stroke_color=color, stroke_width=1.6,
        fill_color=color, fill_opacity=1.0,
    )
    t.move_to(bg)
    bg.set_z_index(PACKET_Z)
    t.set_z_index(PACKET_Z + 1)
    return VGroup(bg, t)


def status_chip(text, color, bg_fill=BG):
    t = mono(text, 11, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.11, width=t.width + 0.28, height=0.30,
        stroke_color=color, stroke_width=1.6,
        fill_color=bg_fill, fill_opacity=0.97,
    )
    t.move_to(bg)
    bg.set_z_index(BADGE_Z)
    t.set_z_index(BADGE_Z + 1)
    return VGroup(bg, t)


def tl_block(x0, x1, y, label, color, fill_color=None, text_color=BG, font_size=11.5, dashed=False):
    """Creates a clean timeline bar between x0 and x1 on row y."""
    w = max(0.18, x1 - x0)
    cx = 0.5 * (x0 + x1)
    fc = fill_color if fill_color is not None else color
    rect = RoundedRectangle(
        corner_radius=0.08, width=w, height=BAR_H,
        stroke_color=color, stroke_width=1.8,
        fill_color=fc, fill_opacity=0.92 if fill_color is None else 0.96,
    ).move_to([cx, y, 0])
    if dashed:
        rect = DashedVMobject(
            RoundedRectangle(
                corner_radius=0.08, width=w, height=BAR_H,
                stroke_color=color, stroke_width=1.8,
            ).move_to([cx, y, 0]),
            num_dashes=max(12, int(w * 6)),
        )
        bg = RoundedRectangle(
            corner_radius=0.08, width=w, height=BAR_H,
            stroke_width=0, fill_color=fc, fill_opacity=0.92,
        ).move_to([cx, y, 0])
        bg.set_z_index(BOX_Z)
        rect.set_z_index(BOX_Z + 1)
        t = mono(label, font_size, text_color, BOLD)
        if t.width > w - 0.14:
            t.scale((w - 0.14) / t.width)
        t.move_to([cx, y, 0]).set_z_index(LABEL_Z)
        return VGroup(bg, rect, t)

    rect.set_z_index(BOX_Z)
    t = mono(label, font_size, text_color, BOLD)
    if t.width > w - 0.12:
        t.scale((w - 0.12) / t.width)
    t.move_to([cx, y, 0]).set_z_index(LABEL_Z)
    return VGroup(rect, t)


def build_inspector_content(step_title, tag_text, tag_color, mid_label, mid_value, mid_color, caption):
    """Builds the dynamic interior of the bottom Inspector Card (swapped via FadeOut -> FadeIn)."""
    hdr = sans(step_title, 16.5, tag_color if tag_color != MUTED else TEXT, BOLD)
    hdr.move_to([-CARD_W / 2 + 0.36 + hdr.width / 2, CARD_Y + CARD_H / 2 - 0.42, 0])
    hdr.set_z_index(LABEL_Z + 1)

    p_txt = mono(tag_text, 11.5, BG if tag_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(
        corner_radius=0.12, width=p_txt.width + 0.32, height=0.34,
        stroke_width=0, fill_color=tag_color if tag_color != MUTED else SLATE, fill_opacity=1.0,
    )
    p_txt.move_to(p_bg)
    pill = VGroup(p_bg, p_txt)
    pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, CARD_Y + CARD_H / 2 - 0.42, 0])
    pill.set_z_index(LABEL_Z + 1)

    # Guard against header colliding with pill
    max_hdr_w = (pill.get_left()[0] - (-CARD_W / 2 + 0.36)) - 0.22
    if hdr.width > max_hdr_w:
        hdr.scale(max_hdr_w / hdr.width)
        hdr.move_to([-CARD_W / 2 + 0.36 + hdr.width / 2, CARD_Y + CARD_H / 2 - 0.42, 0])

    mid_y = CARD_Y + 0.04
    box_m = RoundedRectangle(
        corner_radius=0.12, width=7.58, height=1.02,
        stroke_color=mid_color, stroke_width=1.6,
        fill_color="#0e1b30", fill_opacity=1.0,
    ).move_to([0, mid_y, 0])
    box_m.set_z_index(BOX_Z + 2)

    lbl_t = sans(mid_label, 12, MUTED, BOLD).move_to([0, mid_y + 0.24, 0])
    val_t = mono(mid_value, 14.5, mid_color, BOLD)
    if val_t.width > 7.15:
        val_t.scale(7.15 / val_t.width)
    val_t.move_to([0, mid_y - 0.16, 0])
    lbl_t.set_z_index(LABEL_Z + 2)
    val_t.set_z_index(LABEL_Z + 2)

    cap = sans(caption, 13.5, TEXT)
    if cap.width > CARD_W - 0.64:
        cap.scale((CARD_W - 0.64) / cap.width)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.44, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, pill, box_m, lbl_t, val_t, cap)


def collision_burst(center, color=CORAL):
    pts = []
    n_spikes = 10
    for i in range(n_spikes * 2):
        ang = i * PI / n_spikes
        r = 0.52 if i % 2 == 0 else 0.24
        pts.append([center[0] + r * np.cos(ang), center[1] + r * np.sin(ang), 0.0])
    star = Polygon(*pts, stroke_color=AMBER, stroke_width=2.0, fill_color=color, fill_opacity=0.88)
    star.set_z_index(PACKET_Z + 4)
    return star


# ----------------------------------------------------------------------------
# Main Scene
# ----------------------------------------------------------------------------
class WirelessCSMACAScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_phase(self, text, color):
        """Strict sequential FadeOut -> FadeIn (never Transform on Text)."""
        new_p = phase_badge(text, color).move_to([0, 6.02, 0])
        self.play(FadeOut(self.phase, run_time=0.08))
        self.phase = new_p
        self.play(FadeIn(self.phase, run_time=0.10))

    def swap_mode(self, text, color):
        new_m = mode_pill(text, color).move_to([PANEL_W / 2 - 0.28, TL_Y + TL_H / 2 - 0.34, 0])
        new_m.shift([-new_m.width / 2, 0, 0])
        self.play(FadeOut(self.mode_badge, run_time=0.08))
        self.mode_badge = new_m
        self.play(FadeIn(self.mode_badge, run_time=0.10))

    def swap_inspector(self, step_title, tag_text, tag_color, mid_label, mid_value, mid_color, caption):
        new_c = build_inspector_content(step_title, tag_text, tag_color, mid_label, mid_value, mid_color, caption)
        self.play(FadeOut(self.insp_content, run_time=0.08))
        self.insp_content = new_c
        self.play(FadeIn(self.insp_content, run_time=0.10))

    def radio_pulse(self, origin, color, max_r=RANGE_R, run_time=0.85):
        """Expanding radio wave ring that fades cleanly as it reaches max_r."""
        ring = Circle(radius=0.22, stroke_color=color, stroke_width=3.2, fill_color=color, fill_opacity=0.14)
        ring.move_to(origin).set_z_index(WAVE_Z)
        self.add(ring)
        self.play(
            ring.animate.scale(max_r / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=run_time,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring)

    def build_static(self):
        # Header
        self.title = sans("IEEE 802.11 WIFI", 36, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("hidden terminal problem · CSMA/CA with RTS/CTS", 14.5, MUTED).move_to([0, 6.66, 0])
        self.phase = phase_badge("HIDDEN TERMINAL PROBLEM", MUTED).move_to([0, 6.02, 0])

        # Top Spatial Panel
        self.spatial_panel = RoundedRectangle(
            corner_radius=0.22, width=PANEL_W, height=SPATIAL_H,
            stroke_color=SLATE, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, SPATIAL_Y, 0]).set_z_index(PANEL_Z)

        # Dashed Radio Range Circles (A and C overlap at AP, do NOT reach each other)
        self.range_a = DashedVMobject(
            Circle(radius=RANGE_R, stroke_color=BLUE, stroke_width=1.7, stroke_opacity=0.55).move_to(POS_A),
            num_dashes=42,
        ).set_z_index(RANGE_Z)
        self.range_c = DashedVMobject(
            Circle(radius=RANGE_R, stroke_color=TEAL, stroke_width=1.7, stroke_opacity=0.55).move_to(POS_C),
            num_dashes=42,
        ).set_z_index(RANGE_Z)
        self.range_a_fill = Circle(radius=RANGE_R, stroke_width=0, fill_color=BLUE, fill_opacity=0.045).move_to(POS_A).set_z_index(RANGE_Z - 1)
        self.range_c_fill = Circle(radius=RANGE_R, stroke_width=0, fill_color=TEAL, fill_opacity=0.045).move_to(POS_C).set_z_index(RANGE_Z - 1)

        self.lbl_ra = mono("range of A", 11, BLUE, BOLD).move_to([-3.26, 5.14, 0]).set_z_index(LABEL_Z)
        self.lbl_rc = mono("range of C", 11, TEAL, BOLD).move_to([3.26, 5.14, 0]).set_z_index(LABEL_Z)

        # Nodes A, AP, C
        self.ico_a = laptop_icon(BLUE, "#0b5f8f", 0.76).move_to(POS_A)
        self.lbl_a = mono("A", 16, BLUE, BOLD).next_to(self.ico_a, DOWN, buff=0.14).set_z_index(LABEL_Z)
        self.sub_a = sans("Host A", 10.5, MUTED).next_to(self.lbl_a, DOWN, buff=0.04).set_z_index(LABEL_Z)

        self.ico_ap = ap_icon(AMBER, 0.82).move_to(POS_AP + [0, 0.04, 0])
        self.lbl_ap = mono("AP", 16, AMBER, BOLD).next_to(self.ico_ap, DOWN, buff=0.10).set_z_index(LABEL_Z)
        self.sub_ap = sans("Base Station (B)", 10.5, MUTED).next_to(self.lbl_ap, DOWN, buff=0.04).set_z_index(LABEL_Z)

        self.ico_c = laptop_icon(TEAL, "#0b4f52", 0.76).move_to(POS_C)
        self.lbl_c = mono("C", 16, TEAL, BOLD).next_to(self.ico_c, DOWN, buff=0.14).set_z_index(LABEL_Z)
        self.sub_c = sans("Host C", 10.5, MUTED).next_to(self.lbl_c, DOWN, buff=0.04).set_z_index(LABEL_Z)

        # Subtle bottom legend inside Spatial Panel
        leg_t = mono("A ↔ AP & C ↔ AP hear each other  ·  A ✕ C hidden", 11, MUTED)
        leg_bg = RoundedRectangle(
            corner_radius=0.10, width=leg_t.width + 0.30, height=0.30,
            stroke_color=SLATE, stroke_width=1.0,
            fill_color=BG, fill_opacity=0.92,
        )
        leg_t.move_to(leg_bg)
        self.spatial_legend = VGroup(leg_bg, leg_t).move_to([0, 1.62, 0]).set_z_index(LABEL_Z)

        # Middle MAC Timeline Panel
        self.tl_panel = RoundedRectangle(
            corner_radius=0.22, width=PANEL_W, height=TL_H,
            stroke_color=SLATE, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, TL_Y, 0]).set_z_index(PANEL_Z)

        self.tl_title = sans("CHANNEL TIMELINE", 12, MUTED, BOLD)
        self.tl_title.move_to([-PANEL_W / 2 + 0.32 + self.tl_title.width / 2, TL_Y + TL_H / 2 - 0.34, 0]).set_z_index(LABEL_Z)

        self.mode_badge = mode_pill("WITHOUT RTS/CTS", CORAL)
        self.mode_badge.move_to([PANEL_W / 2 - 0.28 - self.mode_badge.width / 2, TL_Y + TL_H / 2 - 0.34, 0])

        # Swimlane row badges & horizontal baselines
        self.tl_rows = VGroup()
        for lbl, y_pos, col in [("A", ROW_A_Y, BLUE), ("AP", ROW_AP_Y, AMBER), ("C", ROW_C_Y, TEAL)]:
            t = mono(lbl, 13, col, BOLD)
            b = RoundedRectangle(
                corner_radius=0.10, width=0.66, height=0.40,
                stroke_color=col, stroke_width=1.5,
                fill_color=BG, fill_opacity=0.96,
            ).move_to([-3.54, y_pos, 0])
            t.move_to(b)
            line = Line([TRACK_L, y_pos, 0], [TRACK_R, y_pos, 0], stroke_color=TRACK_LINE, stroke_width=2.0)
            b.set_z_index(BOX_Z)
            t.set_z_index(LABEL_Z)
            line.set_z_index(PANEL_Z + 2)
            self.tl_rows.add(b, t, line)

        # Time axis arrow at bottom of timeline panel
        axis_y = TL_Y - TL_H / 2 + 0.34
        self.time_arrow = Arrow(
            [TRACK_L, axis_y, 0], [TRACK_R - 0.72, axis_y, 0],
            buff=0, stroke_width=1.6, max_tip_length_to_length_ratio=0.025, color=MUTED,
        ).set_z_index(LABEL_Z)
        self.time_lbl = mono("time", 10.5, MUTED).move_to([TRACK_R - 0.30, axis_y, 0]).set_z_index(LABEL_Z)

        # Bottom Inspector Card (static outer box + swappable inner content)
        self.card_box = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.7,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(PANEL_Z)

        self.insp_content = self.idle_inspector()

        # Bottom flat progress bar (strictly Rectangle, never stretched RoundedRectangle)
        self.prog_track = Rectangle(
            width=9.0, height=0.10, stroke_width=0,
            fill_color="#111d33", fill_opacity=1.0,
        ).move_to([0, -7.95, 0]).set_z_index(PROG_Z)
        self.prog_fill = Rectangle(
            width=0.001, height=0.10, stroke_width=0,
            fill_color=AMBER, fill_opacity=1.0,
        ).move_to([-4.5, -7.95, 0]).set_z_index(PROG_Z + 1)

        def update_prog(mob):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0002, 1.0)
            w = 9.0 * frac
            mob.stretch_to_fit_width(w)
            mob.move_to([-4.5 + w / 2.0, -7.95, 0])

        self.prog_fill.add_updater(update_prog)

        self.add(
            self.title, self.subtitle, self.phase,
            self.spatial_panel, self.range_a_fill, self.range_c_fill, self.range_a, self.range_c,
            self.lbl_ra, self.lbl_rc,
            self.ico_a, self.lbl_a, self.sub_a,
            self.ico_ap, self.lbl_ap, self.sub_ap,
            self.ico_c, self.lbl_c, self.sub_c,
            self.spatial_legend,
            self.tl_panel, self.tl_title, self.mode_badge, self.tl_rows,
            self.time_arrow, self.time_lbl,
            self.card_box, self.insp_content,
            self.prog_track, self.prog_fill,
        )

    def idle_inspector(self):
        return build_inspector_content(
            "HIDDEN TERMINALS (PATH LOSS)",
            "802.11 MAC",
            MUTED,
            "why carrier sensing alone fails in WiFi",
            "A ↔ AP  and  C ↔ AP,  but  A ✕ C",
            AMBER,
            "A and C cannot hear each other — both sense an idle channel.",
        )

    def construct(self):
        self.build_static()

        # ====================================================================
        # PART 1 (0.0 - 8.5 s): HIDDEN TERMINAL COLLISION (WITHOUT RTS/CTS)
        # ====================================================================
        self.wait_until(1.70)

        # Step 1: Host A senses idle for DIFS, begins transmitting DATA(A)
        self.swap_inspector(
            "1. HOST A SENSES IDLE & SENDS",
            "DIFS + DATA",
            BLUE,
            "802.11 CSMA/CA sender (no collision detection)",
            "wait DIFS  →  transmit entire DATA(A)",
            BLUE,
            "A hears no signal, waits DIFS, and sends DATA(A) to AP.",
        )

        p1_difs_a = tl_block(TRACK_L, TRACK_L + 0.55, ROW_A_Y, "DIFS", MUTED, fill_color="#1a2942", text_color=TEXT, font_size=10)
        p1_data_a = tl_block(TRACK_L + 0.58, TRACK_L + 4.10, ROW_A_Y, "DATA (A)", BLUE, text_color=BG, font_size=12)
        pkt_a = packet_pill("DATA(A)", BLUE).move_to(POS_A + [0.35, 0.56, 0])

        self.play(FadeIn(p1_difs_a, run_time=0.22))
        ring_a = Circle(radius=0.22, stroke_color=BLUE, stroke_width=3.2, fill_color=BLUE, fill_opacity=0.14).move_to(POS_A).set_z_index(WAVE_Z)
        self.add(ring_a)
        self.play(
            FadeIn(p1_data_a, shift=RIGHT * 0.15, run_time=0.65),
            FadeIn(pkt_a, run_time=0.20),
            ring_a.animate.scale(RANGE_R / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=0.85,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring_a)
        self.play(pkt_a.animate.move_to(POS_AP + [-0.48, 0.56, 0]), run_time=0.45)

        self.wait_until(3.75)

        # Step 2: Host C (hidden from A!) also senses idle for DIFS & sends DATA(C)
        self.swap_inspector(
            "2. HIDDEN HOST C ALSO SENDS",
            "HIDDEN NODE",
            TEAL,
            "A's signal fades below threshold before reaching C",
            "C senses IDLE  →  wait DIFS  →  DATA(C)",
            TEAL,
            "Unaware of A, C starts transmitting DATA(C) to AP.",
        )

        p1_difs_c = tl_block(TRACK_L + 1.35, TRACK_L + 1.90, ROW_C_Y, "DIFS", MUTED, fill_color="#1a2942", text_color=TEXT, font_size=10)
        p1_data_c = tl_block(TRACK_L + 1.93, TRACK_L + 5.45, ROW_C_Y, "DATA (C)", TEAL, text_color=BG, font_size=12)
        pkt_c = packet_pill("DATA(C)", TEAL).move_to(POS_C + [-0.35, 0.56, 0])

        self.play(FadeIn(p1_difs_c, run_time=0.20))
        ring_c = Circle(radius=0.22, stroke_color=TEAL, stroke_width=3.2, fill_color=TEAL, fill_opacity=0.14).move_to(POS_C).set_z_index(WAVE_Z)
        self.add(ring_c)
        self.play(
            FadeIn(p1_data_c, shift=RIGHT * 0.15, run_time=0.60),
            FadeIn(pkt_c, run_time=0.20),
            ring_c.animate.scale(RANGE_R / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=0.80,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring_c)
        self.play(pkt_c.animate.move_to(POS_AP + [0.48, 0.56, 0]), run_time=0.35)

        self.wait_until(5.30)

        # Step 3: COLLISION AT AP!
        self.swap_phase("COLLISION AT AP", CORAL)
        self.swap_inspector(
            "COLLISION! BOTH FRAMES LOST",
            "NO ACK",
            CORAL,
            "interference at AP destroys both frames",
            "DATA(A) ✕ DATA(C)  →  AP returns NO ACK",
            CORAL,
            "A and C waste the full frame time — 802.11 cannot detect collisions.",
        )

        burst = collision_burst(POS_AP + [0, 0.56, 0], CORAL)
        col_chip = status_chip("COLLISION!", CORAL, "#2b1116").move_to([0, 4.78, 0])
        p1_col_ap = tl_block(TRACK_L + 1.93, TRACK_L + 4.10, ROW_AP_Y, "COLLISION", CORAL, fill_color="#3a141a", text_color=CORAL, font_size=12, dashed=True)
        p1_no_ack = status_chip("NO ACK", CORAL, "#2b1116").move_to([TRACK_L + 5.10, ROW_AP_Y, 0])

        self.play(
            FadeOut(pkt_a, run_time=0.12),
            FadeOut(pkt_c, run_time=0.12),
            FadeIn(burst, scale=0.6, run_time=0.22),
            FadeIn(col_chip, run_time=0.22),
            FadeIn(p1_col_ap, run_time=0.28),
            FadeIn(p1_no_ack, run_time=0.28),
        )
        self.play(burst.animate.scale(1.16), run_time=0.22)
        self.play(burst.animate.scale(1 / 1.16), run_time=0.22)

        self.wait_until(8.35)

        # ====================================================================
        # CLEAN TRANSITION TO PART 2 (8.35 - 9.35 s)
        # ====================================================================
        part1_objs = VGroup(p1_difs_a, p1_data_a, p1_difs_c, p1_data_c, p1_col_ap, p1_no_ack, burst, col_chip)
        self.play(
            FadeOut(part1_objs, run_time=0.28),
            FadeOut(self.phase, run_time=0.16),
            FadeOut(self.mode_badge, run_time=0.16),
            FadeOut(self.insp_content, run_time=0.16),
        )

        self.phase = phase_badge("RTS / CTS RESERVATION", AMBER).move_to([0, 6.02, 0])
        self.mode_badge = mode_pill("WITH RTS/CTS · CSMA/CA", MINT)
        self.mode_badge.move_to([PANEL_W / 2 - 0.28 - self.mode_badge.width / 2, TL_Y + TL_H / 2 - 0.34, 0])
        self.insp_content = build_inspector_content(
            "CSMA/CA · RESERVE THE CHANNEL",
            "RTS / CTS",
            AMBER,
            "idea: reserve channel with small reservation packets",
            "DIFS → RTS(A) → SIFS → CTS(A) → DATA → ACK",
            AMBER,
            "Short RTS/CTS handshake prevents long data-frame collisions.",
        )
        self.play(
            FadeIn(self.phase, run_time=0.18),
            FadeIn(self.mode_badge, run_time=0.18),
            FadeIn(self.insp_content, run_time=0.18),
        )

        self.wait_until(9.65)

        # ====================================================================
        # PART 2 (9.65 - 22.10 s): CSMA/CA WITH RTS / CTS & DEFER
        # ====================================================================

        # Step 1: DIFS + RTS(A)
        self.swap_inspector(
            "1. HOST A SENDS SHORT RTS(A)",
            "REQUEST TO SEND",
            BLUE,
            "small reservation packet sent to AP via CSMA",
            "RTS(A)  [ duration = DATA + SIFS + ACK ]",
            BLUE,
            "A waits DIFS and sends a short RTS carrying the reserved duration.",
        )

        p2_difs = tl_block(TRACK_L, TRACK_L + 0.44, ROW_A_Y, "DIFS", MUTED, fill_color="#1a2942", text_color=TEXT, font_size=9.5)
        p2_rts = tl_block(TRACK_L + 0.47, TRACK_L + 1.18, ROW_A_Y, "RTS", BLUE, text_color=BG, font_size=11)
        pkt_rts = packet_pill("RTS(A)", BLUE).move_to(POS_A + [0.25, 0.56, 0])

        self.play(FadeIn(p2_difs, run_time=0.18))
        ring_rts = Circle(radius=0.22, stroke_color=BLUE, stroke_width=3.0, fill_color=BLUE, fill_opacity=0.14).move_to(POS_A).set_z_index(WAVE_Z)
        self.add(ring_rts)
        self.play(
            FadeIn(p2_rts, run_time=0.28),
            FadeIn(pkt_rts, run_time=0.16),
            pkt_rts.animate.move_to(POS_AP + [-0.30, 0.56, 0]),
            ring_rts.animate.scale(RANGE_R / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=0.82,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring_rts)
        self.play(FadeOut(pkt_rts, run_time=0.14))

        self.wait_until(12.20)

        # Step 2: SIFS + CTS(A) Broadcast -> C hears CTS & defers for reserved duration
        self.swap_phase("CTS BROADCAST & DEFER", AMBER)
        self.swap_inspector(
            "2. AP BROADCASTS CTS(A)",
            "C: DEFER",
            AMBER,
            "CTS heard by BOTH A and hidden node C",
            "CTS(A)  →  A clears to send  ·  C defers",
            AMBER,
            "C reads the duration field and defers until ACK finishes.",
        )

        p2_sifs1 = tl_block(TRACK_L + 1.21, TRACK_L + 1.48, ROW_AP_Y, "SIFS", MUTED, fill_color="#1a2942", text_color=TEXT, font_size=8.5)
        p2_cts = tl_block(TRACK_L + 1.51, TRACK_L + 2.22, ROW_AP_Y, "CTS(A)", AMBER, text_color=BG, font_size=10.5)

        pkt_cts_l = packet_pill("CTS(A)", AMBER).move_to(POS_AP + [-0.15, 0.56, 0])
        pkt_cts_r = packet_pill("CTS(A)", AMBER).move_to(POS_AP + [0.15, 0.56, 0])

        self.play(FadeIn(p2_sifs1, run_time=0.16))
        ring_cts = Circle(radius=0.22, stroke_color=AMBER, stroke_width=3.6, fill_color=AMBER, fill_opacity=0.16).move_to(POS_AP).set_z_index(WAVE_Z)
        self.add(ring_cts)
        self.play(
            FadeIn(p2_cts, run_time=0.26),
            FadeIn(pkt_cts_l, run_time=0.14),
            FadeIn(pkt_cts_r, run_time=0.14),
            pkt_cts_l.animate.move_to(POS_A + [0.10, 0.56, 0]),
            pkt_cts_r.animate.move_to(POS_C + [-0.10, 0.56, 0]),
            ring_cts.animate.scale(RANGE_R / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=0.95,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring_cts)

        # C defers for reserved duration
        defer_chip = status_chip("DEFER", AMBER, "#28200d").move_to([POS_C[0], 4.66, 0])
        p2_defer = tl_block(TRACK_L + 2.25, TRACK_L + 6.42, ROW_C_Y, "DEFER  (reserved duration)", AMBER, fill_color="#261f0d", text_color=AMBER, font_size=11, dashed=True)
        self.play(
            FadeOut(pkt_cts_l, run_time=0.14),
            FadeOut(pkt_cts_r, run_time=0.14),
            FadeIn(defer_chip, run_time=0.24),
            FadeIn(p2_defer, shift=RIGHT * 0.20, run_time=0.45),
        )

        self.wait_until(15.35)

        # Step 3: SIFS + Collision-free DATA(A)
        self.swap_phase("COLLISION-FREE DATA & ACK", MINT)
        self.swap_inspector(
            "3. A SENDS DATA(A) CLEANLY",
            "RESERVED CHANNEL",
            BLUE,
            "hidden node C defers for reserved duration",
            "SIFS  →  DATA(A) arrives at AP with zero interference",
            GREEN,
            "A transmits its full data frame while C holds off.",
        )

        p2_sifs2 = tl_block(TRACK_L + 2.25, TRACK_L + 2.52, ROW_A_Y, "SIFS", MUTED, fill_color="#1a2942", text_color=TEXT, font_size=8.5)
        p2_data = tl_block(TRACK_L + 2.55, TRACK_L + 5.28, ROW_A_Y, "DATA (A)", BLUE, text_color=BG, font_size=12)
        p2_rx = tl_block(TRACK_L + 2.55, TRACK_L + 5.28, ROW_AP_Y, "RECEIVED OK", GREEN, fill_color="#0e2c22", text_color=GREEN, font_size=11.5)
        pkt_data = packet_pill("DATA(A)", BLUE).move_to(POS_A + [0.22, 0.56, 0])

        self.play(FadeIn(p2_sifs2, run_time=0.16))
        ring_d = Circle(radius=0.22, stroke_color=BLUE, stroke_width=3.2, fill_color=BLUE, fill_opacity=0.14).move_to(POS_A).set_z_index(WAVE_Z)
        self.add(ring_d)
        self.play(
            FadeIn(p2_data, shift=RIGHT * 0.15, run_time=0.65),
            FadeIn(p2_rx, shift=RIGHT * 0.15, run_time=0.65),
            FadeIn(pkt_data, run_time=0.16),
            pkt_data.animate.move_to(POS_AP + [-0.24, 0.56, 0]),
            ring_d.animate.scale(RANGE_R / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=1.05,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring_d)
        self.play(FadeOut(pkt_data, run_time=0.14))

        self.wait_until(19.00)

        # Step 4: SIFS + ACK(A) -> DELIVERED!
        self.swap_inspector(
            "4. AP RETURNS ACK(A)",
            "DELIVERED ✓",
            MINT,
            "802.11 receiver confirms frame after SIFS",
            "SIFS  →  ACK(A)  ·  reserved duration ends",
            MINT,
            "ACK confirms delivery; C may transmit after DIFS.",
        )

        p2_sifs3 = tl_block(TRACK_L + 5.31, TRACK_L + 5.58, ROW_AP_Y, "SIFS", MUTED, fill_color="#1a2942", text_color=TEXT, font_size=8.5)
        p2_ack = tl_block(TRACK_L + 5.61, TRACK_L + 6.42, ROW_AP_Y, "ACK", MINT, text_color=BG, font_size=11.5)
        pkt_ack = packet_pill("ACK(A)", MINT).move_to(POS_AP + [-0.15, 0.56, 0])
        ok_chip = status_chip("DELIVERED ✓", MINT, "#0c2b22").move_to([0, 4.78, 0])

        self.play(FadeIn(p2_sifs3, run_time=0.16))
        ring_ack = Circle(radius=0.22, stroke_color=MINT, stroke_width=3.4, fill_color=MINT, fill_opacity=0.16).move_to(POS_AP).set_z_index(WAVE_Z)
        self.add(ring_ack)
        self.play(
            FadeIn(p2_ack, run_time=0.28),
            FadeIn(pkt_ack, run_time=0.14),
            pkt_ack.animate.move_to(POS_A + [0.15, 0.56, 0]),
            ring_ack.animate.scale(RANGE_R / 0.22).set_stroke(opacity=0.0).set_fill(opacity=0.0),
            run_time=0.88,
            rate_func=rate_functions.ease_out_cubic,
        )
        self.remove(ring_ack)
        self.play(
            FadeOut(pkt_ack, run_time=0.14),
            FadeIn(ok_chip, run_time=0.24),
        )

        self.wait_until(22.10)

        # ====================================================================
        # SEAMLESS LOOP RESET (22.10 - 24.00 s): Sequential FadeOut -> FadeIn
        # ====================================================================
        part2_objs = VGroup(
            p2_difs, p2_rts, p2_sifs1, p2_cts, p2_defer,
            p2_sifs2, p2_data, p2_rx, p2_sifs3, p2_ack,
            defer_chip, ok_chip,
        )
        self.play(
            FadeOut(part2_objs, run_time=0.35),
            FadeOut(self.phase, run_time=0.30),
            FadeOut(self.mode_badge, run_time=0.30),
            FadeOut(self.insp_content, run_time=0.30),
        )

        self.phase = phase_badge("HIDDEN TERMINAL PROBLEM", MUTED).move_to([0, 6.02, 0])
        self.mode_badge = mode_pill("WITHOUT RTS/CTS", CORAL)
        self.mode_badge.move_to([PANEL_W / 2 - 0.28 - self.mode_badge.width / 2, TL_Y + TL_H / 2 - 0.34, 0])
        self.insp_content = self.idle_inspector()

        self.play(
            FadeIn(self.phase, run_time=0.35),
            FadeIn(self.mode_badge, run_time=0.35),
            FadeIn(self.insp_content, run_time=0.35),
        )

        self.wait_until(TOTAL_DURATION)
