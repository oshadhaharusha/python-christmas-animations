import math
import numpy as np
import pygame

# -------- Settings --------
TITLE = "ASCII Christmas Tree"
CW, CH, FONT_PX = 9, 14, 15
COLS, ROWS = 88, 60
W, H = COLS * CW, ROWS * CH
MONO = "consolas,menlo,dejavusansmono,couriernew,monospace"

# Colors
DIM = (60, 70, 90)
WHITE = (245, 248, 255)
GOLD = (255, 210, 80)
RED = (240, 60, 60)
GREEN_BOX = (45, 165, 85)
BLUE_BOX = (65, 130, 230)
SILVER = (205, 215, 225)
WARM = (255, 230, 150)

Y0, Y1 = -0.35, 1.35
R_MAX = 0.85
TAU = 2 * math.pi
MESSAGE = "MERRY CHRISTMAS 2026"

# Optional external song path (leave as None if you don't have the file)
SONG_FILE = None  # e.g., "last_christmas.mp3"


def envelope(y):
    u = np.clip((y - Y0) / (Y1 - Y0), 0.0, 1.0)
    return R_MAX * (1.0 - u) ** 0.92


def build_tree():
    rng = np.random.default_rng(7)
    pts, cols, chars, phases, kinds = [], [], [], [], []

    def add(p, col, ch, phase=None, kind=0):
        n = len(p)
        pts.append(p)
        if np.ndim(col) == 1:
            cols.append(np.tile(col, (n, 1)))
        else:
            cols.append(col)
        chars.append(np.full(n, ch) if np.ndim(ch) == 0 else ch)
        if phase is None:
            phases.append(rng.random(n) * TAU)
        else:
            phases.append(np.full(n, phase))
        kinds.append(np.full(n, kind))

    # 1. Needles (whorls of branches)
    for y in np.linspace(Y0 + 0.02, Y1 - 0.06, 26):
        u = (y - Y0) / (Y1 - Y0)
        R = envelope(y) + 0.05
        nb = int(6 + 12 * (1 - u))
        for b in range(nb):
            a = TAU * (b + 0.5 * rng.random()) / nb + i_offset(y)
            L = R * rng.uniform(0.85, 1.05)
            n = int(22 + 120 * L)
            s = rng.random(n) ** 0.65
            d = np.array([math.cos(a), 0.0, math.sin(a)])
            side = np.array([-math.sin(a), 0.0, math.cos(a)])
            spread = (0.025 + 0.09 * s) * rng.normal(0, 1, n)
            p = d * (s[:, None] * L) + side * spread[:, None]
            p[:, 1] = y + 0.06 * s - 0.16 * s**2 + 0.012 * rng.normal(0, 1, n)
            snow = (rng.random(n) < 0.09) & (p[:, 1] > y - 0.05)
            g = np.array([25, 140, 55]) + rng.integers(-10, 25, (n, 3))
            g = np.clip(g, 0, 255)
            col = np.where(snow[:, None], WHITE, g)
            ch = np.where(snow, ord("*"), rng.choice([ord("^"), ord("/"), ord("\\"), ord(":")], n))
            add(p, col, ch, kind=1)

    # 2. Trunk
    m = 500
    y = Y0 - 0.22 + 0.25 * rng.random(m)
    phi = rng.random(m) * TAU
    r = 0.09 + 0.02 * rng.random(m)
    p = np.stack([r * np.cos(phi), y, r * np.sin(phi)], 1)
    add(p, (110, 72, 42), ord("|"), kind=0)

    # 3. Tinsel garland (gold spiral)
    u = np.linspace(0, 1, 900)
    yg = Y0 + 0.08 + (Y1 - Y0 - 0.22) * u
    ag = TAU * 4.5 * u
    rg = envelope(yg) + 0.06
    p = np.stack([rg * np.cos(ag), yg, rg * np.sin(ag)], 1)
    add(p, GOLD, ord("~"), kind=2)

    # 4. Baubles (Red, Gold, Silver)
    for k in range(42):
        u = (k + rng.random() * 0.7) / 42
        y = Y0 + 0.08 + u * (Y1 - Y0 - 0.25)
        a = k * 2.39996 + rng.random() * 0.3
        rad = envelope(y) + 0.07
        center = np.array([rad * math.cos(a), y, rad * math.sin(a)])
        col = [RED, GOLD, SILVER][k % 3]
        add(center[None, :], col, ord("@"), phase=rng.random() * TAU, kind=3)

    # 5. Fairy lights
    for k in range(70):
        u = rng.uniform(0.05, 0.92)
        y = Y0 + u * (Y1 - Y0)
        a = rng.uniform(0, TAU)
        rad = envelope(y) + 0.065
        p = np.array([[rad * math.cos(a), y, rad * math.sin(a)]])
        col = WARM if rng.random() < 0.75 else (255, 110, 110)
        add(p, col, ord("o"), phase=rng.random() * TAU, kind=4)

    # 6. Presents at the bottom
    gifts = [
        (-0.55, -0.22, 0.28, 0.24, 0.28, RED, GOLD),
        (0.45, -0.22, 0.26, 0.22, 0.26, BLUE_BOX, SILVER),
        (0.0, -0.22, 0.32, 0.26, 0.24, GREEN_BOX, GOLD),
        (-0.22, -0.22, 0.20, 0.18, 0.20, GOLD, RED),
    ]
    for gx, gy, gw, gh, gd, bcol, rcol in gifts:
        n = 280
        face = rng.integers(0, 5, n)
        fx = rng.uniform(-0.5, 0.5, n)
        fy = rng.uniform(-0.5, 0.5, n)
        lx = np.where(face == 0, -0.5, np.where(face == 1, 0.5, fx)) * gw
        lz = np.where(face == 2, -0.5, np.where(face == 3, 0.5, fy)) * gd
        ly = np.where(face == 4, 0.5, fy) * gh + gy
        ribbon = (np.abs(lx) < 0.025) | (np.abs(lz) < 0.025)
        col = np.where(ribbon[:, None], rcol, bcol)
        add(np.stack([lx + gx, ly, lz + 0.25], 1), col, ord("#"), kind=0)

    # 7. Star on top
    star_p = np.array([[0.0, Y1 + 0.04, 0.0]])
    add(star_p, GOLD, ord("*"), phase=0.0, kind=5)

    return (
        np.vstack(pts),
        np.vstack(cols),
        np.concatenate(chars),
        np.concatenate(phases),
        np.concatenate(kinds),
    )


