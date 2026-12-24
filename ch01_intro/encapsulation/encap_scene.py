"""
Encapsulation (5-layer Internet protocol stack) - Manim Community animation
for Hamad Yahya's CCEN 356 Computer Networks course (Chapter 1, Lecture 3,
Section 1.5, slides 29-36).

Visually consistent with /workspace/arp-manim/arp_scene.py (9:16 vertical,
1080x1920, 30 fps, dark #070f1d palette, Inter + JetBrains Mono).

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 encap_scene.py EncapsulationScene
"""

from manim import *
import numpy as np

# ----------------------------------------------------------------------------
# Output configuration (exact match with arp_scene.py)
# ----------------------------------------------------------------------------
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_color = "#070f1d"

# ----------------------------------------------------------------------------
# Palette (exact ARP series palette)
# ----------------------------------------------------------------------------
BG = "#070f1d"
AMBER = "#fcbe06"        # title, link layer (Hl / frame)
BLUE = "#36a8f0"         # devices, transport layer (Ht / segment)
TEAL = "#2da99f"         # router, network layer (Hn / datagram)
CORAL = "#f45f44"        # physical layer (bits / wire)
GREEN = "#2ecc71"        # switch
MINT = "#34d399"         # decapsulation / delivered
MUTED = "#a4acbf"        # secondary labels
SLATE = "#253650"        # subtle panel borders
TEXT = "#f1f5f9"         # primary text & message M
PANEL_FILL = "#0b1526"   # inspector card fill
LINK = "#2b3c55"         # idle wire color

# Layer colors (top -> bottom: application, transport, network, link, physical)
LAYER_NAMES = ["application", "transport", "network", "link", "physical"]
LAYER_PROTO = ["HTTP · SMTP · DNS", "TCP · UDP", "IP", "Ethernet · WiFi", "bits on the wire"]
LAYER_COLORS = [TEXT, BLUE, TEAL, AMBER, CORAL]
LAYER_FILL_DIM = ["#101827", "#0b1b2e", "#0a2026", "#1e1b10", "#211319"]
LAYER_FILL_LIT = ["#1d2b44", "#0e3254", "#0d3840", "#3a2e0b", "#3d1b1d"]

# Z-indices (strict layering so packets never clip behind lines or boxes)
WIRE_Z = 1
WIRE_HL_Z = 5
BOX_Z = 10
LABEL_Z = 15
PACKET_Z = 50
BADGE_Z = 65

SANS = "Inter"
MONO = "JetBrains Mono"

# ----------------------------------------------------------------------------
# Layout coordinates (9.0 x 16.0 Manim units)
# ----------------------------------------------------------------------------
SRC_X = -2.85
DST_X = 2.85
BOX_W = 2.86
BOX_H = 0.82
LAYER_YS = [4.18, 3.16, 2.14, 1.12, 0.10]  # app, transport, network, link, physical

SW_X = -1.35
RT_X = 1.35
MINI_W = 2.15
MINI_H = 0.50
MINI_PHY_Y = -2.82
MINI_LNK_Y = -2.22
MINI_NET_Y = -1.62
WIRE_Y = -3.48

CARD_Y = -5.60
CARD_W = 8.30
CARD_H = 3.05

TOTAL_DURATION = 24.0


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


# ----------------------------------------------------------------------------
# Icon & Component Builders
# ----------------------------------------------------------------------------
def laptop_icon(scale=0.78):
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


def monitor_icon(scale=0.78):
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


def device_pill(text, color, fill="#0b2420"):
    lab = sans(text, 12.5, color, BOLD)
    if lab.width > MINI_W - 0.24:
        lab.scale((MINI_W - 0.24) / lab.width)
    bg = RoundedRectangle(
        corner_radius=0.14, width=MINI_W, height=0.34,
        stroke_color=color, stroke_width=1.6,
        fill_color=fill, fill_opacity=1.0,
    )
    lab.move_to(bg)
    bg.set_z_index(LABEL_Z)
    lab.set_z_index(LABEL_Z + 1)
    return VGroup(bg, lab)


def link_polyline(points, color=LINK, width=3.0, z=WIRE_Z):
    line = VMobject(stroke_color=color, stroke_width=width)
    line.set_points_as_corners([np.array(p, dtype=float) for p in points])
    line.joint_type = LineJointType.ROUND
    line.set_z_index(z)
    return line


