"""
ARP (Address Resolution Protocol) - Manim Community recreation of the
csstackacademy Instagram Reel, for course animations.

Render (9:16 vertical, 1080x1920, 30 fps):
    manim -r 1080,1920 --fps 30 --format mp4 arp_scene.py ARPScene

The scene is silent; make_audio.py synthesises the 120 BPM chiptune track and
render.sh muxes both into arp_recreation.mp4.

Coordinate system: frame_width = 9, frame_height = 16 units, so 1 unit = 120 px
at 1080x1920. Layout positions were measured from the original Reel frames.
"""

from manim import *

# ----------------------------------------------------------------------------
# Output configuration
# ----------------------------------------------------------------------------
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.frame_rate = 30
config.background_color = "#070f1d"

# ----------------------------------------------------------------------------
# Palette
# ----------------------------------------------------------------------------
BG = "#070f1d"
AMBER = "#fcbe06"        # title, ARP query, broadcast
BLUE = "#36a8f0"         # laptops, DATA
TEAL = "#2da99f"         # ARP response, TTL bar
CORAL = "#f45f44"        # unknown / target / expired
GREEN = "#2ecc71"        # switch
MINT = "#34d399"         # success labels
MUTED = "#a4acbf"        # secondary labels
SLATE = "#253650"        # subtle panel border / links
TEXT = "#f1f5f9"         # primary text
PANEL_FILL = "#0b1526"   # panel fill (slightly lighter than background)
LINK = "#2b3c55"         # network link lines
LINK_DIM = "#22304a"

# Layering
LINK_HL_Z = 5     # coloured link highlight segments
DEVICE_Z = 10     # laptops and switch
PILL_Z = 50       # moving packet pills (label at 51)

SANS = "Inter"
MONO = "JetBrains Mono"

# ----------------------------------------------------------------------------
# Layout (Manim units; derived from the original 1080x1920 frames)
# ----------------------------------------------------------------------------
LAPTOP_A_X = -2.625
LINK_X = -2.625                    # vertical uplink from Laptop A
BOTTOM_XS = (-2.25, 0.0, 2.25)      # .20, .30, .40
LAPTOP_A_Y = 4.50
SWITCH_Y = 1.71
SWITCH_W, SWITCH_H = 1.50, 0.48
BOTTOM_LAPTOP_Y = 0.40
BOX_L, BOX_R, BOX_T, BOX_B = -1.75, 3.64, 3.78, 2.28
CACHE_L, CACHE_R, CACHE_T, CACHE_B = -3.75, 3.75, -1.50, -3.875
SWITCH_LABEL_X = 0.95


def sans(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=SANS, font_size=size, color=color, weight=weight)


def mono(text, size, color=TEXT, weight=NORMAL):
    return Text(text, font=MONO, font_size=size, color=color, weight=weight)


# ----------------------------------------------------------------------------
# Icon builders
# ----------------------------------------------------------------------------
def laptop_icon(letter=None, scale=1.0):
    """Flat laptop: blue screen with light outline, 'A' inside (optional), keyboard base."""
    screen = RoundedRectangle(corner_radius=0.06, width=0.92, height=0.58,
                              stroke_color="#8fd0fb", stroke_width=2.2,
                              fill_color="#0b5f8f", fill_opacity=1.0)
    base = Polygon([-0.50, -0.29, 0], [0.50, -0.29, 0], [0.64, -0.40, 0], [-0.64, -0.40, 0],
                   stroke_color="#8fd0fb", stroke_width=2.0,
                   fill_color="#3b6f9c", fill_opacity=1.0)
    screen.move_to(UP * 0.0)
    base.next_to(screen, DOWN, buff=-0.005)
    icon = VGroup(base, screen)
    if letter:
        lab = sans(letter, 18, TEXT, BOLD).move_to(screen.get_center())
        icon.add(lab)
    icon.scale(scale)
    return icon


