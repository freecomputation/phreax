"""Original SVG artwork for Trinity. Only the authored seal is an input."""
from pathlib import Path
import random
import subprocess

SEAL = Path(__file__).resolve().parent.parent / 'desktop/seal.svg'

DEFS = '''
<defs>
  <linearGradient id="sky" x2="0" y2="1">
    <stop stop-color="#061326"/>
    <stop offset=".42" stop-color="#0e2f57"/>
    <stop offset=".63" stop-color="#25628a"/>
    <stop offset=".735" stop-color="#8bbdc9"/>
    <stop offset=".785" stop-color="#f9c98c"/>
    <stop offset="1" stop-color="#777ca4"/>
  </linearGradient>
  <radialGradient id="dawn" gradientTransform="translate(0 .32) scale(1 .68)" cy=".67">
    <stop stop-color="#ffe7a5" stop-opacity=".81"/>
    <stop offset=".29" stop-color="#ffdb94" stop-opacity=".34"/>
    <stop offset="1" stop-color="#ffd28e" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="water" x2="0" y2="1">
    <stop stop-color="#397799"/><stop offset=".24" stop-color="#1c4c73"/>
    <stop offset="1" stop-color="#071427"/>
  </linearGradient>
  <linearGradient id="plain" x2="0" y2="1">
    <stop stop-color="#061327"/><stop offset=".58" stop-color="#143862"/>
    <stop offset="1" stop-color="#071527"/>
  </linearGradient>
</defs>
'''


def seal(x, y, size):
    # Inline paths keep all boot screens independent of external resources.
    data = SEAL.read_text(encoding='utf-8')
    paths = data.partition('>')[2].rpartition('</svg>')[0]
    return (f'<g transform="translate({x-size/2} {y-size/2}) scale({size/256})">'
            f'{paths}</g>')


def mountaintop(rng, x, y, end, height, roughness):
    if end - x < 5:
        return [(x, y)]
    mid = (x + end) // 2
    z = round((y + height) / 2 + roughness * rng.uniform(-1, 1))
    return (mountaintop(rng, x, y, mid, z, roughness * .57)
            + mountaintop(rng, mid, z, end, height, roughness * .57))


