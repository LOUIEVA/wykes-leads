"""Writes plan.json and storyboard.json for the two Wykes fence clips (no speech, no face: B-roll footage edits)."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'pipeline'))
try:
    from trims import apply_trims
except Exception:
    apply_trims = lambda d, sb: sb

ROOT = os.path.dirname(os.path.abspath(__file__))

JOBS = {
    'wykes-v10': {'subtitle': 'with black posts', 'grade': 'golden_hour'},
    'wykes-v11': {'subtitle': 'on concrete posts', 'grade': 'golden_hour'},
}

for name, job in JOBS.items():
    d = os.path.join(ROOT, name)
    dur = json.load(open(os.path.join(d, 'faces.json')))['duration']
    end_at = round(dur - 3.9, 2)
    tick_from = 4.0
    plan = {'beats': [
        {'at': 0.2, 'said': '(no speech) walk along a finished fence', 'idea': 'show the finished job and name it',
         'visual': f'title over the footage: Grey composite fencing {job["subtitle"]}', 'kind': 'text',
         'piece': 'overlays/title-lockup', 'sound': {'cue': 'impact', 'why': 'title lands on the first frame'},
         'moments': [{'at': 1.2, 'what': 'title settles'}, {'at': 2.0, 'what': 'subtitle writes in'}]},
        {'at': 2.6, 'said': '(no speech)', 'idea': 'we cover the whole country', 'visual': 'pin drops: Anywhere in Ireland / Supplied and fitted',
         'kind': 'object', 'piece': 'overlays/location-tag'},
        {'at': tick_from, 'said': '(no speech) camera keeps walking the run', 'idea': 'why composite: the three facts we can stand over',
         'visual': 'paper checklist ticking: no painting or staining, won\'t rot, old fence taken away', 'kind': 'object',
         'piece': 'overlays/checklist',
         'moments': [{'at': tick_from + 1.0, 'what': 'tick 1'}, {'at': tick_from + 2.4, 'what': 'tick 2'}, {'at': tick_from + 3.8, 'what': 'tick 3'}]},
        *([{'at': 9.2, 'said': '(no speech) the run turns the corner', 'idea': 'the job is finished',
            'visual': 'round sticker: DONE, ring "grey composite on black posts"', 'kind': 'text', 'piece': 'text/sticker',
            'moments': [{'at': 10.6, 'what': 'ring turns'}, {'at': 11.8, 'what': 'sticker settles'}]}] if end_at > 11 else []),
        {'at': end_at, 'said': '(no speech) end of the walk', 'idea': 'how to get a quote',
         'visual': 'end card: For quotations contact 085 157 8500', 'kind': 'text', 'piece': 'text/end-card',
         'sound': {'cue': 'ding', 'why': 'phone number lands'}},
    ]}
    json.dump(plan, open(os.path.join(d, 'plan.json'), 'w'), indent=2)

    sb = json.load(open(os.path.join(d, 'storyboard.json')))
    sb.update({
        'title': f'Wykes | grey composite fencing {job["subtitle"]}',
        'theme': 'lifestyle',
        'zooms': [{'start': 0.0, 'end': 3.9, 'scale': 1.08, 'rampIn': 3.9, 'rampOut': 0.0},
                  {'start': end_at - 0.6, 'end': dur, 'scale': 1.06, 'rampIn': 0.6, 'rampOut': 0.0}],
        'effects': [{'name': job['grade'], 'at': 0, 'seconds': round(dur, 2), 'amount': 0.35}],
        'transitions': [],
        'captionTrack': [{'start': 0, 'end': round(dur, 2), 'hide': True}],
        'overlays': [
            {'piece': 'overlays/title-lockup', 'start': 0.2, 'end': 3.9, 'sound': 'impact',
             'props': {'kicker': 'Wykes Contracts', 'title': 'Grey composite fencing', 'subtitle': job['subtitle'],
                       'y': 900, 'align': 'middle', 'accent': 'leaf'}},
            {'piece': 'overlays/location-tag', 'start': 2.6, 'end': end_at,
             'props': {'place': 'Anywhere in Ireland', 'caption': 'Supplied and fitted', 'x': 70, 'y': 250, 'accent': 'leaf'}},
            {'piece': 'overlays/checklist', 'start': tick_from, 'end': end_at,
             'props': {'title': 'Composite fencing', 'items': ['No painting or staining', "Won't rot", 'Old fence taken away'],
                       'times': [1.0, 2.4, 3.8], 'x': 80, 'y': 1080, 'accent': 'leaf'}},
            *([{'piece': 'text/sticker', 'start': 9.2, 'end': end_at,
                'props': {'text': 'Done', 'ring': 'Grey composite on black posts', 'x': 820, 'y': 860, 'r': 150, 'accent': 'leaf', 'tilt': -10}}] if end_at > 11 else []),
            {'piece': 'text/end-card', 'start': end_at, 'end': round(dur, 2), 'sound': 'ding',
             'props': {'lines': ['For quotations contact', '085 157 8500'], 'action': 'Supplied and fitted anywhere in Ireland',
                       'handle': 'Wykes Contracts', 'strip': ' ', 'labels': ['', ''], 'accent': 'leaf'}},
        ],
        'sections': [
            {'id': 'title', 'title': 'Title', 'start': 0, 'end': 3.9, 'job': 'hook'},
            {'id': 'facts', 'title': 'Checklist', 'start': 3.9, 'end': end_at, 'job': 'proof'},
            {'id': 'ask', 'title': 'Quotations', 'start': end_at, 'end': round(dur, 2), 'job': 'ask'},
        ],
    })
    sb = apply_trims(sb, d)
    json.dump(sb, open(os.path.join(d, 'storyboard.json'), 'w'), indent=2)
    print('wrote', name)
