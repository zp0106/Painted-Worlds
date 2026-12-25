"""Grow the small Noto Serif CJK SC supplemental font to cover all game text.
Usage: python font/update_subset.py /path/to/NotoSerifCJK-Regular.ttc
Requires FontTools; upstream font is Noto Serif CJK SC 2.003 (OFL, see license).
The original primary font and all prior fallback glyphs are preserved.
"""
from pathlib import Path
import sys
from fontTools.ttLib import TTFont, TTCollection
from fontTools import subset
root=Path(__file__).resolve().parents[1]
if len(sys.argv)!=2: raise SystemExit(__doc__)
source=Path(sys.argv[1]); primary=root/'font/NotoSerifSC_subset.otf'; extra=root/'font/V091_extra.otf'
base=set(TTFont(primary).getBestCmap()); prior=set(TTFont(extra).getBestCmap())
files=[root/'project.godot',*[p for folder in ('content','ui','core') for p in (root/folder).glob('*') if p.suffix in ('.json','.gd')]]
required={ord(ch) for f in files for ch in f.read_text(encoding='utf-8') if ord(ch)>127}
needed=prior|(required-base)
if needed==prior:
 print(f"{len(required)} unique source characters covered; already complete")
 raise SystemExit(0)
if source.suffix.lower()=='.ttc':
 collection=TTCollection(source,lazy=True)
 i=next(i for i,f in enumerate(collection.fonts) if f['name'].getDebugName(1)=='Noto Serif CJK SC')
 font=TTFont(source,fontNumber=i)
else:font=TTFont(source)
assert font['name'].getDebugName(1)=='Noto Serif CJK SC'
assert needed<=set(font.getBestCmap()), f'Font source has missing glyphs: {needed-set(font.getBestCmap())}'
options=subset.Options();options.name_IDs=['*'];options.name_legacy=True;options.name_languages=['*']
sub=subset.Subsetter(options=options);sub.populate(unicodes=needed);sub.subset(font)
font.save(extra)
assert required<=base|set(TTFont(extra).getBestCmap())
print(f'{len(required)} unique source characters covered; added {len(needed-prior)} previously missing characters; supplemental font {extra.stat().st_size} bytes')
