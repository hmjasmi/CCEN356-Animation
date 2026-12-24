"""
DNS Lookup (Distributed, Hierarchical Name Resolution) - Manim Community animation
for Hamad Yahya's CCEN 356 Computer Networks course (Chapter 2, Lecture 6,
Section 2.4, slides 11-21: hierarchy, local DNS server, recursive vs iterated
queries, resource records, and caching with TTL).

Visually consistent with /workspace/encap-manim/encap_scene.py and
/workspace/arp-manim/arp_scene.py (9:16 vertical, 1080x1920, 30 fps,
dark #070f1d palette, Inter + JetBrains Mono).

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 dns_scene.py DNSLookupScene
"""

from manim import *
import numpy as np

# ----------------------------------------------------------------------------
# Output configuration (exact match with series)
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
AMBER = "#fcbe06"        # title, TLD server, NS referrals
BLUE = "#36a8f0"         # hosts, root server, queries
TEAL = "#2da99f"         # local DNS server
CORAL = "#f45f44"        # authoritative DNS server, cache miss
GREEN = "#2ecc71"        # success / cache
MINT = "#34d399"         # IP answer, cache hit, TTL
MUTED = "#a4acbf"        # secondary labels
SLATE = "#253650"        # subtle borders
TEXT = "#f1f5f9"         # primary text
PANEL_FILL = "#0b1526"   # inspector & bar fill
LINK = "#2b3c55"         # idle link color

# Z-indices (strict layering so moving pills never clip behind lines or nodes)
WIRE_Z = 1
WIRE_HL_Z = 5
BOX_Z = 10
LABEL_Z = 15
CACHE_Z = 22
PACKET_Z = 50
BADGE_Z = 65

SANS = "Inter"
MONO = "JetBrains Mono"

# ----------------------------------------------------------------------------
# Layout coordinates (9.0 x 16.0 Manim units)
# ----------------------------------------------------------------------------
HOST1_POS = np.array([-2.65, 3.60, 0.0])
HOST2_POS = np.array([2.65, 3.60, 0.0])
LOCAL_POS = np.array([0.00, 0.90, 0.0])
CACHE_POS = np.array([2.85, 0.90, 0.0])

ROOT_POS = np.array([-2.90, -2.05, 0.0])
TLD_POS = np.array([0.00, -2.05, 0.0])
AUTH_POS = np.array([2.90, -2.05, 0.0])

CARD_Y = -5.65
CARD_W = 8.30
CARD_H = 3.00

TOTAL_DURATION = 24.0


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


# ----------------------------------------------------------------------------
# Icon & Component Builders
# ----------------------------------------------------------------------------
def laptop_icon(accent=BLUE, fill="#0b5f8f", scale=0.82):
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


def server_rack_icon(accent, fill="#0d1b2e", scale=0.95):
    body = RoundedRectangle(
        corner_radius=0.10, width=0.96, height=1.22,
        stroke_color=accent, stroke_width=2.2,
        fill_color=fill, fill_opacity=1.0,
    )
    slots = VGroup()
    for dy in (0.34, 0.0, -0.34):
        bar = RoundedRectangle(
            corner_radius=0.04, width=0.68, height=0.18,
            stroke_width=0, fill_color="#172840", fill_opacity=1.0,
        ).move_to([0, dy, 0])
        led = Dot(point=[0.22, dy, 0], radius=0.042, color=accent)
        slots.add(bar, led)
    icon = VGroup(body, slots).scale(scale)
    icon.set_z_index(BOX_Z + 1)
    return icon


def local_dns_box():
    outer = RoundedRectangle(
        corner_radius=0.18, width=2.36, height=1.18,
        stroke_color=TEAL, stroke_width=2.5,
        fill_color="#0b2630", fill_opacity=1.0,
    )
    title = mono("DNS", 24, TEAL, BOLD).move_to([0, 0.22, 0])
    sub1 = sans("local DNS server", 13, TEXT, BOLD).move_to([0, -0.14, 0])
    sub2 = mono("dns.nyu.edu", 11, MUTED).move_to([0, -0.40, 0])
    grp = VGroup(outer, title, sub1, sub2)
    grp.set_z_index(BOX_Z + 2)
    return grp


