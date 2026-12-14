"""Draws the moonlit woods: tall spruce near at hand, hillsides of it stepping
back into mist under the moon, and a cabin in a glade with its window lit,
in Osaka Jade's pigments.

    python3 moonlit-woods.py 3840 2160 landscapes/moonlit-woods-green.png

The same numbers draw the same picture, so it can be drawn again at another
size, and a pigment changed here changes it everywhere.
"""

import sys

import numpy as np
from PIL import Image, ImageDraw

# Osaka Jade's pigments, as core.nix's theme names them.
PIGMENTS = {
    "night": "#090f0d",
    "forest": "#111c18",
    "moss": "#32473B",
    "jade": "#509475",
    "seafoam": "#81B8A8",
    "cream": "#F7E8B2",
    "gold": "#E5C736",
}

# Which hill the cabin stands on, and how far across the picture.
CABIN_HILL = 8
CABIN_AT = 0.385


def linear(name):
    h = PIGMENTS[name].lstrip("#")
    srgb = np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def encoded(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


def mix(a, b, t):
    return a * (1 - t) + b * t


def noise1(n, octaves, rng, base=4, persistence=0.5):
    """Fractal value noise over n samples, in -1..1."""
    x = np.linspace(0, 1, n)
    out = np.zeros(n)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        k = base * 2**o
        pts = rng.uniform(-1, 1, k + 2)
        xi = x * k
        i = np.floor(xi).astype(int)
        f = xi - i
        f = f * f * (3 - 2 * f)
        out += amp * (pts[i] * (1 - f) + pts[i + 1] * f)
        total += amp
        amp *= persistence
    return out / total


def noise2(w, h, cells_x, cells_y, octaves, rng):
    """Fractal value noise over a w by h field, in 0..1, from grids scaled up."""
    out = np.zeros((h, w))
    amp, total = 1.0, 0.0
    for o in range(octaves):
        gx, gy = cells_x * 2**o + 1, cells_y * 2**o + 1
        grid = rng.uniform(0, 1, (gy, gx)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(grid, mode="F").resize((w, h), Image.BICUBIC))
        total += amp
        amp *= 0.5
    return np.clip(out / total, 0, 1)


def spruce(draw, cx, base, height, width, rng, lean=0.0):
    """One spruce's silhouette: a trunk, and tiers of boughs that droop from
    it, each hung with a fringe of needles where it's large enough to show."""
    top = base - height
    trunk = max(0.8, width * 0.04)
    draw.polygon(
        [
            (cx - trunk, base + height * 0.03),
            (cx + trunk, base + height * 0.03),
            (cx + lean * height + trunk * 0.25, top),
            (cx + lean * height - trunk * 0.25, top),
        ],
        fill=255,
    )
    tiers = int(np.clip(height / 9.0, 6, 34) + rng.normal(0, 1.2))
    crown = rng.uniform(0.84, 0.93)
    fine = height > 420
    for side in (-1, 1):
        for k in range(tiers):
            t = (k + rng.uniform(0.0, 0.6)) / tiers
            y = top + height * crown * t**0.9 + height * 0.03
            axis = cx + lean * (base - y)
            reach = width * (0.05 + 0.95 * t**0.85) * rng.uniform(0.66, 1.12)
            thick = height / tiers * rng.uniform(0.8, 1.2)
            droop = thick * rng.uniform(0.5, 1.0) + reach * rng.uniform(0.10, 0.24)
            lift = droop * rng.uniform(0.0, 0.35)

            def spine(f):
                return (
                    axis + side * reach * f,
                    y + droop * f**1.4 - lift * f**5,
                )

            def girth(f):
                return thick * (0.62 - 0.50 * f)

            steps = 8 if fine else 3
            upper, lower = [], []
            for s in range(steps + 1):
                f = s / steps
                px, py = spine(f)
                upper.append((px, py - girth(f)))
                lower.append((px, py + girth(f) * 0.8))
            draw.polygon(upper + lower[::-1], fill=255)
            if not fine:
                # A small tree's boughs end in one hanging tip.
                px, py = spine(0.72)
                draw.polygon(
                    [spine(0.45), spine(1.0), (px, py + thick * 0.55)], fill=255
                )
                continue
            # The fringe: needles hanging under the bough, longer near the
            # trunk, so its underside reads as needles rather than an edge.
            count = max(4, int(reach / (thick * 0.55)))
            for n in range(count):
                f = (n + rng.uniform(0.1, 0.9)) / count
                px, py = spine(f)
                span = thick * rng.uniform(0.22, 0.36) * (1.1 - 0.5 * f)
                hang = thick * rng.uniform(0.35, 0.85) * (1.1 - 0.5 * f)
                sway = side * hang * rng.uniform(0.1, 0.5)
                draw.polygon(
                    [(px - span, py), (px + span, py), (px + sway, py + girth(f) * 0.8 + hang)],
                    fill=255,
                )


def tuft(draw, x, y, size, rng):
    """A tuft of grass: thin blades bending out from one foot."""
    for _ in range(int(rng.integers(5, 12))):
        lean = rng.normal(0, 0.28)
        tall = size * rng.uniform(0.35, 1.0)
        wide = max(0.7, size * rng.uniform(0.018, 0.034))
        foot = x + rng.normal(0, size * 0.06)
        bend = (foot + lean * tall * 0.30, y - tall * 0.55)
        tip = (foot + lean * tall * 1.15, y - tall)
        draw.polygon(
            [(foot - wide, y), (bend[0] - wide * 0.7, bend[1]), tip,
             (bend[0] + wide * 0.7, bend[1]), (foot + wide, y)],
            fill=255,
        )


def cabin(draw, x, base, size):
    """A cabin, small among the trees: walls, a pitched roof and a chimney."""
    wide, tall = size * 1.25, size * 0.62
    draw.rectangle([x - wide / 2, base - tall, x + wide / 2, base + size], fill=255)
    draw.polygon(
        [(x - wide * 0.62, base - tall), (x, base - tall - size * 0.52), (x + wide * 0.62, base - tall)],
        fill=255,
    )
    draw.rectangle(
        [x - wide * 0.34, base - tall - size * 0.58, x - wide * 0.22, base - tall], fill=255
    )


def coverage(mask, width, height):
    return np.asarray(mask.resize((width, height), Image.LANCZOS)).astype(float) / 255.0


def render(width, height, seed=7, scale=2):
    rng = np.random.default_rng(seed)
    W, H = width * scale, height * scale
    unit = H / 2160.0

    night, forest = linear("night"), linear("forest")
    moss, jade = linear("moss"), linear("jade")
    seafoam, cream = linear("seafoam"), linear("cream")

    yy = np.linspace(0, 1, height)[:, None]
    xx = np.linspace(0, 1, width)[None, :]
    across = np.linspace(-1, 1, W)

    # The sky: night overhead, and a jade glow low down and round the moon.
    horizon = 0.40
    glow = np.exp(-(((yy - horizon) / 0.26) ** 2))
    moon_x, moon_y = 0.672, 0.185
    aspect = width / height
    dist = np.sqrt(((xx - moon_x) * aspect) ** 2 + (yy - moon_y) ** 2)
    near_moon = np.exp(-((dist / 0.40) ** 2))
    amount = 0.015 + 0.40 * glow + 0.36 * near_moon
    streaks = noise2(width, height, 2, 16, 4, rng)
    # Night overhead: the moon stands high, so its glow is drawn down at the
    # very top, where the desktop draws small things over the picture.
    overhead = np.clip(yy / 0.14, 0, 1)
    overhead = 0.52 + 0.48 * overhead * overhead * (3 - 2 * overhead)
    amount = np.clip(amount * (0.80 + 0.40 * streaks) * overhead, 0, 1)
    sky_low = mix(moss, jade, 0.72)
    image = mix(night[None, None, :], sky_low[None, None, :], amount[..., None])

    # The moon, pale through the haze, and its halo.
    radius = 0.034
    disc = np.clip((radius - dist) / (1.5 / height) + 0.5, 0, 1)
    halo = np.exp(-((dist / 0.080) ** 2)) * 0.20
    moon = mix(seafoam, cream, 0.55) * 0.60
    image = image + halo[..., None] * moon[None, None, :]
    image = mix(image, moon[None, None, :], disc[..., None])

    # The hills, far to near: two bare ranges, then spurs of forest coming
    # down from either side by turns. Each is rows of trees down its slope,
    # its foot lost in the mist the next one stands in.
    haze = mix(moss, jade, 0.62)
    far = mix(haze, forest, 0.30)
    hills = [
        # top, amplitude, tilt, tree height, depth (0 far, 1 near)
        (0.300, 0.080, 0.00, 0, 0.00),
        (0.350, 0.050, 0.04, 26, 0.10),
        (0.385, 0.040, -0.09, 38, 0.20),
        (0.425, 0.038, 0.12, 56, 0.30),
        (0.470, 0.038, -0.15, 82, 0.40),
        (0.520, 0.038, 0.18, 120, 0.50),
        (0.580, 0.036, -0.21, 170, 0.60),
        (0.650, 0.034, 0.22, 240, 0.70),
        (0.735, 0.032, -0.20, 330, 0.80),
        (0.830, 0.028, 0.14, 450, 0.88),
        (0.925, 0.022, -0.10, 600, 0.95),
    ]
    for index, (top, amp, tilt, tree, depth) in enumerate(hills):
        last = index + 1 == len(hills)
        next_top, next_depth = (1.0, 1.0) if last else (hills[index + 1][0], hills[index + 1][4])
        ridge = (top + tilt * across + amp * noise1(W, 5, rng, base=2 + index // 3)) * H
        head = top - amp - abs(tilt)
        foot = next_top + 0.035
        pool = np.clip((yy - head) / max(foot - head, 1e-3), 0, 1) ** 2.0
        wisps = noise2(width, height, 3, 10, 3, rng)
        pool = np.clip(pool * (0.40 + 1.0 * wisps) * (1 - depth) ** 0.95 * 0.95, 0, 1)
        rows = 1 if not tree else 5
        for row in range(rows):
            step = row / rows
            line = ridge + row * tree * unit * 0.62
            mask = Image.new("L", (W, H), 0)
            draw = ImageDraw.Draw(mask)
            draw.polygon(
                [(0, H)] + list(zip(range(W), line.tolist())) + [(W - 1, H)], fill=255
            )
            # The cabin's clearing: no tree stands in front of it.
            clear = (1.0 - 0.45 * row) * tree * unit * 0.7 if index == CABIN_HILL and row < 2 else 0.0
            home = CABIN_AT * W
            if index > CABIN_HILL:
                clear = 0.42 * tree * unit
            lit = index == CABIN_HILL and row == 0
            if lit:
                cabin(draw, home, ridge[int(home)] + 6 * unit, 84 * unit)
            if tree:
                x = rng.uniform(-tree, 0) * unit
                spread = 0.28 + 0.14 * depth
                while x < W + tree * unit:
                    size = tree * unit * float(np.clip(rng.lognormal(0, spread), 0.5, 1.9))
                    at = int(np.clip(x, 0, W - 1))
                    if abs(x - home) > clear:
                        spruce(
                            draw, x, line[at] + size * 0.12, size,
                            size * rng.uniform(0.19, 0.28), rng, lean=rng.normal(0, 0.010),
                        )
                    x += size * rng.uniform(0.10, 0.34)
            alpha = coverage(mask, width, height)
            colour = mix(far, night, mix(depth, next_depth, step * 0.8) ** 0.75)
            body = mix(colour[None, None, :], haze[None, None, :], pool[..., None])
            image = mix(image, body, alpha[..., None])
            if lit:
                # Its one window, lit, and the little light it throws.
                wx = (home + 16 * unit) / W
                wy = (ridge[int(home)] - 25 * unit) / H
                dx = (xx - wx) * aspect
                dy = yy - wy
                pane = np.clip((10 * unit / H - np.abs(dx)) * height + 0.5, 0, 1) * np.clip(
                    (13.5 * unit / H - np.abs(dy)) * height + 0.5, 0, 1
                )
                # Its glazing bars, a cross: through a terminal's page four
                # small panes read as a window, where one lit oblong reads
                # as a cell of the terminal's.
                bar = 1.6 * unit / H
                pane = pane * np.clip(
                    np.maximum((np.abs(dx) - bar), 0) * height * 2, 0, 1
                ) * np.clip(np.maximum((np.abs(dy) - bar), 0) * height * 2, 0, 1)
                lamp = mix(linear("gold"), cream, 0.35) * 0.85
                spill = np.exp(-((np.sqrt(dx**2 + dy**2) / (48 * unit / H)) ** 2)) * 0.10
                image = image + spill[..., None] * lamp[None, None, :]
                image = mix(image, lamp[None, None, :], pane[..., None])

    # The trees he stands among, at either side, the ground under them and
    # the grass on it.
    mask = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(mask)
    ground = (0.968 + 0.010 * noise1(W, 4, rng, base=3)) * H
    draw.polygon([(0, H)] + list(zip(range(W), ground.tolist())) + [(W - 1, H)], fill=255)
    stands = [
        (0.012, 1180), (0.040, 1860), (0.108, 1480), (0.166, 1040), (0.214, 1320),
        (0.258, 760), (0.300, 980),
        (0.990, 1260), (0.962, 1980), (0.902, 1540), (0.848, 1160), (0.800, 1380),
        (0.757, 820), (0.720, 1020), (0.545, 700), (0.508, 960), (0.478, 540),
    ]
    for at, size in stands:
        size = size * unit * rng.uniform(0.94, 1.06)
        spruce(
            draw, at * W, 0.984 * H, size, size * rng.uniform(0.20, 0.25), rng,
            lean=rng.normal(0, 0.005),
        )
    # Grass in drifts: thick where the noise says, bare between.
    drift = noise1(W, 3, rng, base=9)
    x = 0.0
    while x < W:
        at = int(x)
        if drift[at] > -0.15:
            tuft(draw, x, ground[at] + 5 * unit, rng.uniform(26, 58) * unit * (0.7 + drift[at]), rng)
        x += rng.uniform(10, 46) * unit
    alpha = coverage(mask, width, height)
    image = mix(image, np.broadcast_to(night[None, None, :], image.shape), alpha[..., None])

    # Each value is rounded up or down by chance, as near as it is to
    # either, so the sky's slow gradients show no bands in eight bits.
    out = encoded(image) * 255.0 + rng.uniform(0, 1, image.shape)
    return Image.fromarray(np.clip(np.floor(out), 0, 255).astype(np.uint8), "RGB")


if __name__ == "__main__":
    render(int(sys.argv[1]), int(sys.argv[2])).save(sys.argv[3], optimize=True)
