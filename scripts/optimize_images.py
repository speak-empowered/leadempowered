from pathlib import Path
from urllib.parse import unquote, quote
import re
from PIL import Image, ImageOps

root = Path(__file__).resolve().parent.parent
targets = {'Collaborative Office Meeting with Diverse Professionals.png': 1800, 'lucas-clara-hvPB-UCAmmU-unsplash (4).jpg': 2000, 'Smiling Couple in a Sunlit Office.png': 1200, 'Modern Curved Staircase Interior.png': 1800, 'lead-empowered-hero-team.png': 1600, 'nathan-mitchell-new-headshot.png': 1000, 'LETV Canvas.png': 1400}
for page in ('index.html', 'insights/index.html', 'thank-you/index.html'):
    path = root / page
    def optimize(match):
        tag = match.group(0)
        src = re.search(r'src="(/assets/[^"]+)"', tag)
        if not src or src.group(1).lower().endswith('.svg'):
            return tag
        original = root / unquote(src.group(1).lstrip('/'))
        with Image.open(original) as raw:
            im = ImageOps.exif_transpose(raw)
            if original.name in targets:
                im.thumbnail((targets[original.name], targets[original.name]), Image.Resampling.LANCZOS)
                dest = original.with_name(original.stem + '-optimized.webp')
                im.save(dest, 'WEBP', quality=86, method=6)
                print(f'{original.name}: {original.stat().st_size} -> {dest.stat().st_size} bytes')
                tag = tag.replace(src.group(1), '/assets/' + quote(dest.name))
            if not re.search(r'\bwidth=', tag):
                tag = tag[:-1] + f' width="{im.width}" height="{im.height}">'
        return tag
    path.write_text(re.sub(r'<img\b[^>]*>', optimize, path.read_text(encoding='utf-8')), encoding='utf-8')
