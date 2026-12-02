"""Wykes brand posts: every slide in the Wykes theme (forest/green/stone, logo plate, forest quotations bar).
Covers = the post-cs0N storyboards re-themed + logo plate. Photo slides = real job photo + logo plate + location tag + quotations bar.
  python3 projects/build-wykes-brand.py   -> projects brand-*, then render frames at 4.2 s."""
import json, os, shutil, subprocess, importlib.util
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(ROOT)
s = importlib.util.spec_from_file_location('st', os.path.join(ROOT, 'build-wykes-stills.py')); st = importlib.util.module_from_spec(s); s.loader.exec_module(st)
SRC = st.SRC; DUR = st.DUR
LOGO = {'piece': 'overlays/logo-plate', 'start': .2, 'end': DUR, 'props': {'x': 1010, 'y': 322, 'width': 330, 'anchor': 'end', 'variant': 'white'}}
TAG = {'piece': 'overlays/location-tag', 'start': .5, 'end': DUR, 'props': {'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370, 'accent': 'leaf'}}
BAR = {'piece': 'overlays/contact-bar', 'start': .8, 'end': DUR, 'props': {'label': 'For quotations contact', 'number': '085 157 8500', 'y': 1300, 'accent': 'leaf'}}
COVERS = ['cs01-black', 'cs02-grey-concrete', 'cs03-grey-black-posts', 'cs04-teak-gate', 'cs05-charcoal', 'cs06-six-colours']
PHOTOS = {
  'cs02': ['sets/S7_grey-concrete-posts_1.jpg', 'sets/S7_grey-concrete-posts_2.jpg', 'clive3/P06_grey-concrete-corner.jpg'],
  'cs03': ['sets/S6_grey-black-posts_1.jpg', 'sets/S6_grey-black-posts_3.jpg', 'sets/S6_grey-black-posts_4.jpg'],
  'cs01': ['sets/S5_black_1.jpg', 'sets/S5_black_3.jpg', 'sets/S5_black_4.jpg'],
  'cs06': ['clive3/P01_black-patio.jpg', 'clive3/P04_grey-black-posts-gravel.jpg', 'sets/S1_teak-job_2.jpg', 'sets/S2_charcoal-run_1.jpg'],
  'cs04': ['sets/S1_teak-job_2.jpg', 'sets/S1_teak-job_3.jpg', 'sets/S1_teak-job_4.jpg'],
  'cs05': ['sets/S2_charcoal-run_1.jpg', 'sets/S2_charcoal-run_2.jpg', 'sets/S3_50mm-closeups_1.jpg'],
}

def retheme(sb, overlays):
    sb.update({'theme': 'wykes', 'overlays': overlays}); return sb

def cover(name):
    src, dst = os.path.join(ROOT, 'post-' + name), os.path.join(ROOT, 'brand-' + name)
    if not os.path.exists(dst): shutil.copytree(src, dst, ignore=shutil.ignore_patterns('out'))
    sb = json.load(open(os.path.join(src, 'storyboard.json')))
    ov = [o for o in sb['overlays']] + [LOGO]
    for o in ov:
        if o['piece'] == 'overlays/location-tag': o['props']['accent'] = 'leaf'
    json.dump(retheme(sb, ov), open(os.path.join(dst, 'storyboard.json'), 'w'), indent=2)
    return 'brand-' + name

def photo(code, i, rel):
    name = f'brand-{code}-p{i}'; d = os.path.join(ROOT, name); os.makedirs(os.path.join(d, 'edit'), exist_ok=True)
    raw = os.path.join(d, 'edit', 'raw.mp4')
    if not os.path.exists(raw): st.footage(os.path.join(SRC, rel), raw, .35)
    if not os.path.exists(os.path.join(d, 'storyboard.json')):
        subprocess.run(['node', 'pipeline/footage-broll.mjs', name, raw, '/tmp/empty_words_list.json', '--theme', 'wykes', '--uncut'], cwd=REPO, check=True)
    beats = [{'at': .2, 'said': '(still)', 'idea': 'brand mark', 'visual': 'logo plate', 'kind': 'object', 'piece': 'overlays/logo-plate'},
             {'at': .8, 'said': '(still)', 'idea': 'how to get a quote', 'visual': 'quotations bar', 'kind': 'text', 'piece': 'overlays/contact-bar'}]
    json.dump({'beats': beats}, open(os.path.join(d, 'plan.json'), 'w'), indent=2)
    sb = json.load(open(os.path.join(d, 'storyboard.json')))
    sb.update({'title': f'Wykes photo slide {code} {i}', 'zooms': [], 'transitions': [], 'effects': [{'name': 'golden_hour', 'at': 0, 'seconds': DUR, 'amount': .25}],
               'captionTrack': [{'start': 0, 'end': DUR, 'hide': True}], 'sections': [{'id': 'still', 'title': 'photo', 'start': 0, 'end': DUR, 'job': 'proof'}]})
    json.dump(retheme(sb, [LOGO, TAG, BAR]), open(os.path.join(d, 'storyboard.json'), 'w'), indent=2)
    return name

if __name__ == '__main__':
    names = [cover(c) for c in COVERS]
    for code, rels in PHOTOS.items(): names += [photo(code, i + 1, r) for i, r in enumerate(rels)]
    open('/tmp/brand_projects.txt', 'w').write('\n'.join(names)); print('\n'.join(names))
