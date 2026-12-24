"""
Subnetting (/26) - Manim Community animation for Hamad Yahya's CCEN 356
Computer Networks course (Chapter 4, Lecture 14, Section 4.3.2, slides 8-12 & 19).

Visually consistent with /workspace/encap-manim/encap_scene.py and
/workspace/arp-manim/arp_scene.py (9:16 vertical, 1080x1920, 30 fps,
dark #070f1d palette, Inter + JetBrains Mono, no LaTeX).

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 subnet_scene.py SubnettingScene
"""

from manim import *
import numpy as np

# ----------------------------------------------------------------------------
# Output configuration (exact series match)
# ----------------------------------------------------------------------------
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_color = "#070f1d"

# ----------------------------------------------------------------------------
# Palette (exact series palette)
# ----------------------------------------------------------------------------
BG = "#070f1d"
AMBER = "#fcbe06"
BLUE = "#36a8f0"
TEAL = "#2da99f"
CORAL = "#f45f44"
GREEN = "#2ecc71"
MINT = "#34d399"
MUTED = "#a4acbf"
SLATE = "#253650"
TEXT = "#f1f5f9"
PANEL_FILL = "#0b1526"

SANS = "Inter"
MONO = "JetBrains Mono"

# Z-indices
BG_Z = 2
LINE_Z = 8
BOX_Z = 12
LABEL_Z = 18
HL_Z = 30

# Layout constants
CARD_Y = -5.60
CARD_W = 8.30
CARD_H = 3.05
TOTAL_DURATION = 24.0

BIT_WEIGHTS = ["128", "64", "32", "16", "8", "4", "2", "1"]
BIT_XS = [-0.96 + i * 0.64 for i in range(8)]
BIT_Y = 4.02
DIVIDER_X_24 = -1.33
DIVIDER_X_26 = 0.00


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def phase_badge(text, color):
    lab = sans(text, 15, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.19, width=lab.width + 0.50, height=0.38,
        stroke_color=color, stroke_width=1.8,
        fill_color=PANEL_FILL, fill_opacity=0.95,
    )
    lab.move_to(bg)
    bg.set_z_index(LABEL_Z)
    lab.set_z_index(LABEL_Z + 1)
    return VGroup(bg, lab)


def build_ip_header(octet_str, prefix_str, octet_color=AMBER, prefix_color=AMBER):
    p1 = mono("192.168.10.", 27, TEXT, BOLD)
    p2 = mono(octet_str, 27, octet_color, BOLD)
    p3_txt = mono(prefix_str, 21, BG, BOLD)
    p3_bg = RoundedRectangle(
        corner_radius=0.12, width=p3_txt.width + 0.30, height=0.44,
        stroke_width=0, fill_color=prefix_color, fill_opacity=1.0,
    )
    p3_txt.move_to(p3_bg)
    p3 = VGroup(p3_bg, p3_txt)
    row = VGroup(p1, p2, p3).arrange(RIGHT, buff=0.06, aligned_edge=DOWN)
    p3.shift(UP * 0.02)
    row.move_to([0, 5.18, 0])
    row.set_z_index(LABEL_Z + 2)
    return row


def build_mask_pill(text, color=MUTED):
    t = mono(text, 13.5, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.16, width=t.width + 0.44, height=0.38,
        stroke_color=color if color != MUTED else SLATE, stroke_width=1.5,
        fill_color=PANEL_FILL, fill_opacity=1.0,
    )
    t.move_to(bg)
    bg.set_z_index(BOX_Z)
    t.set_z_index(LABEL_Z)
    return VGroup(bg, t).move_to([0, 2.74, 0])


def build_under_labels(mode="24"):
    if mode == "24":
        l1 = sans("24-bit subnet part", 12.5, BLUE, BOLD).move_to([-2.66, 3.30, 0])
        l2 = sans("8-bit host part  (2⁸ = 256)", 12.5, TEAL, BOLD).move_to([1.28, 3.30, 0])
    else:
        l1 = sans("26-bit subnet part (24 + 2)", 12.5, AMBER, BOLD).move_to([-1.96, 3.30, 0])
        l2 = sans("6-bit host part  (2⁶ = 64)", 12.5, TEAL, BOLD).move_to([1.92, 3.30, 0])
    l1.set_z_index(LABEL_Z)
    l2.set_z_index(LABEL_Z)
    return VGroup(l1, l2)


