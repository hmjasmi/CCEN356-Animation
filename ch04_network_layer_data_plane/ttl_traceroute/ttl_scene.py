"""
TTL & Traceroute - Manim Community animation for Hamad Yahya's CCEN 356
Computer Networks course (Round 2, D).

Bridges Chapter 4 (Lecture 14, slide 4 "4.3.1 IP Datagram format":
"time to live", "TTL: remaining max hops (decremented at each router)")
and Chapter 1 (Lecture 3, slides 11-12 "1.4.3 Real Internet delays and routes":
traceroute program, 3 probes, time-to-live field value of i).

All on-screen wording is taken from those slides and their speaker notes.
Strict sequential FadeOut -> FadeIn for every text/badge/chip change
(text swaps use sequential fades only).

Render:
    /workspace/arp-manim/.venv/bin/manim -r 1080,1920 --fps 30 --format mp4 ttl_scene.py TTLScene
"""

from manim import *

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

BOX_Z = 12
LABEL_Z = 18
PKT_Z = 40

TOTAL_DURATION = 24.0
CARD_Y = -5.60
CARD_W = 8.30
CARD_H = 3.05

# Header diagram geometry
HDR_X0 = -0.80
HDR_W = 5.00
U = HDR_W / 32.0
HDR_TOP = 5.40
ROW_H = 0.42

# Path geometry
PATH_Y = -1.75
NODE_X = {"src": -3.60, "r1": -1.80, "r2": 0.00, "r3": 1.80, "dst": 3.60}
ROUTER_NAMES = {"r1": "router 1", "r2": "router 2", "r3": "router 3"}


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
    return VGroup(bg, lab).move_to([0, 6.00, 0])


def two_line(lines, size, color):
    g = VGroup(*[sans(s, size, color) for s in lines]).arrange(DOWN, buff=0.05)
    return g


def build_inspector(step_title, title_color, badge_text, badge_color, mid_lines, caption):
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

    mid_group = VGroup()
    for text, sz, col, is_mono, wt in mid_lines:
        m = mono(text, sz, col, wt) if is_mono else sans(text, sz, col, wt)
        if m.width > CARD_W - 0.64:
            m.scale((CARD_W - 0.64) / m.width)
        m.set_z_index(LABEL_Z + 1)
        mid_group.add(m)
    mid_group.arrange(DOWN, buff=0.15)
    mid_group.move_to([0, CARD_Y - 0.04, 0])

    cap = sans(caption, 14, MUTED)
    if cap.width > CARD_W - 0.60:
        cap.scale((CARD_W - 0.60) / cap.width)
    cap.move_to([0, CARD_Y - CARD_H / 2 + 0.36, 0])
    cap.set_z_index(LABEL_Z + 1)

    return VGroup(hdr, b_bg, b_lab, mid_group, cap)


def chip(text, color, pos, size=13):
    t = mono(text, size, BG, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.12, width=t.width + 0.30, height=0.36,
        stroke_width=0, fill_color=color, fill_opacity=1.0,
    )
    t.move_to(bg)
    g = VGroup(bg, t).move_to(pos)
    bg.set_z_index(PKT_Z - 2)
    t.set_z_index(PKT_Z - 1)
    return g