def chip(label, fill_color, text_color=BG, w=0.52, h=0.34, font_size=14, corner=0.07):
    box = RoundedRectangle(
        corner_radius=corner, width=w, height=h,
        stroke_width=0, fill_color=fill_color, fill_opacity=1.0,
    )
    txt = mono(label, font_size, text_color, BOLD).move_to(box)
    box.set_z_index(PACKET_Z)
    txt.set_z_index(PACKET_Z + 1)
    grp = VGroup(box, txt)
    grp.set_z_index(PACKET_Z)
    return grp


def build_stack_packet(parts, pdu_name=None, pdu_color=MUTED, scale=1.0):
    """Build compact packet chips for inside a layer box: e.g. ['Hl', 'Hn', 'Ht', 'M']."""
    color_map = {
        "M": (TEXT, BG, 0.56),
        "Ht": (BLUE, BG, 0.50),
        "Hn": (TEAL, BG, 0.50),
        "Hl": (AMBER, BG, 0.50),
        "Hl'": (AMBER, BG, 0.54),
    }
    chips = VGroup()
    for p in parts:
        fc, tc, w = color_map[p]
        chips.add(chip(p, fc, tc, w=w, h=0.34, font_size=14))
    chips.arrange(RIGHT, buff=0.05)
    grp = VGroup(chips)
    if pdu_name:
        lab = sans(pdu_name, 11, pdu_color, BOLD)
        lab.next_to(chips, DOWN, buff=0.05)
        lab.set_z_index(PACKET_Z + 1)
        grp.add(lab)
    grp.scale(scale)
    grp.set_z_index(PACKET_Z)
    return grp


def bits_pill(text="011010011101", w=2.10, h=0.36, font_size=12):
    box = RoundedRectangle(
        corner_radius=0.10, width=w, height=h,
        stroke_color=CORAL, stroke_width=1.8,
        fill_color="#2a1216", fill_opacity=1.0,
    )
    txt = mono(text, font_size, CORAL, BOLD).move_to(box)
    box.set_z_index(PACKET_Z)
    txt.set_z_index(PACKET_Z + 1)
    grp = VGroup(box, txt)
    grp.set_z_index(PACKET_Z)
    return grp


def build_inspector_content(step_title, title_color, pdu_badge_text, pdu_color, parts, caption, bits_mode=False):
    """Build the interior contents of the bottom Live Packet Inspector card."""
    card_top = CARD_Y + CARD_H / 2
    card_left = -CARD_W / 2
    card_right = CARD_W / 2

    hdr = sans(step_title, 16, title_color, BOLD)
    hdr.move_to([card_left + 0.32, card_top - 0.38, 0], aligned_edge=LEFT)
    hdr.set_z_index(LABEL_Z + 1)

    p_lab = sans(pdu_badge_text, 13, BG if pdu_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(
        corner_radius=0.14, width=max(1.30, p_lab.width + 0.36), height=0.32,
        stroke_width=0, fill_color=pdu_color if pdu_color != MUTED else SLATE, fill_opacity=1.0,
    )
    p_bg.move_to([card_right - 0.32, card_top - 0.38, 0], aligned_edge=RIGHT)
    p_lab.move_to(p_bg)
    p_bg.set_z_index(LABEL_Z)
    p_lab.set_z_index(LABEL_Z + 1)
    pdu_pill = VGroup(p_bg, p_lab)

    # Middle zoomed-in packet diagram
    mid_y = CARD_Y - 0.05
    if bits_mode:
        b_box = RoundedRectangle(
            corner_radius=0.14, width=6.60, height=0.72,
            stroke_color=CORAL, stroke_width=2.2,
            fill_color="#2a1216", fill_opacity=1.0,
        ).move_to([0, mid_y + 0.08, 0])
        b_txt = mono("01101001 11010010 00110101 10101100", 16, CORAL, BOLD).move_to(b_box)
        b_sub = sans("physical layer · bits on the wire", 12, MUTED).next_to(b_box, DOWN, buff=0.10)
        b_box.set_z_index(PACKET_Z)
        b_txt.set_z_index(PACKET_Z + 1)
        b_sub.set_z_index(LABEL_Z + 1)
        mid_group = VGroup(b_box, b_txt, b_sub)
    elif not parts:
        idle_txt = sans("Waiting for application message M ...", 16, "#6b7790").move_to([0, mid_y, 0])
        idle_txt.set_z_index(LABEL_Z + 1)
        mid_group = VGroup(idle_txt)
    else:
        meta = {
            "M":   (TEXT, BG, 1.80, "message"),
            "Ht":  (BLUE, BG, 1.25, "transport"),
            "Hn":  (TEAL, BG, 1.25, "network"),
            "Hl":  (AMBER, BG, 1.25, "link"),
            "Hl'": (AMBER, BG, 1.30, "new link"),
        }
        cols = VGroup()
        for p in parts:
            fc, tc, w, sub = meta[p]
            blk = RoundedRectangle(
                corner_radius=0.10, width=w, height=0.66,
                stroke_width=0, fill_color=fc, fill_opacity=1.0,
            )
            lbl = mono(p, 20, tc, BOLD).move_to(blk)
            sub_t = sans(sub, 11, fc if fc != TEXT else MUTED).next_to(blk, DOWN, buff=0.09)
            blk.set_z_index(PACKET_Z)
            lbl.set_z_index(PACKET_Z + 1)
            sub_t.set_z_index(LABEL_Z + 1)
            cols.add(VGroup(blk, lbl, sub_t))
        cols.arrange(RIGHT, buff=0.10, aligned_edge=UP)
        cols.move_to([0, mid_y, 0])
        mid_group = cols

    cap = sans(caption, 14, TEXT)
    if cap.width > CARD_W - 0.60:
        cap.scale((CARD_W - 0.60) / cap.width)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, pdu_pill, mid_group, cap)


