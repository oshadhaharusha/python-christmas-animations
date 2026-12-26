import math
import numpy as np
import pygame
from PIL import Image, ImageDraw
import music

# Resolution & Dot-Matrix cell size
W, H = 160, 96
CELL = 6
WIN_W, WIN_H = W * CELL, H * CELL


def build_base_room():
    img = Image.new("RGB", (W, H), (22, 18, 22))
    d = ImageDraw.Draw(img)

    # Brick wall
    d.rectangle([0, 0, W, 62], fill=(82, 68, 62))
    for y in range(0, 62, 6):
        offset = 6 if (y // 6) % 2 else 0
        for x in range(-6, W, 12):
            c = 78 + ((x * 7 + y * 13) % 18)
            d.rectangle([x + offset + 1, y + 1, x + offset + 11, y + 5], fill=(c, c - 14, c - 20))

    # Wooden floor
    d.rectangle([0, 62, W, H], fill=(86, 52, 30))
    for y in range(62, H, 4):
        d.line([0, y, W, y], fill=(64, 38, 20))

    # Rug
    d.polygon([(12, 70), (118, 70), (146, 94), (2, 94)], fill=(155, 38, 36))
    d.polygon([(20, 74), (110, 74), (132, 90), (14, 90)], outline=(225, 200, 150), width=1)

    # Fireplace
    d.rectangle([6, 30, 44, 68], fill=(108, 92, 82))
    d.rectangle([12, 46, 38, 66], fill=(22, 14, 12))
    d.rectangle([4, 28, 46, 32], fill=(75, 48, 28))  # Mantle
    # Stockings
    for sx in (14, 24, 34):
        d.rectangle([sx, 32, sx + 4, 41], fill=(190, 40, 40))
        d.rectangle([sx, 32, sx + 4, 34], fill=(240, 235, 225))
    # Wreath
    d.ellipse([18, 10, 32, 24], outline=(40, 115, 50), width=3)

    # Window (snowy night outside)
    d.rectangle([92, 14, 138, 50], fill=(20, 32, 58))
    d.rectangle([90, 12, 140, 52], outline=(95, 62, 38), width=2)
    d.line([115, 14, 115, 50], fill=(95, 62, 38), width=2)
    d.line([92, 32, 138, 32], fill=(95, 62, 38), width=2)
    # Curtains
    d.rectangle([86, 12, 92, 62], fill=(155, 45, 45))
    d.rectangle([138, 12, 144, 62], fill=(155, 45, 45))

    # Christmas Tree
    for i in range(5):
        y_top = 14 + i * 7
        half = 6 + i * 4
        d.polygon([(68, y_top), (68 - half, y_top + 13), (68 + half, y_top + 13)], fill=(30, 108, 45))
    d.rectangle([65, 58, 71, 66], fill=(80, 48, 26))

    # Armchair
    d.rounded_rectangle([88, 42, 116, 70], radius=5, fill=(38, 102, 110))
    d.rectangle([91, 56, 113, 66], fill=(48, 122, 130))

    # Side table & Mug
    d.ellipse([118, 58, 138, 65], fill=(135, 90, 55))
    d.rectangle([126, 65, 130, 74], fill=(90, 58, 32))
    d.rectangle([126, 54, 131, 59], fill=(235, 225, 215))

    return np.array(img, dtype=np.float32) / 255.0


def main():
    pygame.mixer.pre_init(music.SR, -16, 2, 1024)
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Living Room - Dot Matrix Christmas")
    clock = pygame.time.Clock()

    # Start procedural music box loop
    pcm = music.generate_music_box()
    sound = pygame.sndarray.make_sound(pcm)
    sound.play(loops=-1)

    base = build_base_room()
    rng = np.random.default_rng(17)

    # Fairy lights on the tree
    bulbs = []
    for i in range(28):
        row = rng.integers(18, 56)
        spread = int((row - 12) * 0.48)
        col = int(68 + rng.integers(-spread, spread + 1))
        col_rgb = [(1.0, 0.9, 0.5), (1.0, 0.25, 0.25), (0.3, 0.9, 1.0)][i % 3]
        bulbs.append((col, row, col_rgb, rng.random() * 6.28))

    # Falling snow outside window
    snow = np.stack([
        rng.uniform(93, 137, 45),
        rng.uniform(15, 49, 45),
        rng.uniform(4, 10, 45),
    ], axis=1)

    t = 0.0
    running = True
    while running:
        dt = clock.tick(24) / 1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                running = False

        t += dt
        frame = base.copy()

        # Snow animation
        snow[:, 1] = 15 + (snow[:, 1] - 15 + snow[:, 2] * dt) % 34
        for sx, sy, _ in snow:
            ix, iy = int(sx), int(sy)
            if 92 < ix < 138 and 14 < iy < 50:
                frame[iy, ix] = (0.85, 0.9, 1.0)

        # Fireplace flickering flames
        for fx in range(16, 34):
            h = int(6 + 4 * math.sin(t * 7 + fx * 0.6) + 2 * math.cos(t * 11 + fx))
            for fy in range(65 - h, 65):
                frac = (65 - fy) / max(1, h)
                frame[fy, fx] = (1.0, 0.85 * (1 - frac) + 0.25 * frac, 0.1)

        # Warm fireplace glow on floor
        glow = 0.12 + 0.04 * math.sin(t * 6.0)
        yy, xx = np.ogrid[:H, :W]
        dist = np.sqrt((xx - 25) ** 2 + (yy - 62) ** 2)
        warm_mask = np.clip(1.0 - dist / 48.0, 0.0, 1.0) * glow
        frame[:, :, 0] += warm_mask * 1.2
        frame[:, :, 1] += warm_mask * 0.6

        # Twinkling fairy lights & star
        for bx, by, bc, ph in bulbs:
            tw = 0.5 + 0.5 * math.sin(t * 4.0 + ph)
            frame[by, bx] = tuple(min(1.0, frame[by, bx, c] + bc[c] * tw) for c in range(3))
        frame[12:15, 67:70] = (1.0, 0.88, 0.35)

        # Sleeping cat breathing on rug
        cat_h = 4 + (1 if math.sin(t * 2.2) > 0 else 0)
        frame[78 - cat_h:80, 48:60] = (0.55, 0.55, 0.58)
        frame[76:79, 58:62] = (0.6, 0.6, 0.63)

        # Cocoa steam
        for s in range(4):
            sy = int(53 - ((t * 4 + s * 2.5) % 8))
            sx = int(128 + math.sin(t * 3 + s) * 1.2)
            frame[sy, sx] = (0.9, 0.9, 0.92)

        frame = np.clip(frame * 255, 0, 255).astype(np.uint8)

        # Render dot-matrix display
        screen.fill((6, 6, 8))
        r = CELL // 2 - 1
        for y in range(H):
            cy = y * CELL + CELL // 2
            for x in range(W):
                col = tuple(int(v) for v in frame[y, x])
                if col[0] + col[1] + col[2] > 18:
                    pygame.draw.circle(screen, col, (x * CELL + CELL // 2, cy), r)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()