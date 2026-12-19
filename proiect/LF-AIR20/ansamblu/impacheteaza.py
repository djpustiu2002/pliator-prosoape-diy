from pathlib import Path
import base64

p = Path(__file__).parent
dest = p.parents[1] / 'build'
dest.mkdir(exist_ok=True)
for path, name in [(p/'C380_700.glb', 'C380_interactiv.html'),
                   (p.parent/'mese/Mese_C380.glb', 'C380_mese.html')]:
    if not path.is_file():
        continue
    html = (p/'Vizualizator.html').read_text(encoding='utf-8')
    if 'mese' in name:
        html = html.replace('C380 · Pliator de prosoape', 'C380-M · Mese portante')
    out = dest/name
    out.write_text(html.replace('__EMBED__', base64.b64encode(path.read_bytes()).decode()), encoding='utf-8')
    print(out)
