"""
tls_scene.py — Chapter 8: Security in Computer Networks
TLS Handshake (Securing TCP connections: TLS · Section 8.6 · CCEN 356)

100% grounded in Hamad Yahya's Chapter 8 slides (no outside RFC/textbook acronyms):
- Chapter_8_v9.1.pptx s17 (8-17): AES (Advanced Encryption Standard) symmetric cipher
- Lecture 25, slide 36 (8-36): Public-key crypto to establish secure connection, then
  symmetric session key KS for encrypting data (symmetric is 100 times faster than RSA)
- Lecture 25, slide 56 (8-56): SHA-2 cryptographic hash function
- Lecture 26, slides 58-60 (8-58..8-60): Message Authentication Code (MAC = H(m + s))
- Lecture 26, slides 63-66 (8-63..8-66): Certification Authority (CA), PKI, certificate
  signed with CA's private key KCA- and verified with CA's public key KCA+
- Lecture 26, slides 68-70 (8-68..8-70): Diffie-Hellman (DH) shared key derivation
  (p, g, SA, SB, KA+ = g^SA mod p, KB+ = g^SB mod p, (KB+)^SA mod p == (KA+)^SB mod p)

9:16 vertical (1080x1920), 30 fps, exact 24.0 s seamless loop.
Manim Community v0.22.1. Text-only (Inter + JetBrains Mono), zero LaTeX,
strict sequential FadeOut -> FadeIn transitions (zero Transform on text).
"""
import numpy as np
from manim import *

# ----------------------------------------------------------------------------
# Canvas & Series Visual Palette (matching Ch 1-7)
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

SANS = "Inter"
MONO = "JetBrains Mono"

TOTAL_DURATION = 24.0

# Z-layers
WIRE_Z = 2
BOX_Z = 5
WIRE_HL_Z = 8
PACKET_Z = 14
LABEL_Z = 18
BADGE_Z = 22

# Layout anchors
CLIENT_X = -2.95
SERVER_X = 2.95
NODE_Y = 4.68
CA_POS = np.array([0.0, 5.02, 0.0])
LOCK_POS = np.array([0.0, 3.68, 0.0])
KEY_Y = 3.24

# Message lane Y coordinates
LANE1_Y = 2.18   # Hello & DH public key KA+
LANE2_Y = 1.24   # Server response + CA certificate + KB+
LANE3_Y = 0.28   # CA Certificate verification (PKI)
LANE4_Y = -0.68  # DH Shared Secret -> session key KS
LANE5_Y = -1.56  # MAC verified + Padlock Closes
TUNNEL_Y = -2.96
LANE6A_Y = -2.76 # Encrypted HTTP request: KS(m) + MAC
LANE6B_Y = -3.48 # Encrypted HTTP reply: KS(m) + MAC

# Inspector card geometry
CARD_W = 8.20
CARD_H = 3.00
CARD_Y = -5.78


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
# Icons & Series Components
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


def ca_shield_badge(verified=False):
    color = MINT if verified else MUTED
    fill = "#0c2b23" if verified else "#0d1a2e"
    w = 2.58 if verified else 2.30
    bg = RoundedRectangle(
        corner_radius=0.16, width=w, height=0.58,
        stroke_color=color, stroke_width=2.2 if verified else 1.5,
        fill_color=fill, fill_opacity=0.98,
    )
    sh = Polygon(
        [0, 0.16, 0], [0.13, 0.11, 0], [0.11, -0.06, 0],
        [0, -0.16, 0], [-0.11, -0.06, 0], [-0.13, 0.11, 0],
        stroke_color=color, stroke_width=1.8,
        fill_color=color, fill_opacity=0.22 if verified else 0.10,
    )
    lbl = sans("CA VERIFIED ✓" if verified else "TRUSTED CA", 11.5, color, BOLD)
    sub = mono("Cert(KB+) OK" if verified else "CA key KCA+", 9.5, TEXT if verified else MUTED)
    txt = VGroup(lbl, sub).arrange(DOWN, buff=0.03, aligned_edge=LEFT)
    row = VGroup(sh, txt).arrange(RIGHT, buff=0.14).move_to(bg)
    grp = VGroup(bg, row).move_to(CA_POS)
    grp.set_z_index(BADGE_Z)
    return grp