def switch_icon():
    """Green switch/rack with two rows of small port LEDs."""
    body = RoundedRectangle(corner_radius=0.07, width=SWITCH_W, height=SWITCH_H,
                            stroke_color="#5ee0b0", stroke_width=2.2,
                            fill_color="#0a6b5e", fill_opacity=1.0)
    leds = VGroup()
    for row, y in enumerate((0.09, -0.09)):
        for i in range(5):
            x = -0.52 + i * 0.26
            leds.add(Rectangle(width=0.12, height=0.07, stroke_width=0,
                               fill_color="#063f38" if (i + row) % 2 == 0 else "#0d8a76",
                               fill_opacity=1.0).move_to([x, y, 0]))
    return VGroup(body, leds).move_to([0, SWITCH_Y, 0])


def pill(text, fill, text_color=BG, w=0.86, h=0.32, size=14):
    box = RoundedRectangle(corner_radius=h / 2, width=w, height=h, stroke_width=0,
                           fill_color=fill, fill_opacity=1.0)
    lab = sans(text, size, text_color, BOLD).move_to(box)
    lab.scale(min(1.0, (w - 0.30) / lab.width))
    grp = VGroup(box, lab)
    # Packets always ride above links (z=0), link highlights (z=5) and devices (z=10).
    box.set_z_index(PILL_Z)
    lab.set_z_index(PILL_Z + 1)
    grp.set_z_index(PILL_Z)
    return grp


