#!/usr/bin/env python3
"""Generate 7 clean, print-ready SVG figures for
The "Pro Enough" Guide to Prime Numbers: From Euclid to the Hunt for Giant Primes.

Pure Python 3 standard library — zero external dependencies.

Run:
    python3 figures/make_figures.py
"""
from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent

FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
INK = "#0f172a"
SLATE = "#475569"
MUTED = "#64748b"
LIGHT_BG = "#f8fafc"
BORDER = "#cbd5e1"
GRID = "#e2e8f0"
BLUE = "#2563eb"
BLUE_BG = "#eff6ff"
BLUE_MID = "#93c5fd"
GREEN = "#16a34a"
GREEN_BG = "#f0fdf4"
RED = "#dc2626"
RED_BG = "#fef2f2"
AMBER = "#d97706"
AMBER_BG = "#fffbeb"
PURPLE = "#7c3aed"
PURPLE_BG = "#f5f3ff"


def svg_wrap(w: int, h: int, body: str, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" fill="{INK}">\n'
        f"  <defs>\n"
        f"    <style>\n"
        f"      text {{ font-family: {FONT}; }}\n"
        f"      .mono {{ font-family: {MONO}; }}\n"
        f"      .title {{ font-size: 14px; font-weight: 700; fill: {INK}; }}\n"
        f"      .sub {{ font-size: 11.5px; font-weight: 700; fill: {SLATE}; }}\n"
        f"      .lbl {{ font-size: 11px; font-weight: 600; fill: {INK}; }}\n"
        f"      .sm {{ font-size: 10px; fill: {SLATE}; }}\n"
        f"      .xs {{ font-size: 9px; fill: {MUTED}; }}\n"
        f"      .hdr {{ font-size: 10.5px; font-weight: 700; fill: #ffffff; }}\n"
        f"    </style>\n"
        f'    <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{BLUE}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowSlate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{SLATE}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{GREEN}"/>\n'
        f"    </marker>\n"
        f'    <marker id="arrowRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">\n'
        f'      <path d="M 0 1 L 10 5 L 0 9 z" fill="{RED}"/>\n'
        f"    </marker>\n"
        f"{defs}\n"
        f"  </defs>\n"
        f'  <rect width="{w}" height="{h}" fill="#ffffff" rx="8"/>\n'
        f"{body}\n"
        f"</svg>\n"
    )


def sieve_flags(limit: int) -> list[bool]:
    flags = [True] * (limit + 1)
    flags[0] = flags[1] = False
    for p in range(2, math.isqrt(limit) + 1):
        if flags[p]:
            for m in range(p * p, limit + 1, p):
                flags[m] = False
    return flags


def li_val(x: float, steps: int = 800) -> float:
    li_2 = 1.0451637801174927
    if x <= 2.0:
        return li_2
    a, b = math.log(2.0), math.log(float(x))
    h = (b - a) / steps
    total = math.exp(a) / a + math.exp(b) / b
    for i in range(1, steps):
        u = a + i * h
        total += (4.0 if i % 2 == 1 else 2.0) * (math.exp(u) / u)
    return li_2 + total * h / 3.0


# ---------------------------------------------------------------------------
# Figure 1: Sieve of Eratosthenes (1 to 100)
# ---------------------------------------------------------------------------

