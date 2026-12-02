"""Wykes price-led ads in the Wykes brand theme (Dec 2026). Facts: Clive-confirmed only (group_plan.md).
bp1/bp2/bp3 = stills (9:16 frame at 4.2 s, 4:5 crop y285-1635); brand-r1-price = the R1 price reel re-themed."""
import json, os, shutil, subprocess, importlib.util
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(ROOT)
s = importlib.util.spec_from_file_location('st', os.path.join(ROOT, 'build-wykes-stills.py')); st = importlib.util.module_from_spec(s); s.loader.exec_module(st)
DUR = st.DUR
LOGO = lambda end: {'piece': 'overlays/logo-plate', 'start': .2, 'end': end, 'props': {'x': 1010, 'y': 322, 'width': 330, 'anchor': 'end', 'variant': 'white'}}
TAG = {'piece': 'overlays/location-tag', 'start': .5, 'end': DUR, 'props': {'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370, 'accent': 'leaf'}}
st.ADS = {
  'bp1-price-metre': dict(photo='clive3/P06_grey-concrete-corner.jpg', fy=.3, title=('Composite fencing', '€100 to €160 a metre', 'supplied and fitted'),
                          ticks=['Concrete posts', 'Old fence taken away'], tag=TAG),
  'bp2-price-cost': dict(photo='sets/S6_grey-black-posts_2.jpg', fy=.3, title=('What does a new fence cost?', 'From €100 a metre', 'fitted, anywhere in Ireland'),
                          ticks=['Old fence taken away', 'No painting or staining'], tag=None),
  'bp3-price-photo': dict(photo='clive3/P01_black-patio.jpg', fy=.35, title=('Composite fencing', 'Send a photo, get a price', 'on WhatsApp'),
                          steps=['WhatsApp a photo and your eircode', 'We send your quote', 'We fit it, old fence taken away'], tag=TAG),
}
def brandify(name, end=DUR):
    p = os.path.join(ROOT, name, 'storyboard.json'); sb = json.load(open(p))
    sb['theme'] = 'wykes'
    if not any(o['piece'] == 'overlays/logo-plate' for o in sb['overlays']): sb['overlays'].append(LOGO(end))
    json.dump(sb, open(p, 'w'), indent=2)

if __name__ == '__main__':
    st.setup()
    for n in st.ADS: brandify(n)
    src, dst = os.path.join(ROOT, 'reel-r1-price'), os.path.join(ROOT, 'brand-r1-price')
    if not os.path.exists(dst): shutil.copytree(src, dst, ignore=shutil.ignore_patterns('out', 'make.log', 'approval.json'))
    brandify('brand-r1-price', 11.4)
    print('ok')