def phase_badge(text, color):
    t = sans(text, 13, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.18, width=t.width + 0.56, height=0.40,
        stroke_color=color, stroke_width=1.6,
        fill_color=PANEL_FILL, fill_opacity=0.96,
    )
    t.move_to(bg)
    bg.set_z_index(BADGE_Z)
    t.set_z_index(BADGE_Z + 1)
    return VGroup(bg, t)


def make_query_bar(resolved=False):
    bar = RoundedRectangle(
        corner_radius=0.22, width=7.90, height=0.64,
        stroke_color=MINT if resolved else SLATE,
        stroke_width=2.0 if resolved else 1.5,
        fill_color=PANEL_FILL, fill_opacity=0.98,
    ).move_to([0, 5.15, 0])
    bar.set_z_index(BOX_Z)

    lbl = sans("resolve:", 14, MUTED, BOLD)
    host = mono("gaia.cs.umass.edu", 16, TEXT, BOLD)
    arr = sans("→", 16, MUTED)
    if resolved:
        ip = mono("192.0.2.42 ✓", 16, MINT, BOLD)
    else:
        ip = mono("?.?.?.?", 16, AMBER, BOLD)

    row = VGroup(lbl, host, arr, ip).arrange(RIGHT, buff=0.18).move_to(bar)
    row.set_z_index(LABEL_Z)
    return VGroup(bar, row)


def packet_pill(text, color, text_color=BG, font_size=13):
    t = mono(text, font_size, text_color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.16, width=t.width + 0.36, height=0.38,
        stroke_color=color, stroke_width=1.8,
        fill_color=color, fill_opacity=1.0,
    )
    t.move_to(bg)
    bg.set_z_index(PACKET_Z)
    t.set_z_index(PACKET_Z + 1)
    return VGroup(bg, t)


def mini_tag(text, color):
    t = mono(text, 11, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.10, width=t.width + 0.26, height=0.28,
        stroke_color=color, stroke_width=1.4,
        fill_color=BG, fill_opacity=0.96,
    )
    t.move_to(bg)
    bg.set_z_index(BADGE_Z)
    t.set_z_index(BADGE_Z + 1)
    return VGroup(bg, t)


def make_cache_card(ttl_frac=0.92, highlight=False):
    w, h = 2.65, 1.18
    border = MINT if highlight else GREEN
    fill = "#0c2d25" if highlight else "#091e1c"
    box = RoundedRectangle(
        corner_radius=0.14, width=w, height=h,
        stroke_color=border, stroke_width=2.4 if highlight else 1.7,
        fill_color=fill, fill_opacity=0.98,
    )
    hdr = sans("LOCAL CACHE", 10, MINT, BOLD).move_to([0, 0.38, 0])
    dom = mono("gaia.cs.umass.edu", 10, TEXT, BOLD).move_to([0, 0.12, 0])
    ip = mono("→ 192.0.2.42 (A)", 11, MINT, BOLD).move_to([0, -0.14, 0])

    # TTL bar
    bar_w = 1.60
    track = Rectangle(
        width=bar_w, height=0.10, stroke_width=0,
        fill_color="#1a3430", fill_opacity=1.0,
    ).move_to([-0.24, -0.40, 0])
    fill_w = max(0.08, bar_w * ttl_frac)
    ttl_bar = Rectangle(
        width=fill_w, height=0.10, stroke_width=0,
        fill_color=MINT, fill_opacity=1.0,
    ).align_to(track, LEFT).move_to([track.get_left()[0] + fill_w / 2, -0.40, 0])
    ttl_lbl = mono("TTL", 9, MUTED, BOLD).next_to(track, RIGHT, buff=0.10)

    grp = VGroup(box, hdr, dom, ip, track, ttl_bar, ttl_lbl).move_to(CACHE_POS)
    grp.set_z_index(CACHE_Z)
    return grp