class TTLScene(Scene):
    # ------------------------------------------------------------------ utils
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_many(self, pairs, fade_out_t=0.08, fade_in_t=0.10):
        """Strict sequential FadeOut(all old) -> FadeIn(all new). Sequential fades only."""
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

    # ------------------------------------------------------------- builders
    def ttl_cell_box(self):
        return [HDR_X0, HDR_X0 + 8 * U, HDR_TOP - 3 * ROW_H, HDR_TOP - 2 * ROW_H]

    def make_ttl_value(self, value, color):
        x0, x1, y0, y1 = self.ttl_cell_box()
        t = mono(str(value), 22, color, BOLD).move_to([x1 - 0.36, (y0 + y1) / 2, 0])
        t.set_z_index(LABEL_Z + 2)
        return t

    def make_packet(self, values, color):
        """A probe = small stack of packets (3 probes per router, Lecture 3 slide 11)."""
        w, h = 0.92, 0.46
        back2 = RoundedRectangle(corner_radius=0.08, width=w, height=h, stroke_color=color,
                                 stroke_width=1.4, fill_color=PANEL_FILL, fill_opacity=1.0).shift(UP * 0.12 + RIGHT * 0.12)
        back1 = RoundedRectangle(corner_radius=0.08, width=w, height=h, stroke_color=color,
                                 stroke_width=1.6, fill_color=PANEL_FILL, fill_opacity=1.0).shift(UP * 0.06 + RIGHT * 0.06)
        front = RoundedRectangle(corner_radius=0.08, width=w, height=h, stroke_color=color,
                                 stroke_width=2.4, fill_color="#101c31", fill_opacity=1.0)
        lab = mono("TTL " + str(values), 13, color, BOLD).move_to(front)
        for m in (back2, back1, front):
            m.set_z_index(PKT_Z)
        lab.set_z_index(PKT_Z + 1)
        g = VGroup(back2, back1, front, lab)
        g.ttl_label = lab
        g.front = front
        return g

    def make_reply(self, pos):
        t = mono("reply", 12, BG, BOLD)
        bg = RoundedRectangle(corner_radius=0.10, width=t.width + 0.26, height=0.34,
                              stroke_width=0, fill_color=MINT, fill_opacity=1.0)
        t.move_to(bg)
        g = VGroup(bg, t).move_to(pos)
        bg.set_z_index(PKT_Z)
        t.set_z_index(PKT_Z + 1)
        return g

    # ---------------------------------------------------------- static frame
    def build_header(self):
        cells = VGroup()
        labels = VGroup()

        def cell(c0, c1, row, lines, hl=False):
            x0 = HDR_X0 + c0 * U
            x1 = HDR_X0 + c1 * U
            y1 = HDR_TOP - row * ROW_H
            y0 = y1 - ROW_H
            r = Rectangle(width=x1 - x0, height=ROW_H,
                          stroke_color=AMBER if hl else SLATE, stroke_width=2.6 if hl else 1.4,
                          fill_color="#2a2208" if hl else PANEL_FILL, fill_opacity=1.0)
            r.move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
            r.set_z_index(BOX_Z + (2 if hl else 0))
            cells.add(r)
            if lines:
                if len(lines) == 1:
                    t = sans(lines[0], 12, TEXT).move_to(r)
                else:
                    t = two_line(lines, 10.5, AMBER if hl else TEXT).move_to(r)
                if t.width > (x1 - x0) - 0.10:
                    t.scale(((x1 - x0) - 0.10) / t.width)
                t.set_z_index(LABEL_Z)
                labels.add(t)
            return r

        cell(0, 4, 0, ["ver"])
        cell(4, 8, 0, ["head.", "len"])
        cell(8, 16, 0, ["type of", "service"])
        cell(16, 32, 0, ["length"])
        cell(0, 16, 1, ["16-bit identifier"])
        cell(16, 19, 1, ["flgs"])
        cell(19, 32, 1, ["fragment", "offset"])
        self.ttl_cell = cell(0, 8, 2, None, hl=True)
        cell(8, 16, 2, ["upper", "layer"])
        cell(16, 32, 2, ["header", "checksum"])
        cell(0, 32, 3, ["source IP address"])
        cell(0, 32, 4, ["destination IP address"])
        cell(0, 32, 5, ["options (if any)"])
        pay = Rectangle(width=HDR_W, height=0.80, stroke_color=SLATE, stroke_width=1.4,
                        fill_color=PANEL_FILL, fill_opacity=1.0)
        pay.move_to([HDR_X0 + HDR_W / 2, HDR_TOP - 6 * ROW_H - 0.40, 0])
        pay.set_z_index(BOX_Z)
        cells.add(pay)
        pt = two_line(["payload data"], 12, MUTED).move_to(pay)
        pt.set_z_index(LABEL_Z)
        labels.add(pt)

        # "time to live" label on the left of the TTL cell; live TTL value on the right
        x0, x1, y0, y1 = self.ttl_cell_box()
        tl = two_line(["time to", "live"], 9.5, AMBER)
        tl.scale(0.90)
        tl.move_to([x0 + 0.40, (y0 + y1) / 2, 0])
        tl.set_z_index(LABEL_Z + 1)
        labels.add(tl)

        title = sans("IP datagram format", 15, TEXT, BOLD).move_to([HDR_X0 + HDR_W / 2, HDR_TOP + 0.24, 0])
        title.set_z_index(LABEL_Z)

        # left callout: TTL: remaining max hops (decremented at each router)
        c1 = sans("TTL: remaining max hops", 13, AMBER, BOLD)
        c2 = sans("(decremented at each router)", 12.5, AMBER)
        call = VGroup(c1, c2).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        call.move_to([-4.30, (y0 + y1) / 2 + 0.05, 0], aligned_edge=LEFT)
        call.set_z_index(LABEL_Z)
        lead = Line([call.get_right()[0] + 0.08, (y0 + y1) / 2, 0], [x0 - 0.04, (y0 + y1) / 2, 0],
                    stroke_color=CORAL, stroke_width=1.8)
        lead.set_z_index(LABEL_Z)

        self.hdr_group = VGroup(cells, labels, title, call, lead)
        self.ttl_value = self.make_ttl_value(3, AMBER)

    def build_path(self):
        g = VGroup()
        self.links = {}
        order = ["src", "r1", "r2", "r3", "dst"]
        for a, b in zip(order, order[1:]):
            ln = Line([NODE_X[a] + 0.42, PATH_Y, 0], [NODE_X[b] - 0.42, PATH_Y, 0],
                      stroke_color=SLATE, stroke_width=4.0)
            ln.set_z_index(6)
            g.add(ln)
            self.links[(a, b)] = ln

        # source
        s = RoundedRectangle(corner_radius=0.12, width=0.84, height=0.66, stroke_color=BLUE,
                             stroke_width=2.2, fill_color="#0b233a", fill_opacity=1.0).move_to([NODE_X["src"], PATH_Y, 0])
        sl = sans("source", 12, BLUE, BOLD).move_to([NODE_X["src"], PATH_Y - 0.62, 0])
        # destination
        d = RoundedRectangle(corner_radius=0.12, width=0.84, height=0.66, stroke_color=TEAL,
                             stroke_width=2.2, fill_color="#0a2026", fill_opacity=1.0).move_to([NODE_X["dst"], PATH_Y, 0])
        dl = sans("destination", 12, TEAL, BOLD).move_to([NODE_X["dst"], PATH_Y - 0.62, 0])
        for m in (s, d):
            m.set_z_index(BOX_Z)
        for m in (sl, dl):
            m.set_z_index(LABEL_Z)
        g.add(s, sl, d, dl)

        self.routers = {}
        self.router_rings = {}
        for k in ("r1", "r2", "r3"):
            c = Circle(radius=0.38, stroke_color=MUTED, stroke_width=2.2,
                       fill_color=PANEL_FILL, fill_opacity=1.0).move_to([NODE_X[k], PATH_Y, 0])
            c.set_z_index(BOX_Z)
            glyph = mono(k.upper(), 15, TEXT, BOLD).move_to(c)
            glyph.set_z_index(BOX_Z + 1)
            lab = sans(ROUTER_NAMES[k], 12, MUTED).move_to([NODE_X[k], PATH_Y - 0.62, 0])
            lab.set_z_index(LABEL_Z)
            ring = Circle(radius=0.50, stroke_color=AMBER, stroke_width=3.0).move_to(c)
            ring.set_z_index(BOX_Z + 2)
            self.routers[k] = VGroup(c, glyph, lab)
            self.router_rings[k] = ring
            g.add(c, glyph, lab)

        # lane guides for probes (upper) and replies (lower)
        up = DashedLine([-3.60, PATH_Y + 0.92, 0], [3.60, PATH_Y + 0.92, 0], stroke_color=SLATE,
                        stroke_width=1.2, dash_length=0.10).set_opacity(0.55)
        dn = DashedLine([-3.60, PATH_Y - 1.02, 0], [3.60, PATH_Y - 1.02, 0], stroke_color=SLATE,
                        stroke_width=1.2, dash_length=0.10).set_opacity(0.55)
        for m in (up, dn):
            m.set_z_index(4)
        g.add(up, dn)
        self.path_group = g

    def build_static_frame(self):
        self.title = sans("TTL & TRACEROUTE", 38, AMBER, BOLD).move_to([0, 7.20, 0])
        self.subtitle = sans("time-to-live field  ·  decremented at each router", 16, MUTED).move_to([0, 6.62, 0])
        self.phase = phase_badge("IP DATAGRAM  ·  TIME TO LIVE", MUTED)

        self.build_header()
        self.build_path()

        # chips under each router: TTL after decrement / drop status
        self.chips = {k: None for k in ("r1", "r2", "r3")}

        # measurement table (right side under header) -- built later
        self.table = None
        self.table_rows = {1: None, 2: None, 3: None}

        self.card_bg = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=2.0,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0])
        self.card_bg.set_z_index(BOX_Z)

        self.inspector = build_inspector(
            "IP DATAGRAM FORMAT", AMBER, "TTL", AMBER,
            [
                ("TTL: remaining max hops (decremented at each router)", 15, TEXT, False, BOLD),
                ("time-to-live (TTL) field: datagrams do not circulate forever", 13.5, MUTED, False, NORMAL),
            ],
            "Lecture 14 · Section 4.3.1 · IP datagram format",
        )

        prog_y = -7.60
        self.prog_track = Rectangle(width=CARD_W, height=0.08, stroke_width=0,
                                    fill_color=SLATE, fill_opacity=0.75).move_to([0, prog_y, 0])
        self.prog_track.set_z_index(BOX_Z)
        self.prog_fill = always_redraw(
            lambda: Rectangle(
                width=max(0.02, CARD_W * min(1.0, self.renderer.time / TOTAL_DURATION)),
                height=0.08, stroke_width=0, fill_color=AMBER, fill_opacity=1.0,
            ).move_to([-CARD_W / 2, prog_y, 0], aligned_edge=LEFT).set_z_index(BOX_Z + 1)
        )

        self.packet = None
        self.reply = None
        self.drop_mark = None
        self.timer = None

        self.add(
            self.title, self.subtitle, self.phase,
            self.hdr_group, self.ttl_value,
            self.path_group,
            self.card_bg, self.inspector,
            self.prog_track, self.prog_fill,
        )

    # -------------------------------------------------------------- actions
    LANE_OUT = PATH_Y + 0.92
    LANE_BACK = PATH_Y - 1.02

    def set_ttl_header(self, value, color):
        self.swap_many([("ttl_value", self.make_ttl_value(value, color))], 0.06, 0.08)

    def set_packet_ttl(self, value, color):
        old = self.packet.ttl_label
        new = mono("TTL " + str(value), 13, color, BOLD).move_to(self.packet.front)
        new.set_z_index(PKT_Z + 1)
        self.play(FadeOut(old, run_time=0.06), self.packet.front.animate.set_stroke(color), run_time=0.08)
        self.remove(old)
        self.packet.remove(old)
        self.packet.add(new)
        self.packet.ttl_label = new
        self.play(FadeIn(new, run_time=0.08))

    def set_chip(self, k, text, color):
        self.swap_many_chips(k, chip(text, color, [NODE_X[k], PATH_Y - 1.02, 0]) if text else None)

    def swap_many_chips(self, k, new):
        old = self.chips[k]
        if old is not None:
            self.play(FadeOut(old, run_time=0.06))
            self.remove(old)
        self.chips[k] = new
        if new is not None:
            self.play(FadeIn(new, run_time=0.08))

    def move_packet_to(self, x, run_time=0.45):
        self.play(self.packet.animate.move_to([x, self.LANE_OUT, 0]), run_time=run_time, rate_func=smooth)

    # ------------------------------------------------------------ construct
    def construct(self):
        self.build_static_frame()
        self.wait_until(0.80)

        # =============== PART 1: TTL decremented at each router (0.8 - 8.6 s)
        # send a datagram with TTL 3 from the source
        self.packet = self.make_packet(3, AMBER).move_to([NODE_X["src"], self.LANE_OUT, 0])
        self.play(FadeIn(self.packet, run_time=0.25))
        self.wait_until(1.60)

        self.move_packet_to(NODE_X["r1"], 0.55)
        self.play(FadeIn(self.router_rings["r1"], run_time=0.12))
        self.set_packet_ttl(2, AMBER)
        self.set_ttl_header(2, AMBER)
        self.set_chip("r1", "TTL 3 → 2", AMBER)
        self.play(FadeOut(self.router_rings["r1"], run_time=0.12))
        self.wait_until(3.30)

        self.move_packet_to(NODE_X["r2"], 0.55)
        self.play(FadeIn(self.router_rings["r2"], run_time=0.12))
        self.set_packet_ttl(1, AMBER)
        self.set_ttl_header(1, AMBER)
        self.set_chip("r2", "TTL 2 → 1", AMBER)
        self.play(FadeOut(self.router_rings["r2"], run_time=0.12))
        self.wait_until(5.00)

        self.move_packet_to(NODE_X["r3"], 0.55)
        self.play(FadeIn(self.router_rings["r3"], run_time=0.12))
        self.set_packet_ttl(0, CORAL)
        self.set_ttl_header(0, CORAL)
        self.set_chip("r3", "TTL 1 → 0", CORAL)
        # TTL reaches 0: router must drop that datagram
        dm_t = mono("dropped", 12, BG, BOLD)
        dm_b = RoundedRectangle(corner_radius=0.10, width=dm_t.width + 0.28, height=0.34,
                                stroke_width=0, fill_color=CORAL, fill_opacity=1.0)
        dm_t.move_to(dm_b)
        self.drop_mark = VGroup(dm_b, dm_t).move_to([NODE_X["r3"], self.LANE_OUT, 0])
        dm_b.set_z_index(PKT_Z + 2)
        dm_t.set_z_index(PKT_Z + 3)
        self.play(FadeOut(self.packet, run_time=0.14))
        self.remove(self.packet)
        self.play(FadeIn(self.drop_mark, run_time=0.14),
                  self.router_rings["r3"].animate.set_stroke(CORAL), run_time=0.14)
        self.swap_many([("inspector", build_inspector(
            "TIME-TO-LIVE (TTL) FIELD", CORAL, "TTL 0", CORAL,
            [
                ("decremented by one each time the datagram is processed by a router", 14, TEXT, False, BOLD),
                ("TTL reaches 0  →  a router must drop that datagram", 14, CORAL, False, BOLD),
                ("datagrams do not circulate forever (e.g., a long-lived routing loop)", 13, MUTED, False, NORMAL),
            ],
            "Lecture 14 · Section 4.3.1 · IP datagram format (notes)",
        ))])
        self.wait_until(8.30)

        # =============== PART 2: traceroute (8.3 - 21.6 s)
        outs = [self.drop_mark, self.router_rings["r3"]] + [c for c in self.chips.values() if c is not None]
        self.play(*[FadeOut(m, run_time=0.25) for m in outs])
        self.remove(*outs)
        self.drop_mark = None
        for k in self.chips:
            self.chips[k] = None
        self.swap_many([
            ("phase", phase_badge("TRACEROUTE  ·  “REAL” INTERNET DELAYS AND ROUTES", BLUE)),
            ("ttl_value", self.make_ttl_value("i", BLUE)),
            ("inspector", build_inspector(
                "TRACEROUTE PROGRAM", BLUE, "3 probes", BLUE,
                [
                    ("provides delay measurement from source to router", 14.5, TEXT, False, BOLD),
                    ("along end-end Internet path towards destination", 14.5, TEXT, False, BOLD),
                    ("For all i:  sends three packets  ·  time-to-live field value of i", 13, MUTED, False, NORMAL),
                ],
                "Lecture 3 · Section 1.4.3 · “Real” Internet delays and routes",
            )),
        ], 0.12, 0.14)
        self.wait_until(10.00)

        results = {
            1: ("1.899 ms", "3.266 ms", "3.280 ms"),
            2: ("1.296 ms", "1.276 ms", "1.245 ms"),
            3: ("2.237 ms", "2.217 ms", "2.187 ms"),
        }
        starts = {1: 10.00, 2: 13.60, 3: 17.20}
        for i in (1, 2, 3):
            k = f"r{i}"
            t0 = starts[i]
            self.wait_until(t0)
            # probes with time-to-live field value of i
            self.packet = self.make_packet(i, BLUE).move_to([NODE_X["src"], self.LANE_OUT, 0])
            self.set_ttl_header(i, BLUE)
            self.play(FadeIn(self.packet, run_time=0.16))
            # travel, decrementing at each router on the way
            prev_ttl = i
            for j in range(1, i + 1):
                rj = f"r{j}"
                self.move_packet_to(NODE_X[rj], 0.42 if i == 1 else 0.36)
                new_ttl = prev_ttl - 1
                self.play(FadeIn(self.router_rings[rj], run_time=0.08))
                self.set_packet_ttl(new_ttl, CORAL if new_ttl == 0 else BLUE)
                prev_ttl = new_ttl
                if j < i:
                    self.play(FadeOut(self.router_rings[rj], run_time=0.08))
            # TTL hits 0 at router i: datagram dropped, router i will return packets to sender
            self.play(FadeOut(self.packet, run_time=0.10))
            self.remove(self.packet)
            self.swap_many([("inspector", build_inspector(
                f"TRACEROUTE  ·  i = {i}", BLUE, f"TTL = {i}", BLUE,
                [
                    (f"three packets reach router {i}  (time-to-live field value of {i})", 14, TEXT, False, BOLD),
                    (f"TTL reaches 0 at router {i}  →  router must drop that datagram", 13.5, CORAL, False, NORMAL),
                    (f"router {i} will return packets to sender", 14.5, MINT, False, BOLD),
                ],
                "Lecture 3 · Section 1.4.3 · “Real” Internet delays and routes",
            ))], 0.07, 0.09)
            self.reply = self.make_reply([NODE_X[k], self.LANE_BACK, 0])
            self.play(FadeIn(self.reply, run_time=0.12))
            self.play(self.reply.animate.move_to([NODE_X["src"], self.LANE_BACK, 0]),
                      run_time=0.40 + 0.12 * i, rate_func=smooth)
            self.play(FadeOut(self.reply, run_time=0.10), FadeOut(self.router_rings[k], run_time=0.10))
            self.remove(self.reply)
            self.reply = None
            # sender measures time interval between transmission and reply
            self.add_table_row(i, results[i])
            self.swap_many([("inspector", build_inspector(
                f"TRACEROUTE  ·  i = {i}", MINT, f"router {i}", MINT,
                [
                    ("sender measures time interval between transmission and reply", 14.5, TEXT, False, BOLD),
                    ("   ".join(results[i]), 17, MINT, True, BOLD),
                    ("3 probes  ·  3 delay measurements", 13, MUTED, False, NORMAL),
                ],
                "Lecture 3 · Section 1.4.3 · Real Internet delays and routes",
            ))], 0.07, 0.09)
            self.wait_until(t0 + (3.40 if i < 3 else 3.20))

        # summary hold
        self.wait_until(20.60)
        self.swap_many([("inspector", build_inspector(
            "TRACEROUTE PROGRAM", AMBER, "3 probes/hop", AMBER,
            [
                ("provides delay measurement from source to router", 14.5, TEXT, False, BOLD),
                ("along end-end Internet path towards destination", 14.5, TEXT, False, BOLD),
                ("TTL: remaining max hops (decremented at each router)", 13, AMBER, False, NORMAL),
            ],
            "Lecture 3 · 1.4.3  ·  Lecture 14 · 4.3.1",
        ))], 0.08, 0.10)
        self.wait_until(21.90)

        # =============== RESET to the opening frame (seamless loop)
        self.swap_many([
            ("phase", phase_badge("IP DATAGRAM  ·  TIME TO LIVE", MUTED)),
            ("ttl_value", self.make_ttl_value(3, AMBER)),
            ("inspector", build_inspector(
                "IP DATAGRAM FORMAT", AMBER, "TTL", AMBER,
                [
                    ("TTL: remaining max hops (decremented at each router)", 15, TEXT, False, BOLD),
                    ("time-to-live (TTL) field: datagrams do not circulate forever", 13.5, MUTED, False, NORMAL),
                ],
                "Lecture 14 · Section 4.3.1 · IP datagram format",
            )),
        ], 0.14, 0.16)
        outs = [self.table] + [r for r in self.table_rows.values() if r is not None]
        self.play(*[FadeOut(m, run_time=0.30) for m in outs])
        self.remove(*outs)
        self.table = None
        for r in self.table_rows:
            self.table_rows[r] = None
        self.wait_until(TOTAL_DURATION)

    # ----------------------------------------------------------- table
    TX = [-2.45, -0.95, 0.75, 2.45]  # columns: hop, m1, m2, m3
    TY0 = 1.12
    TDY = 0.44

    def add_table_row(self, i, vals):
        if self.table is None:
            box = RoundedRectangle(corner_radius=0.14, width=7.60, height=2.12, stroke_color=SLATE,
                                   stroke_width=1.6, fill_color=PANEL_FILL, fill_opacity=0.96)
            box.move_to([0.0, 0.84, 0])
            box.set_z_index(BOX_Z)
            hd = sans("traceroute:  gaia.cs.umass.edu → University of Sorbonne, Paris", 12.5, BLUE, BOLD)
            if hd.width > 7.0:
                hd.scale(7.0 / hd.width)
            hd.move_to([0.0, 1.66, 0])
            hd.set_z_index(LABEL_Z)
            cols = VGroup()
            for x, c in zip(self.TX, ["hop", "probe 1", "probe 2", "probe 3"]):
                t = sans(c, 11, MUTED).move_to([x, 1.34, 0])
                t.set_z_index(LABEL_Z)
                cols.add(t)
            hd = VGroup(hd, cols)
            self.table = VGroup(box, hd)
            self.play(FadeIn(self.table, run_time=0.12))
        y = self.TY0 - i * self.TDY + 0.02
        row = VGroup()
        cells = [str(i)] + list(vals)
        for x, c in zip(self.TX, cells):
            t = mono(c, 13, MUTED if x == self.TX[0] else MINT, BOLD if x != self.TX[0] else NORMAL)
            t.move_to([x, y, 0])
            t.set_z_index(LABEL_Z)
            row.add(t)
        self.table_rows[i] = row
        self.play(FadeIn(row, run_time=0.14))
