"""
NAT: network address translation - Manim Community animation for Hamad Yahya's
CCEN 356 Computer Networks course (Chapter 4, Lecture 14, Section 4.3.3,
slides 22-27 / Network Layer: 4-51 .. 4-56).

All on-screen wording and addresses follow Lecture 14 slides 22-25 (the
4-step example on slide 25, implementation bullets on slide 24).

Visually consistent with /workspace/ch4-subnet-manim/subnet_scene.py and
/workspace/arp-manim/arp_scene.py (9:16 vertical, 1080x1920, 30 fps,
dark #070f1d palette, Inter + JetBrains Mono, no LaTeX).
No morphing transitions: every text / chip / badge change is a
sequential FadeOut -> FadeIn.

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 nat_scene.py NATScene
"""

from manim import *
import numpy as np

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_color = "#070f1d"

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

LINE_Z = 8
BOX_Z = 12
LABEL_Z = 18
PKT_Z = 40

CARD_Y = -5.60
CARD_W = 8.30
CARD_H = 3.05
TOTAL_DURATION = 24.0

# Slide addresses (Lecture 14 s25)
HOST_LAN = "10.0.0.1, 3345"
NAT_WAN = "138.76.29.7, 5001"
REMOTE = "128.119.40.186, 80"

# Topology geometry
LAN_BOX = dict(x=0.0, y=4.85, w=8.30, h=2.30)       # y 3.70 .. 6.00
HOSTS = {"10.0.0.1": -2.55, "10.0.0.2": 0.0, "10.0.0.3": 2.55}
HOST_Y = 5.28
ROUTER = np.array([0.0, 1.55, 0.0])
ROUTER_W, ROUTER_H = 2.30, 0.96
SERVER = dict(x=0.0, y=-1.50, w=3.30, h=0.86)

# Packet chip parking spots
P_HOST = np.array([-2.30, 2.72, 0.0])     # LAN side, left of vertical link
P_OUT = np.array([-2.30, 0.02, 0.0])      # rest of Internet, left of link
P_IN = np.array([2.30, 0.02, 0.0])        # rest of Internet, right of link
P_BACK = np.array([2.30, 2.72, 0.0])      # LAN side, right of link

# Table geometry
TBL_TOP = -2.22
TBL_W = 7.60
ROW_H = 0.46
HDR_H = 0.42
TITLE_H = 0.46


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


def fit(m, max_w):
    if m.width > max_w:
        m.scale(max_w / m.width)
    return m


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
    return VGroup(bg, lab).move_to([0, 6.46, 0])


def step_circle(n, color, pos):
    c = Circle(radius=0.21, stroke_color=color, stroke_width=2.4,
               fill_color=BG, fill_opacity=1.0).move_to(pos)
    t = sans(str(n), 15, color, BOLD).move_to(pos)
    c.set_z_index(PKT_Z - 2)
    t.set_z_index(PKT_Z - 1)
    return VGroup(c, t)


def datagram(src, dst, color, pos, src_color=None, dst_color=None):
    """Datagram chip showing the slide's 'S:' / 'D:' address fields."""
    w, h = 3.70, 0.78
    box = RoundedRectangle(
        corner_radius=0.12, width=w, height=h,
        stroke_color=color, stroke_width=2.2,
        fill_color="#0d1a2e", fill_opacity=1.0,
    )
    s = mono("S: " + src, 15, src_color or TEXT, BOLD)
    d = mono("D: " + dst, 15, dst_color or TEXT, BOLD)
    fit(s, w - 0.36)
    fit(d, w - 0.36)
    s.move_to(box.get_center() + UP * 0.17, aligned_edge=LEFT).align_to(box.get_left() + RIGHT * 0.18, LEFT)
    d.move_to(box.get_center() + DOWN * 0.17, aligned_edge=LEFT).align_to(box.get_left() + RIGHT * 0.18, LEFT)
    box.set_z_index(PKT_Z)
    s.set_z_index(PKT_Z + 1)
    d.set_z_index(PKT_Z + 1)
    g = VGroup(box, s, d).move_to(pos)
    g.box = box
    return g


