"""
frag_scene.py — Chapter 4: Network Layer (Data Plane)
IP Fragmentation / Reassembly (Section 4.3.1 IP Datagram format · CCEN 356)

100% grounded in Hamad Yahya's Chapter 4 slides + speaker notes:
- Lecture 14, slide 4 (4.3.1 IP Datagram format): 16-bit identifier, flgs,
  fragment offset, "fragmentation/ reassembly", length = total datagram
  length (bytes), payload data, header checksum,
  "Maximum length: 64K bytes", "Typically: 1500 bytes or less"
- Lecture 14, slide 4 speaker notes: "For long packets that will be fragmented
  and sent independently, specific fields are used for assembly such as
  Identifier, flags, fragmentation offset"; "in practice it rarely exceed 1,500 bytes"
- Lecture 13, slide 6 (4.1.1): end-end path from source host to destination host
- Lecture 14, slide 29 (4.3.4 IPv6 datagram format): "no fragmentation/reassembly"
Not in slides/notes (dropped): MTU, fragflag, ID, the oversized-datagram attack name, the 16-bit maximum,
4000-byte example, offset arithmetic.

9:16 vertical (1080x1920), 30 fps, exact 24.0 s seamless loop.
Manim Community v0.22.1. Text-only (Inter + JetBrains Mono), zero LaTeX,
strict sequential FadeOut -> FadeIn transitions (zero Transform on text).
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

SANS = "Inter"
MONO = "JetBrains Mono"
TOTAL_DURATION = 24.0

WIRE_Z = 2
BOX_Z = 5
HL_Z = 8
PACKET_Z = 14
LABEL_Z = 18
BADGE_Z = 22

# Path nodes
SRC_X, R1_X, R2_X, DST_X = -3.30, -1.10, 1.10, 3.30
NODE_Y = 4.92

# Header-format card
HDR_Y = 2.55
HDR_W = 8.20
HDR_H = 2.30

# Work area rows
LONG_Y = 0.55
FRAG_YS = [0.10, -1.15, -2.40]
FRAG_X0 = -1.80     # left-of-centre start (under routers)
FRAG_X1 = 1.80      # destination side

CARD_W = 8.20
CARD_H = 3.00
CARD_Y = -5.78


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit_width(mob, max_w):
    if mob.width > max_w:
        mob.scale(max_w / mob.width)
    return mob


def host_icon(stroke=BLUE, fill="#0b4670", scale=0.72):
    screen = RoundedRectangle(
        corner_radius=0.07, width=0.98, height=0.62,
        stroke_color=stroke, stroke_width=2.3,
        fill_color=fill, fill_opacity=1.0,
    )
    inner = Rectangle(width=0.76, height=0.40, stroke_width=0,
                      fill_color="#071a2f", fill_opacity=0.85).move_to(screen)
    base = Polygon(
        [-0.54, -0.31, 0], [0.54, -0.31, 0], [0.68, -0.43, 0], [-0.68, -0.43, 0],
        stroke_color=stroke, stroke_width=2.0, fill_color="#2a557c", fill_opacity=1.0,
    )
    base.next_to(screen, DOWN, buff=-0.005)
    icon = VGroup(base, screen, inner).scale(scale)
    icon.set_z_index(LABEL_Z)
    return icon


def router_icon(stroke=TEAL, scale=0.72):
    body = RoundedRectangle(
        corner_radius=0.16, width=1.05, height=0.56,
        stroke_color=stroke, stroke_width=2.3,
        fill_color="#0a2a2a", fill_opacity=1.0,
    )
    arrows = VGroup()
    for dy, d in [(0.11, RIGHT), (-0.11, LEFT)]:
        a = Arrow([-0.30 * d[0], dy, 0], [0.30 * d[0], dy, 0], buff=0,
                  color=stroke, stroke_width=2.4, tip_length=0.12,
                  max_tip_length_to_length_ratio=0.3)
        arrows.add(a)
    icon = VGroup(body, arrows).scale(scale)
    icon.set_z_index(LABEL_Z)
    return icon


# ----------------------------------------------------------------------------
# Header-format card (static replica of Lecture 14 slide 4 fields)
# ----------------------------------------------------------------------------
def header_card(highlight=False):
    card = RoundedRectangle(
        corner_radius=0.18, width=HDR_W, height=HDR_H,
        stroke_color=SLATE, stroke_width=1.6,
        fill_color=PANEL_FILL, fill_opacity=0.98,
    ).move_to([0, HDR_Y, 0]).set_z_index(BOX_Z)

    title = sans("IP datagram format", 15, TEXT, BOLD)
    title.move_to([-HDR_W / 2 + 0.34 + title.width / 2, HDR_Y + HDR_H / 2 - 0.30, 0])
    title.set_z_index(LABEL_Z)
    cap = sans("fragmentation/ reassembly", 13, AMBER if highlight else MUTED, BOLD)
    cap.move_to([HDR_W / 2 - 0.34 - cap.width / 2, HDR_Y + HDR_H / 2 - 0.30, 0])
    cap.set_z_index(LABEL_Z)

    # Row of fields: 16-bit identifier | flgs | fragment offset
    row_y = HDR_Y + 0.20
    row_w = 7.50
    x_left = -row_w / 2
    widths = [3.30, 1.20, 3.00]
    labels = [("16-bit identifier", AMBER), ("flgs", CORAL), ("fragment offset", TEAL)]
    cells = VGroup()
    x = x_left
    for w, (lab, col) in zip(widths, labels):
        c = Rectangle(
            width=w, height=0.62,
            stroke_color=col if highlight else SLATE, stroke_width=2.2 if highlight else 1.4,
            fill_color=col, fill_opacity=0.20 if highlight else 0.06,
        ).move_to([x + w / 2, row_y, 0]).set_z_index(BOX_Z + 1)
        t = mono(lab, 15, col if highlight else TEXT, BOLD).move_to(c).set_z_index(LABEL_Z)
        cells.add(c, t)
        x += w
    # payload row beneath
    pay = Rectangle(
        width=row_w, height=0.50, stroke_color=SLATE, stroke_width=1.4,
        fill_color=BLUE, fill_opacity=0.08,
    ).move_to([0, row_y - 0.56, 0]).set_z_index(BOX_Z + 1)
    pay_t = sans("payload data", 13, MUTED).move_to(pay).set_z_index(LABEL_Z)

    foot_l = sans("length: total datagram length (bytes)", 12, MUTED)
    foot_l.move_to([-row_w / 2 + foot_l.width / 2, HDR_Y - HDR_H / 2 + 0.27, 0]).set_z_index(LABEL_Z)
    foot_r = sans("Typically: 1500 bytes or less", 12, MINT, BOLD)
    foot_r.move_to([row_w / 2 - foot_r.width / 2, HDR_Y - HDR_H / 2 + 0.27, 0]).set_z_index(LABEL_Z)
    return VGroup(card, title, cap, cells, pay, pay_t, foot_l, foot_r)


# ----------------------------------------------------------------------------
# Datagrams
# ----------------------------------------------------------------------------
def long_datagram(center, width=5.00, height=1.05, length_label="long IP datagram"):
    body = RoundedRectangle(
        corner_radius=0.10, width=width, height=height,
        stroke_color=BLUE, stroke_width=2.2,
        fill_color="#0a1f36", fill_opacity=1.0,
    )
    hw = 1.15
    hdr = Rectangle(
        width=hw, height=height - 0.08, stroke_width=0,
        fill_color=AMBER, fill_opacity=0.85,
    ).move_to([-width / 2 + hw / 2 + 0.04, 0, 0])
    hdr_t = mono("header", 12, BG, BOLD).move_to(hdr)
    pay_w = width - hw - 0.12
    thirds = VGroup()
    cols = [BLUE, TEAL, MINT]
    tw = pay_w / 3
    for i, col in enumerate(cols):
        r = Rectangle(width=tw - 0.03, height=height - 0.08, stroke_width=0,
                      fill_color=col, fill_opacity=0.55)
        r.move_to([-width / 2 + hw + 0.06 + tw * (i + 0.5), 0, 0])
        thirds.add(r)
    pay_t = sans("payload data", 14, TEXT, BOLD).move_to([-width / 2 + hw + 0.06 + pay_w / 2, 0, 0])
    grp = VGroup(body, hdr, hdr_t, thirds, pay_t).move_to(center)
    grp.set_z_index(PACKET_Z)
    for m in grp:
        m.set_z_index(PACKET_Z + 1)
    body.set_z_index(PACKET_Z)
    lab = sans(length_label, 13, BLUE, BOLD).next_to(grp, UP, buff=0.12).set_z_index(LABEL_Z)
    return VGroup(grp, lab)


def fragment(idx, center, width=4.40, height=0.98):
    """One fragment: own header (identifier · flgs · fragment offset) + payload part."""
    cols = [BLUE, TEAL, MINT]
    body = RoundedRectangle(
        corner_radius=0.10, width=width, height=height,
        stroke_color=cols[idx], stroke_width=2.2,
        fill_color="#0a1a2c", fill_opacity=1.0,
    )
    # header strip: three field chips
    chip_w = [1.30, 0.58, 1.80]
    chip_cols = [AMBER, CORAL, TEAL]
    chip_txt = ["identifier", "flgs", "fragment offset"]
    chips = VGroup()
    x = -width / 2 + 0.08
    for w, col, tx in zip(chip_w, chip_cols, chip_txt):
        c = RoundedRectangle(corner_radius=0.06, width=w, height=0.36,
                             stroke_color=col, stroke_width=1.4,
                             fill_color=col, fill_opacity=0.22)
        c.move_to([x + w / 2, height / 2 - 0.26, 0])
        t = mono(tx, 11, col, BOLD).move_to(c)
        chips.add(c, t)
        x += w + 0.06
    part = Rectangle(width=width - 0.16, height=0.38, stroke_width=0,
                     fill_color=cols[idx], fill_opacity=0.55)
    part.move_to([0, -height / 2 + 0.26, 0])
    part_t = sans(f"payload data · part {idx + 1}", 12.5, TEXT, BOLD).move_to(part)
    grp = VGroup(body, chips, part, part_t).move_to(center)
    for m in grp:
        m.set_z_index(PACKET_Z + 1)
    body.set_z_index(PACKET_Z)
    return grp


# ----------------------------------------------------------------------------
# Inspector
# ----------------------------------------------------------------------------
def build_inspector_inner(step_title, tag_text, tag_color, box_label, box_value, box_color, caption):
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

    mid_y = CARD_Y + 0.04
    in_box = RoundedRectangle(
        corner_radius=0.12, width=7.55, height=0.98,
        stroke_color=box_color, stroke_width=1.6,
        fill_color="#0e1b30", fill_opacity=1.0,
    ).move_to([0, mid_y, 0]).set_z_index(BOX_Z + 2)

    lbl_t = sans(box_label, 11.2, MUTED, BOLD)
    fit_width(lbl_t, 7.10)
    lbl_t.move_to([0, mid_y + 0.25, 0]).set_z_index(LABEL_Z + 2)

    val_t = mono(box_value, 14.5, box_color, BOLD)
    fit_width(val_t, 7.10)
    val_t.move_to([0, mid_y - 0.14, 0]).set_z_index(LABEL_Z + 2)

    cap = sans(caption, 13.0, TEXT)
    fit_width(cap, CARD_W - 0.64)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.38, 0]).set_z_index(LABEL_Z + 1)
    return VGroup(hdr, pill, in_box, lbl_t, val_t, cap)


IDLE_INSPECTOR = (
    "IP Datagram Inspector", "IP · 4.3.1", MUTED,
    "IP DATAGRAM FORMAT",
    "16-bit identifier · flgs · fragment offset",
    TEXT,
    "Maximum length: 64K bytes · Typically: 1500 bytes or less",
)


class FragmentationScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_phase(self, text, color):
        new_txt = sans(text, 13.5, color, BOLD).move_to(self.phase_box)
        fit_width(new_txt, 6.2)
        new_txt.set_z_index(BADGE_Z + 1)
        self.play(FadeOut(self.phase_txt, run_time=0.08))
        self.phase_box.set_stroke(color=color, width=1.7)
        self.play(FadeIn(new_txt, run_time=0.10))
        self.phase_txt = new_txt

    def swap_inspector(self, *args):
        new_ins = build_inspector_inner(*args)
        self.play(FadeOut(self.inspector, run_time=0.08))
        self.play(FadeIn(new_ins, run_time=0.10))
        self.inspector = new_ins

    def swap_header(self, highlight):
        new_h = header_card(highlight)
        self.play(FadeOut(self.header, run_time=0.10))
        self.play(FadeIn(new_h, run_time=0.12))
        self.header = new_h

    def build_static(self):
        self.title = sans("IP FRAGMENTATION / REASSEMBLY", 34, AMBER, BOLD).move_to([0, 7.22, 0])
        fit_width(self.title, 8.3)
        self.subtitle = sans("IP datagram format · 16-bit identifier · flgs · fragment offset", 14.0, MUTED).move_to([0, 6.64, 0])

        self.phase_box = RoundedRectangle(
            corner_radius=0.23, width=6.55, height=0.46,
            stroke_color=MUTED, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, 6.02, 0]).set_z_index(BADGE_Z)
        self.phase_txt = sans("READY · SOURCE HOST TO DESTINATION HOST", 13.5, MUTED, BOLD).move_to(self.phase_box).set_z_index(BADGE_Z + 1)

        # path
        self.path = Line([SRC_X, NODE_Y, 0], [DST_X, NODE_Y, 0], color=LINK, stroke_width=4.0).set_z_index(WIRE_Z)
        nodes = VGroup()
        specs = [
            (SRC_X, host_icon(BLUE, "#0b4670"), "source host", BLUE),
            (R1_X, router_icon(TEAL), "router", TEAL),
            (R2_X, router_icon(TEAL), "router", TEAL),
            (DST_X, host_icon(MINT, "#0b3b30"), "destination host", MINT),
        ]
        self.node_labels = []
        for x, ic, lab, col in specs:
            ic.move_to([x, NODE_Y, 0])
            l = sans(lab, 13.5, col, BOLD).move_to([x, NODE_Y - 0.66, 0]).set_z_index(LABEL_Z)
            nodes.add(ic, l)
            self.node_labels.append(l)
        self.nodes = nodes

        self.header = header_card(False)

        self.card = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.8,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)
        self.inspector = build_inspector_inner(*IDLE_INSPECTOR)

        self.prog_bg = Rectangle(width=9.0, height=0.09, stroke_width=0,
                                 fill_color="#111d30", fill_opacity=1.0).move_to([0, -7.82, 0]).set_z_index(BADGE_Z)
        self.prog_tracker = ValueTracker(0.0)
        self.prog_bar = always_redraw(lambda: Rectangle(
            width=max(0.001, 9.0 * self.prog_tracker.get_value()),
            height=0.09, stroke_width=0, fill_color=AMBER, fill_opacity=1.0,
        ).move_to([-4.5 + 4.5 * self.prog_tracker.get_value(), -7.82, 0]).set_z_index(BADGE_Z + 1))

        self.add(self.title, self.subtitle, self.phase_box, self.phase_txt,
                 self.path, self.nodes, self.header, self.card, self.inspector,
                 self.prog_bg, self.prog_bar)

        def _upd_prog(mob, dt):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0)
            self.prog_tracker.set_value(frac)
        self.prog_bg.add_updater(_upd_prog)

    def construct(self):
        self.build_static()
        dyn = []

        # 0.0 - 1.4 : idle
        self.wait_until(1.40)

        # 1.4 - 4.6 : long IP datagram at the source host
        self.swap_phase("1 · LONG IP DATAGRAM AT SOURCE HOST", BLUE)
        self.swap_inspector(
            "Step 1 · Long IP datagram", "length", BLUE,
            "TOTAL DATAGRAM LENGTH (BYTES)",
            "long packets · Typically: 1500 bytes or less",
            BLUE,
            "length = header plus payload length",
        )
        dg = long_datagram([FRAG_X0, -1.15, 0], width=4.40)
        self.play(FadeIn(dg, shift=RIGHT * 0.2, run_time=0.40))
        dyn.append(dg)
        self.wait_until(4.60)

        # 4.6 - 8.6 : fragmented (split) — each fragment gets its own header
        self.swap_phase("2 · FRAGMENTED · SENT INDEPENDENTLY", AMBER)
        self.swap_header(True)
        self.swap_inspector(
            "Step 2 · Fragmented", "fragmentation", AMBER,
            "FIELDS USED FOR ASSEMBLY",
            "Identifier · flags · fragmentation offset",
            AMBER,
            "For long packets that will be fragmented and sent independently",
        )
        frags = [fragment(i, [FRAG_X0, FRAG_YS[i], 0]) for i in range(3)]
        self.play(FadeOut(dg, run_time=0.25))
        dyn.remove(dg)
        self.play(*[FadeIn(f, run_time=0.35) for f in frags])
        dyn.extend(frags)
        self.wait_until(8.80)

        # 8.8 - 14.2 : fragments in flight through routers to destination host
        self.swap_phase("3 · FRAGMENTS IN FLIGHT VIA ROUTERS", TEAL)
        self.swap_inspector(
            "Step 3 · Sent independently", "routers", TEAL,
            "EACH FRAGMENT = HEADER + PAYLOAD DATA",
            "same identifier · flgs · fragment offset",
            TEAL,
            "fragmented and sent independently",
        )
        for i, f in enumerate(frags):
            self.play(f.animate.move_to([FRAG_X1, FRAG_YS[i], 0]), run_time=1.25, rate_func=smooth)
            self.wait(0.25)
        self.wait_until(14.40)

        # 14.4 - 19.0 : reassembly at destination host
        self.swap_phase("4 · REASSEMBLY AT DESTINATION HOST", MINT)
        self.swap_inspector(
            "Step 4 · Reassembly", "reassembly", MINT,
            "SPECIFIC FIELDS ARE USED FOR ASSEMBLY",
            "Identifier · flags · fragmentation offset",
            MINT,
            "fields used for assembly: Identifier, flags, fragmentation offset",
        )
        reasm = long_datagram([FRAG_X1, -1.15, 0], width=4.40, length_label="reassembled IP datagram")
        self.play(*[FadeOut(f, run_time=0.30) for f in frags])
        for f in frags:
            dyn.remove(f)
        self.play(FadeIn(reasm, run_time=0.35))
        dyn.append(reasm)
        ok = sans("reassembly · destination host", 14, MINT, BOLD).move_to([FRAG_X1, -2.30, 0]).set_z_index(LABEL_Z)
        self.play(FadeIn(ok, run_time=0.25))
        dyn.append(ok)
        self.wait_until(19.20)

        # 19.2 - 22.3 : summary
        self.swap_phase("FRAGMENTATION / REASSEMBLY · SUMMARY", GREEN)
        self.swap_inspector(
            "Summary · fragmentation/ reassembly", "IPv4", GREEN,
            "IPv6: NO FRAGMENTATION/REASSEMBLY",
            "IPv4: identifier · flgs · fragment offset",
            GREEN,
            "For long packets that will be fragmented and sent independently",
        )
        self.wait_until(22.30)

        # 22.3 - 24.0 : reset (sequential fade out -> fade in)
        self.play(*[FadeOut(m) for m in dyn],
                  FadeOut(self.phase_txt), FadeOut(self.inspector),
                  run_time=0.40)
        self.phase_box.set_stroke(color=MUTED, width=1.6)
        self.phase_txt = sans("READY · SOURCE HOST TO DESTINATION HOST", 13.5, MUTED, BOLD).move_to(self.phase_box).set_z_index(BADGE_Z + 1)
        self.inspector = build_inspector_inner(*IDLE_INSPECTOR)
        self.play(FadeIn(self.phase_txt), FadeIn(self.inspector), run_time=0.20)
        self.swap_header(False)
        self.wait_until(TOTAL_DURATION)