def link_polyline(points, color=LINK, width=3.0):
    line = VMobject(stroke_color=color, stroke_width=width)
    line.set_points_as_corners([np.array(p, dtype=float) for p in points])
    line.joint_type = LineJointType.ROUND
    return line


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class ARPScene(Scene):
    # ---- timing helpers -----------------------------------------------------
    def wait_until(self, t):
        """Wait until absolute scene time t (keeps the storyboard beat-locked)."""
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def play_at(self, t, *anims, run_time=0.3, **kw):
        self.wait_until(t)
        self.play(*anims, run_time=run_time, **kw)

    # ---- static diagram -----------------------------------------------------
    def build_static(self):
        self.title = sans("ARP", 42, AMBER, BOLD).move_to([0, 6.61, 0])
        self.subtitle = sans("IPv4 address → MAC address", 18, MUTED).move_to([0, 6.11, 0])

        # Laptop A + labels
        self.laptop_a = laptop_icon("A", scale=1.05).move_to([LAPTOP_A_X, LAPTOP_A_Y, 0])
        la_name = sans("Laptop A", 18, BLUE, BOLD)
        la_ip = mono("192.168.1.10", 17, TEXT, BOLD)
        la_mac = mono("00-00-5E-00-53-0A", 14, MUTED)
        self.la_labels = VGroup(la_name, la_ip, la_mac).arrange(DOWN, aligned_edge=LEFT, buff=0.10)
        self.la_labels.move_to([-1.60, 4.42, 0], aligned_edge=LEFT)

        # Switch
        self.switch = switch_icon()
        self.switch_label = sans("Switch", 17, MUTED).next_to(self.switch, RIGHT, buff=0.18)

        # Bottom laptops
        self.bottom = VGroup()
        self.bottom_ips = []
        macs = ("00-00-5E-00-53-14", "00-00-5E-00-53-1E", "00-00-5E-00-53-28")
        ips = ("192.168.1.20", "192.168.1.30", "192.168.1.40")
        # .40 starts white (loop baseline) and turns coral only when "unknown" appears (~1 s)
        ip_colors = (TEXT, TEXT, TEXT)
        for x, ip, mac, c in zip(BOTTOM_XS, ips, macs, ip_colors):
            icon = laptop_icon(scale=0.98).move_to([x, BOTTOM_LAPTOP_Y, 0])
            ip_t = mono(ip, 17, c, BOLD).move_to([x, -0.22, 0])
            mac_t = mono(mac, 14, MUTED).move_to([x, -0.58, 0])
            self.bottom.add(VGroup(icon, ip_t, mac_t))
            self.bottom_ips.append(ip_t)
        self.target_ip = self.bottom_ips[2]

        # Links: Laptop A -> down -> right -> switch left side; switch bottom -> 3 laptops
        a_bottom = self.laptop_a.get_bottom()[1]
        self.link_up = link_polyline([[LINK_X, a_bottom - 0.02, 0], [LINK_X, SWITCH_Y, 0],
                                      [-SWITCH_W / 2, SWITCH_Y, 0]])
        sw_bottom = SWITCH_Y - SWITCH_H / 2
        top_of_bottom = self.bottom[0][0].get_top()[1]
        self.links_down = VGroup(*[
            link_polyline([[0, sw_bottom, 0], [x, top_of_bottom + 0.02, 0]]) if x != 0 else
            link_polyline([[0, sw_bottom, 0], [0, top_of_bottom + 0.02, 0]])
            for x in BOTTOM_XS])

        # ARP table card
        self.cache_card = RoundedRectangle(
            corner_radius=0.18, width=CACHE_R - CACHE_L, height=CACHE_T - CACHE_B,
            stroke_color="#31425c", stroke_width=2.2, fill_color=PANEL_FILL, fill_opacity=1.0
        ).move_to([(CACHE_L + CACHE_R) / 2, (CACHE_T + CACHE_B) / 2, 0])
        self.cache_title = sans("A's ARP table", 18, BLUE, BOLD)
        self.cache_title.move_to([CACHE_L + 0.30, CACHE_T - 0.36, 0], aligned_edge=LEFT)
        col_ip_x, col_mac_x = -3.25, -0.35
        self.col_ip = sans("IP address", 15, MUTED).move_to([col_ip_x, CACHE_T - 0.86, 0], aligned_edge=LEFT)
        self.col_mac = sans("MAC address", 15, MUTED).move_to([col_mac_x, CACHE_T - 0.86, 0], aligned_edge=LEFT)
        self.col_rule = Line([CACHE_L + 0.22, CACHE_T - 1.10, 0], [CACHE_R - 0.22, CACHE_T - 1.10, 0],
                             stroke_color="#1f2d44", stroke_width=2)
        self.cache_empty = sans("empty", 16, "#6b7790").move_to([0, CACHE_T - 1.60, 0])
        self.row_bg = RoundedRectangle(corner_radius=0.08, width=CACHE_R - CACHE_L - 0.44, height=0.46,
                                       stroke_width=0, fill_color="#0e2a33", fill_opacity=1.0
                                       ).move_to([0, CACHE_T - 1.52, 0])
        self.row_ip = mono("192.168.1.40", 18, TEXT, BOLD).move_to([col_ip_x, CACHE_T - 1.52, 0], aligned_edge=LEFT)
        self.row_mac = mono("00-00-5E-00-53-28", 18, MINT, BOLD).move_to([col_mac_x, CACHE_T - 1.52, 0], aligned_edge=LEFT)
        # TTL column (right side of the row): header + "20 min" ... "0 min" countdown,
        # right-aligned to the TTL bar's right end. Shown only while an entry exists,
        # so the empty baseline (loop point) is unchanged.
        self.ttl_col_right = CACHE_R - 0.30
        self.col_ttl = sans("TTL", 15, MUTED).move_to([self.ttl_col_right, CACHE_T - 0.86, 0], aligned_edge=RIGHT)
        self.ttl_left, self.ttl_right = CACHE_L + 0.30, CACHE_R - 0.30
        self.ttl_y = CACHE_B + 0.34
        self.ttl_track = Line([self.ttl_left, self.ttl_y, 0], [self.ttl_right, self.ttl_y, 0],
                              stroke_color="#1d2c45", stroke_width=7)
        self.ttl = ValueTracker(1.0)

        def ttl_minutes():
            frac = min(1.0, max(0.0, self.ttl.get_value()))
            # Normalise so the bar's 0.03 floor (reached at 18.5 s) reads "0 min".
            return int(round(20.0 * max(0.0, (frac - 0.03) / 0.97)))

        def ttl_label():
            n = ttl_minutes()
            frac = self.ttl.get_value()
            col = TEAL if frac > 0.25 else interpolate_color(ManimColor(CORAL), ManimColor(TEAL), max(frac, 0.0) / 0.25)
            lab = mono(f"{n} min", 16, col, BOLD)
            lab.move_to([self.ttl_col_right, CACHE_T - 1.52, 0], aligned_edge=RIGHT)
            return lab

        self.ttl_label = always_redraw(ttl_label)

        def ttl_bar():
            frac = max(self.ttl.get_value(), 0.0)
            w = (self.ttl_right - self.ttl_left) * frac
            col = TEAL if frac > 0.25 else interpolate_color(ManimColor(CORAL), ManimColor(TEAL), frac / 0.25)
            bar = Line([self.ttl_left, self.ttl_y, 0], [self.ttl_left + max(w, 0.001), self.ttl_y, 0],
                       stroke_color=col, stroke_width=7)
            bar.set_opacity(1.0 if frac > 0.002 else 0.0)
            return bar

        self.ttl_bar = always_redraw(ttl_bar)
        self.cache_row = VGroup(self.row_bg, self.row_ip, self.row_mac)

        for dev in (self.laptop_a, self.switch, self.bottom):
            dev.set_z_index(DEVICE_Z, family=True)
        for lk in (self.link_up, self.links_down):
            lk.set_z_index(0, family=True)

        self.static = VGroup(self.link_up, self.links_down, self.title, self.subtitle, self.laptop_a,
                             self.la_labels, self.switch, self.switch_label, self.bottom,
                             self.cache_card, self.cache_title, self.col_ip, self.col_mac,
                             self.col_rule, self.cache_empty)

    # ---- dynamic message box ------------------------------------------------
    def panel(self, border):
        return RoundedRectangle(corner_radius=0.16, width=BOX_R - BOX_L, height=BOX_T - BOX_B,
                                stroke_color=border, stroke_width=2.6,
                                fill_color=PANEL_FILL, fill_opacity=1.0
                                ).move_to([(BOX_L + BOX_R) / 2, (BOX_T + BOX_B) / 2, 0])

    def data_box(self, mac_text, mac_color, unknown=False):
        frame = self.panel(BLUE)
        x0 = BOX_L + 0.30
        head = sans("DATA", 14, BLUE, BOLD).move_to([x0, BOX_T - 0.27, 0], aligned_edge=LEFT)
        l1 = sans("Destination IP", 16, MUTED).move_to([x0, BOX_T - 0.72, 0], aligned_edge=LEFT)
        v1 = mono("192.168.1.40", 18, TEXT, BOLD).move_to([x0 + 1.95, BOX_T - 0.72, 0], aligned_edge=LEFT)
        l2 = sans("Destination MAC", 16, MUTED).move_to([x0, BOX_T - 1.17, 0], aligned_edge=LEFT)
        v2 = mono(mac_text, 18, mac_color, BOLD).move_to([x0 + 2.15, BOX_T - 1.17, 0], aligned_edge=LEFT)
        grp = VGroup(frame, head, l1, v1, l2, v2)
        if unknown:
            unk = sans("unknown", 16, CORAL, BOLD).next_to(v2, RIGHT, buff=0.28)
            grp.add(unk)
        return grp

    def request_box(self):
        frame = self.panel(AMBER)
        x0 = BOX_L + 0.30
        head = sans("ARP QUERY · broadcast", 14, AMBER, BOLD).move_to([x0, BOX_T - 0.27, 0], aligned_edge=LEFT)
        q = sans("Who has 192.168.1.40?", 20, AMBER, BOLD).move_to([x0, BOX_T - 0.72, 0], aligned_edge=LEFT)
        l2 = sans("Destination MAC", 16, MUTED).move_to([x0, BOX_T - 1.17, 0], aligned_edge=LEFT)
        v2 = mono("FF-FF-FF-FF-FF-FF", 18, TEXT, BOLD).move_to([x0 + 2.15, BOX_T - 1.17, 0], aligned_edge=LEFT)
        return VGroup(frame, head, q, l2, v2)

    def reply_box(self):
        frame = self.panel(TEAL)
        x0 = BOX_L + 0.30
        head = sans("ARP RESPONSE · unicast", 14, MINT, BOLD).move_to([x0, BOX_T - 0.27, 0], aligned_edge=LEFT)
        q = sans("192.168.1.40 is at", 20, TEXT, BOLD).move_to([x0, BOX_T - 0.72, 0], aligned_edge=LEFT)
        v2 = mono("00-00-5E-00-53-28", 18, MINT, BOLD).move_to([x0, BOX_T - 1.17, 0], aligned_edge=LEFT)
        return VGroup(frame, head, q, v2)

    def status(self, text, color):
        """Micro-label centred just above the cache card."""
        return sans(text, 17, color, BOLD).move_to([0, CACHE_T + 0.36, 0])

    def highlight_link(self, points, color):
        hl = link_polyline(points, color=color, width=4.5)
        hl.set_z_index(LINK_HL_Z, family=True)
        return hl

    # ---- packet motion ------------------------------------------------------
    def travel(self, mob, points, run_time, rate_func=linear):
        path = VMobject()
        path.set_points_as_corners([np.array(p, dtype=float) for p in points])
        self.play(MoveAlongPath(mob, path, rate_func=rate_func), run_time=run_time)

    # ---- storyboard ---------------------------------------------------------
    def construct(self):
        self.build_static()
        self.add(self.static)

        a_bottom = self.laptop_a.get_bottom()[1]
        # Start/stop the uplink leg just BELOW Laptop A's base (pill half-height 0.16),
        # so a pill never overlaps the laptop icon.
        up_stop_y = a_bottom - 0.16 - 0.08
        up_path_down = [[LINK_X, up_stop_y, 0], [LINK_X, SWITCH_Y, 0], [-SWITCH_W / 2 - 0.05, SWITCH_Y, 0]]
        up_path_up = list(reversed(up_path_down))
        sw_bottom = SWITCH_Y - SWITCH_H / 2
        laptop_top = self.bottom[0][0].get_top()[1]
        # Pills stop cleanly just ABOVE the laptop top edge (pill half-height 0.16 + gap).
        pill_stop_y = laptop_top + 0.16 + 0.07

        def down_path(i, reverse=False):
            x = BOTTOM_XS[i]
            start = [x * 0.5, sw_bottom - 0.10, 0]
            end = [x, pill_stop_y, 0]
            pts = [start, end]
            return pts[::-1] if reverse else pts

        # 0.0 s - baseline: blue DATA box, destination MAC unknown ("?")
        data0 = self.data_box("?", TEXT)
        self.add(data0)  # visible from frame 0 so the loop point matches the end

        # ~1.0 s - "unknown" flashes coral, target IP already coral
        data_unknown = self.data_box("?", CORAL, unknown=True)
        self.play_at(0.7, ReplacementTransform(data0, data_unknown),
                     self.target_ip.animate.set_color(CORAL),
                     Flash(data_unknown[-1], color=CORAL, flash_radius=0.45, num_lines=10, line_length=0.12),
                     run_time=0.35)
        current_box = data_unknown

        # 2.0 s - "not in table"
        not_in_cache = self.status("not in table", CORAL)
        self.play_at(2.0, FadeIn(not_in_cache, shift=UP * 0.08), run_time=0.3)

        # 3.0 s - morph into ARP QUERY - broadcast
        req = self.request_box()
        self.play_at(3.0, ReplacementTransform(current_box, req), FadeOut(not_in_cache), run_time=0.45)
        current_box = req

        # 4.0 s - amber ARP pill from Laptop A to Switch, uplink lit amber
        p_req = pill("ARP", AMBER).move_to(up_path_down[0])
        hl_up = self.highlight_link(up_path_down, AMBER)
        self.wait_until(4.0)
        self.add(p_req)
        self.play(Create(hl_up), run_time=0.25)
        self.travel(p_req, up_path_down, 0.7)

        # 5.0-6.0 s - "flood": pill splits into three, travelling to .20/.30/.40
        flood = sans("flood", 17, AMBER, BOLD).move_to([2.45, SWITCH_Y, 0])
        flood_pills = [pill("ARP", AMBER).move_to(down_path(i)[0]) for i in range(3)]
        hl_down = VGroup(*[self.highlight_link(down_path(i), AMBER) for i in range(3)])
        self.wait_until(5.0)
        self.play(FadeIn(flood), FadeOut(p_req), FadeOut(hl_up), *[FadeIn(fp) for fp in flood_pills],
                  run_time=0.1)
        for fp in flood_pills:
            self.add(fp)
        paths = []
        for i, fp in enumerate(flood_pills):
            pth = VMobject()
            pth.set_points_as_corners([np.array(p) for p in down_path(i)])
            paths.append(MoveAlongPath(fp, pth))
        self.play(LaggedStart(*[Create(h) for h in hl_down], lag_ratio=0.0), *paths, run_time=0.9)

        # 7.0 s - "not me" / "that's me" + pulsing ring on .40
        self.wait_until(6.9)
        self.play(FadeOut(VGroup(*flood_pills)), FadeOut(hl_down), FadeOut(flood), run_time=0.25)
        not_me = [sans("not me", 16, "#6f7c96").move_to([BOTTOM_XS[i], 1.05, 0]) for i in (0, 1)]
        thats_me = sans("that's me", 16, "#f7a8c4", BOLD).move_to([BOTTOM_XS[2], 1.05, 0])
        # Ellipse sized to frame the laptop icon only: its lower edge stays above the
        # 192.168.1.40 IP label and its upper edge stays below "that's me".
        ring = Ellipse(width=1.62, height=1.02, stroke_color=CORAL, stroke_width=3.5
                       ).move_to(self.bottom[2][0].get_center())
        ring.set_z_index(DEVICE_Z - 1)
        self.play_at(7.15, *[FadeIn(n) for n in not_me], FadeIn(thats_me), Create(ring), run_time=0.3)
        self.play(ring.animate.scale(1.07).set_stroke(opacity=0.55), run_time=0.25, rate_func=there_and_back)

        # 8.0 s - morph into ARP RESPONSE - unicast
        rep = self.reply_box()
        self.play_at(8.0, ReplacementTransform(current_box, rep), run_time=0.45)
        current_box = rep

        # 9.0 s - teal ARP response pill from .40 to Switch
        self.wait_until(8.85)
        self.play(FadeOut(VGroup(*not_me, thats_me, ring)), run_time=0.25)
        p_rep = pill("ARP", TEAL, BG).move_to(down_path(2, reverse=True)[0])
        hl_rep_down = self.highlight_link(down_path(2, reverse=True), TEAL)
        self.wait_until(9.1)
        self.add(p_rep)
        self.play(Create(hl_rep_down), run_time=0.15)
        self.travel(p_rep, down_path(2, reverse=True), 0.6)

        # 10.0 s - "to A's port only": response routed solely up to Laptop A
        to_a = sans("to A's port only", 15, MINT).next_to(self.switch_label, RIGHT, buff=0.25)
        hl_rep_up = self.highlight_link(up_path_up, TEAL)
        self.wait_until(9.9)
        self.play(FadeIn(to_a), FadeOut(hl_rep_down), Create(hl_rep_up), run_time=0.25)
        self.travel(p_rep, up_path_up, 0.75)
        self.play(FadeOut(p_rep), FadeOut(hl_rep_up), FadeOut(to_a), run_time=0.25)

        # 11.0 s - "added to table": table row + full TTL bar
        cached = self.status("added to table", MINT)
        self.ttl.set_value(1.0)
        self.play_at(11.0, FadeIn(cached, shift=UP * 0.08), FadeOut(self.cache_empty),
                     FadeIn(self.cache_row), FadeIn(self.col_ttl), FadeIn(self.ttl_label),
                     FadeIn(self.ttl_track), run_time=0.35)
        self.add(self.ttl_bar)
        # Swap the fading copy for the live countdown label.
        self.remove(self.ttl_label)
        self.add(self.ttl_label)

        # 12.0 s - DATA box returns with the resolved MAC; TTL starts counting down
        data_res = self.data_box("00-00-5E-00-53-28", MINT)
        self.play_at(12.0, ReplacementTransform(current_box, data_res), FadeOut(cached), run_time=0.4)
        current_box = data_res
        self.ttl_anim_start = self.renderer.time

        # 12.5-14.0 s - blue DATA pill Laptop A -> Switch -> .40
        p_d1 = pill("DATA", BLUE, BG).move_to(up_path_down[0])
        hl_d_up = self.highlight_link(up_path_down, BLUE)
        hl_d_dn = self.highlight_link(down_path(2), BLUE)
        self.wait_until(12.5)
        self.add(p_d1)
        self.play(Create(hl_d_up), run_time=0.15)
        self.travel(p_d1, up_path_down, 0.6)
        self.play(FadeOut(hl_d_up), Create(hl_d_dn), run_time=0.15)
        self.travel(p_d1, down_path(2), 0.6)

        # 15.0 s - "delivered ✓"
        delivered = sans("delivered ✓", 16, MINT, BOLD).move_to([2.0, 1.05, 0])
        self.play_at(14.9, FadeOut(p_d1), FadeOut(hl_d_dn), run_time=0.2)
        self.play_at(15.1, FadeIn(delivered, shift=UP * 0.08), run_time=0.3)

        # 16.0-17.0 s - "found in table": second DATA pill, no ARP needed
        found = self.status("found in table", MINT)
        self.play_at(15.9, FadeOut(delivered), run_time=0.2)
        self.play_at(16.1, FadeIn(found, shift=UP * 0.08),
                     self.cache_card.animate.set_stroke(MINT), run_time=0.3)
        p_d2 = pill("DATA", BLUE, BG).move_to(up_path_down[0])
        self.wait_until(16.45)
        self.add(p_d2)
        self.play(Create(hl_d_up), run_time=0.1)
        self.travel(p_d2, up_path_down, 0.45)
        self.play(FadeOut(hl_d_up), Create(hl_d_dn), run_time=0.1)
        self.travel(p_d2, down_path(2), 0.45)
        self.play(FadeOut(p_d2), FadeOut(hl_d_dn), run_time=0.2)

        # TTL countdown: linear from 12.4 s to 18.5 s (driven by an updater so it
        # shrinks smoothly underneath the packet animations)
        def shrink(m, dt):
            t = self.renderer.time
            frac = 1.0 - (t - 12.4) / (18.5 - 12.4)
            self.ttl.set_value(min(1.0, max(0.03, frac)))
        driver = VMobject()
        driver.add_updater(shrink)
        self.add(driver)

        # 18.0 s - top DATA box dims
        self.play_at(18.0, current_box.animate.set_opacity(0.18), FadeOut(found),
                     self.cache_card.animate.set_stroke("#31425c"), run_time=0.4)

        # 19.0 s - "entry expired": row and TTL bar cleared back to "empty"
        expired = self.status("entry expired", CORAL)
        self.wait_until(18.9)
        driver.clear_updaters()
        self.ttl.set_value(0.03)
        self.play(FadeOut(current_box), run_time=0.2)
        self.play_at(19.1, FadeIn(expired, shift=UP * 0.08), FadeOut(self.cache_row),
                     FadeOut(self.ttl_bar), FadeOut(self.ttl_track), FadeOut(self.ttl_label),
                     FadeOut(self.col_ttl), FadeIn(self.cache_empty),
                     run_time=0.35)

        # 20.0-21.0 s - back to the baseline state (loop point): status clears,
        # the initial DATA box fades back in with "Destination MAC: ?"
        data_loop = self.data_box("?", TEXT)
        # Start at 19.55 s so "entry expired" is completely gone by 20.0 s.
        self.play_at(19.55, FadeOut(expired), FadeIn(data_loop),
                     self.target_ip.animate.set_color(TEXT), run_time=0.4)
        # Guarantee the loop point is exactly the baseline state.
        self.wait_until(20.0)
        self.remove(expired)
        self.target_ip.set_color(TEXT)
        self.wait_until(21.0)