def build_padlock(locked=False):
    """Crisp vector padlock icon: open (amber) vs locked (glowing mint)."""
    color = MINT if locked else AMBER
    fill = "#0d3228" if locked else "#261d09"

    if locked:
        shackle = Arc(
            radius=0.20, start_angle=0, angle=PI,
            stroke_color=color, stroke_width=5.5,
        ).move_to([0, 0.28, 0])
        leg_l = Line([-0.20, 0.28, 0], [-0.20, 0.10, 0], stroke_color=color, stroke_width=5.5)
        leg_r = Line([0.20, 0.28, 0], [0.20, 0.10, 0], stroke_color=color, stroke_width=5.5)
        shackle_grp = VGroup(shackle, leg_l, leg_r)
    else:
        shackle = Arc(
            radius=0.20, start_angle=0, angle=PI,
            stroke_color=color, stroke_width=5.5,
        ).move_to([0, 0.42, 0])
        leg_l = Line([-0.20, 0.42, 0], [-0.20, 0.10, 0], stroke_color=color, stroke_width=5.5)
        leg_r = Line([0.20, 0.42, 0], [0.20, 0.29, 0], stroke_color=color, stroke_width=5.5)
        shackle_grp = VGroup(shackle, leg_l, leg_r)

    body = RoundedRectangle(
        corner_radius=0.10, width=0.62, height=0.46,
        stroke_color=color, stroke_width=2.6,
        fill_color=fill, fill_opacity=1.0,
    ).move_to([0, -0.10, 0])

    hole_dot = Dot([0, -0.05, 0], radius=0.052, color=color)
    hole_stem = Rectangle(
        width=0.044, height=0.12, stroke_width=0,
        fill_color=color, fill_opacity=1.0,
    ).move_to([0, -0.14, 0])

    status = mono("TLS SECURED · KS" if locked else "UNENCRYPTED", 10.5, color, BOLD)
    status.next_to(body, DOWN, buff=0.10)

    grp = VGroup(shackle_grp, body, hole_dot, hole_stem, status).move_to(LOCK_POS)
    grp.set_z_index(BADGE_Z)
    return grp, shackle_grp


def key_badge(label, color=MINT):
    t = mono(label, 11.5, color, BOLD)
    bg = RoundedRectangle(
        corner_radius=0.11, width=t.width + 0.34, height=0.34,
        stroke_color=color, stroke_width=1.8,
        fill_color="#0b2620" if color == MINT else "#102036", fill_opacity=0.98,
    )
    t.move_to(bg)
    grp = VGroup(bg, t)
    grp.set_z_index(BADGE_Z)
    return grp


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


def lane_arrow_row(y, direction, title_txt, detail_txt, color):
    """Creates a crisp static sequence-diagram arrow with label above and mono detail below."""
    x0 = CLIENT_X + 0.14
    x1 = SERVER_X - 0.14
    if direction == "R":
        arr = Arrow([x0, y, 0], [x1, y, 0], buff=0, color=color, stroke_width=3.2,
                    max_tip_length_to_length_ratio=0.045, tip_length=0.22)
    elif direction == "L":
        arr = Arrow([x1, y, 0], [x0, y, 0], buff=0, color=color, stroke_width=3.2,
                    max_tip_length_to_length_ratio=0.045, tip_length=0.22)
    else:
        arr = DoubleArrow([x0, y, 0], [x1, y, 0], buff=0, color=color, stroke_width=3.2,
                          tip_length=0.20)
    arr.set_z_index(WIRE_HL_Z)

    t1 = sans(title_txt, 13.5, color, BOLD)
    t1.move_to([0, y + 0.24, 0]).set_z_index(LABEL_Z)

    t2 = mono(detail_txt, 11.0, MUTED)
    fit_width(t2, 5.45)
    t2.move_to([0, y - 0.21, 0]).set_z_index(LABEL_Z)

    return VGroup(arr, t1, t2)


