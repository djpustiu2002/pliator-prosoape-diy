from pathlib import Path
import base64
p=Path(__file__).parent
out=p.parents[1]/'build'/'C380_interactiv.html'
out.parent.mkdir(exist_ok=True)
out.write_text((p/'Vizualizator.html').read_text(encoding='utf-8').replace('__EMBED__',base64.b64encode((p/'C380_700.glb').read_bytes()).decode()),encoding='utf-8')
print(out)
