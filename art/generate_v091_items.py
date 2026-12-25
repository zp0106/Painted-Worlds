"""Reproducible vector patina, coherent photo fragments and independent backs."""
from pathlib import Path
import random,xml.etree.ElementTree as ET
base=Path(__file__).resolve().parents[1]/'assets/items'
ns='http://www.w3.org/2000/svg'
def file(name,body): (base/(name+'.svg')).write_text(f'<svg xmlns="{ns}" width="240" height="180" viewBox="0 0 240 180">'+body+'</svg>')
def paper(seed,edge='#a18b66'):
 r=random.Random(seed);return ''.join(f'<path d="M{r.randrange(24,213)} {r.randrange(24,155)}l{r.uniform(1,7):.1f} {r.uniform(-1,1):.1f}" stroke="{edge}" stroke-width=".5" opacity=".25"/>' for i in range(260))
photo='<rect x="20" y="18" width="200" height="144" rx="2" fill="#c9b18a" stroke="#756354" stroke-width="2"/><rect x="30" y="28" width="180" height="124" fill="#5b665e"/><path d="M30 108L210 95V152H30Z" fill="#78634e"/><rect x="126" y="35" width="68" height="80" fill="#b9ab88" stroke="#6b6254" stroke-width="3"/><path d="M160 35V115M126 72H194" stroke="#736e5c" stroke-width="2"/><path d="M65 146V109Q65 88 83 85Q72 71 75 57Q90 39 103 54Q115 69 104 85Q121 93 123 147Z" fill="#4d4c44"/><path d="M151 146V99Q150 82 163 76Q152 61 162 49Q181 40 191 59Q194 74 181 82Q197 99 201 146Z" fill="#74695b"/><path d="M40 124L168 116L206 147L31 153Z" fill="#968060"/><ellipse cx="82" cy="137" rx="19" ry="5" fill="#d0bb91"/><ellipse cx="157" cy="131" rx="19" ry="5" fill="#d0bb91"/><path d="M116 119Q125 101 131 119L127 136H120Z" fill="#b19c73"/><path d="M122 116q-8 -24 -10 -35m12 30q9 -18 15 -28" stroke="#647762" fill="none" stroke-width="2"/><path d="M164 35L194 35L210 97L170 111Z" fill="#e5cea4" opacity=".25"/>'
photo+=paper(7)
file('old_photo',photo)
for name,d in [('photo_left','M20 18H122L115 42L127 61L116 83L124 107L111 132L123 162H20Z'),('photo_right','M122 18H220V162H123L111 132L124 107L116 83L127 61L115 42Z')]:
 file(name,f'<defs><clipPath id="frag"><path d="{d}"/></clipPath></defs><g clip-path="url(#frag)">'+photo+f'</g><path d="{d}" fill="none" stroke="#c7b08e" stroke-width="1.5"/>')
file('photo_back','<rect x="20" y="18" width="200" height="144" fill="#cbb590" stroke="#756354" stroke-width="2"/>'+paper(15)+'<path d="M120 90Q84 58 108 39Q121 58 130 39Q153 58 120 90Z" fill="#896a91" stroke="#6d5577" stroke-width="2"/><path d="M120 86V106" stroke="#667953" stroke-width="3"/><text x="120" y="133" text-anchor="middle" font-family="serif" font-size="19" fill="#705843">10 / 23</text>')
for n in ['letter','key','glass','card','moon_seal','repair_key','lamp_lens','brass_ring','mirror_plate','optical_reflector']:
 p=base/(n+'.svg');s=p.read_text()
 # Keep silhouettes; add subtle clipped brush texture wholly within original artwork.
 body=s[s.index('>')+1:s.rindex('</svg>')]
 r=random.Random(n)
 flecks=''.join(f'<path d="M{r.randint(30,210)} {r.randint(28,151)}l{r.uniform(1,6):.1f} {r.uniform(-1.2,1.2):.1f}" stroke="#eece9b" stroke-width=".7" opacity=".14"/>' for _ in range(155))
 file(n,body+'<defs><clipPath id="patina">'+body+'</clipPath></defs><g clip-path="url(#patina)">'+flecks+'</g>')