def build_inspector_content(step_title, tag_text, tag_color, rr_label, rr_value, rr_color, caption):
    """Builds the dynamic interior of the bottom DNS inspector card."""
    hdr = sans(step_title, 17, tag_color if tag_color != MUTED else TEXT, BOLD)
    hdr.move_to([-CARD_W / 2 + 0.38 + hdr.width / 2, CARD_Y + CARD_H / 2 - 0.38, 0])
    hdr.set_z_index(LABEL_Z + 1)

    p_txt = mono(tag_text, 12, BG if tag_color != MUTED else TEXT, BOLD)
    p_bg = RoundedRectangle(
        corner_radius=0.12, width=p_txt.width + 0.34, height=0.34,
        stroke_width=0, fill_color=tag_color if tag_color != MUTED else SLATE, fill_opacity=1.0,
    )
    p_txt.move_to(p_bg)
    pill = VGroup(p_bg, p_txt)
    pill.move_to([CARD_W / 2 - 0.36 - pill.width / 2, CARD_Y + CARD_H / 2 - 0.38, 0])
    pill.set_z_index(LABEL_Z + 1)

    mid_y = CARD_Y + 0.06
    rr_box = RoundedRectangle(
        corner_radius=0.12, width=7.55, height=0.92,
        stroke_color=rr_color, stroke_width=1.6,
        fill_color="#0e1b30", fill_opacity=1.0,
    ).move_to([0, mid_y, 0])
    rr_box.set_z_index(BOX_Z + 2)

    lbl_t = sans(rr_label, 12, MUTED, BOLD).move_to([0, mid_y + 0.22, 0])
    val_t = mono(rr_value, 15, rr_color, BOLD)
    if val_t.width > 7.10:
        val_t.scale(7.10 / val_t.width)
    val_t.move_to([0, mid_y - 0.14, 0])
    lbl_t.set_z_index(LABEL_Z + 2)
    val_t.set_z_index(LABEL_Z + 2)

    cap = sans(caption, 13.5, TEXT)
    if cap.width > CARD_W - 0.64:
        cap.scale((CARD_W - 0.64) / cap.width)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, pill, rr_box, lbl_t, val_t, cap)


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class DNSLookupScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def build_static(self):
        # Header (exact match with encap_scene.py)
        self.title = sans("DNS LOOKUP", 38, AMBER, BOLD).move_to([0, 7.20, 0])
        self.subtitle = sans("distributed, hierarchical name resolution · UDP port 53", 15, MUTED).move_to([0, 6.62, 0])
        self.phase = phase_badge("HIERARCHICAL RESOLUTION", MUTED).move_to([0, 6.00, 0])
        self.query_bar = make_query_bar(resolved=False)

        # Top hosts
        self.host1_ico = laptop_icon(BLUE, "#0b5f8f", 0.86).move_to(HOST1_POS)
        self.host1_lbl = sans("requesting host", 14, BLUE, BOLD).next_to(self.host1_ico, DOWN, buff=0.14)
        self.host1_sub = mono("engineering.nyu.edu", 11, MUTED).next_to(self.host1_lbl, DOWN, buff=0.05)
        self.host1_grp = VGroup(self.host1_ico, self.host1_lbl, self.host1_sub)

        self.host2_ico = laptop_icon(MUTED, "#152538", 0.86).move_to(HOST2_POS)
        self.host2_lbl = sans("2nd host (same LAN)", 14, MUTED, BOLD).next_to(self.host2_ico, DOWN, buff=0.14)
        self.host2_sub = mono("host2.nyu.edu", 11, "#6b7790").next_to(self.host2_lbl, DOWN, buff=0.05)
        self.host2_grp = VGroup(self.host2_ico, self.host2_lbl, self.host2_sub)

        # Local DNS server (center — does not strictly belong to hierarchy)
        self.local_box = local_dns_box().move_to(LOCAL_POS)

        # 3-tier DNS hierarchy (bottom row)
        self.root_ico = server_rack_icon(BLUE, "#0b1c30", 0.94).move_to(ROOT_POS)
        self.root_lbl = sans("root DNS", 15, BLUE, BOLD).next_to(self.root_ico, DOWN, buff=0.14)
        self.root_sub = sans("13 logical · A–M", 11, MUTED).next_to(self.root_lbl, DOWN, buff=0.04)

        self.tld_ico = server_rack_icon(AMBER, "#231c0b", 0.94).move_to(TLD_POS)
        self.tld_lbl = sans("TLD DNS", 15, AMBER, BOLD).next_to(self.tld_ico, DOWN, buff=0.14)
        self.tld_sub = mono(".edu server", 11, MUTED).next_to(self.tld_lbl, DOWN, buff=0.04)

        self.auth_ico = server_rack_icon(CORAL, "#261218", 0.94).move_to(AUTH_POS)
        self.auth_lbl = sans("authoritative DNS", 14, CORAL, BOLD).next_to(self.auth_ico, DOWN, buff=0.14)
        self.auth_sub = mono("dns.cs.umass.edu", 11, MUTED).next_to(self.auth_lbl, DOWN, buff=0.04)

        # Hierarchy subtle divider label
        h_line_l = Line([-4.05, -3.56, 0], [-2.15, -3.56, 0], color=SLATE, stroke_width=1.4)
        h_line_r = Line([2.15, -3.56, 0], [4.05, -3.56, 0], color=SLATE, stroke_width=1.4)
        h_lbl = sans("DNS hierarchy: root → TLD → authoritative", 11, MUTED).move_to([0, -3.56, 0])
        self.hier_div = VGroup(h_line_l, h_line_r, h_lbl).set_z_index(WIRE_Z)

        # Connection lines (idle)
        self.p_h1 = HOST1_POS + np.array([0.45, -1.02, 0])
        self.p_loc_tl = LOCAL_POS + np.array([-0.85, 0.59, 0])

        self.p_h2 = HOST2_POS + np.array([-0.45, -1.02, 0])
        self.p_loc_tr = LOCAL_POS + np.array([0.85, 0.59, 0])

        self.p_loc_bl = LOCAL_POS + np.array([-0.75, -0.59, 0])
        self.p_root = ROOT_POS + np.array([0.28, 0.62, 0])

        self.p_loc_bm = LOCAL_POS + np.array([0.0, -0.59, 0])
        self.p_tld = TLD_POS + np.array([0.0, 0.62, 0])

        self.p_loc_br = LOCAL_POS + np.array([0.75, -0.59, 0])
        self.p_auth = AUTH_POS + np.array([-0.28, 0.62, 0])

        self.line_h1 = Line(self.p_h1, self.p_loc_tl, color=LINK, stroke_width=2.4).set_z_index(WIRE_Z)
        self.line_h2 = DashedLine(self.p_h2, self.p_loc_tr, color=LINK, stroke_width=2.0, dash_length=0.14).set_z_index(WIRE_Z)
        self.line_root = Line(self.p_loc_bl, self.p_root, color=LINK, stroke_width=2.4).set_z_index(WIRE_Z)
        self.line_tld = Line(self.p_loc_bm, self.p_tld, color=LINK, stroke_width=2.4).set_z_index(WIRE_Z)
        self.line_auth = Line(self.p_loc_br, self.p_auth, color=LINK, stroke_width=2.4).set_z_index(WIRE_Z)

        # Bottom Inspector Card
        self.card = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.8,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)

        self.inspector = build_inspector_content(
            "DNS Inspector",
            "ready",
            MUTED,
            "SCENARIO (LECTURE 6 · SECTION 2.4)",
            "engineering.nyu.edu  wants IP of  gaia.cs.umass.edu",
            TEXT,
            "Recursive query to local DNS; iterated queries across the hierarchy",
        )

        # Progress bar (flat crisp Rectangle, exact series convention)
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
            self.title, self.subtitle, self.phase, self.query_bar,
            self.line_h1, self.line_h2, self.line_root, self.line_tld, self.line_auth,
            self.hier_div,
            self.host1_grp, self.host2_grp, self.local_box,
            self.root_ico, self.root_lbl, self.root_sub,
            self.tld_ico, self.tld_lbl, self.tld_sub,
            self.auth_ico, self.auth_lbl, self.auth_sub,
            self.card, self.inspector,
            self.prog_bg, self.prog_bar,
        )

        # Continuous linear progress bar updater
        self.t0 = 0.0
        def _upd_prog(mob, dt):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0)
            self.prog_tracker.set_value(frac)
        self.prog_bg.add_updater(_upd_prog)

    def swap_phase(self, text, color, rt=0.25):
        new_p = phase_badge(text, color).move_to([0, 6.00, 0])
        self.play(FadeOut(self.phase, run_time=rt * 0.5), FadeIn(new_p, run_time=rt * 0.5))
        self.phase = new_p

    def swap_inspector(self, step_title, tag_text, tag_color, rr_label, rr_value, rr_color, caption, rt=0.28):
        new_ins = build_inspector_content(step_title, tag_text, tag_color, rr_label, rr_value, rr_color, caption)
        self.play(FadeOut(self.inspector, run_time=rt * 0.45), FadeIn(new_ins, run_time=rt * 0.55))
        self.inspector = new_ins

    def pulse_server(self, icon_grp, color, rt=0.22):
        ring = SurroundingRectangle(icon_grp, color=color, buff=0.08, corner_radius=0.14, stroke_width=3.0)
        ring.set_z_index(BOX_Z + 3)
        self.play(Create(ring, run_time=rt))
        return ring

    def send_pill(self, start, end, text, color, text_color=BG, rt=0.85, font_size=12.5):
        hl = Line(start, end, color=color, stroke_width=4.2).set_z_index(WIRE_HL_Z)
        pill = packet_pill(text, color, text_color=text_color, font_size=font_size).move_to(start)
        self.add(hl, pill)
        self.play(
            pill.animate.move_to(end),
            run_time=rt,
            rate_func=smooth,
        )
        self.play(FadeOut(pill, run_time=0.18), FadeOut(hl, run_time=0.22))

    def construct(self):
        self.build_static()

        # ------------------------------------------------------------------
        # 0.0 - 1.5 s : Intro overview
        # ------------------------------------------------------------------
        self.wait_until(1.45)

        # ------------------------------------------------------------------
        # 1.5 - 4.0 s : Step 1 — Recursive query (Host -> Local DNS)
        # ------------------------------------------------------------------
        self.swap_phase("1 · RECURSIVE QUERY", BLUE, rt=0.24)
        self.swap_inspector(
            "1 · Recursive query",
            "UDP · port 53",
            BLUE,
            "HOST → LOCAL DNS SERVER (dns.nyu.edu)",
            "query: gaia.cs.umass.edu   (type=A, RD=1)",
            BLUE,
            "Host asks its local DNS server to resolve the full hostname",
            rt=0.26,
        )
        self.send_pill(self.p_h1, self.p_loc_tl, "1: gaia.cs.umass.edu?", BLUE, BG, rt=0.95)

        # Cache miss indicator
        miss_tag = mini_tag("not in cache", CORAL).next_to(self.local_box, RIGHT, buff=0.20)
        self.play(FadeIn(miss_tag, run_time=0.20))
        self.wait_until(3.65)
        self.play(FadeOut(miss_tag, run_time=0.22))
        self.wait_until(4.00)

        # ------------------------------------------------------------------
        # 4.0 - 7.5 s : Steps 2 & 3 — Iterated query to Root DNS server
        # ------------------------------------------------------------------
        self.swap_phase("2–3 · ITERATED QUERY · ROOT", BLUE, rt=0.22)
        self.swap_inspector(
            "2–3 · Root DNS server",
            "iterated · NS",
            AMBER,
            "ITERATED QUERY → REFERRAL TO .edu TLD",
            "referral: (.edu, .edu TLD server, NS)",
            AMBER,
            "Root doesn't know the IP — replies with .edu TLD server",
            rt=0.26,
        )
        self.send_pill(self.p_loc_bl, self.p_root, "2: gaia.cs.umass.edu?", BLUE, BG, rt=0.88)
        root_ring = self.pulse_server(self.root_ico, BLUE, rt=0.20)
        self.send_pill(self.p_root, self.p_loc_bl, "3: ask .edu TLD", AMBER, BG, rt=0.88)
        self.play(FadeOut(root_ring, run_time=0.20))
        self.wait_until(7.50)

        # ------------------------------------------------------------------
        # 7.5 - 11.0 s : Steps 4 & 5 — Iterated query to TLD DNS server
        # ------------------------------------------------------------------
        self.swap_phase("4–5 · ITERATED QUERY · TLD", AMBER, rt=0.22)
        self.swap_inspector(
            "4–5 · TLD DNS server (.edu)",
            "iterated · NS",
            AMBER,
            "ITERATED QUERY → REFERRAL TO AUTHORITATIVE",
            "RR: (umass.edu, dns.cs.umass.edu, NS)",
            AMBER,
            ".edu TLD server refers local DNS to umass.edu authoritative server",
            rt=0.26,
        )
        self.send_pill(self.p_loc_bm, self.p_tld, "4: gaia.cs.umass.edu?", BLUE, BG, rt=0.88)
        tld_ring = self.pulse_server(self.tld_ico, AMBER, rt=0.20)
        self.send_pill(self.p_tld, self.p_loc_bm, "5: ask dns.cs.umass.edu", AMBER, BG, rt=0.88)
        self.play(FadeOut(tld_ring, run_time=0.20))
        self.wait_until(11.00)

        # ------------------------------------------------------------------
        # 11.0 - 14.8 s : Steps 6 & 7 — Iterated query to Authoritative DNS
        # ------------------------------------------------------------------
        self.swap_phase("6–7 · ITERATED · AUTHORITATIVE", CORAL, rt=0.22)
        self.swap_inspector(
            "6–7 · Authoritative DNS server",
            "type = A",
            MINT,
            "RESOURCE RECORD (name, value, type, ttl)",
            "(gaia.cs.umass.edu, 192.0.2.42, A, TTL)  [example IP]",
            MINT,
            "Authoritative server holds the Type A hostname-to-IP mapping",
            rt=0.26,
        )
        self.send_pill(self.p_loc_br, self.p_auth, "6: gaia.cs.umass.edu?", BLUE, BG, rt=0.88)
        auth_ring = self.pulse_server(self.auth_ico, CORAL, rt=0.20)
        self.send_pill(self.p_auth, self.p_loc_br, "7: 192.0.2.42 (A)", MINT, BG, rt=0.92)
        self.play(FadeOut(auth_ring, run_time=0.20))
        self.wait_until(14.80)

        # ------------------------------------------------------------------
        # 14.8 - 17.8 s : Step 8 — Local DNS caches mapping + replies to host
        # ------------------------------------------------------------------
        self.swap_phase("8 · CACHED (TTL) & REPLY ✓", MINT, rt=0.22)
        self.swap_inspector(
            "8 · Reply & Local Caching",
            "cached · TTL",
            MINT,
            "LOCAL DNS CACHE ENTRY",
            "gaia.cs.umass.edu  →  192.0.2.42   (expires after TTL)",
            MINT,
            "Local DNS caches the mapping for TTL and returns IP to host",
            rt=0.26,
        )
        cache_card = make_cache_card(ttl_frac=0.92, highlight=True)
        self.play(FadeIn(cache_card, scale=0.92, run_time=0.30))
        self.send_pill(self.p_loc_tl, self.p_h1, "8: 192.0.2.42", MINT, BG, rt=0.88)

        # Update top query bar to resolved state + checkmark on host 1
        resolved_bar = make_query_bar(resolved=True)
        chk1 = sans("✓", 18, MINT, BOLD).move_to(self.host1_ico.get_center() + np.array([0, 0.06, 0])).set_z_index(BADGE_Z)
        self.play(
            FadeOut(self.query_bar, run_time=0.18),
            FadeIn(resolved_bar, run_time=0.22),
            FadeIn(chk1, run_time=0.22),
        )
        self.query_bar = resolved_bar
        self.wait_until(17.80)

        # ------------------------------------------------------------------
        # 17.8 - 22.0 s : Cache Hit demonstration (2nd host)
        # ------------------------------------------------------------------
        self.swap_phase("CACHE HIT · 0 HIERARCHY HOPS ✓", MINT, rt=0.22)
        self.swap_inspector(
            "Cache hit · 2nd host",
            "from cache",
            MINT,
            "IMMEDIATE REPLY FROM LOCAL DNS CACHE",
            "0 root / TLD / auth queries  →  192.0.2.42  (faster RTT)",
            MINT,
            "Cached entries speed up lookups until TTL expires (best-effort)",
            rt=0.26,
        )

        # Light up 2nd host
        host2_lit_ico = laptop_icon(MINT, "#0d4a3e", 0.86).move_to(HOST2_POS)
        host2_lit_lbl = sans("2nd host (same LAN)", 14, MINT, BOLD).next_to(host2_lit_ico, DOWN, buff=0.14)
        host2_lit_sub = mono("host2.nyu.edu", 11, TEXT).next_to(host2_lit_lbl, DOWN, buff=0.05)
        host2_lit = VGroup(host2_lit_ico, host2_lit_lbl, host2_lit_sub)
        self.play(FadeOut(self.host2_grp, run_time=0.18), FadeIn(host2_lit, run_time=0.22))

        self.send_pill(self.p_h2, self.p_loc_tr, "gaia.cs.umass.edu?", BLUE, BG, rt=0.72)

        # Flash cache card with slightly decayed TTL bar
        cache_hit_card = make_cache_card(ttl_frac=0.68, highlight=True)
        hit_tag = mini_tag("CACHE HIT ✓", MINT).next_to(cache_hit_card, UP, buff=0.12)
        self.play(
            FadeOut(cache_card, run_time=0.12),
            FadeIn(cache_hit_card, run_time=0.16),
            FadeIn(hit_tag, run_time=0.18),
        )
        self.send_pill(self.p_loc_tr, self.p_h2, "192.0.2.42 (cached)", MINT, BG, rt=0.72)
        chk2 = sans("✓", 18, MINT, BOLD).move_to(host2_lit_ico.get_center() + np.array([0, 0.06, 0])).set_z_index(BADGE_Z)
        self.play(FadeIn(chk2, run_time=0.20))
        self.wait_until(22.00)

        # ------------------------------------------------------------------
        # 22.0 - 24.0 s : Seamless loop reset back to frame-0 state
        # ------------------------------------------------------------------
        orig_bar = make_query_bar(resolved=False)
        orig_phase = phase_badge("HIERARCHICAL RESOLUTION", MUTED).move_to([0, 6.00, 0])
        orig_ins = build_inspector_content(
            "DNS Inspector",
            "ready",
            MUTED,
            "SCENARIO (LECTURE 6 · SECTION 2.4)",
            "engineering.nyu.edu  wants IP of  gaia.cs.umass.edu",
            TEXT,
            "Recursive query to local DNS; iterated queries across the hierarchy",
        )
        orig_h2_ico = laptop_icon(MUTED, "#152538", 0.86).move_to(HOST2_POS)
        orig_h2_lbl = sans("2nd host (same LAN)", 14, MUTED, BOLD).next_to(orig_h2_ico, DOWN, buff=0.14)
        orig_h2_sub = mono("host2.nyu.edu", 11, "#6b7790").next_to(orig_h2_lbl, DOWN, buff=0.05)
        orig_h2 = VGroup(orig_h2_ico, orig_h2_lbl, orig_h2_sub)

        # Sequential reset (no crossfade): fade the old state fully out first,
        # then fade the clean idle state in, so no double-exposed text appears.
        self.play(
            FadeOut(cache_hit_card),
            FadeOut(hit_tag),
            FadeOut(chk1),
            FadeOut(chk2),
            FadeOut(host2_lit),
            FadeOut(self.query_bar),
            FadeOut(self.phase),
            FadeOut(self.inspector),
            run_time=0.40,
        )
        self.play(
            FadeIn(orig_h2),
            FadeIn(orig_bar),
            FadeIn(orig_phase),
            FadeIn(orig_ins),
            run_time=0.40,
        )
        self.query_bar = orig_bar
        self.phase = orig_phase
        self.inspector = orig_ins
        self.host2_grp = orig_h2
        self.wait_until(TOTAL_DURATION)
