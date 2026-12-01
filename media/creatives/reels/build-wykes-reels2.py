"""R1 (price) and V3 (50mm) reels rebuilt with ContentSkills from real job photos: each photo becomes a 3 s push-in
shot (hard cuts), lifestyle pieces on top, end card with the quotations line. Facts as confirmed by Clive."""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(ROOT)
SRC = '/home/claude/wykes-leads-repo/media/creatives'
SHOT = 3.0
PHONE = '085 157 8500'

REELS = {
    'reel-r1-price': dict(
        photos=['clive3/P04_grey-black-posts-gravel.jpg', 'clive3/P06_grey-concrete-corner.jpg', 'clive3/P01_black-patio.jpg', 'sets/S2_charcoal-run_2.jpg', 'clive3/P07_grey-concrete-paving.jpg'],
        fy=[.3, .3, .35, .35, .3],
        title=('Composite fencing', 'What does a new fence cost?', 'supplied and fitted anywhere in Ireland'),
        middle=dict(piece='overlays/price-tag', props={'name': 'Composite fencing', 'price': '€100-160', 'was': '', 'note': 'a metre, fitted', 'x': 330, 'y': 760, 'accent': 'leaf'}),
        ticks=['Concrete posts', 'No painting or staining', 'Old fence taken away']),
    'reel-v3-50mm': dict(
        photos=['sets/S3_50mm-closeups_1.jpg', 'sets/S3_50mm-closeups_2.jpg', 'sets/S2_charcoal-run_3.jpg', 'sets/S3_50mm-closeups_3.jpg', 'sets/S2_charcoal-run_2.jpg'],
        fy=[.5, .5, .3, .5, .35],
        title=('Heavy-duty composite', '50mm boards', 'our thickest, in charcoal grey'),
        middle=dict(piece='text/sticker', props={'text': '50mm', 'ring': 'Our thickest composite board', 'x': 540, 'y': 860, 'r': 170, 'accent': 'leaf', 'tilt': -8}),
        ticks=['Set on concrete posts', "Won't rot", 'No painting or staining']),
}


def shot(photo, out, fy):
    n = int(SHOT * 30)
    vf = (f"scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112:(iw-1188)/2:(ih-2112)*{fy},"
          f"zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30")
    fc = f"[0:v]{vf}[b];[b][1:v]overlay=0:0,format=yuv420p[v]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', photo, '-i', os.path.join(ROOT, 'scrim.png'), '-filter_complex', fc, '-map', '[v]',
                    '-t', str(SHOT), '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', out], check=True)


def setup():
    for name, r in REELS.items():
        d = os.path.join(ROOT, name); e = os.path.join(d, 'edit'); os.makedirs(e, exist_ok=True)
        raw = os.path.join(e, 'raw.mp4')
        if not os.path.exists(raw):
            parts = []
            for i, (p, fy) in enumerate(zip(r['photos'], r['fy'])):
                o = os.path.join(e, f'shot{i}.mp4'); shot(os.path.join(SRC, p), o, fy); parts.append(o)
            lst = os.path.join(e, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
            dur = SHOT * len(parts)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                            '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-t', str(dur), raw], check=True)
        if not os.path.exists(os.path.join(d, 'faces.json')):
            subprocess.run(['node', 'pipeline/footage-broll.mjs', name, raw, '/tmp/empty_words_list.json', '--theme', 'lifestyle', '--uncut'], cwd=REPO, check=True)
        dur = json.load(open(os.path.join(d, 'faces.json')))['duration']
        end_at = round(dur - 3.6, 2)
        k, t, s = r['title']
        ov = [
            {'piece': 'overlays/title-lockup', 'start': .2, 'end': 3.0, 'sound': 'impact', 'props': {'kicker': k, 'title': t, 'subtitle': s, 'y': 640, 'align': 'middle', 'accent': 'leaf'}},
            {'piece': 'overlays/location-tag', 'start': 1.4, 'end': end_at, 'props': {'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370, 'accent': 'leaf'}},
            {**r['middle'], 'start': 3.1, 'end': 6.6},
            {'piece': 'overlays/checklist', 'start': 6.2, 'end': end_at, 'props': {'title': 'Composite fencing', 'items': r['ticks'], 'times': [.6, 1.6, 2.6], 'x': 70, 'y': 880, 'accent': 'leaf'}},
            {'piece': 'text/end-card', 'start': end_at, 'end': round(dur, 2), 'sound': 'ding',
             'props': {'lines': ['For quotations contact', PHONE], 'action': 'Supplied and fitted anywhere in Ireland', 'handle': 'Wykes Contracts', 'strip': ' ', 'labels': ['', ''], 'accent': 'leaf'}},
        ]
        mid_kind = 'object' if r['middle']['piece'].startswith('overlays/') else 'text'
        plan = {'beats': [
            {'at': .2, 'said': '(music)', 'idea': 'the question buyers ask', 'visual': t, 'kind': 'text', 'piece': 'overlays/title-lockup', 'sound': {'cue': 'impact', 'why': 'title lands'},
             'moments': [{'at': 1.4, 'what': 'pin drops: Anywhere in Ireland'}, {'at': 2.2, 'what': 'subtitle'}]},
            {'at': 3.1, 'said': '(music)', 'idea': 'the answer', 'visual': r['middle']['piece'], 'kind': mid_kind, 'piece': r['middle']['piece'],
             'moments': [{'at': 4.2, 'what': 'settles'}, {'at': 5.4, 'what': 'next job photo'}]},
            {'at': 6.2, 'said': '(music)', 'idea': 'facts we stand over', 'visual': 'ticking checklist', 'kind': 'object', 'piece': 'overlays/checklist',
             'moments': [{'at': 6.8, 'what': 'tick 1'}, {'at': 7.8, 'what': 'tick 2'}, {'at': 8.8, 'what': 'tick 3'}, {'at': 10.0, 'what': 'next job photo'}]},
            {'at': end_at, 'said': '(music)', 'idea': 'how to get a quote', 'visual': 'end card: For quotations contact 085 157 8500', 'kind': 'text', 'piece': 'text/end-card',
             'sound': {'cue': 'ding', 'why': 'number lands'}},
        ]}
        json.dump(plan, open(os.path.join(d, 'plan.json'), 'w'), indent=2)
        sb = json.load(open(os.path.join(d, 'storyboard.json')))
        sb.update({'title': f'Wykes | {t}', 'theme': 'lifestyle', 'zooms': [], 'transitions': [],
                   'effects': [{'name': 'golden_hour', 'at': 0, 'seconds': round(dur, 2), 'amount': .3}],
                   'captionTrack': [{'start': 0, 'end': round(dur, 2), 'hide': True}], 'overlays': ov,
                   'sections': [{'id': 'title', 'title': t, 'start': 0, 'end': 3.0, 'job': 'hook'},
                                {'id': 'answer', 'title': 'Answer', 'start': 3.0, 'end': 6.2, 'job': 'proof'},
                                {'id': 'facts', 'title': 'Checklist', 'start': 6.2, 'end': end_at, 'job': 'proof'},
                                {'id': 'ask', 'title': 'Quotations', 'start': end_at, 'end': round(dur, 2), 'job': 'ask'}]})
        json.dump(sb, open(os.path.join(d, 'storyboard.json'), 'w'), indent=2)
        print('ready', name, dur)


if __name__ == '__main__':
    setup()