def landscape(rng):
    parts = ['<rect width="1600" height="1000" fill="url(#sky)"/>',
             '<ellipse cx="800" cy="624" rx="860" ry="406" fill="url(#dawn)"/>']
    for _ in range(540):
        x, y = rng.randrange(1600), rng.randrange(600)
        r = rng.choice((.55, .7, .85, 1, 1.3))
        opacity = rng.randrange(25, 91) / 100
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f1fcff" opacity="{opacity}"/>')
    for x, y in ((314, 249), (480, 494), (981, 103), (1293, 377), (1542, 241),
                 (1201, 225), (1418, 455), (224, 377), (645, 81), (73, 155)):
        parts.append(f'<path fill="#fff5ce" d="M{x} {y-9}l1.5 7.5 6 1.5-6 1.5-1.5 7.5'
                     ' -1.5-7.5-6-1.5 6-1.5Z"/>')
    for base, shade, light, depth in (
            (724, '#366690', '#8fb2c9', 130),
            (760, '#1a466e', '#42729a', 150),
            (799, '#0b2c4b', '#23507a', 150)):
        x = 0
        y = base - depth
        while x < 1600:
            end = x + rng.randrange(90, 230)
            height = round(base - depth * abs(end-800)/860 + rng.randint(-26, 20))
            points = mountaintop(rng, x, y, end, height, 45)
            points.append((end, height))
            path = ' '.join(f'{a},{b}' for a, b in points)
            parts.append(f'<polygon fill="{shade}" points="{path} {end+1},841 {x-1},841"/>')
            peak = min(points, key=lambda p: p[1])
            ridge = points[points.index(peak):] if x < 800 else points[:points.index(peak)+1]
            if len(ridge) > 3:
                edge = ' '.join(f'{a},{b}' for a, b in ridge)
                parts.append(f'<polygon fill="{light}" points="{edge} '
                             f'{peak[0] + (18 if x < 800 else -18)},{peak[1]+64}"/>')
            x, y = end, height
    parts.append('<rect y="810" width="1600" height="190" fill="url(#water)"/>')
    for _ in range(530):
        y = rng.randrange(810, 990)
        horizon = y - 810
        x = rng.randrange(1600)
        length = rng.randrange(4, 38 + horizon // 4)
        lit = abs(x - 800) < rng.randrange(34, 140+horizon)
        color = '#ffd59d' if lit else '#6dafcf'
        alpha = round((.84 if lit else .28) * (200-horizon) / 200, 2)
        parts.append(f'<path stroke="{color}" opacity="{alpha}" d="M{x} {y}h{length}"/>')
    for transform in ('', 'translate(1600 0) scale(-1 1)'):
        parts.append(f'<g transform="{transform}" fill="#06162c">')
        parts.append('<path d="M0 763l108 30 129 9 121 43 125 9 4 5-244 5-243 7Z"/>')
        for i in range(90):
            x = rng.randrange(378)
            y = int(793 + .16*x)
            h = rng.randrange(15, 110) * (409-x) // 400
            branches = [(x, y-h)]
            for side in (1, -1):
                for k in ((5, 7, 10) if side == 1 else (10, 7, 5)):
                    branches.extend(((x+side*h*k//46, y-h+h*k//10),
                                     (x+side*h*k//96, y-h+h*k//12)))
            pts = ' '.join(f'{a},{b}' for a, b in branches)
            parts.append(f'<polygon points="{pts}"/>')
        parts.append('</g>')
    return ''.join(parts)


def dial():
    parts = ['<g stroke="#cbe6f7" fill="none" opacity=".65">',
             '<circle r="192"/><circle r="162"/><circle r="158"/>']
    for i in range(120):
        start = 168 if i % 10 == 0 else 174 if i % 5 == 0 else 181
        parts.append(f'<path transform="rotate({i*3})" d="M0 -{start} V-187"/>')
    parts.append('</g>')
    for t in range(0, 360, 90):
        parts.append(f'<g transform="rotate({t})"><path d="M0 -207l6 15-6 14-6-14Z" '
                     'fill="#f5d695"/><circle cy="-192" r="2" fill="#0c2041"/></g>')
    return ''.join(parts)


def art(kind):
    """Render independent, explicitly sized vector scenes."""
    rng = random.Random(119105)
    if kind == 'desktop-landscape':
        w, h = 1600, 1000
        body = (landscape(rng) + '<g transform="translate(800 400)">' + dial()
                + seal(0, 0, 282) + '</g>')
    elif kind == 'splash':
        w, h = 1024, 1024
        body = (seal(512, 446, 256) +
                '<g text-anchor="middle"><text x="518" y="656" fill="#fff4d4" '
                'font-family="DejaVu Serif" font-size="60" letter-spacing="12">TRINITY</text>'
                '<text x="515" y="706" fill="#b8d6f4" font-family="DejaVu Sans Mono" '
                'font-size="23" letter-spacing="6">GNU/LINUX</text></g>')
    elif kind == 'halo':
        w, h = 1024, 1024
        body = '<g transform="translate(512 446) scale(.82)">' + dial() + '</g>'
    elif kind == 'boot':
        w, h = 640, 480
        body = (f'<rect width="{w}" height="{h}" fill="url(#plain)"/>'
                '<path d="M30 101H610 M30 426H610" stroke="#6c9abc"/>'
                '<path d="M30 104H610 M30 429H610" stroke="#071429"/>'
                + seal(71, 56, 74) +
                '<text x="120" y="60" font-family="DejaVu Serif" font-size="31" '
                'letter-spacing="5" fill="#ffedbf">TRINITY</text>'
                '<g fill="#c7e2fa" font-family="DejaVu Sans Mono" font-size="12">'
                '<text x="122" y="80" letter-spacing="2">GNU/LINUX</text>'
                '<text x="607" y="58" text-anchor="end">0.1  /  AMD64</text>'
                '<text x="607" y="77" text-anchor="end">DEVELOPMENT</text>'
                '<text x="320" y="457" text-anchor="middle">PSALM 119:105</text></g>')
    elif kind == 'night':
        w, h = 1280, 800
        body = '<rect width="1280" height="800" fill="url(#plain)"/>'
    else:
        raise ValueError('unknown scene')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">{DEFS}{body}</svg>').encode('utf-8')


def render(kind, path):
    with path.open('xb') as f:
        subprocess.run(['rsvg-convert', '--format=png'], input=art(kind), stdout=f,
                       check=True, env={'LC_ALL': 'C.UTF-8', 'PATH': '/usr/bin:/bin'})