def i_offset(y):
    return y * 1.9


def main():
    pygame.init()
    if SONG_FILE:
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(SONG_FILE)
            pygame.mixer.music.play(-1)
        except Exception as e:
            print("Audio could not be loaded:", e)

    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption(TITLE)
    font = pygame.font.SysFont(MONO, FONT_PX, bold=True)
    clock = pygame.time.Clock()

    pts, cols, chars, phases, kinds = build_tree()

    # Background falling snow
    rng = np.random.default_rng(42)
    nsnow = 140
    sx = rng.uniform(0, COLS, nsnow)
    sy = rng.uniform(0, ROWS, nsnow)
    sv = rng.uniform(4, 12, nsnow)

    t = 0.0
    paused = False
    running = True

    while running:
        dt = clock.tick(30) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    running = False
                elif ev.key == pygame.K_SPACE:
                    paused = not paused
                elif ev.key == pygame.K_r:
                    t = 0.0

        if not paused:
            t += dt

        screen.fill((5, 7, 13))

        # Draw snow
        if not paused:
            sy = (sy + sv * dt) % ROWS
        for i in range(nsnow):
            ch = "." if i % 3 else "*"
            surf = font.render(ch, True, (150, 165, 190))
            screen.blit(surf, (int(sx[i]) * CW, int(sy[i]) * CH))

        # Rotate tree
        ang = t * 0.55
        ca, sa = math.cos(ang), math.sin(ang)
        x = pts[:, 0] * ca - pts[:, 2] * sa
        z = pts[:, 0] * sa + pts[:, 2] * ca
        y = pts[:, 1]

        # Perspective projection
        dist = 3.2 + z
        scale = 34.0 / dist
        col_idx = np.round(COLS / 2 + x * scale * 1.15).astype(int)
        row_idx = np.round(ROWS * 0.63 - y * scale).astype(int)

        # Depth sort (back to front)
        order = np.argsort(-z)
        for i in order:
            c, r = col_idx[i], row_idx[i]
            if 0 <= c < COLS and 0 <= r < ROWS:
                col = cols[i]
                kind = kinds[i]
                if kind == 4:  # Twinkling fairy light
                    tw = 0.45 + 0.55 * math.sin(t * 5.0 + phases[i])
                    col = tuple(int(v * tw) for v in col)
                elif kind == 5:  # Star
                    tw = 0.8 + 0.2 * math.sin(t * 8.0)
                    col = tuple(min(255, int(v * tw)) for v in col)
                    star_surf = font.render("★", True, col)
                    screen.blit(star_surf, (c * CW, r * CH))
                    continue
                else:
                    shade = max(0.35, min(1.0, 0.85 - z[i] * 0.35))
                    col = tuple(int(v * shade) for v in col)

                ch = chr(int(chars[i]))
                surf = font.render(ch, True, col)
                screen.blit(surf, (c * CW, r * CH))

        # Draw message
        shown = min(len(MESSAGE), int(max(0.0, t - 2.0) * 14))
        msg = MESSAGE[:shown]
        start_c = (COLS - len(MESSAGE)) // 2
        msg_r = ROWS - 4
        for idx, ch in enumerate(msg):
            mcol = [RED, GOLD, GREEN_BOX][(idx // 2 + int(t * 2)) % 3]
            surf = font.render(ch, True, mcol)
            screen.blit(surf, ((start_c + idx) * CW, msg_r * CH))

        # HUD
        hud = f"t {t:05.2f}s   rotation {math.degrees(ang) % 360:05.1f}°   [Space] pause  [R] restart  [Esc] quit"
        screen.blit(font.render(hud, True, DIM), (CW, CH))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()