"""Wykes GBP joke/meme posts in the Wykes brand theme. 4:3 crop (1080x810, y 520-1330) for Google Business Profile.
Facts only: composite never needs painting or staining, won't rot, supplied and fitted anywhere in Ireland."""
import json, os, importlib.util
ROOT = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('st', os.path.join(ROOT, 'build-wykes-stills.py')); st = importlib.util.module_from_spec(s); s.loader.exec_module(st)
DUR = st.DUR
TOP = 545
TAG = dict(piece='overlays/location-tag', props={'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': TOP + 48, 'accent': 'leaf'})
st.QUOTE = {'piece': 'overlays/contact-bar', 'start': 1.0, 'end': DUR, 'props': {'label': 'For quotations contact', 'number': '085 157 8500', 'y': 1115, 'accent': 'leaf'}}
st.ADS = {
  'meme1-summer': dict(photo='sets/S7_grey-concrete-posts_1.jpg', fy=.35, title=('Irish summer plans', 'Paint the fence again?', 'not with composite, it never needs it'), ticks=[], tag=TAG),
  'meme2-rain': dict(photo='sets/S6_grey-black-posts_2.jpg', fy=.3, title=('Things that rot in Irish rain', 'Timber fences. Not this one.', 'composite won’t rot'), ticks=[], tag=TAG),
  'meme3-neighbour': dict(photo='sets/S5_black_1.jpg', fy=.35, title=('Your neighbour, every Saturday', 'Out painting the fence', 'you: kettle on, composite never needs it'), ticks=[], tag=TAG),
  'meme4-wood': dict(photo='sets/S1_teak-job_2.jpg', fy=.35, title=('Ask a fencer for a joke', 'Wood you believe it?', 'no painting, no staining, no rot'), ticks=[], tag=TAG),
  'meme6-season': dict(photo='sets/S2_charcoal-run_2.jpg', fy=.3, title=('Fence painting season', 'Cancelled.', 'composite never needs painting or staining'), ticks=[], tag=TAG),
  'meme7-winter': dict(photo='sets/S7_grey-concrete-posts_2.jpg', fy=.35, title=('Old fence after another Irish winter', 'Time for a new one?', 'we take the old one away'), ticks=[], tag=TAG),
  'meme8-santa': dict(photo='clive3/P01_black-patio.jpg', fy=.35, title=('Dear Santa', 'A fence I never have to paint', 'composite, supplied and fitted anywhere in Ireland'), ticks=[], tag=TAG),
  'meme5-sit': dict(photo='clive3/P04_grey-black-posts-gravel.jpg', fy=.3, title=('We never sit on the fence', 'We fit them', 'composite, supplied and fitted anywhere in Ireland'), ticks=[], tag=TAG),
}
LOGO = {'piece': 'overlays/logo-plate', 'start': .2, 'end': DUR, 'props': {'x': 1010, 'y': TOP, 'width': 330, 'anchor': 'end', 'variant': 'white'}}
if __name__ == '__main__':
    st.setup()
    for n in st.ADS:
        p = os.path.join(ROOT, n, 'storyboard.json'); sb = json.load(open(p)); sb['theme'] = 'wykes'
        for o in sb['overlays']:
            if o['piece'] == 'overlays/title-lockup': o['props']['y'] = 860
        if not any(o['piece'] == 'overlays/logo-plate' for o in sb['overlays']): sb['overlays'].append(LOGO)
        json.dump(sb, open(p, 'w'), indent=2)
    print('ok')