def table_row(wan, lan, y, color=TEXT, highlight=False, hl_color=AMBER):
    cells = VGroup()
    bg = Rectangle(
        width=TBL_W - 0.06, height=ROW_H - 0.04, stroke_width=0,
        fill_color=hl_color if highlight else PANEL_FILL,
        fill_opacity=0.16 if highlight else 0.0,
    ).move_to([0, y, 0])
    bg.set_z_index(BOX_Z + 1)
    a = mono(wan, 16, color, BOLD).move_to([-TBL_W / 4, y, 0])
    b = mono(lan, 16, color, BOLD).move_to([TBL_W / 4, y, 0])
    a.set_z_index(LABEL_Z + 1)
    b.set_z_index(LABEL_Z + 1)
    cells.add(bg, a, b)
    return cells


def build_inspector_content(step_title, title_color, badge_text, badge_color, mid_lines, caption):
    card_top = CARD_Y + CARD_H / 2
    card_left = -CARD_W / 2
    card_right = CARD_W / 2

    hdr = sans(step_title, 16, title_color, BOLD)
    fit(hdr, 5.6)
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
        fit(m, CARD_W - 0.64)
        m.set_z_index(LABEL_Z + 1)
        mid_group.add(m)
    mid_group.arrange(DOWN, buff=0.15)
    mid_group.move_to([0, CARD_Y - 0.04, 0])

    cap = sans(caption, 14, MUTED)
    fit(cap, CARD_W - 0.60)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, badge, mid_group, cap)


INTRO_INSPECTOR = dict(
    step_title="NAT: NETWORK ADDRESS TRANSLATION", title_color=BLUE,
    badge_text="4.3.3", badge_color=BLUE,
    mid_lines=[
        ("All devices in local area network (LAN) share just", 14.5, TEXT, False, NORMAL),
        ("one IPv4 address as far as outside world is concerned", 14.5, TEXT, False, NORMAL),
        ("NAT IP address: 138.76.29.7", 15, AMBER, True, BOLD),
    ],
    caption="Lecture 14 · Section 4.3.3 · NAT: network address translation",
)


class NATScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_many(self, pairs, fade_out_t=0.08, fade_in_t=0.10):
        """Sequential FadeOut(all old) -> FadeIn(all new). Never Transform."""
        olds, news = [], []
        for attr, new_mob in pairs:
            old_mob = getattr(self, attr, None)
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

    # ------------------------------------------------------------------
    def build_static_frame(self):
        self.title = sans("NAT: NETWORK ADDRESS TRANSLATION", 30, AMBER, BOLD).move_to([0, 7.45, 0])
        self.subtitle = sans("local network (e.g., home network) 10.0.0/24  ·  rest of Internet", 15, MUTED).move_to([0, 6.92, 0])
        fit(self.subtitle, 8.3)
        self.phase = phase_badge("NAT IP ADDRESS: 138.76.29.7", BLUE)

        # Local network panel (top)
        self.lan_panel = RoundedRectangle(
            corner_radius=0.30, width=LAN_BOX["w"], height=LAN_BOX["h"],
            stroke_color=TEAL, stroke_width=2.0, stroke_opacity=0.8,
            fill_color="#0a1c2a", fill_opacity=0.85,
        ).move_to([LAN_BOX["x"], LAN_BOX["y"], 0]).set_z_index(BG_Z := 3)
        self.lan_label = sans("local network (e.g., home network) 10.0.0/24", 14, TEAL, BOLD)
        self.lan_label.move_to([0, LAN_BOX["y"] + LAN_BOX["h"] / 2 - 0.30, 0]).set_z_index(LABEL_Z)

        self.hosts = {}
        host_mobs = []
        for name, x in HOSTS.items():
            box = RoundedRectangle(
                corner_radius=0.12, width=1.70, height=0.66,
                stroke_color=TEAL, stroke_width=2.0,
                fill_color=PANEL_FILL, fill_opacity=1.0,
            ).move_to([x, HOST_Y, 0]).set_z_index(BOX_Z)
            lab = mono(name, 17, TEXT, BOLD).move_to(box).set_z_index(LABEL_Z)
            self.hosts[name] = box
            host_mobs += [box, lab]
        self.host_mobs = host_mobs

        # Host bus lines inside the LAN
        bus_y = 4.42
        self.lan_bus = VGroup(
            Line([HOSTS["10.0.0.1"], HOST_Y - 0.33, 0], [HOSTS["10.0.0.1"], bus_y, 0]),
            Line([HOSTS["10.0.0.3"], HOST_Y - 0.33, 0], [HOSTS["10.0.0.3"], bus_y, 0]),
            Line([HOSTS["10.0.0.1"], bus_y, 0], [HOSTS["10.0.0.3"], bus_y, 0]),
            Line([0, HOST_Y - 0.33, 0], [0, bus_y, 0]),
        ).set_stroke(TEAL, width=2.0, opacity=0.7).set_z_index(LINE_Z)

        # LAN link from panel down to router, with LAN-side router address
        lan_bottom = LAN_BOX["y"] - LAN_BOX["h"] / 2
        self.link_lan = Line([0, lan_bottom, 0], [0, ROUTER[1] + ROUTER_H / 2, 0],
                             stroke_color=TEAL, stroke_width=3.0, stroke_opacity=0.8).set_z_index(LINE_Z)
        self.lan_side_addr = mono("10.0.0.4", 15, TEAL, BOLD).move_to([-0.30, 3.12, 0], aligned_edge=RIGHT).set_z_index(LABEL_Z)

        # NAT router
        self.router = RoundedRectangle(
            corner_radius=0.46, width=ROUTER_W, height=ROUTER_H,
            stroke_color=AMBER, stroke_width=2.6,
            fill_color="#1d1a10", fill_opacity=1.0,
        ).move_to(ROUTER).set_z_index(BOX_Z)
        self.router_lbl = sans("NAT router", 16, AMBER, BOLD).move_to(ROUTER).set_z_index(LABEL_Z)

        # WAN link from router down to rest of Internet
        self.link_wan = Line([0, ROUTER[1] - ROUTER_H / 2, 0], [0, SERVER["y"] + SERVER["h"] / 2, 0],
                             stroke_color=BLUE, stroke_width=3.0, stroke_opacity=0.8).set_z_index(LINE_Z)
        self.wan_side_addr = mono("138.76.29.7", 15, AMBER, BOLD).move_to([0.22, 0.62, 0], aligned_edge=LEFT).set_z_index(LABEL_Z)

        # rest of Internet + remote server
        self.inet_label = sans("rest of Internet", 14, BLUE, BOLD).move_to([2.75, -1.50, 0]).set_z_index(LABEL_Z)
        self.server = RoundedRectangle(
            corner_radius=0.14, width=SERVER["w"], height=SERVER["h"],
            stroke_color=BLUE, stroke_width=2.2,
            fill_color=PANEL_FILL, fill_opacity=1.0,
        ).move_to([SERVER["x"], SERVER["y"], 0]).set_z_index(BOX_Z)
        self.server_lbl = mono("128.119.40.186, 80", 16, TEXT, BOLD).move_to(self.server).set_z_index(LABEL_Z)

        # NAT translation table
        top = TBL_TOP
        title_y = top - TITLE_H / 2
        hdr_y = top - TITLE_H - HDR_H / 2
        self.row_y = top - TITLE_H - HDR_H - ROW_H / 2
        dots_y = self.row_y - ROW_H
        bottom = top - TITLE_H - HDR_H - 2 * ROW_H
        self.tbl_frame = Rectangle(
            width=TBL_W, height=top - bottom, stroke_color=SLATE, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, (top + bottom) / 2, 0]).set_z_index(BOX_Z)
        lines = VGroup(
            Line([-TBL_W / 2, top - TITLE_H, 0], [TBL_W / 2, top - TITLE_H, 0]),
            Line([-TBL_W / 2, top - TITLE_H - HDR_H, 0], [TBL_W / 2, top - TITLE_H - HDR_H, 0]),
            Line([-TBL_W / 2, self.row_y - ROW_H / 2, 0], [TBL_W / 2, self.row_y - ROW_H / 2, 0]),
            Line([0, top - TITLE_H, 0], [0, bottom, 0]),
        ).set_stroke(SLATE, width=1.6).set_z_index(BOX_Z + 1)
        self.tbl_lines = lines
        self.tbl_title = sans("NAT translation table", 16, TEXT, BOLD).move_to([0, title_y, 0]).set_z_index(LABEL_Z)
        self.tbl_h1 = sans("WAN side addr", 15, AMBER, BOLD).move_to([-TBL_W / 4, hdr_y, 0]).set_z_index(LABEL_Z)
        self.tbl_h2 = sans("LAN side addr", 15, TEAL, BOLD).move_to([TBL_W / 4, hdr_y, 0]).set_z_index(LABEL_Z)
        self.tbl_dots = VGroup(
            mono("……", 16, MUTED).move_to([-TBL_W / 4, dots_y, 0]),
            mono("……", 16, MUTED).move_to([TBL_W / 4, dots_y, 0]),
        ).set_z_index(LABEL_Z)
        self.tbl_empty = None
        self.tbl_entry = None

        # Inspector card
        self.card_bg = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)
        self.inspector = build_inspector_content(**INTRO_INSPECTOR)

        # Flat progress bar
        prog_y = -7.60
        self.prog_track = Rectangle(
            width=CARD_W, height=0.08, stroke_width=0,
            fill_color=SLATE, fill_opacity=0.75,
        ).move_to([0, prog_y, 0]).set_z_index(BOX_Z)
        self.prog_fill = always_redraw(
            lambda: Rectangle(
                width=max(0.02, CARD_W * min(1.0, self.renderer.time / TOTAL_DURATION)),
                height=0.08, stroke_width=0,
                fill_color=AMBER, fill_opacity=1.0,
            ).move_to([-CARD_W / 2, prog_y, 0], aligned_edge=LEFT).set_z_index(BOX_Z + 1)
        )

        self.add(
            self.title, self.subtitle, self.phase,
            self.lan_panel, self.lan_label, *self.host_mobs, self.lan_bus,
            self.link_lan, self.lan_side_addr,
            self.router, self.router_lbl,
            self.link_wan, self.wan_side_addr,
            self.inet_label, self.server, self.server_lbl,
            self.tbl_frame, self.tbl_lines, self.tbl_title, self.tbl_h1, self.tbl_h2, self.tbl_dots,
            self.card_bg, self.inspector,
            self.prog_track, self.prog_fill,
        )

    # ------------------------------------------------------------------
    def construct(self):
        self.build_static_frame()
        h1 = self.hosts["10.0.0.1"]

        # 0.00 - 1.50 s: intro hold
        self.wait_until(1.50)

        # ---------------- STEP 1: host sends datagram ----------------
        self.pkt = datagram(HOST_LAN, REMOTE, TEAL, P_HOST)
        self.num = step_circle(1, CORAL, P_HOST + UP * 0.62 + LEFT * 1.25)
        self.play(
            h1.animate.set_stroke(MINT, width=3.2).set_fill("#0e2a24", opacity=1.0),
            FadeIn(VGroup(self.pkt, self.num)),
            run_time=0.40,
        )
        self.swap_many([
            ("phase", phase_badge("1 · HOST SENDS DATAGRAM", TEAL)),
            ("inspector", build_inspector_content(
                "1: HOST 10.0.0.1 SENDS DATAGRAM", TEAL, "STEP 1", TEAL,
                [
                    ("S: 10.0.0.1, 3345", 16, TEXT, True, BOLD),
                    ("D: 128.119.40.186, 80", 16, TEXT, True, BOLD),
                    ("datagram to 128.119.40.186, 80", 14, MUTED, False, NORMAL),
                ],
                "1: host 10.0.0.1 sends datagram to 128.119.40.186, 80",
            )),
        ])
        self.wait_until(5.00)

        # ---------------- STEP 2: outgoing datagram rewrite ----------------
        # datagram reaches the NAT router: old chip fades, rewritten chip fades in
        self.play(FadeOut(VGroup(self.pkt, self.num), run_time=0.18))
        self.remove(self.pkt, self.num)
        self.play(self.router.animate.set_stroke(AMBER, width=4.0), run_time=0.20)
        self.pkt = datagram(NAT_WAN, REMOTE, AMBER, P_OUT, src_color=AMBER)
        self.num = step_circle(2, CORAL, P_OUT + DOWN * 0.66 + LEFT * 1.25)
        self.play(FadeIn(VGroup(self.pkt, self.num), run_time=0.22))
        # updates table: new row fades in
        self.tbl_entry = table_row(NAT_WAN, HOST_LAN, self.row_y, highlight=True, hl_color=AMBER)
        self.play(FadeIn(self.tbl_entry, run_time=0.30))
        self.swap_many([
            ("phase", phase_badge("2 · OUTGOING DATAGRAMS", AMBER)),
            ("inspector", build_inspector_content(
                "2: NAT ROUTER CHANGES SOURCE ADDRESS", AMBER, "STEP 2", AMBER,
                [
                    ("from 10.0.0.1, 3345  to  138.76.29.7, 5001", 15.5, TEXT, True, BOLD),
                    ("updates table", 15, AMBER, True, BOLD),
                    ("outgoing datagrams: replace (source IP address, port #)", 13.5, MUTED, False, NORMAL),
                    ("with (NAT IP address, new port #)", 13.5, MUTED, False, NORMAL),
                ],
                "remember (in NAT translation table) every translation pair",
            )),
        ])
        self.wait_until(8.20)

        # rewritten datagram leaves toward rest of Internet -> arrives at server
        self.play(
            self.server.animate.set_stroke(BLUE, width=3.4),
            self.tbl_entry[0].animate.set_fill(AMBER, opacity=0.0),
            run_time=0.30,
        )
        self.wait_until(10.00)

        # remote server responds using (NAT IP address, new port #) as destination
        self.play(FadeOut(VGroup(self.pkt, self.num), run_time=0.18))
        self.remove(self.pkt, self.num)
        self.pkt = datagram(REMOTE, NAT_WAN, BLUE, P_IN, dst_color=BLUE)
        self.play(FadeIn(self.pkt, run_time=0.22))
        self.swap_many([
            ("phase", phase_badge("REPLY FROM 128.119.40.186, 80", BLUE)),
            ("inspector", build_inspector_content(
                "REMOTE CLIENTS/SERVERS RESPOND", BLUE, "REPLY", BLUE,
                [
                    ("S: 128.119.40.186, 80", 16, TEXT, True, BOLD),
                    ("D: 138.76.29.7, 5001", 16, BLUE, True, BOLD),
                    ("respond using (NAT IP address, new port #)", 14, MUTED, False, NORMAL),
                    ("as destination address", 14, MUTED, False, NORMAL),
                ],
                "all datagrams leaving LAN have same source NAT IP address: 138.76.29.7",
            )),
        ])
        self.wait_until(13.00)

        # ---------------- STEP 3: reply arrives at NAT router ----------------
        self.play(FadeOut(self.pkt, run_time=0.18))
        self.remove(self.pkt)
        self.pkt = datagram(REMOTE, NAT_WAN, BLUE, P_IN, dst_color=BLUE)
        self.num = step_circle(3, CORAL, P_IN + DOWN * 0.66 + RIGHT * 1.25)
        self.play(
            FadeIn(VGroup(self.pkt, self.num), run_time=0.20),
            self.router.animate.set_stroke(BLUE, width=4.0),
            self.server.animate.set_stroke(BLUE, width=2.2),
        )
        # lookup in NAT translation table: WAN side addr matches
        hl = table_row(NAT_WAN, HOST_LAN, self.row_y, highlight=True, hl_color=BLUE)
        self.play(FadeOut(self.tbl_entry, run_time=0.08))
        self.remove(self.tbl_entry)
        self.tbl_entry = hl
        self.play(FadeIn(self.tbl_entry, run_time=0.12))
        self.swap_many([
            ("phase", phase_badge("3 · REPLY ARRIVES", BLUE)),
            ("inspector", build_inspector_content(
                "3: REPLY ARRIVES", BLUE, "STEP 3", BLUE,
                [
                    ("destination address: 138.76.29.7, 5001", 15.5, BLUE, True, BOLD),
                    ("NAT translation table: WAN side addr 138.76.29.7, 5001", 14, TEXT, True, BOLD),
                    ("→ LAN side addr 10.0.0.1, 3345", 15, TEAL, True, BOLD),
                ],
                "3: reply arrives, destination address: 138.76.29.7, 5001",
            )),
        ])
        self.wait_until(16.50)

        # ---------------- STEP 4: incoming datagram rewrite ----------------
        self.play(FadeOut(VGroup(self.pkt, self.num), run_time=0.18))
        self.remove(self.pkt, self.num)
        self.pkt = datagram(REMOTE, HOST_LAN, MINT, P_BACK, dst_color=MINT)
        self.num = step_circle(4, CORAL, P_BACK + UP * 0.62 + RIGHT * 1.25)
        self.play(
            FadeIn(VGroup(self.pkt, self.num), run_time=0.22),
            self.router.animate.set_stroke(MINT, width=4.0),
        )
        hl2 = table_row(NAT_WAN, HOST_LAN, self.row_y, highlight=True, hl_color=MINT)
        self.play(FadeOut(self.tbl_entry, run_time=0.08))
        self.remove(self.tbl_entry)
        self.tbl_entry = hl2
        self.play(FadeIn(self.tbl_entry, run_time=0.12),
                  h1.animate.set_stroke(MINT, width=3.2))
        self.swap_many([
            ("phase", phase_badge("4 · INCOMING DATAGRAMS", MINT)),
            ("inspector", build_inspector_content(
                "4: INCOMING DATAGRAMS", MINT, "STEP 4", MINT,
                [
                    ("S: 128.119.40.186, 80", 16, TEXT, True, BOLD),
                    ("D: 10.0.0.1, 3345", 16, MINT, True, BOLD),
                    ("replace (NAT IP address, new port #) in destination fields", 13.5, MUTED, False, NORMAL),
                    ("with corresponding (source IP address, port #) stored in NAT table", 13.5, MUTED, False, NORMAL),
                ],
                "incoming datagrams: destination fields  →  10.0.0.1, 3345",
            )),
        ])
        self.wait_until(20.40)

        # ---------------- reset for seamless loop ----------------
        self.play(
            FadeOut(VGroup(self.pkt, self.num, self.tbl_entry), run_time=0.35),
            h1.animate.set_stroke(TEAL, width=2.0).set_fill(PANEL_FILL, opacity=1.0),
            self.router.animate.set_stroke(AMBER, width=2.6),
            run_time=0.35,
        )
        self.remove(self.pkt, self.num, self.tbl_entry)
        self.swap_many([
            ("phase", phase_badge("NAT IP ADDRESS: 138.76.29.7", BLUE)),
            ("inspector", build_inspector_content(**INTRO_INSPECTOR)),
        ])
        self.wait_until(TOTAL_DURATION)