def computation_card(y, title_txt, left_txt, right_txt, center_sym, color, fill="#0c2030"):
    """Full-width clean card between lifelines for local PKI verification or DH derivation."""
    box = RoundedRectangle(
        corner_radius=0.14, width=6.15, height=0.72,
        stroke_color=color, stroke_width=1.8,
        fill_color=fill, fill_opacity=0.96,
    ).move_to([0, y, 0]).set_z_index(BOX_Z + 1)

    hdr = sans(title_txt, 11.5, color, BOLD)
    fit_width(hdr, 5.85)
    hdr.move_to([0, y + 0.19, 0]).set_z_index(LABEL_Z)

    if right_txt:
        lt = mono(left_txt, 11.0, TEXT, BOLD)
        ct = mono(center_sym, 12.0, color, BOLD)
        rt = mono(right_txt, 11.0, TEXT, BOLD)
        row = VGroup(lt, ct, rt).arrange(RIGHT, buff=0.18)
        fit_width(row, 5.75)
        row.move_to([0, y - 0.14, 0]).set_z_index(LABEL_Z)
        return VGroup(box, hdr, row)
    else:
        lt = mono(left_txt, 11.5, TEXT, BOLD)
        fit_width(lt, 5.75)
        lt.move_to([0, y - 0.14, 0]).set_z_index(LABEL_Z)
        return VGroup(box, hdr, lt)


def build_inspector_inner(step_title, tag_text, tag_color, box_label, box_value, box_color, caption):
    """Builds ONLY the inner content of the bottom Inspector card (outer card stays static)."""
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