def action_tag(text, color):
    """Floating '+ Ht' / '- Hl' badge positioned cleanly above a layer box."""
    t = mono(text, 13, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.10, width=t.width + 0.28, height=0.28,
        stroke_color=color, stroke_width=1.4,
        fill_color=BG, fill_opacity=0.95,
    )
    t.move_to(bg)
    bg.set_z_index(BADGE_Z)
    t.set_z_index(BADGE_Z + 1)
    return VGroup(bg, t)


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class EncapsulationScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def build_static(self):
        # Header
        self.title = sans("ENCAPSULATION", 38, AMBER, BOLD).move_to([0, 7.20, 0])
        self.subtitle = sans("5-layer Internet protocol stack", 16, MUTED).move_to([0, 6.62, 0])
        self.phase = phase_badge("END-TO-END FLOW", MUTED).move_to([0, 6.00, 0])

        # Source & Destination device headers
        src_ico = laptop_icon(0.72)
        src_lbl = sans("source", 17, BLUE, BOLD)
        self.src_hdr = VGroup(src_ico, src_lbl).arrange(RIGHT, buff=0.18).move_to([SRC_X, 5.30, 0])

        dst_ico = monitor_icon(0.72)
        dst_lbl = sans("destination", 17, BLUE, BOLD)
        self.dst_hdr = VGroup(dst_lbl, dst_ico).arrange(RIGHT, buff=0.18).move_to([DST_X, 5.30, 0])

        # 5-layer boxes (left = source, right = destination) + center labels
        self.src_boxes = []
        self.dst_boxes = []
        self.center_labels = VGroup()

        for i, (name, proto, col, y) in enumerate(zip(LAYER_NAMES, LAYER_PROTO, LAYER_COLORS, LAYER_YS)):
            sb = RoundedRectangle(
                corner_radius=0.13, width=BOX_W, height=BOX_H,
                stroke_color=col, stroke_width=1.5, stroke_opacity=0.35,
                fill_color=LAYER_FILL_DIM[i], fill_opacity=0.95,
            ).move_to([SRC_X, y, 0])
            sb.set_z_index(BOX_Z)
            self.src_boxes.append(sb)

            db = RoundedRectangle(
                corner_radius=0.13, width=BOX_W, height=BOX_H,
                stroke_color=col, stroke_width=1.5, stroke_opacity=0.35,
                fill_color=LAYER_FILL_DIM[i], fill_opacity=0.95,
            ).move_to([DST_X, y, 0])
            db.set_z_index(BOX_Z)
            self.dst_boxes.append(db)

            lbl_main = sans(name, 16, col, BOLD)
            lbl_sub = sans(proto, 10, MUTED)
            lbl_grp = VGroup(lbl_main, lbl_sub).arrange(DOWN, buff=0.05).move_to([0, y, 0])
            lbl_grp.set_z_index(LABEL_Z)
            self.center_labels.add(lbl_grp)

        # Intermediate network devices: Switch (L2: link + physical) & Router (L3: network + link + physical)
        self.sw_badge = device_pill("switch · link + phy", GREEN, "#09241b").move_to([SW_X, -1.66, 0])
        self.sw_lnk_box = RoundedRectangle(
            corner_radius=0.10, width=MINI_W, height=MINI_H,
            stroke_color=AMBER, stroke_width=1.5, stroke_opacity=0.4,
            fill_color=LAYER_FILL_DIM[3], fill_opacity=0.95,
        ).move_to([SW_X, MINI_LNK_Y, 0]).set_z_index(BOX_Z)
        self.sw_lnk_lbl = sans("link", 13, AMBER, BOLD).move_to(self.sw_lnk_box).set_z_index(LABEL_Z)

        self.sw_phy_box = RoundedRectangle(
            corner_radius=0.10, width=MINI_W, height=MINI_H,
            stroke_color=CORAL, stroke_width=1.5, stroke_opacity=0.4,
            fill_color=LAYER_FILL_DIM[4], fill_opacity=0.95,
        ).move_to([SW_X, MINI_PHY_Y, 0]).set_z_index(BOX_Z)
        self.sw_phy_lbl = sans("physical", 13, CORAL, BOLD).move_to(self.sw_phy_box).set_z_index(LABEL_Z)

        self.rt_badge = device_pill("router · net + link + phy", TEAL, "#092226").move_to([RT_X, -1.06, 0])
        self.rt_net_box = RoundedRectangle(
            corner_radius=0.10, width=MINI_W, height=MINI_H,
            stroke_color=TEAL, stroke_width=1.5, stroke_opacity=0.4,
            fill_color=LAYER_FILL_DIM[2], fill_opacity=0.95,
        ).move_to([RT_X, MINI_NET_Y, 0]).set_z_index(BOX_Z)
        self.rt_net_lbl = sans("network", 13, TEAL, BOLD).move_to(self.rt_net_box).set_z_index(LABEL_Z)

        self.rt_lnk_box = RoundedRectangle(
            corner_radius=0.10, width=MINI_W, height=MINI_H,
            stroke_color=AMBER, stroke_width=1.5, stroke_opacity=0.4,
            fill_color=LAYER_FILL_DIM[3], fill_opacity=0.95,
        ).move_to([RT_X, MINI_LNK_Y, 0]).set_z_index(BOX_Z)
        self.rt_lnk_lbl = sans("link", 13, AMBER, BOLD).move_to(self.rt_lnk_box).set_z_index(LABEL_Z)

        self.rt_phy_box = RoundedRectangle(
            corner_radius=0.10, width=MINI_W, height=MINI_H,
            stroke_color=CORAL, stroke_width=1.5, stroke_opacity=0.4,
            fill_color=LAYER_FILL_DIM[4], fill_opacity=0.95,
        ).move_to([RT_X, MINI_PHY_Y, 0]).set_z_index(BOX_Z)
        self.rt_phy_lbl = sans("physical", 13, CORAL, BOLD).move_to(self.rt_phy_box).set_z_index(LABEL_Z)

        # Physical wire segments (source -> switch -> router -> destination)
        src_phy_bot = LAYER_YS[4] - BOX_H / 2
        dst_phy_bot = LAYER_YS[4] - BOX_H / 2
        mini_phy_bot = MINI_PHY_Y - MINI_H / 2

        self.wire_pts_1 = [
            [SRC_X, src_phy_bot, 0],
            [SRC_X, WIRE_Y, 0],
            [SW_X, WIRE_Y, 0],
            [SW_X, mini_phy_bot, 0],
        ]
        self.wire_pts_2 = [
            [SW_X, mini_phy_bot, 0],
            [SW_X, WIRE_Y, 0],
            [RT_X, WIRE_Y, 0],
            [RT_X, mini_phy_bot, 0],
        ]
        self.wire_pts_3 = [
            [RT_X, mini_phy_bot, 0],
            [RT_X, WIRE_Y, 0],
            [DST_X, WIRE_Y, 0],
            [DST_X, dst_phy_bot, 0],
        ]

        self.wire_1 = link_polyline(self.wire_pts_1, LINK, 3.0, WIRE_Z)
        self.wire_2 = link_polyline(self.wire_pts_2, LINK, 3.0, WIRE_Z)
        self.wire_3 = link_polyline(self.wire_pts_3, LINK, 3.0, WIRE_Z)

        # Bottom Live Packet Inspector card
        self.card = RoundedRectangle(
            corner_radius=0.18, width=CARD_W, height=CARD_H,
            stroke_color="#31425c", stroke_width=2.2,
            fill_color=PANEL_FILL, fill_opacity=1.0,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)
        self.card_rule = Line(
            [-CARD_W / 2 + 0.24, CARD_Y + CARD_H / 2 - 0.72, 0],
            [CARD_W / 2 - 0.24, CARD_Y + CARD_H / 2 - 0.72, 0],
            stroke_color="#1f2d44", stroke_width=2.0,
        ).set_z_index(LABEL_Z)
        self.inspector = build_inspector_content(
            "Packet inspector", MUTED, "ready", MUTED, [],
            "Data wraps down the stack at source, unwraps at destination",
        )

        # Subtle bottom progress bar
        self.prog_bg = Rectangle(
            width=CARD_W, height=0.055,
            stroke_width=0, fill_color="#162236", fill_opacity=1.0,
        ).move_to([0, -7.48, 0]).set_z_index(BOX_Z)
        self.prog_fill = Rectangle(
            width=0.055, height=0.055,
            stroke_width=0, fill_color=AMBER, fill_opacity=0.88,
        ).move_to([-CARD_W / 2 + 0.0275, -7.48, 0]).set_z_index(BOX_Z + 1)

        def update_prog(m):
            frac = min(1.0, max(0.008, self.renderer.time / TOTAL_DURATION))
            w = CARD_W * frac
            m.stretch_to_fit_width(w)
            m.move_to([-CARD_W / 2 + w / 2, -7.48, 0])

        self.prog_fill.add_updater(update_prog)

        self.add(
            self.title, self.subtitle, self.phase,
            self.src_hdr, self.dst_hdr,
            *self.src_boxes, *self.dst_boxes, self.center_labels,
            self.wire_1, self.wire_2, self.wire_3,
            self.sw_badge, self.sw_lnk_box, self.sw_lnk_lbl, self.sw_phy_box, self.sw_phy_lbl,
            self.rt_badge, self.rt_net_box, self.rt_net_lbl, self.rt_lnk_box, self.rt_lnk_lbl,
            self.rt_phy_box, self.rt_phy_lbl,
            self.card, self.card_rule, self.inspector,
            self.prog_bg, self.prog_fill,
        )

    def set_box_lit(self, box, layer_idx, lit=True):
        col = LAYER_COLORS[layer_idx]
        if lit:
            return box.animate.set_stroke(col, width=3.0, opacity=1.0).set_fill(LAYER_FILL_LIT[layer_idx], opacity=1.0)
        return box.animate.set_stroke(col, width=1.5, opacity=0.35).set_fill(LAYER_FILL_DIM[layer_idx], opacity=0.95)

    def swap_phase(self, text, color, run_time=0.25):
        new_p = phase_badge(text, color).move_to([0, 6.00, 0])
        anim = Transform(self.phase, new_p, run_time=run_time)
        return anim

    def swap_inspector(self, step_title, title_color, pdu_text, pdu_color, parts, caption, bits_mode=False):
        new_ins = build_inspector_content(step_title, title_color, pdu_text, pdu_color, parts, caption, bits_mode)
        return ReplacementTransform(self.inspector, new_ins), new_ins

    def construct(self):
        self.build_static()

        # ====================================================================
        # 0.0 - 0.8 s: Clean opening idle frame
        # ====================================================================
        self.wait_until(0.8)

        # ====================================================================
        # 0.8 - 2.5 s: SOURCE APPLICATION -> message M
        # ====================================================================
        pkt = build_stack_packet(["M"], "message", TEXT).move_to(self.src_boxes[0])
        tag = action_tag("create M", TEXT).move_to([SRC_X, LAYER_YS[0] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "1 · Application layer", TEXT, "message", TEXT, ["M"],
            "Application creates message M (e.g. HTTP, SMTP, DNS)",
        )
        self.play(
            self.swap_phase("ENCAPSULATION ↓", AMBER, run_time=0.3),
            self.set_box_lit(self.src_boxes[0], 0, True),
            FadeIn(pkt, scale=0.85),
            FadeIn(tag, shift=DOWN * 0.10),
            ins_anim,
            run_time=0.55,
        )
        self.inspector = new_ins
        self.wait_until(2.25)
        self.play(FadeOut(tag, run_time=0.20))

        # ====================================================================
        # 2.5 - 4.5 s: SOURCE TRANSPORT -> segment [Ht | M]
        # ====================================================================
        self.wait_until(2.5)
        pkt_seg = build_stack_packet(["Ht", "M"], "segment", BLUE).move_to(self.src_boxes[1])
        tag_t = action_tag("+ Ht header", BLUE).move_to([SRC_X, LAYER_YS[1] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "2 · Transport layer", BLUE, "segment", BLUE, ["Ht", "M"],
            "Transport wraps message M with Ht → segment",
        )
        self.play(
            self.set_box_lit(self.src_boxes[0], 0, False),
            self.set_box_lit(self.src_boxes[1], 1, True),
            ReplacementTransform(pkt, pkt_seg),
            FadeIn(tag_t, shift=DOWN * 0.10),
            ins_anim,
            run_time=0.60,
        )
        pkt = pkt_seg
        self.inspector = new_ins
        self.wait_until(4.25)
        self.play(FadeOut(tag_t, run_time=0.20))

        # ====================================================================
        # 4.5 - 6.5 s: SOURCE NETWORK -> datagram [Hn | Ht | M]
        # ====================================================================
        self.wait_until(4.5)
        pkt_dg = build_stack_packet(["Hn", "Ht", "M"], "datagram", TEAL).move_to(self.src_boxes[2])
        tag_n = action_tag("+ Hn header", TEAL).move_to([SRC_X, LAYER_YS[2] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "3 · Network layer", TEAL, "datagram", TEAL, ["Hn", "Ht", "M"],
            "Network wraps segment [Ht | M] with Hn → datagram",
        )
        self.play(
            self.set_box_lit(self.src_boxes[1], 1, False),
            self.set_box_lit(self.src_boxes[2], 2, True),
            ReplacementTransform(pkt, pkt_dg),
            FadeIn(tag_n, shift=DOWN * 0.10),
            ins_anim,
            run_time=0.60,
        )
        pkt = pkt_dg
        self.inspector = new_ins
        self.wait_until(6.25)
        self.play(FadeOut(tag_n, run_time=0.20))

        # ====================================================================
        # 6.5 - 8.5 s: SOURCE LINK -> frame [Hl | Hn | Ht | M]
        # ====================================================================
        self.wait_until(6.5)
        pkt_fr = build_stack_packet(["Hl", "Hn", "Ht", "M"], "frame", AMBER).move_to(self.src_boxes[3])
        tag_l = action_tag("+ Hl header", AMBER).move_to([SRC_X, LAYER_YS[3] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "4 · Link layer", AMBER, "frame", AMBER, ["Hl", "Hn", "Ht", "M"],
            "Link wraps datagram [Hn | Ht | M] with Hl → frame",
        )
        self.play(
            self.set_box_lit(self.src_boxes[2], 2, False),
            self.set_box_lit(self.src_boxes[3], 3, True),
            ReplacementTransform(pkt, pkt_fr),
            FadeIn(tag_l, shift=DOWN * 0.10),
            ins_anim,
            run_time=0.60,
        )
        pkt = pkt_fr
        self.inspector = new_ins
        self.wait_until(8.25)
        self.play(FadeOut(tag_l, run_time=0.20))

        # ====================================================================
        # 8.5 - 10.0 s: SOURCE PHYSICAL -> bits on the wire -> SWITCH
        # ====================================================================
        self.wait_until(8.5)
        pkt_bits = bits_pill("011010011101").move_to(self.src_boxes[4])
        ins_anim, new_ins = self.swap_inspector(
            "5 · Physical layer", CORAL, "bits", CORAL, [],
            "Frame is transmitted as bits on the wire toward the switch",
            bits_mode=True,
        )
        self.play(
            self.set_box_lit(self.src_boxes[3], 3, False),
            self.set_box_lit(self.src_boxes[4], 4, True),
            ReplacementTransform(pkt, pkt_bits),
            ins_anim,
            run_time=0.50,
        )
        pkt = pkt_bits
        self.inspector = new_ins

        # Travel along wire 1: source -> switch
        wire_hl_1 = link_polyline(self.wire_pts_1, CORAL, 4.0, WIRE_HL_Z)
        travel_dot = bits_pill("01101", w=0.88, h=0.28, font_size=11).move_to(self.wire_pts_1[0])
        self.play(
            self.set_box_lit(self.src_boxes[4], 4, False),
            FadeOut(pkt, run_time=0.20),
            Create(wire_hl_1, run_time=0.75),
            MoveAlongPath(travel_dot, wire_hl_1, run_time=0.75),
        )

        # ====================================================================
        # 10.0 - 12.0 s: SWITCH (physical -> link -> physical) -> ROUTER
        # ====================================================================
        self.wait_until(10.0)
        sw_pkt = build_stack_packet(["Hl", "Hn", "Ht", "M"], scale=0.78).move_to(self.sw_lnk_box)
        ins_anim, new_ins = self.swap_inspector(
            "Switch · Link layer only", GREEN, "frame", AMBER, ["Hl", "Hn", "Ht", "M"],
            "Switch inspects Hl and forwards frame (Hn, Ht, M untouched)",
        )
        self.play(
            self.swap_phase("SWITCH · LINK LAYER →", GREEN, run_time=0.25),
            FadeOut(travel_dot, run_time=0.15),
            FadeOut(wire_hl_1, run_time=0.25),
            self.set_box_lit(self.sw_phy_box, 4, True),
            self.set_box_lit(self.sw_lnk_box, 3, True),
            FadeOut(self.sw_lnk_lbl, run_time=0.15),
            FadeIn(sw_pkt, scale=0.85),
            ins_anim,
            run_time=0.45,
        )
        self.inspector = new_ins
        self.wait_until(11.15)

        # Switch -> Router along wire 2
        wire_hl_2 = link_polyline(self.wire_pts_2, CORAL, 4.0, WIRE_HL_Z)
        travel_dot2 = bits_pill("01101", w=0.88, h=0.28, font_size=11).move_to(self.wire_pts_2[0])
        self.play(
            self.set_box_lit(self.sw_lnk_box, 3, False),
            self.set_box_lit(self.sw_phy_box, 4, False),
            FadeOut(sw_pkt, run_time=0.20),
            FadeIn(self.sw_lnk_lbl, run_time=0.20),
            Create(wire_hl_2, run_time=0.70),
            MoveAlongPath(travel_dot2, wire_hl_2, run_time=0.70),
        )

        # ====================================================================
        # 12.0 - 15.5 s: ROUTER (phy -> link strips Hl -> net reads Hn -> link wraps Hl' -> phy)
        # ====================================================================
        self.wait_until(12.0)
        rt_dg = build_stack_packet(["Hn", "Ht", "M"], scale=0.78).move_to(self.rt_net_box)
        ins_anim, new_ins = self.swap_inspector(
            "Router · Network layer", TEAL, "datagram", TEAL, ["Hn", "Ht", "M"],
            "Router strips Hl and inspects Hn to choose the next hop",
        )
        self.play(
            self.swap_phase("ROUTER · NETWORK LAYER →", TEAL, run_time=0.25),
            FadeOut(travel_dot2, run_time=0.15),
            FadeOut(wire_hl_2, run_time=0.25),
            self.set_box_lit(self.rt_phy_box, 4, True),
            self.set_box_lit(self.rt_lnk_box, 3, True),
            self.set_box_lit(self.rt_net_box, 2, True),
            FadeOut(self.rt_net_lbl, run_time=0.15),
            FadeIn(rt_dg, scale=0.85),
            ins_anim,
            run_time=0.50,
        )
        self.inspector = new_ins
        self.wait_until(13.45)

        # Router re-encapsulates with new Hl' at link layer
        rt_fr = build_stack_packet(["Hl'", "Hn", "Ht", "M"], scale=0.76).move_to(self.rt_lnk_box)
        ins_anim, new_ins = self.swap_inspector(
            "Router · Re-encapsulate link", AMBER, "new frame", AMBER, ["Hl'", "Hn", "Ht", "M"],
            "Router wraps datagram with a new link header Hl' for next link",
        )
        self.play(
            self.set_box_lit(self.rt_net_box, 2, False),
            FadeIn(self.rt_net_lbl, run_time=0.20),
            FadeOut(self.rt_lnk_lbl, run_time=0.15),
            ReplacementTransform(rt_dg, rt_fr),
            ins_anim,
            run_time=0.50,
        )
        self.inspector = new_ins
        self.wait_until(14.65)

        # Router -> Destination along wire 3
        wire_hl_3 = link_polyline(self.wire_pts_3, CORAL, 4.0, WIRE_HL_Z)
        travel_dot3 = bits_pill("01101", w=0.88, h=0.28, font_size=11).move_to(self.wire_pts_3[0])
        self.play(
            self.set_box_lit(self.rt_lnk_box, 3, False),
            self.set_box_lit(self.rt_phy_box, 4, False),
            FadeOut(rt_fr, run_time=0.20),
            FadeIn(self.rt_lnk_lbl, run_time=0.20),
            Create(wire_hl_3, run_time=0.75),
            MoveAlongPath(travel_dot3, wire_hl_3, run_time=0.75),
        )

        # ====================================================================
        # 15.5 - 17.0 s: DESTINATION PHYSICAL -> LINK (strips Hl')
        # ====================================================================
        self.wait_until(15.5)
        dst_fr = build_stack_packet(["Hl'", "Hn", "Ht", "M"], "frame", AMBER).move_to(self.dst_boxes[3])
        tag_dl = action_tag("− Hl' header", AMBER).move_to([DST_X, LAYER_YS[3] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "Destination · Link layer", AMBER, "frame → datagram", AMBER, ["Hn", "Ht", "M"],
            "Link layer strips Hl' and passes datagram [Hn | Ht | M] up",
        )
        self.play(
            self.swap_phase("DECAPSULATION ↑", MINT, run_time=0.25),
            FadeOut(travel_dot3, run_time=0.15),
            FadeOut(wire_hl_3, run_time=0.25),
            self.set_box_lit(self.dst_boxes[4], 4, True),
            self.set_box_lit(self.dst_boxes[3], 3, True),
            FadeIn(dst_fr, scale=0.85),
            FadeIn(tag_dl, shift=UP * 0.10),
            ins_anim,
            run_time=0.50,
        )
        self.inspector = new_ins
        self.wait_until(16.75)
        self.play(
            self.set_box_lit(self.dst_boxes[4], 4, False),
            FadeOut(tag_dl, run_time=0.20),
            run_time=0.20,
        )

        # ====================================================================
        # 17.0 - 18.5 s: DESTINATION NETWORK (strips Hn)
        # ====================================================================
        self.wait_until(17.0)
        dst_dg = build_stack_packet(["Hn", "Ht", "M"], "datagram", TEAL).move_to(self.dst_boxes[2])
        tag_dn = action_tag("− Hn header", TEAL).move_to([DST_X, LAYER_YS[2] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "Destination · Network layer", TEAL, "datagram → segment", TEAL, ["Ht", "M"],
            "Network layer strips Hn and passes segment [Ht | M] up",
        )
        self.play(
            self.set_box_lit(self.dst_boxes[3], 3, False),
            self.set_box_lit(self.dst_boxes[2], 2, True),
            ReplacementTransform(dst_fr, dst_dg),
            FadeIn(tag_dn, shift=UP * 0.10),
            ins_anim,
            run_time=0.50,
        )
        self.inspector = new_ins
        self.wait_until(18.25)
        self.play(FadeOut(tag_dn, run_time=0.20))

        # ====================================================================
        # 18.5 - 20.0 s: DESTINATION TRANSPORT (strips Ht)
        # ====================================================================
        self.wait_until(18.5)
        dst_seg = build_stack_packet(["Ht", "M"], "segment", BLUE).move_to(self.dst_boxes[1])
        tag_dt = action_tag("− Ht header", BLUE).move_to([DST_X, LAYER_YS[1] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "Destination · Transport layer", BLUE, "segment → message", BLUE, ["M"],
            "Transport layer strips Ht and passes message M up",
        )
        self.play(
            self.set_box_lit(self.dst_boxes[2], 2, False),
            self.set_box_lit(self.dst_boxes[1], 1, True),
            ReplacementTransform(dst_dg, dst_seg),
            FadeIn(tag_dt, shift=UP * 0.10),
            ins_anim,
            run_time=0.50,
        )
        self.inspector = new_ins
        self.wait_until(19.75)
        self.play(FadeOut(tag_dt, run_time=0.20))

        # ====================================================================
        # 20.0 - 22.4 s: DESTINATION APPLICATION -> DELIVERED ✓
        # ====================================================================
        self.wait_until(20.0)
        dst_msg = build_stack_packet(["M"], "message", MINT).move_to(self.dst_boxes[0])
        tag_ok = action_tag("delivered ✓", MINT).move_to([DST_X, LAYER_YS[0] + 0.56, 0])
        ins_anim, new_ins = self.swap_inspector(
            "Delivered · Application layer", MINT, "message M ✓", MINT, ["M"],
            "Destination application receives original message M intact!",
        )
        self.play(
            self.swap_phase("DELIVERED ✓", MINT, run_time=0.30),
            self.set_box_lit(self.dst_boxes[1], 1, False),
            self.dst_boxes[0].animate.set_stroke(MINT, width=3.2, opacity=1.0).set_fill("#0d332b", opacity=1.0),
            ReplacementTransform(dst_seg, dst_msg),
            FadeIn(tag_ok, shift=UP * 0.10),
            ins_anim,
            run_time=0.55,
        )
        self.inspector = new_ins
        self.wait_until(22.4)

        # ====================================================================
        # 22.4 - 24.0 s: Clean reset for seamless loop
        # ====================================================================
        ins_idle_anim, idle_ins = self.swap_inspector(
            "Packet inspector", MUTED, "ready", MUTED, [],
            "Data wraps down the stack at source, unwraps at destination",
        )
        self.play(
            self.swap_phase("END-TO-END FLOW", MUTED, run_time=0.45),
            self.set_box_lit(self.dst_boxes[0], 0, False),
            FadeOut(dst_msg, run_time=0.40),
            FadeOut(tag_ok, run_time=0.40),
            ins_idle_anim,
            run_time=0.60,
        )
        self.inspector = idle_ins
        self.wait_until(TOTAL_DURATION)