def build_subnet_card(bits_id, suffix, rng, color, x_pos, y_pos=1.48):
    w, h = 1.88, 1.12
    box = RoundedRectangle(
        corner_radius=0.12, width=w, height=h,
        stroke_color=color, stroke_width=2.0,
        fill_color=PANEL_FILL, fill_opacity=1.0,
    ).move_to([x_pos, y_pos, 0])
    b_lbl = mono(bits_id, 13.5, color, BOLD).move_to([x_pos, y_pos + h / 2 + 0.20, 0])
    t1 = mono(suffix, 16, color, BOLD).move_to([x_pos, y_pos + 0.27, 0])
    t2 = mono(rng, 11.5, TEXT).move_to([x_pos, y_pos - 0.04, 0])
    t3 = sans("62 hosts", 11.5, MUTED, BOLD).move_to([x_pos, y_pos - 0.34, 0])
    for m in (box, b_lbl, t1, t2, t3):
        m.set_z_index(BOX_Z if m is box else LABEL_Z)
    grp = VGroup(box, b_lbl, t1, t2, t3)
    grp.box = box
    grp.accent = color
    return grp


def build_inspector_content(step_title, title_color, badge_text, badge_color, mid_lines, caption):
    """Interior contents of the bottom inspector card (static box stays untouched)."""
    card_top = CARD_Y + CARD_H / 2
    card_left = -CARD_W / 2
    card_right = CARD_W / 2

    hdr = sans(step_title, 16, title_color, BOLD)
    hdr.move_to([card_left + 0.32, card_top - 0.38, 0], aligned_edge=LEFT)
    hdr.set_z_index(LABEL_Z + 1)

    b_lab = mono(badge_text, 13, BG if badge_color != MUTED else TEXT, BOLD)
    b_bg = RoundedRectangle(
        corner_radius=0.14, width=max(1.30, b_lab.width + 0.36), height=0.34,
        stroke_width=0, fill_color=badge_color if badge_color != MUTED else SLATE, fill_opacity=1.0,
    )
    b_bg.move_to([card_right - 0.32, card_top - 0.38, 0], aligned_edge=RIGHT)
    b_lab.move_to(b_bg)
    b_bg.set_z_index(LABEL_Z)
    b_lab.set_z_index(LABEL_Z + 1)
    badge = VGroup(b_bg, b_lab)

    mid_group = VGroup()
    for text, sz, col, is_mono, wt in mid_lines:
        m = mono(text, sz, col, wt) if is_mono else sans(text, sz, col, wt)
        if m.width > CARD_W - 0.64:
            m.scale((CARD_W - 0.64) / m.width)
        m.set_z_index(LABEL_Z + 1)
        mid_group.add(m)
    mid_group.arrange(DOWN, buff=0.14)
    mid_group.move_to([0, CARD_Y - 0.04, 0])

    cap = sans(caption, 14, MUTED)
    if cap.width > CARD_W - 0.60:
        cap.scale((CARD_W - 0.60) / cap.width)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, badge, mid_group, cap)


class SubnettingScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_many(self, pairs, fade_out_t=0.08, fade_in_t=0.10):
        """
        Crisp sequential FadeOut(all old) -> FadeIn(all new) across multiple
        named attributes simultaneously. Never uses Transform on Text/badges!
        """
        olds = []
        news = []
        for attr, new_mob in pairs:
            old_mob = getattr(self, attr)
            if old_mob is not None:
                olds.append(old_mob)
            setattr(self, attr, new_mob)
            if new_mob is not None:
                news.append(new_mob)
        if olds:
            self.play(*[FadeOut(m, run_time=fade_out_t) for m in olds])
            self.remove(*olds)
        if news:
            self.play(*[FadeIn(m, run_time=fade_in_t) for m in news])

    def set_bits(self, bit_str, mode="24", run_time=0.12):
        """Crisply swap the 8 bit digits and box styling with sequential FadeOut/FadeIn."""
        old_digits = VGroup(*self.bit_digits)
        new_digits = []
        box_anims = []
        for i, ch in enumerate(bit_str):
            if mode == "24":
                stroke_c = TEAL
                fill_c = "#0a2026" if ch == "0" else "#0f3740"
                txt_c = TEXT if ch == "1" else MUTED
            else:
                if i < 2:
                    stroke_c = AMBER
                    fill_c = "#2c2208" if ch == "1" else "#1a170e"
                    txt_c = AMBER if ch == "1" else "#e2c26b"
                else:
                    stroke_c = TEAL
                    fill_c = "#0f3740" if ch == "1" else "#0a2026"
                    txt_c = MINT if ch == "1" else MUTED
            d = mono(ch, 21, txt_c, BOLD).move_to(self.bit_boxes[i])
            d.set_z_index(LABEL_Z + 2)
            new_digits.append(d)
            box_anims.append(
                self.bit_boxes[i].animate.set_stroke(stroke_c, width=2.0).set_fill(fill_c, opacity=1.0)
            )
        self.play(FadeOut(old_digits, run_time=0.07), *box_anims, run_time=run_time)
        self.remove(old_digits)
        self.bit_digits = new_digits
        self.play(FadeIn(VGroup(*self.bit_digits), run_time=0.08))

    def build_static_frame(self):
        # Top Header
        self.title = sans("SUBNETTING (/26)", 38, AMBER, BOLD).move_to([0, 7.20, 0])
        self.subtitle = sans("CIDR a.b.c.d/x · subnet part & host part", 16, MUTED).move_to([0, 6.62, 0])
        self.phase = phase_badge("CIDR · 32-BIT STRUCTURE", MUTED).move_to([0, 6.00, 0])

        # Live IP Header
        self.ip_hdr = build_ip_header("0", "/24", BLUE, BLUE)

        # 32-Bit Strip: 24-bit fixed network block + 8 individual last-octet bits
        self.net24_box = RoundedRectangle(
            corner_radius=0.10, width=2.48, height=0.74,
            stroke_color=BLUE, stroke_width=2.0,
            fill_color="#0b233a", fill_opacity=1.0,
        ).move_to([-2.66, BIT_Y, 0])
        self.net24_t1 = sans("24 bits", 17, BLUE, BOLD).move_to([-2.66, BIT_Y + 0.12, 0])
        self.net24_t2 = mono("192.168.10", 11, MUTED).move_to([-2.66, BIT_Y - 0.17, 0])
        for m in (self.net24_box, self.net24_t1, self.net24_t2):
            m.set_z_index(BOX_Z if m is self.net24_box else LABEL_Z)

        self.bit_boxes = []
        self.bit_digits = []
        self.bit_weights = []
        for i, x in enumerate(BIT_XS):
            bx = RoundedRectangle(
                corner_radius=0.08, width=0.56, height=0.74,
                stroke_color=TEAL, stroke_width=1.8,
                fill_color="#0a2026", fill_opacity=1.0,
            ).move_to([x, BIT_Y, 0])
            bx.set_z_index(BOX_Z)
            dg = mono("0", 21, MUTED, BOLD).move_to(bx)
            dg.set_z_index(LABEL_Z + 2)
            wt = mono(BIT_WEIGHTS[i], 11, MUTED).move_to([x, BIT_Y + 0.54, 0])
            wt.set_z_index(LABEL_Z)
            self.bit_boxes.append(bx)
            self.bit_digits.append(dg)
            self.bit_weights.append(wt)

        # Sliding CIDR divider line
        self.divider = Line(
            [DIVIDER_X_24, BIT_Y - 0.48, 0],
            [DIVIDER_X_24, BIT_Y + 0.56, 0],
            stroke_color=AMBER, stroke_width=4.0,
        )
        self.divider.set_z_index(HL_Z)

        # Under-labels and Mask Pill
        self.under_lbls = build_under_labels("24")
        self.mask_pill = build_mask_pill("subnet mask: 255.255.255.0", BLUE)

        # Initial /24 single wide subnet bar
        self.bar24_box = RoundedRectangle(
            corner_radius=0.14, width=7.90, height=1.08,
            stroke_color=BLUE, stroke_width=2.0,
            fill_color="#0b233a", fill_opacity=0.95,
        ).move_to([0, 1.48, 0])
        self.bar24_t1 = mono("192.168.10.0/24", 19, BLUE, BOLD).move_to([0, 1.68, 0])
        self.bar24_t2 = sans("256 total addresses (.0 – .255)  ·  254 usable hosts", 13, TEXT).move_to([0, 1.24, 0])
        self.bar24 = VGroup(self.bar24_box, self.bar24_t1, self.bar24_t2)
        self.bar24.set_z_index(BOX_Z)

        # Bottom Inspector Card (static frame)
        self.card_bg = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0])
        self.card_bg.set_z_index(BOX_Z)

        self.inspector = build_inspector_content(
            "CIDR ADDRESS FORMAT", BLUE, "a.b.c.d/x", BLUE,
            [
                ("32 bits  =  subnet part (x)  +  host part (32 − x)", 15, TEXT, True, BOLD),
                ("Start with 192.168.10.0/24  →  8 host bits  =  256 addresses", 13.5, MUTED, False, NORMAL),
            ],
            "Lecture 14 · Section 4.3.2 · IP addressing: CIDR",
        )

        # Flat crisp progress bar (Rectangle, exact series style)
        prog_y = -7.60
        self.prog_track = Rectangle(
            width=CARD_W, height=0.08, stroke_width=0,
            fill_color=SLATE, fill_opacity=0.75,
        ).move_to([0, prog_y, 0])
        self.prog_track.set_z_index(BOX_Z)

        self.prog_fill = always_redraw(
            lambda: Rectangle(
                width=max(0.02, CARD_W * min(1.0, self.renderer.time / TOTAL_DURATION)),
                height=0.08, stroke_width=0,
                fill_color=AMBER, fill_opacity=1.0,
            ).move_to([-CARD_W / 2, prog_y, 0], aligned_edge=LEFT).set_z_index(BOX_Z + 1)
        )

        self.add(
            self.title, self.subtitle, self.phase,
            self.ip_hdr,
            self.net24_box, self.net24_t1, self.net24_t2,
            *self.bit_boxes, *self.bit_digits, *self.bit_weights,
            self.divider, self.under_lbls, self.mask_pill,
            self.bar24,
            self.card_bg, self.inspector,
            self.prog_track, self.prog_fill,
        )

    def construct(self):
        self.build_static_frame()

        # ------------------------------------------------------------------
        # 0.00 - 0.80 s: Clean intro hold
        # ------------------------------------------------------------------
        self.wait_until(0.80)

        # ------------------------------------------------------------------
        # 0.80 - 3.00 s: Phase 1 — CIDR /24 Structure
        # ------------------------------------------------------------------
        self.play(
            self.net24_box.animate.set_stroke(BLUE, width=2.8),
            self.bar24_box.animate.set_stroke(BLUE, width=2.8),
            run_time=0.35,
        )
        self.wait_until(3.00)

        # ------------------------------------------------------------------
        # 3.00 - 5.50 s: Phase 2 — Borrow 2 Host Bits (/24 -> /26)
        # ------------------------------------------------------------------
        self.play(
            self.divider.animate.move_to([DIVIDER_X_26, BIT_Y + 0.04, 0]),
            self.bit_boxes[0].animate.set_stroke(AMBER, width=2.4).set_fill("#241d0b", opacity=1.0),
            self.bit_boxes[1].animate.set_stroke(AMBER, width=2.4).set_fill("#241d0b", opacity=1.0),
            self.bit_weights[0].animate.set_color(AMBER),
            self.bit_weights[1].animate.set_color(AMBER),
            run_time=0.50,
        )
        self.swap_many([
            ("phase", phase_badge("BORROW 2 HOST BITS → /26", AMBER).move_to([0, 6.00, 0])),
            ("ip_hdr", build_ip_header("0", "/26", AMBER, AMBER)),
            ("under_lbls", build_under_labels("26")),
            ("mask_pill", build_mask_pill("subnet mask: 255.255.255.192  (128 + 64)", AMBER)),
            ("inspector", build_inspector_content(
                "BORROW 2 BITS FOR SUBNETS", AMBER, "/26", AMBER,
                [
                    ("32 − 26  =  6 host bits   →   2⁶ = 64 addresses / subnet", 15, TEXT, True, BOLD),
                    ("2 borrowed bits   →   2² = 4 subnets   (mask .192 = 128 + 64)", 13.5, AMBER, False, NORMAL),
                ],
                "Each borrowed host bit doubles subnets and halves addresses per subnet",
            )),
        ])
        self.wait_until(5.50)

        # ------------------------------------------------------------------
        # 5.50 - 9.00 s: Phase 3 — Split /24 into 4 /26 Subnets
        # ------------------------------------------------------------------
        card_specs = [
            ("00", ".0/26",   ".0 – .63",    AMBER, -3.015, "00000000", "0"),
            ("01", ".64/26",  ".64 – .127",  TEAL,  -1.005, "01000000", "64"),
            ("10", ".128/26", ".128 – .191", BLUE,   1.005, "10000000", "128"),
            ("11", ".192/26", ".192 – .255", MINT,   3.015, "11000000", "192"),
        ]
        self.subnet_cards = [
            build_subnet_card(bid, suf, rng, col, xp)
            for (bid, suf, rng, col, xp, _, _) in card_specs
        ]
        self.play(FadeOut(self.bar24, run_time=0.12))
        self.remove(self.bar24)
        self.play(FadeIn(VGroup(*self.subnet_cards), run_time=0.20))

        self.swap_many([
            ("phase", phase_badge("4 SUBNETS OF 64 ADDRESSES", BLUE).move_to([0, 6.00, 0])),
            ("inspector", build_inspector_content(
                "FOUR /26 SUBNETS FROM ONE /24", BLUE, "4 × 64", BLUE,
                [
                    ("00 → .0/26    01 → .64/26    10 → .128/26    11 → .192/26", 14.5, TEXT, True, BOLD),
                    ("2 borrowed bits name the 4 subnet starting boundaries", 13.5, MUTED, False, NORMAL),
                ],
                "Subnets start at multiples of 64: .0, .64, .128, and .192",
            )),
        ])

        # Cycle through 00 -> 01 -> 10 -> 11 highlighting each subnet card
        step_times = [6.30, 7.10, 7.90, 8.70]
        for idx, (bid, suf, rng, col, xp, bstr, dec) in enumerate(card_specs):
            hl_anims = []
            for j, c in enumerate(self.subnet_cards):
                if j == idx:
                    hl_anims.append(c.box.animate.set_fill(col, opacity=0.20).set_stroke(col, width=3.0))
                else:
                    hl_anims.append(c.box.animate.set_fill(PANEL_FILL, opacity=1.0).set_stroke(c.accent, width=1.6))
            self.play(*hl_anims, run_time=0.14)
            self.set_bits(bstr, mode="26", run_time=0.12)
            self.swap_many([("ip_hdr", build_ip_header(dec, "/26", col, AMBER))], 0.06, 0.08)
            self.wait_until(step_times[idx])

        self.wait_until(9.00)

        # ------------------------------------------------------------------
        # 9.00 - 11.50 s: Phase 4 — Zoom into 01 (192.168.10.64/26)
        # ------------------------------------------------------------------
        self.set_bits("01000000", mode="26", run_time=0.12)

        # Highlight card 1 (01 .64/26) and cleanly reset + dim the other 3 cards
        dim_anims = []
        for j, c in enumerate(self.subnet_cards):
            if j == 1:
                dim_anims.append(c.box.animate.set_fill(TEAL, opacity=0.24).set_stroke(TEAL, width=3.2, opacity=1.0))
                dim_anims.append(c[1:].animate.set_opacity(1.0))
            else:
                dim_anims.append(c.box.animate.set_fill(PANEL_FILL, opacity=0.35).set_stroke(c.accent, width=1.4, opacity=0.35))
                dim_anims.append(c[1:].animate.set_opacity(0.35))
        self.play(*dim_anims, run_time=0.24)

        # Zoom connectors + opaque-backed header pill + 64-slot address bar
        c1_x = -1.005
        c1_bot = 1.48 - 1.12 / 2
        bar_y = -0.58
        bar_w = 7.90
        bar_h = 0.78
        bar_top = bar_y + bar_h / 2

        self.zoom_l = Line([c1_x - 0.85, c1_bot, 0], [-bar_w / 2, bar_top, 0], stroke_color=TEAL, stroke_width=1.8, stroke_opacity=0.65).set_z_index(LINE_Z)
        self.zoom_r = Line([c1_x + 0.85, c1_bot, 0], [bar_w / 2, bar_top, 0], stroke_color=TEAL, stroke_width=1.8, stroke_opacity=0.65).set_z_index(LINE_Z)

        zh_txt = mono("192.168.10.64/26  ·  64 addresses (.64 – .127)", 12.5, TEAL, BOLD)
        zh_bg = RoundedRectangle(
            corner_radius=0.12, width=zh_txt.width + 0.34, height=0.34,
            stroke_color=TEAL, stroke_width=1.2,
            fill_color=BG, fill_opacity=1.0,
        )
        zh_txt.move_to(zh_bg)
        zh_bg.set_z_index(BOX_Z + 1)
        zh_txt.set_z_index(LABEL_Z)
        self.zoom_hdr = VGroup(zh_bg, zh_txt).move_to([0, 0.42, 0])

        self.slot_frame = RoundedRectangle(
            corner_radius=0.10, width=bar_w, height=bar_h,
            stroke_color=TEAL, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=1.0,
        ).move_to([0, bar_y, 0]).set_z_index(BOX_Z)

        self.slots = VGroup()
        slot_step = 7.68 / 64.0
        slot_w = slot_step * 0.78
        for k in range(64):
            sx = -3.84 + (k + 0.5) * slot_step
            r = Rectangle(
                width=slot_w, height=0.56, stroke_width=0,
                fill_color=TEAL, fill_opacity=0.35,
            ).move_to([sx, bar_y, 0])
            r.set_z_index(BOX_Z + 2)
            self.slots.add(r)

        self.bar_lbl_l = mono(".64", 12, MUTED, BOLD).move_to([-3.78, bar_y - 0.58, 0]).set_z_index(LABEL_Z)
        self.bar_lbl_r = mono(".127", 12, MUTED, BOLD).move_to([3.78, bar_y - 0.58, 0]).set_z_index(LABEL_Z)
        self.bar_lbl_mid = mono("64 total slots  (host bits 000000 → 111111)", 12, MUTED).move_to([0, bar_y - 0.58, 0]).set_z_index(LABEL_Z)

        self.play(
            FadeIn(VGroup(self.zoom_l, self.zoom_r, self.zoom_hdr, self.slot_frame, self.slots, self.bar_lbl_l, self.bar_lbl_r, self.bar_lbl_mid)),
            run_time=0.36,
        )
        self.swap_many([
            ("phase", phase_badge("ZOOM IN · 192.168.10.64/26", TEAL).move_to([0, 6.00, 0])),
            ("ip_hdr", build_ip_header("64", "/26", TEAL, AMBER)),
            ("inspector", build_inspector_content(
                "ZOOM INTO 192.168.10.64/26", TEAL, "2⁶ = 64", TEAL,
                [
                    ("Address range: 192.168.10.64  to  192.168.10.127", 15.5, TEXT, True, BOLD),
                    ("6 host bits give 64 combinations — why only 62 usable?", 13.5, MUTED, False, NORMAL),
                ],
                "Every /26 subnet has 64 total addresses — but 2 are reserved",
            )),
        ])
        self.wait_until(11.50)

        # ------------------------------------------------------------------
        # 11.50 - 13.00 s: Phase 5a — Reserve First Address (.64 Network ID)
        # ------------------------------------------------------------------
        self.set_bits("01000000", mode="26", run_time=0.10)

        self.x_mark_l = mono("✕", 16, CORAL, BOLD).move_to([self.slots[0].get_x(), bar_y + 0.54, 0]).set_z_index(HL_Z)

        net_box = RoundedRectangle(
            corner_radius=0.12, width=3.80, height=0.88,
            stroke_color=CORAL, stroke_width=2.0,
            fill_color="#241117", fill_opacity=1.0,
        ).move_to([-2.05, -1.98, 0]).set_z_index(BOX_Z)
        net_t1 = sans("✕  Network Address (.64)", 13.5, CORAL, BOLD).move_to([-2.05, -1.78, 0]).set_z_index(LABEL_Z)
        net_t2 = mono("host bits: 000000 · reserved", 11, MUTED).move_to([-2.05, -2.14, 0]).set_z_index(LABEL_Z)
        self.net_callout = VGroup(net_box, net_t1, net_t2)

        self.play(
            self.slots[0].animate.set_fill(CORAL, opacity=1.0),
            self.bar_lbl_l.animate.set_color(CORAL),
            FadeIn(VGroup(self.x_mark_l, self.net_callout)),
            run_time=0.30,
        )
        self.swap_many([
            ("phase", phase_badge("WHY 62 HOSTS, NOT 64?", CORAL).move_to([0, 6.00, 0])),
            ("ip_hdr", build_ip_header("64", "/26", CORAL, AMBER)),
            ("inspector", build_inspector_content(
                "RESERVED #1 · SUBNET / NETWORK ID", CORAL, "−1 (.64)", CORAL,
                [
                    ("01 000000  =  192.168.10.64  (all host bits = 0)", 15.5, CORAL, True, BOLD),
                    ("First address names the subnet itself — cannot assign to a host", 13.5, MUTED, False, NORMAL),
                ],
                "Lecture 14 s12: 'the first address names the subnet'",
            )),
        ])
        self.wait_until(13.00)

        # ------------------------------------------------------------------
        # 13.00 - 14.50 s: Phase 5b — Reserve Last Address (.127 Broadcast)
        # ------------------------------------------------------------------
        self.set_bits("01111111", mode="26", run_time=0.12)

        self.x_mark_r = mono("✕", 16, CORAL, BOLD).move_to([self.slots[63].get_x(), bar_y + 0.54, 0]).set_z_index(HL_Z)

        bcast_box = RoundedRectangle(
            corner_radius=0.12, width=3.80, height=0.88,
            stroke_color=CORAL, stroke_width=2.0,
            fill_color="#241117", fill_opacity=1.0,
        ).move_to([2.05, -1.98, 0]).set_z_index(BOX_Z)
        bcast_t1 = sans("✕  Broadcast Address (.127)", 13.5, CORAL, BOLD).move_to([2.05, -1.78, 0]).set_z_index(LABEL_Z)
        bcast_t2 = mono("host bits: 111111 · reserved", 11, MUTED).move_to([2.05, -2.14, 0]).set_z_index(LABEL_Z)
        self.bcast_callout = VGroup(bcast_box, bcast_t1, bcast_t2)

        self.play(
            self.slots[63].animate.set_fill(CORAL, opacity=1.0),
            self.bar_lbl_r.animate.set_color(CORAL),
            FadeIn(VGroup(self.x_mark_r, self.bcast_callout)),
            run_time=0.30,
        )
        self.swap_many([
            ("ip_hdr", build_ip_header("127", "/26", CORAL, AMBER)),
            ("inspector", build_inspector_content(
                "RESERVED #2 · BROADCAST ADDRESS", CORAL, "−1 (.127)", CORAL,
                [
                    ("01 111111  =  192.168.10.127  (all host bits = 1)", 15.5, CORAL, True, BOLD),
                    ("Last address reaches every host on the subnet — also reserved", 13.5, MUTED, False, NORMAL),
                ],
                "Lecture 14 s12: 'the last is for broadcast'",
            )),
        ])
        self.wait_until(14.50)

        # ------------------------------------------------------------------
        # 14.50 - 17.50 s: Phase 6 — 62 Usable Hosts (.65 – .126)
        # ------------------------------------------------------------------
        self.set_bits("01000001", mode="26", run_time=0.12)

        middle_slots = VGroup(*[self.slots[k] for k in range(1, 63)])
        self.play(
            LaggedStart(
                *[s.animate.set_fill(MINT, opacity=0.92) for s in middle_slots],
                lag_ratio=0.012,
                run_time=0.55,
            )
        )

        f_box = RoundedRectangle(
            corner_radius=0.14, width=7.90, height=0.76,
            stroke_color=MINT, stroke_width=2.2,
            fill_color="#0b2822", fill_opacity=1.0,
        ).move_to([0, -3.06, 0]).set_z_index(BOX_Z)
        f_txt = mono("2⁶ = 64 total  −  2 reserved  =  62 usable hosts", 15.5, MINT, BOLD).move_to(f_box).set_z_index(LABEL_Z)
        self.formula_pill = VGroup(f_box, f_txt)
        self.play(FadeIn(self.formula_pill, run_time=0.20))

        self.swap_many([
            ("phase", phase_badge("USABLE HOSTS · .65 TO .126", MINT).move_to([0, 6.00, 0])),
            ("ip_hdr", build_ip_header("65", "/26", MINT, AMBER)),
            ("bar_lbl_mid", mono(".65  —  .126   (62 usable host addresses)", 12.5, MINT, BOLD).move_to([0, bar_y - 0.58, 0]).set_z_index(LABEL_Z)),
            ("inspector", build_inspector_content(
                "62 USABLE HOSTS PER /26 SUBNET", MINT, "64 − 2 = 62", MINT,
                [
                    ("Usable range: .65 – .126  (same rule for .0/26 → .1 – .62)", 14.5, MINT, True, BOLD),
                    ("General formula for /x:  2^(32 − x) − 2  usable host addresses", 13.5, TEXT, False, NORMAL),
                ],
                "Every /26 subnet holds exactly 62 host devices",
            )),
        ])
        self.wait_until(17.50)

        # ------------------------------------------------------------------
        # 17.50 - 21.50 s: Phase 7 — Slide 12 Practice Check (.77 vs .130)
        # ------------------------------------------------------------------
        self.play(FadeOut(self.formula_pill, run_time=0.10))
        self.remove(self.formula_pill)

        # Host 1: 192.168.10.77 (01 001101 -> slot 13 in .64/26)
        self.set_bits("01001101", mode="26", run_time=0.12)

        slot_77_x = self.slots[13].get_x()
        self.pin_77 = VGroup(
            Dot([slot_77_x, bar_y + 0.48, 0], radius=0.07, color=AMBER).set_z_index(HL_Z),
            mono(".77", 11.5, AMBER, BOLD).move_to([slot_77_x, bar_y + 0.68, 0]).set_z_index(HL_Z),
        )
        p1_box = RoundedRectangle(
            corner_radius=0.12, width=3.80, height=0.86,
            stroke_color=MINT, stroke_width=2.0,
            fill_color="#0b2822", fill_opacity=1.0,
        ).move_to([-2.05, -3.06, 0]).set_z_index(BOX_Z)
        p1_t1 = mono("✓ 192.168.10.77", 14, MINT, BOLD).move_to([-2.05, -2.86, 0]).set_z_index(LABEL_Z)
        p1_t2 = mono("01 001101 → in .64/26", 11.5, TEXT).move_to([-2.05, -3.22, 0]).set_z_index(LABEL_Z)
        self.prac_1 = VGroup(p1_box, p1_t1, p1_t2)

        self.play(
            self.slots[13].animate.set_fill(AMBER, opacity=1.0),
            FadeIn(VGroup(self.pin_77, self.prac_1)),
            run_time=0.26,
        )
        self.swap_many([
            ("phase", phase_badge("PRACTICE · .77 vs .130", GREEN).move_to([0, 6.00, 0])),
            ("ip_hdr", build_ip_header("77", "/26", MINT, AMBER)),
            ("inspector", build_inspector_content(
                "PRACTICE · WHICH SUBNET IS .77 IN?", MINT, "IN .64/26", MINT,
                [
                    ("77 = 64 + 8 + 4 + 1 = 01 001101  →  prefix 01 (.64/26)", 14.5, MINT, True, BOLD),
                    ("Inside .65 – .126, so 192.168.10.77 is a valid host in .64/26", 13.5, MUTED, False, NORMAL),
                ],
                "Lecture 14 s12: 192.168.10.77/26 belongs to 192.168.10.64/26",
            )),
        ])
        self.wait_until(19.40)

        # Host 2: 192.168.10.130 (10 000010 -> in .128/26, different subnet!)
        self.set_bits("10000010", mode="26", run_time=0.12)

        p2_box = RoundedRectangle(
            corner_radius=0.12, width=3.80, height=0.86,
            stroke_color=BLUE, stroke_width=2.0,
            fill_color="#0b233a", fill_opacity=1.0,
        ).move_to([2.05, -3.06, 0]).set_z_index(BOX_Z)
        p2_t1 = mono("↗ 192.168.10.130", 14, BLUE, BOLD).move_to([2.05, -2.86, 0]).set_z_index(LABEL_Z)
        p2_t2 = mono("10 000010 → .128/26 (router)", 11, TEXT).move_to([2.05, -3.22, 0]).set_z_index(LABEL_Z)
        self.prac_2 = VGroup(p2_box, p2_t1, p2_t2)

        self.play(
            self.subnet_cards[2][1:].animate.set_opacity(1.0),
            self.subnet_cards[2].box.animate.set_fill(BLUE, opacity=0.26).set_stroke(BLUE, width=3.2, opacity=1.0),
            FadeIn(self.prac_2),
            run_time=0.26,
        )
        self.swap_many([
            ("ip_hdr", build_ip_header("130", "/26", BLUE, AMBER)),
            ("inspector", build_inspector_content(
                "IS .130 IN THE SAME SUBNET?", BLUE, "VIA ROUTER", BLUE,
                [
                    ("130 = 128 + 2 = 10 000010  →  prefix 10 (.128/26)", 14.5, BLUE, True, BOLD),
                    ("Different subnet from .77 → packets must cross a router", 13.5, MUTED, False, NORMAL),
                ],
                "Lecture 14 s12: .77 (.64/26) and .130 (.128/26) need a router",
            )),
        ])
        self.wait_until(21.80)

        # ------------------------------------------------------------------
        # 21.80 - 24.00 s: Clean Seamless Loop Reset (sequential FadeOut/FadeIn)
        # ------------------------------------------------------------------
        lower_all = VGroup(
            self.zoom_l, self.zoom_r, self.zoom_hdr,
            self.slot_frame, self.slots,
            self.bar_lbl_l, self.bar_lbl_r, self.bar_lbl_mid,
            self.x_mark_l, self.x_mark_r,
            self.net_callout, self.bcast_callout,
            self.pin_77, self.prac_1, self.prac_2,
            *self.subnet_cards,
        )
        self.play(FadeOut(lower_all, run_time=0.30))
        self.remove(lower_all)

        self.set_bits("00000000", mode="24", run_time=0.12)
        self.play(
            self.divider.animate.move_to([DIVIDER_X_24, BIT_Y + 0.04, 0]),
            self.bit_weights[0].animate.set_color(MUTED),
            self.bit_weights[1].animate.set_color(MUTED),
            self.net24_box.animate.set_stroke(BLUE, width=2.0),
            run_time=0.28,
        )

        self.bar24_box = RoundedRectangle(
            corner_radius=0.14, width=7.90, height=1.08,
            stroke_color=BLUE, stroke_width=2.0,
            fill_color="#0b233a", fill_opacity=0.95,
        ).move_to([0, 1.48, 0])
        self.bar24_t1 = mono("192.168.10.0/24", 19, BLUE, BOLD).move_to([0, 1.68, 0])
        self.bar24_t2 = sans("256 total addresses (.0 – .255)  ·  254 usable hosts", 13, TEXT).move_to([0, 1.24, 0])
        self.bar24 = VGroup(self.bar24_box, self.bar24_t1, self.bar24_t2).set_z_index(BOX_Z)
        self.play(FadeIn(self.bar24, run_time=0.16))

        self.swap_many([
            ("ip_hdr", build_ip_header("0", "/24", BLUE, BLUE)),
            ("under_lbls", build_under_labels("24")),
            ("mask_pill", build_mask_pill("subnet mask: 255.255.255.0", BLUE)),
            ("phase", phase_badge("CIDR · 32-BIT STRUCTURE", MUTED).move_to([0, 6.00, 0])),
            ("inspector", build_inspector_content(
                "CIDR ADDRESS FORMAT", BLUE, "a.b.c.d/x", BLUE,
                [
                    ("32 bits  =  subnet part (x)  +  host part (32 − x)", 15, TEXT, True, BOLD),
                    ("Start with 192.168.10.0/24  →  8 host bits  =  256 addresses", 13.5, MUTED, False, NORMAL),
                ],
                "Lecture 14 · Section 4.3.2 · IP addressing: CIDR",
            )),
        ])

        self.wait_until(TOTAL_DURATION)
