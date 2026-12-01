"""Wykes Page/group posts made with ContentSkills (same lifestyle look as the Dec ads).
CS01-CS05 = carousel covers (real job photo + title + 2 ticks + quotations bar), CS06 = six colours,
reel-colours = 5-photo reel with music. Facts only from group_plan.md (Clive-confirmed)."""
import importlib.util, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
def load(n):
    s = importlib.util.spec_from_file_location(n.replace('-', '_'), os.path.join(ROOT, n + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
stills = load('build-wykes-stills'); reels = load('build-wykes-reels2')
TAG = dict(piece='overlays/location-tag', props={'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370})
stills.ADS = {
  'post-cs01-black': dict(photo='sets/S5_black_2.jpg', fy=.3, title=('Composite fencing', 'Black on black', 'black boards on black composite posts'),
                          ticks=['Bolted down on steel base plates', 'No painting or staining'], tag=TAG),
  'post-cs02-grey-concrete': dict(photo='sets/S7_grey-concrete-posts_3.jpg', fy=.3, title=('Composite fencing', 'Grey on concrete posts', 'round a back garden patio'),
                          ticks=["Won't rot", 'No painting or staining'], tag=TAG),
  'post-cs03-grey-black-posts': dict(photo='sets/S6_grey-black-posts_2.jpg', fy=.3, title=('Composite fencing', 'Grey boards on black posts', 'along the side of a house'),
                          ticks=['Gravel along the bottom', 'No painting or staining'], tag=TAG),
  'post-cs04-teak-gate': dict(photo='sets/S1_teak-job_1.jpg', fy=.35, title=('Composite fencing', 'Teak fence and gate', 'posts set in concrete'),
                          ticks=['Gate to match the fence', 'Concrete gravel board'], tag=TAG),
  'post-cs05-charcoal': dict(photo='sets/S2_charcoal-run_3.jpg', fy=.3, title=('Composite fencing', 'Charcoal on concrete posts', 'old fence taken away'),
                          ticks=["Won't rot", 'No painting or staining'], tag=TAG),
  'post-cs06-six-colours': dict(photo='clive3/P08_six-colours.jpg', fy=.4, title=('Composite fencing', 'Six colours to pick from', 'light timber shades to grey and black'),
                          ticks=['No painting or staining', "Won't rot"], tag=TAG),
}
reels.REELS = {
  'reel-colours': dict(
     photos=['clive3/P04_grey-black-posts-gravel.jpg', 'clive3/P08_six-colours.jpg', 'clive3/P01_black-patio.jpg', 'sets/S1_teak-job_3.jpg', 'clive3/P06_grey-concrete-corner.jpg'],
     fy=[.3, .4, .35, .3, .3],
     title=('Composite fencing', 'Which colour suits your garden?', 'six colours, light timber to black'),
     middle=dict(piece='text/sticker', props={'text': '6 colours', 'ring': 'Composite fencing in six colours', 'x': 540, 'y': 1180, 'r': 170, 'accent': 'leaf', 'tilt': -8}),
     ticks=['No painting or staining', "Won't rot", 'Old fence taken away']),
}
if __name__ == '__main__':
    stills.setup(); reels.setup()