# ----------------------------------------------------------------------------
# Scene
# ----------------------------------------------------------------------------
class TLSHandshakeScene(Scene):
    def wait_until(self, t):
        dt = t - self.renderer.time
        if dt > 1e-3:
            self.wait(dt)

    def swap_phase(self, text, color):
        """Strict sequential FadeOut -> FadeIn (ZERO Transform on text!)."""
        new_txt = sans(text, 13.5, color, BOLD).move_to(self.phase_box)
        fit_width(new_txt, 5.15)
        new_txt.set_z_index(BADGE_Z + 1)
        self.play(FadeOut(self.phase_txt, run_time=0.08))
        self.phase_box.set_stroke(color=color, width=1.7)
        self.play(FadeIn(new_txt, run_time=0.10))
        self.phase_txt = new_txt

    def swap_inspector(self, step_title, tag_text, tag_color, box_label, box_value, box_color, caption):
        """Strict sequential FadeOut -> FadeIn on inspector interior."""
        new_ins = build_inspector_inner(step_title, tag_text, tag_color, box_label, box_value, box_color, caption)
        self.play(FadeOut(self.inspector, run_time=0.08))
        self.play(FadeIn(new_ins, run_time=0.10))
        self.inspector = new_ins

    def fly_pill(self, y, direction, text, color, text_color=BG, rt=0.78):
        x0 = CLIENT_X + 0.18
        x1 = SERVER_X - 0.18
        start = np.array([x0, y, 0.0]) if direction == "R" else np.array([x1, y, 0.0])
        end = np.array([x1, y, 0.0]) if direction == "R" else np.array([x0, y, 0.0])
        hl = Line(start, end, color=color, stroke_width=4.0).set_z_index(WIRE_HL_Z)
        pill = packet_pill(text, color, text_color=text_color).move_to(start)
        self.add(hl, pill)
        self.play(pill.animate.move_to(end), run_time=rt, rate_func=smooth)
        self.play(FadeOut(pill, run_time=0.12), FadeOut(hl, run_time=0.14))

    def build_static(self):
        # 1. Header
        self.title = sans("TLS HANDSHAKE", 38, AMBER, BOLD).move_to([0, 7.22, 0])
        self.subtitle = sans("securing TCP connections · public-key crypto → symmetric KS", 14.0, MUTED).move_to([0, 6.64, 0])

        # Static phase pill frame + swappable inner text
        self.phase_box = RoundedRectangle(
            corner_radius=0.23, width=5.55, height=0.46,
            stroke_color=MUTED, stroke_width=1.6,
            fill_color=PANEL_FILL, fill_opacity=0.96,
        ).move_to([0, 5.98, 0]).set_z_index(BADGE_Z)
        self.phase_txt = sans("READY · TCP CONNECTION ESTABLISHED", 13.5, MUTED, BOLD).move_to(self.phase_box).set_z_index(BADGE_Z + 1)

        # 2. Client (Alice) & Server (Bob) endpoints
        self.client_ico = laptop_icon(BLUE, "#0b4670", 0.80).move_to([CLIENT_X, NODE_Y, 0])
        self.client_lbl = sans("Client (Alice)", 15.5, BLUE, BOLD).next_to(self.client_ico, DOWN, buff=0.12)
        self.client_sub = mono("TCP · secret SA", 10.5, MUTED).next_to(self.client_lbl, DOWN, buff=0.04)

        self.server_ico = server_rack_icon(AMBER, "#231c0b", 0.80).move_to([SERVER_X, NODE_Y, 0])
        self.server_lbl = sans("Server (Bob)", 15.5, AMBER, BOLD).next_to(self.server_ico, DOWN, buff=0.12)
        self.server_sub = mono("TCP · secret SB", 10.5, MUTED).next_to(self.server_lbl, DOWN, buff=0.04)

        # 3. CA Trust Badge & Open Padlock (initial frame-0 state)
        self.ca_badge = ca_shield_badge(verified=False)
        self.padlock, self.padlock_shackle = build_padlock(locked=False)

        # 4. Vertical lifelines
        self.line_c = DashedLine(
            [CLIENT_X, 2.75, 0], [CLIENT_X, -3.88, 0],
            color=LINK, stroke_width=2.2, dash_length=0.16,
        ).set_z_index(WIRE_Z)
        self.line_s = DashedLine(
            [SERVER_X, 2.75, 0], [SERVER_X, -3.88, 0],
            color=LINK, stroke_width=2.2, dash_length=0.16,
        ).set_z_index(WIRE_Z)

        # Section divider separating Public-Key Handshake vs Symmetric Tunnel
        pk_l = Line([-4.05, 2.72, 0], [-2.25, 2.72, 0], color=SLATE, stroke_width=1.2)
        pk_r = Line([2.25, 2.72, 0], [4.05, 2.72, 0], color=SLATE, stroke_width=1.2)
        pk_t = sans("PUBLIC-KEY HANDSHAKE (PKI + DH)", 10.5, MUTED, BOLD).move_to([0, 2.72, 0])
        self.pk_div = VGroup(pk_l, pk_r, pk_t).set_z_index(WIRE_Z + 1)

        # Symmetric tunnel container (dimmed in idle, glows green once locked)
        self.tunnel_idle = RoundedRectangle(
            corner_radius=0.16, width=7.70, height=1.88,
            stroke_color=SLATE, stroke_width=1.5,
            fill_color="#081424", fill_opacity=0.80,
        ).move_to([0, TUNNEL_Y, 0]).set_z_index(WIRE_Z + 1)
        self.tunnel_lbl_idle = sans(
            "SYMMETRIC DATA TUNNEL (AWAITING SESSION KEY KS)", 10.5, MUTED, BOLD
        ).move_to([0, TUNNEL_Y + 0.74, 0]).set_z_index(WIRE_Z + 2)

        # 5. Bottom Inspector Card (static outer container)
        self.card = RoundedRectangle(
            corner_radius=0.22, width=CARD_W, height=CARD_H,
            stroke_color=SLATE, stroke_width=1.8,
            fill_color=PANEL_FILL, fill_opacity=0.98,
        ).move_to([0, CARD_Y, 0]).set_z_index(BOX_Z)

        self.inspector = build_inspector_inner(
            "TLS Handshake Inspector",
            "TCP · TLS",
            MUTED,
            "GOAL (CHAPTER 8 · SECURING TCP CONNECTIONS)",
            "Authenticate server + agree on symmetric session key KS",
            TEXT,
            "Public-key crypto establishes trust; symmetric KS encrypts data",
        )

        # 6. Flat crisp Rectangle progress bar (exact series convention)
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
            self.line_c, self.line_s, self.pk_div,
            self.tunnel_idle, self.tunnel_lbl_idle,
            self.client_ico, self.client_lbl, self.client_sub,
            self.server_ico, self.server_lbl, self.server_sub,
            self.ca_badge, self.padlock,
            self.card, self.inspector,
            self.prog_bg, self.prog_bar,
        )

        def _upd_prog(mob, dt):
            frac = np.clip(self.renderer.time / TOTAL_DURATION, 0.0, 1.0)
            self.prog_tracker.set_value(frac)
        self.prog_bg.add_updater(_upd_prog)

    def construct(self):
        self.build_static()
        dynamic_objs = []

        # ------------------------------------------------------------------
        # 0.00 - 1.50 s : Clean Idle Frame-0 Intro
        # ------------------------------------------------------------------
        self.wait_until(1.45)

        # ------------------------------------------------------------------
        # 1.50 - 4.60 s : Step 1 — Hello & DH Public Key (Client -> Server)
        # ------------------------------------------------------------------
        self.swap_phase("1 · HELLO & DH PUBLIC KEY (KA+)", BLUE)
        self.swap_inspector(
            "1 · Hello & cipher offer",
            "Client → Server",
            BLUE,
            "CIPHER PROPOSAL + DIFFIE-HELLMAN PUBLIC KEY",
            "TLS · AES · SHA-2 · KA+ = g^SA mod p",
            BLUE,
            "Client offers AES + SHA-2 and sends its DH public key KA+",
        )
        self.fly_pill(LANE1_Y, "R", "Hello · AES · KA+", BLUE, BG, rt=0.82)
        row1 = lane_arrow_row(
            LANE1_Y, "R",
            "1. Hello + DH public key",
            "TLS · AES · SHA-2 · KA+ = g^SA mod p",
            BLUE,
        )
        self.play(FadeIn(row1, run_time=0.22))
        dynamic_objs.append(row1)
        self.wait_until(4.60)

        # ------------------------------------------------------------------
        # 4.60 - 8.40 s : Step 2 — Server Response + CA Certificate
        # ------------------------------------------------------------------
        self.swap_phase("2 · SERVER CERTIFICATE + DH KEY (KB+)", AMBER)
        self.swap_inspector(
            "2 · Server Certificate + KB+",
            "Server → Client",
            AMBER,
            "DH PUBLIC KEY + CA-SIGNED CERTIFICATE (LECTURE 26)",
            "KB+ = g^SB mod p  |  Cert(Bob, KB+) signed by KCA-",
            AMBER,
            "Server sends its DH key KB+ and CA-signed public-key certificate",
        )
        self.fly_pill(LANE2_Y, "L", "Certificate + KB+", AMBER, BG, rt=0.85)
        row2 = lane_arrow_row(
            LANE2_Y, "L",
            "2. Server Certificate + DH key",
            "KB+ = g^SB mod p · Certificate signed by KCA-",
            AMBER,
        )
        self.play(FadeIn(row2, run_time=0.22))
        dynamic_objs.append(row2)
        self.wait_until(8.40)

        # ------------------------------------------------------------------
        # 8.40 - 11.60 s : Step 3 — CA Verification (PKI · Lecture 26 s09-s11)
        # ------------------------------------------------------------------
        self.swap_phase("3 · CA CERTIFICATE VERIFICATION (PKI)", MINT)
        self.swap_inspector(
            "3 · Verify Certificate via CA",
            "PKI · CA",
            MINT,
            "APPLY CA PUBLIC KEY KCA+ (LECTURE 26 · SLIDES 64–66)",
            "Apply KCA+ to certificate  →  Server public key KB+ ✓",
            MINT,
            "Certification Authority binds server identity to its public key",
        )
        # Sequential swap of CA badge to verified state
        ca_verified = ca_shield_badge(verified=True)
        self.play(FadeOut(self.ca_badge, run_time=0.08))
        self.play(FadeIn(ca_verified, run_time=0.14))
        self.ca_badge = ca_verified

        # Subtle link pulse from CA to Client
        ca_pulse = DashedLine(
            CA_POS + np.array([-1.30, -0.04, 0]),
            np.array([CLIENT_X + 0.56, NODE_Y + 0.14, 0]),
            color=MINT, stroke_width=2.4, dash_length=0.12,
        ).set_z_index(WIRE_HL_Z)
        card3 = computation_card(
            LANE3_Y,
            "3. Client verifies Certificate using CA's public key KCA+",
            "CA digital signature valid  →  Server identity & KB+ trusted ✓",
            None, "", MINT, fill="#0a241e",
        )
        self.play(FadeIn(ca_pulse, run_time=0.18), FadeIn(card3, run_time=0.24))
        dynamic_objs.extend([ca_pulse, card3])
        self.wait_until(11.60)

        # ------------------------------------------------------------------
        # 11.60 - 14.80 s : Step 4 — DH Shared Key Derivation (Lecture 26 s13-s15)
        # ------------------------------------------------------------------
        self.swap_phase("4 · DIFFIE-HELLMAN SHARED KEY (KS)", TEAL)
        self.swap_inspector(
            "4 · Shared Session Key KS",
            "DH · Local",
            TEAL,
            "COMPUTE COMMON SHARED SECRET WITHOUT SENDING IT",
            "(KB+)^SA mod p  ==  (KA+)^SB mod p  →  session key KS",
            TEAL,
            "Trudy sees p, g, KA+, KB+ — never SA, SB, or session key KS",
        )
        card4 = computation_card(
            LANE4_Y,
            "4. Diffie-Hellman shared key derivation → symmetric session key KS",
            "Alice: (KB+)^SA mod p",
            "Bob: (KA+)^SB mod p",
            "==",
            TEAL, fill="#092029",
        )
        self.play(FadeIn(card4, run_time=0.24))
        dynamic_objs.append(card4)

        # Session key badges appear simultaneously on Client & Server!
        k_client = key_badge("KS ✓", MINT).move_to([CLIENT_X, KEY_Y, 0])
        k_server = key_badge("KS ✓", MINT).move_to([SERVER_X, KEY_Y, 0])
        self.play(FadeIn(k_client, run_time=0.24), FadeIn(k_server, run_time=0.24))
        dynamic_objs.extend([k_client, k_server])
        self.wait_until(14.80)

        # ------------------------------------------------------------------
        # 14.80 - 17.80 s : Step 5 — MAC Verified & Padlock Closes!
        # ------------------------------------------------------------------
        self.swap_phase("5 · MAC VERIFIED · PADLOCK CLOSES", GREEN)
        self.swap_inspector(
            "5 · MAC Verified & Locked",
            "MAC · Locked",
            GREEN,
            "MESSAGE AUTHENTICATION CODE (LECTURE 26 · SLIDE 59)",
            "MAC = H(m + KS) verified  →  TLS channel secured!",
            MINT,
            "Public-key handshake done — switching to symmetric session key KS",
        )
        row5 = lane_arrow_row(
            LANE5_Y, "B",
            "5. Handshake MAC confirmed",
            "MAC = H(m + KS) checks message integrity → padlock closes",
            MINT,
        )
        self.play(FadeIn(row5, run_time=0.24))
        dynamic_objs.append(row5)

        # Padlock visibly clicks closed! (Geometric shackle drop -> clean sequential swap)
        self.play(self.padlock_shackle.animate.shift(DOWN * 0.14), run_time=0.22, rate_func=rush_into)
        locked_padlock, _ = build_padlock(locked=True)
        self.play(FadeOut(self.padlock, run_time=0.08))
        self.play(FadeIn(locked_padlock, run_time=0.14))
        self.padlock = locked_padlock

        # Glowing mint lock pulse + illuminate symmetric tunnel
        lock_ring = Circle(radius=0.58, stroke_color=MINT, stroke_width=3.2).move_to(LOCK_POS + np.array([0, 0.05, 0]))
        lock_ring.set_z_index(BADGE_Z + 2)
        tunnel_glow = RoundedRectangle(
            corner_radius=0.16, width=7.70, height=1.88,
            stroke_color=MINT, stroke_width=2.4,
            fill_color="#09241e", fill_opacity=0.94,
        ).move_to([0, TUNNEL_Y, 0]).set_z_index(WIRE_Z + 3)
        tunnel_lbl_on = sans(
            "SYMMETRIC ENCRYPTED TUNNEL · SESSION KEY KS (100 TIMES FASTER)", 10.2, MINT, BOLD
        ).move_to([0, TUNNEL_Y + 0.74, 0]).set_z_index(WIRE_Z + 4)

        self.play(FadeOut(self.tunnel_lbl_idle, run_time=0.08))
        self.play(
            Create(lock_ring, run_time=0.22),
            FadeIn(tunnel_glow, run_time=0.24),
            FadeIn(tunnel_lbl_on, run_time=0.24),
        )
        self.play(FadeOut(lock_ring, run_time=0.24))
        dynamic_objs.extend([tunnel_glow, tunnel_lbl_on])
        self.wait_until(17.80)

        # ------------------------------------------------------------------
        # 17.80 - 22.40 s : Step 6 — Encrypted Data (Symmetric KS + MAC)
        # ------------------------------------------------------------------
        self.swap_phase("6 · ENCRYPTED DATA (SYMMETRIC KS)", MINT)
        self.swap_inspector(
            "6 · Encrypted Data (KS + MAC)",
            "Symmetric · KS",
            MINT,
            "CONFIDENTIALITY + MESSAGE INTEGRITY (LECTURES 25 & 26)",
            "Send: KS(m) + H(m + KS)  (symmetric 100 times faster than RSA)",
            MINT,
            "Symmetric KS encrypts data; MAC detects any change by Trudy",
        )

        # Encrypted HTTP request Client -> Server
        self.fly_pill(LANE6A_Y, "R", "KS(HTTP request) + MAC", GREEN, BG, rt=0.72)
        row6a = lane_arrow_row(
            LANE6A_Y, "R",
            "Encrypted HTTP Request",
            "KS(m) + MAC = H(m + KS)",
            GREEN,
        )
        self.play(FadeIn(row6a, run_time=0.18))
        dynamic_objs.append(row6a)

        # Encrypted HTTP reply Server -> Client
        self.fly_pill(LANE6B_Y, "L", "KS(HTTP reply) + MAC", MINT, BG, rt=0.72)
        row6b = lane_arrow_row(
            LANE6B_Y, "L",
            "Encrypted HTTP Reply",
            "KS(m) + MAC = H(m + KS)",
            MINT,
        )
        self.play(FadeIn(row6b, run_time=0.18))
        dynamic_objs.append(row6b)
        self.wait_until(22.40)

        # ------------------------------------------------------------------
        # 22.40 - 24.00 s : Clean Seamless Loop Reset (strict sequential fade)
        # ------------------------------------------------------------------
        self.play(
            *[FadeOut(m) for m in dynamic_objs],
            FadeOut(self.ca_badge),
            FadeOut(self.padlock),
            FadeOut(self.phase_txt),
            FadeOut(self.inspector),
            run_time=0.35,
        )

        self.phase_box.set_stroke(color=MUTED, width=1.6)
        self.ca_badge = ca_shield_badge(verified=False)
        self.padlock, self.padlock_shackle = build_padlock(locked=False)
        self.phase_txt = sans(
            "READY · TCP CONNECTION ESTABLISHED", 13.5, MUTED, BOLD
        ).move_to(self.phase_box).set_z_index(BADGE_Z + 1)
        self.inspector = build_inspector_inner(
            "TLS Handshake Inspector",
            "TCP · TLS",
            MUTED,
            "GOAL (CHAPTER 8 · SECURING TCP CONNECTIONS)",
            "Authenticate server + agree on symmetric session key KS",
            TEXT,
            "Public-key crypto establishes trust; symmetric KS encrypts data",
        )

        self.play(
            FadeIn(self.ca_badge),
            FadeIn(self.padlock),
            FadeIn(self.phase_txt),
            FadeIn(self.inspector),
            FadeIn(self.tunnel_lbl_idle),
            run_time=0.35,
        )

        self.wait_until(TOTAL_DURATION)