def make_fig01() -> None:
    w, h = 760, 415
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">Sieve of Eratosthenes from 1 to 100 (Crossing Out Multiples up to &#8730;100 = 10)</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Only four passes (p = 2, 3, 5, 7) are needed; every remaining uncrossed number is guaranteed prime (25 primes total).</text>'
    )

    gx, gy = 24, 62
    cw, ch = 44, 33
    is_p = sieve_flags(100)

    def cell_style(n: int) -> tuple[str, str, str, bool]:
        """Return (fill, stroke, text_color, is_prime)."""
        if n == 1:
            return ("#e2e8f0", "#94a3b8", "#64748b", False)
        if is_p[n]:
            return (BLUE, "#1d4ed8", "#ffffff", True)
        if n % 2 == 0:
            return ("#fee2e2", "#fca5a5", "#991b1b", False)
        if n % 3 == 0:
            return ("#fef3c7", "#fcd34d", "#92400e", False)
        if n % 5 == 0:
            return ("#dcfce7", "#86efac", "#166534", False)
        if n % 7 == 0:
            return ("#ede9fe", "#c4b5fd", "#5b21b6", False)
        return (LIGHT_BG, BORDER, SLATE, False)

    for n in range(1, 101):
        r = (n - 1) // 10
        c = (n - 1) % 10
        x = gx + c * cw
        y = gy + r * ch
        fill, stroke, tcol, prime_flag = cell_style(n)
        parts.append(
            f'<rect x="{x + 2}" y="{y + 2}" width="{cw - 4}" height="{ch - 4}" '
            f'rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        )
        weight = "700" if prime_flag else "500"
        parts.append(
            f'<text x="{x + cw / 2:.1f}" y="{y + 21}" text-anchor="middle" '
            f'font-size="11.5" font-weight="{weight}" fill="{tcol}">{n}</text>'
        )
        if n == 1:
            parts.append(
                f'<line x1="{x + 7}" y1="{y + 7}" x2="{x + cw - 7}" y2="{y + ch - 7}" '
                f'stroke="#64748b" stroke-width="1.5"/>'
            )

    # Legend & insight panel on the right
    lx = 486
    parts.append(
        f'<rect x="{lx}" y="{gy + 2}" width="250" height="330" rx="8" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1.2"/>'
    )
    parts.append(f'<text x="{lx + 16}" y="{gy + 24}" class="sub">Color Key (Smallest Factor)</text>')

    legend_items = [
        (BLUE, "#1d4ed8", "Prime number (25 found)", "#ffffff", "P"),
        ("#e2e8f0", "#94a3b8", "1 (unit — neither prime nor comp.)", "#64748b", "1"),
        ("#fee2e2", "#fca5a5", "Pass 1: multiples of 2 (from 4)", "#991b1b", "2k"),
        ("#fef3c7", "#fcd34d", "Pass 2: multiples of 3 (from 9)", "#92400e", "3k"),
        ("#dcfce7", "#86efac", "Pass 3: multiples of 5 (from 25)", "#166534", "5k"),
        ("#ede9fe", "#c4b5fd", "Pass 4: multiples of 7 (from 49)", "#5b21b6", "7k"),
    ]
    ly = gy + 38
    for fill, stroke, label, tcol, badge in legend_items:
        parts.append(
            f'<rect x="{lx + 16}" y="{ly}" width="28" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        )
        parts.append(
            f'<text x="{lx + 30}" y="{ly + 14}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{tcol}">{badge}</text>'
        )
        parts.append(f'<text x="{lx + 54}" y="{ly + 14}" class="sm">{escape(label)}</text>')
        ly += 28

    # Key insight box inside right panel
    parts.append(
        f'<line x1="{lx + 16}" y1="{ly + 4}" x2="{lx + 234}" y2="{ly + 4}" stroke="{BORDER}" stroke-width="1"/>'
    )
    parts.append(f'<text x="{lx + 16}" y="{ly + 22}" class="lbl">Why stop at p = 7?</text>')
    notes = [
        "Next prime is 11, and 11&#178; = 121 &gt; 100.",
        "Every composite &#8804; 100 must have a",
        "prime factor &#8804; &#8730;100 = 10.",
        "Notice Pass 4 only newly marks",
        "three cells: 49, 77, and 91!",
    ]
    ny = ly + 39
    for line in notes:
        parts.append(f'<text x="{lx + 16}" y="{ny}" class="sm">{line}</text>')
        ny += 15.5

    (OUT / "fig01_sieve_eratosthenes.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 2: Prime Counting Function pi(x) vs x/ln(x) vs li(x)
# ---------------------------------------------------------------------------

def make_fig02() -> None:
    w, h = 760, 360
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">Prime Number Theorem: Exact &#960;(x) vs. x/ln(x) and Logarithmic Integral li(x)</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Left: counts up to x = 2,000. Right: relative ratio (estimate / &#960;(x)) from 10&#178; to 10&#8311; showing li(x) hugs &#960;(x) far tighter.</text>'
    )

    # --- Left Panel: x in [0, 2000], y in [0, 350] ---
    lx0, ly0, lw, lh = 66, 70, 300, 225
    parts.append(f'<rect x="{lx0}" y="{ly0}" width="{lw}" height="{lh}" fill="{LIGHT_BG}" stroke="{BORDER}"/>')
    parts.append(f'<text x="{lx0 + lw / 2:.1f}" y="{ly0 + 18}" text-anchor="middle" class="lbl">Counts up to x = 2,000</text>')

    max_x, max_y = 2000.0, 350.0
    def sx1(xv: float) -> float:
        return lx0 + (xv / max_x) * lw
    def sy1(yv: float) -> float:
        return ly0 + lh - (yv / max_y) * lh

    for gv in (0, 100, 200, 300):
        yy = sy1(gv)
        parts.append(f'<line x1="{lx0}" y1="{yy:.1f}" x2="{lx0 + lw}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{lx0 - 8}" y="{yy + 3.5:.1f}" text-anchor="end" class="xs">{gv}</text>')
    for gx in (0, 500, 1000, 1500, 2000):
        xx = sx1(gx)
        parts.append(f'<line x1="{xx:.1f}" y1="{ly0}" x2="{xx:.1f}" y2="{ly0 + lh}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{ly0 + lh + 15}" text-anchor="middle" class="xs">{gx:,}</text>')

    flags = sieve_flags(2000)
    pi_arr = [0] * 2001
    c = 0
    for i in range(1, 2001):
        if flags[i]:
            c += 1
        pi_arr[i] = c

    pts_pi = []
    pts_xln = []
    pts_li = []
    for xv in range(20, 2001, 20):
        pts_pi.append(f"{sx1(xv):.1f},{sy1(pi_arr[xv]):.1f}")
        pts_xln.append(f"{sx1(xv):.1f},{sy1(xv / math.log(xv)):.1f}")
        pts_li.append(f"{sx1(xv):.1f},{sy1(li_val(xv, 200)):.1f}")

    parts.append(f'<polyline fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="5,3" points="{" ".join(pts_li)}"/>')
    parts.append(f'<polyline fill="none" stroke="{BLUE}" stroke-width="2.2" points="{" ".join(pts_pi)}"/>')
    parts.append(f'<polyline fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="2,3" points="{" ".join(pts_xln)}"/>')

    # Axis labels left
    parts.append(f'<text x="{lx0 + lw / 2:.1f}" y="{ly0 + lh + 34}" text-anchor="middle" class="sm">x (upper bound)</text>')
    parts.append(
        f'<text x="20" y="{ly0 + lh / 2:.1f}" text-anchor="middle" class="sm" '
        f'transform="rotate(-90 20 {ly0 + lh / 2:.1f})">Prime count</text>'
    )

    # --- Right Panel: Ratio estimate / pi(x) for x = 10^2 .. 10^7 ---
    rx0, ry0, rw, rh = 434, 70, 302, 225
    parts.append(f'<rect x="{rx0}" y="{ry0}" width="{rw}" height="{rh}" fill="{LIGHT_BG}" stroke="{BORDER}"/>')
    parts.append(f'<text x="{rx0 + rw / 2:.1f}" y="{ry0 + 18}" text-anchor="middle" class="lbl">Ratio to Exact &#960;(x) (1.00 = Perfect)</text>')

    exact_data = [
        (2, 25),
        (3, 168),
        (4, 1229),
        (5, 9592),
        (6, 78498),
        (7, 664579),
    ]
    ymin, ymax = 0.80, 1.25
    def sx2(k: float) -> float:
        return rx0 + ((k - 2.0) / 5.0) * (rw - 28) + 14
    def sy2(rv: float) -> float:
        return ry0 + rh - ((rv - ymin) / (ymax - ymin)) * (rh - 30) - 8

    for rv in (0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20):
        yy = sy2(rv)
        stroke = SLATE if abs(rv - 1.0) < 1e-6 else GRID
        sw = "1.4" if abs(rv - 1.0) < 1e-6 else "1"
        parts.append(f'<line x1="{rx0}" y1="{yy:.1f}" x2="{rx0 + rw}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="{sw}"/>')
        if rv in (0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20):
            parts.append(f'<text x="{rx0 - 6}" y="{yy + 3.5:.1f}" text-anchor="end" class="xs">{rv:.2f}</text>')

    r_xln = []
    r_li = []
    for k, pi_v in exact_data:
        xv = 10 ** k
        xx = sx2(k)
        parts.append(f'<line x1="{xx:.1f}" y1="{ry0 + 22}" x2="{xx:.1f}" y2="{ry0 + rh}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{ry0 + rh + 15}" text-anchor="middle" class="xs">10^{k}</text>')
        rat_xln = (xv / math.log(xv)) / pi_v
        rat_li = li_val(xv, 800) / pi_v
        r_xln.append((xx, sy2(rat_xln), rat_xln))
        r_li.append((xx, sy2(rat_li), rat_li))

    parts.append(f'<polyline fill="none" stroke="{GREEN}" stroke-width="2.2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _ in r_li)}"/>')
    parts.append(f'<polyline fill="none" stroke="{RED}" stroke-width="2.2" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y, _ in r_xln)}"/>')
    for x, y, _ in r_li:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{GREEN}"/>')
    for x, y, _ in r_xln:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{RED}"/>')

    # Value callouts at 10^7
    parts.append(f'<text x="{r_li[-1][0] - 8:.1f}" y="{r_li[-1][1] - 10:.1f}" text-anchor="end" font-size="9.5" font-weight="700" fill="{GREEN}">li(10^7)/&#960; = 1.0005</text>')
    parts.append(f'<text x="{r_xln[-1][0] - 2:.1f}" y="{r_xln[-1][1] + 22:.1f}" text-anchor="end" font-size="9.5" font-weight="700" fill="{RED}">(x/ln x)/&#960; = 0.9336</text>')
    parts.append(f'<text x="{rx0 + rw / 2:.1f}" y="{ry0 + rh + 34}" text-anchor="middle" class="sm">x (log scale)</text>')

    # Shared Legend at bottom
    ly = 338
    parts.append(f'<line x1="150" y1="{ly}" x2="178" y2="{ly}" stroke="{BLUE}" stroke-width="2.5"/>')
    parts.append(f'<text x="184" y="{ly + 4}" class="sm">Exact &#960;(x)</text>')
    parts.append(f'<line x1="278" y1="{ly}" x2="306" y2="{ly}" stroke="{GREEN}" stroke-width="2.5" stroke-dasharray="5,3"/>')
    parts.append(f'<text x="312" y="{ly + 4}" class="sm">li(x) (logarithmic integral)</text>')
    parts.append(f'<line x1="482" y1="{ly}" x2="510" y2="{ly}" stroke="{RED}" stroke-width="2.5" stroke-dasharray="2,3"/>')
    parts.append(f'<text x="516" y="{ly + 4}" class="sm">x / ln(x) (asymptotic rule of thumb)</text>')

    (OUT / "fig02_pnt_pi_vs_li.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 3: Ulam Spiral (41x41 exact prime spiral + 7x7 numbered center)
# ---------------------------------------------------------------------------

def make_fig03() -> None:
    w, h = 760, 420
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">The Ulam Spiral (1 to 1,681): Prime Numbers Align Along Quadratic Diagonals</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Left: integers 1..1,681 spiraled outward from the center (blue dots = primes). Right: how the spiral turns and why diagonals appear.</text>'
    )

    N = 41
    is_p = sieve_flags(N * N)

    # Generate spiral coordinates (dx, dy) for 1..N*N
    coords: dict[int, tuple[int, int]] = {}
    x = y = 0
    coords[1] = (0, 0)
    dirs = [(1, 0), (0, -1), (-1, 0), (0, 1)]  # Right, Up, Left, Down
    step_len = 1
    val = 2
    d_idx = 0
    while val <= N * N:
        for _ in range(2):
            dx, dy = dirs[d_idx % 4]
            for _ in range(step_len):
                if val > N * N:
                    break
                x += dx
                y += dy
                coords[val] = (x, y)
                val += 1
            d_idx += 1
        step_len += 1

    # Draw 41x41 spiral on the left
    ox, oy = 24, 62
    cell = 8.2
    half = N // 2
    box_size = N * cell
    parts.append(
        f'<rect x="{ox - 4}" y="{oy - 4}" width="{box_size + 8:.1f}" height="{box_size + 8:.1f}" '
        f'rx="6" fill="#0f172a" stroke="{BORDER}" stroke-width="1.2"/>'
    )

    for num, (gx, gy) in coords.items():
        cx = ox + (gx + half + 0.5) * cell
        cy = oy + (gy + half + 0.5) * cell
        if num == 1:
            parts.append(f'<rect x="{cx - 3:.1f}" y="{cy - 3:.1f}" width="6" height="6" fill="{AMBER}"/>')
        elif is_p[num]:
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.7" fill="#60a5fa"/>')
        else:
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="0.8" fill="#334155"/>')

    # Right side: 5x5 numbered center diagram + explanation
    rx = 390
    parts.append(
        f'<rect x="{rx}" y="{oy - 4}" width="346" height="{box_size + 8:.1f}" rx="8" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1.2"/>'
    )
    parts.append(f'<text x="{rx + 18}" y="{oy + 18}" class="sub">Zoomed Center (1 to 25)</text>')

    # 5x5 grid
    zcell = 34
    zx0 = rx + 88
    zy0 = oy + 32
    for num in range(1, 26):
        gx, gy = coords[num]
        px = zx0 + (gx + 2) * zcell
        py = zy0 + (gy + 2) * zcell
        if num == 1:
            fill, stroke, tcol = AMBER_BG, AMBER, "#92400e"
        elif is_p[num]:
            fill, stroke, tcol = BLUE, "#1d4ed8", "#ffffff"
        else:
            fill, stroke, tcol = "#ffffff", BORDER, SLATE
        parts.append(
            f'<rect x="{px + 2}" y="{py + 2}" width="{zcell - 4}" height="{zcell - 4}" '
            f'rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        )
        parts.append(
            f'<text x="{px + zcell / 2:.1f}" y="{py + 21}" text-anchor="middle" '
            f'font-size="11" font-weight="700" fill="{tcol}">{num}</text>'
        )

    # Explanation below zoomed 5x5
    ey = zy0 + 5 * zcell + 22
    parts.append(f'<text x="{rx + 18}" y="{ey}" class="lbl">Why Do Diagonals Light Up?</text>')
    lines = [
        "Each complete turn adds 8n to the perimeter, so every",
        "straight diagonal follows a quadratic polynomial:",
        "   f(n) = 4n&#178; + bn + c",
        "Some quadratics (like Euler's 4n&#178; &#8722; 2n + 41) avoid",
        "small factors (2, 3, 5, 7...) and stay unusually",
        "prime-rich, creating striking bright streaks.",
    ]
    for idx, line in enumerate(lines):
        cls = "mono" if idx == 2 else "sm"
        col = BLUE if idx == 2 else SLATE
        parts.append(f'<text x="{rx + 18}" y="{ey + 18 + idx * 16}" class="{cls}" font-size="10.5" fill="{col}">{line}</text>')

    # Mini legend at bottom left
    parts.append(f'<rect x="24" y="402" width="8" height="8" fill="{AMBER}"/>')
    parts.append('<text x="37" y="410" class="xs">Start (1)</text>')
    parts.append('<circle cx="104" cy="406" r="3.5" fill="#60a5fa"/>')
    parts.append(f'<text x="113" y="410" class="xs">Prime ({sum(is_p)} primes in 1..1,681)</text>')
    parts.append('<circle cx="282" cy="406" r="2" fill="#64748b"/>')
    parts.append('<text x="290" y="410" class="xs">Composite</text>')

    (OUT / "fig03_ulam_spiral.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 4: Record Largest Known Primes Timeline (Log Digits + EFF Prizes)
# ---------------------------------------------------------------------------

def make_fig04() -> None:
    w, h = 760, 390
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">Growth of the Largest Known Prime (1952&#8211;2026) and EFF Prize Thresholds</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Logarithmic scale of decimal digits. Every record since 1996 (GIMPS) is a Mersenne prime; 2024 inaugurated the cloud-GPU era.</text>'
    )

    px, py, pw, ph = 74, 82, 650, 248
    min_yr, max_yr = 1950, 2028
    min_log, max_log = 2.0, 9.4  # 10^2 = 100 digits up to 2.5e9 digits

    def sx(yr: float) -> float:
        return px + ((yr - min_yr) / (max_yr - min_yr)) * pw

    def sy(digits: float) -> float:
        ld = math.log10(digits)
        return py + ph - ((ld - min_log) / (max_log - min_log)) * ph

    # Era background bands
    eras = [
        (1950, 1978, "#f8fafc", "Mainframes"),
        (1978, 1996, "#eff6ff", "Supercomputers"),
        (1996, 2024, "#f0fdf4", "GIMPS Volunteer CPUs"),
        (2024, 2028, "#f5f3ff", "GPU"),
    ]
    for y1, y2, bg, label in eras:
        x1, x2 = sx(y1), sx(y2)
        parts.append(f'<rect x="{x1:.1f}" y="{py}" width="{x2 - x1:.1f}" height="{ph}" fill="{bg}"/>')
        parts.append(
            f'<text x="{(x1 + x2) / 2:.1f}" y="{py - 6}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{MUTED}">{label}</text>'
        )

    parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="none" stroke="{BORDER}" stroke-width="1.2"/>')

    # Horizontal gridlines (powers of 10 digits)
    y_ticks = [
        (1e2, "100"),
        (1e3, "1K"),
        (1e4, "10K"),
        (1e5, "100K"),
        (1e6, "1M"),
        (1e7, "10M"),
        (1e8, "100M"),
        (1e9, "1B"),
    ]
    for val, lbl in y_ticks:
        yy = sy(val)
        parts.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px + pw}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{px - 8}" y="{yy + 3.5:.1f}" text-anchor="end" class="xs">{lbl}</text>')

    # Vertical year ticks
    for yr in range(1950, 2029, 10):
        xx = sx(yr)
        parts.append(f'<line x1="{xx:.1f}" y1="{py}" x2="{xx:.1f}" y2="{py + ph}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{py + ph + 16}" text-anchor="middle" class="xs">{yr}</text>')

    # EFF Prize horizontal lines
    eff_lines = [
        (1e6, GREEN, "EFF $50K (Claimed 2000)", 1953),
        (1e7, GREEN, "EFF $100K (Claimed 2009)", 1953),
        (1e8, AMBER, "EFF $150K (Unclaimed as of Dec 2026)", 1953),
        (1e9, RED, "EFF $250K (Unclaimed as of Dec 2026)", 1953),
    ]
    for val, col, text, lx_yr in eff_lines:
        yy = sy(val)
        parts.append(f'<line x1="{px}" y1="{yy:.1f}" x2="{px + pw}" y2="{yy:.1f}" stroke="{col}" stroke-width="1.3" stroke-dasharray="5,4"/>')
        parts.append(f'<text x="{sx(lx_yr):.1f}" y="{yy - 4:.1f}" font-size="9" font-weight="700" fill="{col}">{escape(text)}</text>')

    # Historical record points (year, digits, label, dx, dy, anchor)
    records = [
        (1952.1, 157, "M521 (SWAC, 1952)", 8, 12, "start"),
        (1961.9, 1332, "", 0, 0, "start"),
        (1963.4, 3376, "M11213 (1963)", 8, 10, "start"),
        (1971.2, 6002, "", 0, 0, "start"),
        (1979.3, 13395, "M44497 (Cray-1)", 8, 11, "start"),
        (1985.7, 65050, "", 0, 0, "start"),
        (1994.0, 258716, "", 0, 0, "start"),
        (1996.9, 420921, "GIMPS 1st (1996)", -6, 14, "end"),
        (1999.4, 2098960, "M6972593 (2.1M)", 8, 12, "start"),
        (2005.9, 9152052, "", 0, 0, "start"),
        (2008.6, 12978189, "M43112609 (13.0M)", -8, -8, "end"),
        (2013.1, 17425170, "", 0, 0, "start"),
        (2016.0, 22338618, "", 0, 0, "start"),
        (2018.9, 24862048, "M82589933 (24.9M)", -8, 14, "end"),
        (2024.8, 41024320, "M136279841 (41.0M, 2024)", -8, -9, "end"),
    ]
    pts = " ".join(f"{sx(yr):.1f},{sy(d):.1f}" for yr, d, *_ in records)
    parts.append(f'<polyline fill="none" stroke="{BLUE}" stroke-width="2.4" points="{pts}"/>')

    for yr, d, lbl, dx, dy, anchor in records:
        cx, cy = sx(yr), sy(d)
        is_latest = yr > 2024
        r = 5.0 if is_latest else 3.3
        fill = PURPLE if is_latest else BLUE
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="#ffffff" stroke-width="1.2"/>')
        if lbl:
            col = PURPLE if is_latest else INK
            weight = "700" if is_latest else "600"
            parts.append(
                f'<text x="{cx + dx:.1f}" y="{cy + dy:.1f}" text-anchor="{anchor}" '
                f'font-size="9.5" font-weight="{weight}" fill="{col}">{escape(lbl)}</text>'
            )

    # Also plot Dec 2026 largest non-Mersenne prime (Oct 2025, 13.4M digits) as a red diamond
    gx, gy_pt = sx(2025.8), sy(13426224)
    parts.append(
        f'<polygon points="{gx:.1f},{gy_pt - 5:.1f} {gx + 5:.1f},{gy_pt:.1f} {gx:.1f},{gy_pt + 5:.1f} {gx - 5:.1f},{gy_pt:.1f}" '
        f'fill="{RED}" stroke="#ffffff" stroke-width="1"/>'
    )
    parts.append(
        f'<text x="{gx - 8:.1f}" y="{gy_pt + 16:.1f}" text-anchor="end" font-size="9" font-weight="700" fill="{RED}">'
        f'Non-Mersenne record (13.4M, Oct 2025)</text>'
    )

    parts.append(f'<text x="{px + pw / 2:.1f}" y="{py + ph + 36}" text-anchor="middle" class="sm">Discovery Year</text>')
    parts.append(
        f'<text x="20" y="{py + ph / 2:.1f}" text-anchor="middle" class="sm" '
        f'transform="rotate(-90 20 {py + ph / 2:.1f})">Decimal Digits (log scale)</text>'
    )

    (OUT / "fig04_mersenne_record_timeline.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 5: GIMPS Multi-Stage Giant Prime Funnel
# ---------------------------------------------------------------------------

def make_fig05() -> None:
    w, h = 760, 395
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">The GIMPS Multi-Stage Funnel: Filtering Out 99.99%+ of Composites Cheaply</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Why spend GPU-days running a full primality test when fast modular filters discard most candidates in seconds or minutes?</text>'
    )

    stages = [
        ("Stage 1: Prime Exponent Filter", "Only test M_p = 2^p - 1 when p is prime (composite p forces composite M_p).", "Cost: microseconds", "100% of primes p", BLUE, BLUE_BG, 520),
        ("Stage 2: Trial Factoring (TF)", "Test divisors q = 2kp + 1 with q &#8801; &#177;1 (mod 8) up to ~2^75&#8211;2^84 on GPUs.", "Eliminates ~50%+", "Cheap GPU sieve", GREEN, GREEN_BG, 480),
        ("Stage 3: Pollard's p &#8722; 1 &amp; ECM", "Hunt medium factors (~30&#8211;60 digits) whose p&#8722;1 or curve order is smooth.", "Eliminates ~5&#8211;10% more", "Medium CPU/GPU", AMBER, AMBER_BG, 444),
        ("Stage 4: Fermat PRP + Gerbicz + Pietrzak", "3^(M_p&#8722;1) mod M_p via IBDWT FFT, error-checked &amp; certified.", "Eliminates 99.9999%", "Hours&#8211;days on GPU", PURPLE, PURPLE_BG, 408),
        ("Stage 5: Lucas&#8211;Lehmer Verification", "Independent CPU/GPU check (Prime95 / Mlucas) proves primality.", "Only rare PRP hits!", "Certainty achieved", RED, RED_BG, 376),
    ]

    cx = 285
    y = 66
    bh = 52
    gap = 14
    for idx, (title, desc, badge_l, badge_r, col, bg, bw) in enumerate(stages):
        x = cx - bw / 2
        parts.append(
            f'<rect x="{x:.1f}" y="{y}" width="{bw}" height="{bh}" rx="7" fill="{bg}" stroke="{col}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<text x="{cx}" y="{y + 20}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{col}">{title}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="{y + 38}" text-anchor="middle" font-size="9.5" fill="{INK}">{desc}</text>'
        )

        # Right-hand callout card for cost & attrition
        rx = 564
        parts.append(
            f'<rect x="{rx}" y="{y + 4}" width="172" height="{bh - 8}" rx="5" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1"/>'
        )
        parts.append(f'<text x="{rx + 10}" y="{y + 21}" font-size="9.5" font-weight="700" fill="{col}">{badge_l}</text>')
        parts.append(f'<text x="{rx + 10}" y="{y + 36}" class="xs">{badge_r}</text>')
        parts.append(
            f'<line x1="{x + bw:.1f}" y1="{y + bh / 2:.1f}" x2="{rx}" y2="{y + bh / 2:.1f}" '
            f'stroke="{BORDER}" stroke-width="1.2" stroke-dasharray="3,2"/>'
        )

        if idx < len(stages) - 1:
            parts.append(
                f'<line x1="{cx}" y1="{y + bh}" x2="{cx}" y2="{y + bh + gap - 2}" '
                f'stroke="{SLATE}" stroke-width="1.8" marker-end="url(#arrowSlate)"/>'
            )
        y += bh + gap

    (OUT / "fig05_giant_prime_pipeline.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 6: FFT / IBDWT Multiplication Scaling + Cyclic Convolution Loop
# ---------------------------------------------------------------------------

def make_fig06() -> None:
    w, h = 760, 365
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">Multiplying Giant Numbers: Why FFT &amp; IBDWT Make 41-Million-Digit Primes Possible</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Left: operation count vs. digit length (log-log scale). Right: one IBDWT squaring step modulo 2^p &#8722; 1.</text>'
    )

    # --- Left Panel: Log-Log Scaling ---
    lx, ly, lw, lh = 68, 68, 330, 232
    parts.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="{LIGHT_BG}" stroke="{BORDER}"/>')
    parts.append(f'<text x="{lx + lw / 2:.1f}" y="{ly + 18}" text-anchor="middle" class="lbl">Multiply Operations vs. Digits (n)</text>')

    # log10(n) from 2 to 8 (100 to 10^8 digits); log10(ops) from 3 to 17
    x_min, x_max = 2.0, 8.0
    y_min, y_max = 3.0, 17.0
    def sx(ln: float) -> float:
        return lx + ((ln - x_min) / (x_max - x_min)) * (lw - 24) + 12
    def sy(lo: float) -> float:
        return ly + lh - ((lo - y_min) / (y_max - y_min)) * (lh - 34) - 10

    for k in range(2, 9):
        xx = sx(k)
        parts.append(f'<line x1="{xx:.1f}" y1="{ly + 24}" x2="{xx:.1f}" y2="{ly + lh}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{ly + lh + 15}" text-anchor="middle" class="xs">10^{k}</text>')

    for lo in (4, 6, 8, 10, 12, 14, 16):
        yy = sy(lo)
        parts.append(f'<line x1="{lx}" y1="{yy:.1f}" x2="{lx + lw}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{lx - 7}" y="{yy + 3.5:.1f}" text-anchor="end" class="xs">10^{lo}</text>')

    # Curves: Schoolbook n^2, Karatsuba n^1.585, FFT ~ 6 * n * log2(n)
    pts_sb, pts_ka, pts_fft = [], [], []
    for i in range(61):
        ln = 2.0 + i * 0.1
        n = 10 ** ln
        op_sb = math.log10(n * n)
        op_ka = math.log10(n ** 1.585)
        op_fft = math.log10(6.0 * n * math.log2(n))
        if op_sb <= y_max:
            pts_sb.append(f"{sx(ln):.1f},{sy(op_sb):.1f}")
        if op_ka <= y_max:
            pts_ka.append(f"{sx(ln):.1f},{sy(op_ka):.1f}")
        if op_fft <= y_max:
            pts_fft.append(f"{sx(ln):.1f},{sy(op_fft):.1f}")

    parts.append(f'<polyline fill="none" stroke="{RED}" stroke-width="2.3" points="{" ".join(pts_sb)}"/>')
    parts.append(f'<polyline fill="none" stroke="{AMBER}" stroke-width="2.3" points="{" ".join(pts_ka)}"/>')
    parts.append(f'<polyline fill="none" stroke="{BLUE}" stroke-width="2.5" points="{" ".join(pts_fft)}"/>')

    # Vertical marker at 41M digits (log10(4.1e7) = 7.61)
    x41 = sx(math.log10(41_024_320))
    parts.append(f'<line x1="{x41:.1f}" y1="{ly + 24}" x2="{x41:.1f}" y2="{ly + lh}" stroke="{PURPLE}" stroke-width="1.4" stroke-dasharray="4,3"/>')
    parts.append(f'<text x="{x41 - 4:.1f}" y="{ly + 36}" text-anchor="end" font-size="9" font-weight="700" fill="{PURPLE}">41M digits</text>')

    # Curve labels (positioned cleanly clear of lines)
    parts.append(f'<text x="{sx(4.1):.1f}" y="{sy(13.6):.1f}" font-size="9.5" font-weight="700" fill="{RED}">Schoolbook O(n&#178;)</text>')
    parts.append(f'<text x="{sx(4.5):.1f}" y="{sy(10.8):.1f}" font-size="9.5" font-weight="700" fill="{AMBER}">Karatsuba O(n^1.585)</text>')
    parts.append(f'<text x="{sx(4.6):.1f}" y="{sy(5.7):.1f}" font-size="9.5" font-weight="700" fill="{BLUE}">FFT / IBDWT O(n log n)</text>')

    parts.append(f'<text x="{lx + lw / 2:.1f}" y="{ly + lh + 34}" text-anchor="middle" class="sm">Number of decimal digits (n)</text>')
    parts.append(
        f'<text x="19" y="{ly + lh / 2:.1f}" text-anchor="middle" class="sm" '
        f'transform="rotate(-90 19 {ly + lh / 2:.1f})">Scalar operations per squaring</text>'
    )

    # --- Right Panel: IBDWT Squaring Cycle ---
    rx, ry, rw, rh = 424, 68, 312, 268
    parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1.2"/>')
    parts.append(f'<text x="{rx + rw / 2:.1f}" y="{ry + 22}" text-anchor="middle" class="sub">Inside One IBDWT Squaring Step</text>')

    steps_box = [
        ("1. Irrational-Base Weighting", "Pack p bits into N words; multiply by 2^(ceil(jp/N) &#8722; jp/N)", BLUE, BLUE_BG),
        ("2. Forward FFT (Length N)", "Convert N time-domain digits into frequency spectrum", PURPLE, PURPLE_BG),
        ("3. Pointwise Square", "Square each frequency bin independently: X[k] &#8592; X[k]&#178;", GREEN, GREEN_BG),
        ("4. Inverse FFT + Unweight", "Cyclic convolution auto-wraps mod (2^p &#8722; 1) for free!", AMBER, AMBER_BG),
        ("5. Round &amp; Carry Propagate", "Check max round-off error (&lt; 0.4), release carries, &#8722;2", INK, "#ffffff"),
    ]
    by = ry + 34
    for idx, (t, sub, col, bg) in enumerate(steps_box):
        parts.append(
            f'<rect x="{rx + 14}" y="{by}" width="{rw - 28}" height="36" rx="5" fill="{bg}" stroke="{col}" stroke-width="1.4"/>'
        )
        parts.append(f'<text x="{rx + 24}" y="{by + 15}" font-size="10" font-weight="700" fill="{col}">{t}</text>')
        parts.append(f'<text x="{rx + 24}" y="{by + 29}" font-size="9" fill="{SLATE}">{sub}</text>')
        if idx < len(steps_box) - 1:
            parts.append(
                f'<line x1="{rx + rw / 2:.1f}" y1="{by + 36}" x2="{rx + rw / 2:.1f}" y2="{by + 44}" '
                f'stroke="{SLATE}" stroke-width="1.5" marker-end="url(#arrowSlate)"/>'
            )
        by += 45

    (OUT / "fig06_fft_ibdwt_multiplication.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 7: Prime Gaps & Bounded Gaps Breakthrough Timeline
# ---------------------------------------------------------------------------

def make_fig07() -> None:
    w, h = 760, 365
    parts: list[str] = []
    parts.append(
        '<text x="24" y="28" class="title">Prime Gaps: Local Chaos Around Average ln(p) &amp; The Race to Twin Primes</text>'
    )
    parts.append(
        '<text x="24" y="45" class="sm">Left: gaps g_n = p_{n+1} &#8722; p_n for primes up to 1,000. Right: proved upper bounds on infinitely recurring prime gaps.</text>'
    )

    # --- Left Panel: Prime gaps up to p = 1000 ---
    lx, ly, lw, lh = 58, 68, 336, 232
    parts.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="{LIGHT_BG}" stroke="{BORDER}"/>')
    parts.append(f'<text x="{lx + lw / 2:.1f}" y="{ly + 18}" text-anchor="middle" class="lbl">Prime Gaps g_n for p &#8804; 1,000</text>')

    flags = sieve_flags(1020)
    primes = [i for i in range(2, 1010) if flags[i]]
    gaps = [(primes[i], primes[i + 1] - primes[i]) for i in range(len(primes) - 1) if primes[i] <= 1000]

    max_g = 24.0
    def sx1(p: float) -> float:
        return lx + (p / 1000.0) * (lw - 16) + 8
    def sy1(g: float) -> float:
        return ly + lh - (g / max_g) * (lh - 34) - 6

    for gv in (0, 6, 12, 18, 24):
        yy = sy1(gv)
        parts.append(f'<line x1="{lx}" y1="{yy:.1f}" x2="{lx + lw}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{lx - 7}" y="{yy + 3.5:.1f}" text-anchor="end" class="xs">{gv}</text>')
    for pxv in (0, 250, 500, 750, 1000):
        xx = sx1(pxv)
        parts.append(f'<line x1="{xx:.1f}" y1="{ly + 24}" x2="{xx:.1f}" y2="{ly + lh}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{ly + lh + 15}" text-anchor="middle" class="xs">{pxv}</text>')

    # Plot vertical stems + dots for gaps
    for p, g in gaps:
        xx = sx1(p)
        yy = sy1(g)
        col = GREEN if g == 2 else (RED if g >= 18 else BLUE)
        parts.append(f'<line x1="{xx:.1f}" y1="{sy1(0):.1f}" x2="{xx:.1f}" y2="{yy:.1f}" stroke="{col}" stroke-width="1.1" opacity="0.55"/>')
        parts.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="2.1" fill="{col}"/>')

    # Average gap curve ln(p)
    avg_pts = " ".join(f"{sx1(p):.1f},{sy1(math.log(p)):.1f}" for p in range(10, 1001, 15))
    parts.append(f'<polyline fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="4,3" points="{avg_pts}"/>')
    parts.append(f'<text x="{sx1(980):.1f}" y="{sy1(math.log(980)) - 7:.1f}" text-anchor="end" font-size="9.5" font-weight="700" fill="{INK}">Avg &#8776; ln(p)</text>')
    parts.append(f'<text x="{sx1(887) - 5:.1f}" y="{sy1(20) - 5:.1f}" text-anchor="end" font-size="9" font-weight="700" fill="{RED}">887&#8594;907 (gap 20)</text>')

    parts.append(f'<text x="{lx + lw / 2:.1f}" y="{ly + lh + 34}" text-anchor="middle" class="sm">Prime p_n (green dots = twin primes, gap 2)</text>')
    parts.append(
        f'<text x="18" y="{ly + lh / 2:.1f}" text-anchor="middle" class="sm" '
        f'transform="rotate(-90 18 {ly + lh / 2:.1f})">Gap g_n</text>'
    )

    # --- Right Panel: Bounded Prime Gaps Milestones (Log Bar Chart) ---
    rx, ry, rw, rh = 420, 68, 316, 268
    parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{LIGHT_BG}" stroke="{BORDER}" stroke-width="1.2"/>')
    parts.append(f'<text x="{rx + rw / 2:.1f}" y="{ry + 22}" text-anchor="middle" class="sub">Bounded Prime Gaps (Log Scale)</text>')

    milestones = [
        ("Zhang (Apr 2013)", 70_000_000, "70,000,000", RED),
        ("Polymath8a (Jul 2013)", 4_680, "4,680", AMBER),
        ("Maynard (Nov 2013)", 600, "600", BLUE),
        ("Polymath8b (2014)", 246, "246 (uncond.)", BLUE),
        ("Polymath8b (GEH)", 6, "6 (conditional)", PURPLE),
        ("Twin Primes (Open)", 2, "2 (conjecture)", GREEN),
    ]
    max_log = math.log10(70_000_000)
    bar_x = rx + 16
    bar_max_w = rw - 110
    by = ry + 36
    for label, val, txt, col in milestones:
        bw = max(14.0, (math.log10(val) / max_log) * bar_max_w)
        parts.append(f'<text x="{bar_x}" y="{by + 10}" font-size="9.5" font-weight="700" fill="{INK}">{label}</text>')
        parts.append(f'<rect x="{bar_x}" y="{by + 14}" width="{bw:.1f}" height="15" rx="3" fill="{col}"/>')
        parts.append(f'<text x="{bar_x + bw + 7:.1f}" y="{by + 25}" font-size="9.5" font-weight="700" fill="{col}">{txt}</text>')
        by += 37

    (OUT / "fig07_prime_gaps_landscape.svg").write_text(svg_wrap(w, h, "\n".join(parts)), encoding="utf-8")


def main() -> None:
    make_fig01()
    make_fig02()
    make_fig03()
    make_fig04()
    make_fig05()
    make_fig06()
    make_fig07()
    print("Generated 7 SVG figures in", OUT)


if __name__ == "__main__":
    main()
