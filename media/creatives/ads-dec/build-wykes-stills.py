"""Wykes image ads made with the ContentSkills pipeline (lifestyle theme, same look as the R2/R3 reels).
Each ad = one real job photo turned into a 4.5 s footage clip, with theme pieces on top; a still is taken at 4.2 s
and saved at 9:16 and cropped to 4:5 (y 285-1635). Every claim is a fact Clive has confirmed (group_plan.md).
  python3 projects/build-wykes-stills.py setup   -> footage + storyboards
  (then npm run frames per project; see stills.sh)"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
SRC = '/home/claude/wykes-leads-repo/media/creatives'
DUR = 4.5
PHONE = '085 157 8500'
QUOTE = {'piece': 'overlays/contact-bar', 'start': 1.8, 'end': DUR,
         'props': {'label': 'For quotations contact', 'number': PHONE, 'y': 1300, 'accent': 'leaf'}}

ADS = {
    'still-p1-price': dict(photo='sets/S2_charcoal-run_2.jpg', fy=.35,
        title=('Composite fencing', '€100 to €160 a metre', 'supplied and fitted'),
        ticks=['Concrete posts', 'Old fence taken away'],
        tag=dict(piece='overlays/location-tag', props={'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370})),
    'still-p2-cost': dict(photo='clive3/P06_grey-concrete-corner.jpg', fy=.3,
        title=('What does a new fence cost?', 'From €100 a metre', 'fitted, on concrete posts'),
        ticks=[],
        tag=dict(piece='overlays/price-tag', props={'name': 'Composite fencing', 'price': '€100-160', 'was': '', 'note': 'a metre, fitted', 'x': 330, 'y': 930, 'accent': 'leaf'})),
    'still-p3-paint': dict(photo='clive3/P04_grey-black-posts-gravel.jpg', fy=.25,
        title=('Composite fencing', 'Put the paintbrush away', 'it never needs painting or staining'),
        ticks=["Won't rot", 'Old fence taken away'],
        tag=dict(piece='text/sticker', props={'text': 'No paint', 'ring': 'Composite fencing that never needs painting', 'x': 840, 'y': 1040, 'r': 130, 'accent': 'leaf', 'tilt': -10})),
    'still-p4-old': dict(photo='sets/S2_charcoal-run_1.jpg', fy=.3,
        title=('Old fence falling down?', 'We take the old one away', 'and fit composite on concrete posts'),
        ticks=['Anywhere in Ireland', 'No painting or staining'],
        tag=dict(piece='overlays/location-tag', props={'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370})),
    'still-w1-50mm': dict(photo='sets/S3_50mm-closeups_1.jpg', fy=.5,
        title=('Heavy-duty composite', '50mm boards', 'our thickest, in charcoal grey'),
        ticks=['Set on concrete posts', "Won't rot", 'No painting or staining'],
        tag=dict(piece='text/sticker', props={'text': '50mm', 'ring': 'Our thickest composite board', 'x': 840, 'y': 1040, 'r': 130, 'accent': 'leaf', 'tilt': -10})),
    'still-w3-run': dict(photo='sets/S2_charcoal-run_3.jpg', fy=.3,
        title=('Our most popular fence', '50mm charcoal composite', 'on concrete posts'),
        ticks=["Won't rot", 'Old fence taken away'],
        tag=dict(piece='overlays/location-tag', props={'place': 'Anywhere in Ireland', 'caption': '', 'x': 70, 'y': 370})),
    'still-w4-how': dict(photo='clive3/P07_grey-concrete-paving.jpg', fy=.25,
        title=('How it works', 'Three steps to a new fence', ''),
        steps=['WhatsApp a photo and measurements', 'We send your quote', 'We fit it, old fence taken away'],
        tag=None),
}


def footage(photo, out, fy):
    # a still photo as a gently pushing 4.5 s clip, 1080x1920
    vf = (f"scale=1188:2112:force_original_aspect_ratio=increase,crop=1188:2112:(iw-1188)/2:(ih-2112)*{fy},"
          f"zoompan=z='1+0.035*on/{int(DUR*30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={int(DUR*30)}:s=1080x1920:fps=30,format=yuv420p")
    fc = f"[0:v]{vf}[b];[b][2:v]overlay=0:0,format=yuv420p[v]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', photo, '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-i', os.path.join(ROOT, 'scrim.png'),
                    '-filter_complex', fc, '-map', '[v]', '-map', '1:a',
                    '-t', str(DUR), '-c:v', 'libx264', '-crf', '17', '-c:a', 'aac', '-shortest', out], check=True)


def setup():
    for name, ad in ADS.items():
        d = os.path.join(ROOT, name); os.makedirs(os.path.join(d, 'edit'), exist_ok=True)
        raw = os.path.join(d, 'edit', 'raw.mp4')
        if not os.path.exists(raw): footage(os.path.join(SRC, ad['photo']), raw, ad['fy'])
        if not os.path.exists(os.path.join(d, 'faces.json')):
            subprocess.run(['node', 'pipeline/footage-broll.mjs', name, raw, '/tmp/empty_words_list.json', '--theme', 'lifestyle', '--uncut'], cwd=REPO, check=True)
        kicker, title, sub = ad['title']
        ov = [{'piece': 'overlays/title-lockup', 'start': .1, 'end': DUR,
               'props': {'kicker': kicker, 'title': title, 'subtitle': sub, 'y': 640, 'align': 'middle', 'accent': 'leaf'}}]
        beats = [{'at': .1, 'said': '(still)', 'idea': 'name the offer', 'visual': f'title: {title}', 'kind': 'text', 'piece': 'overlays/title-lockup'}]
        if ad.get('tag'):
            ov.append({**ad['tag'], 'start': .5, 'end': DUR})
            kind = 'text' if ad['tag']['piece'].startswith('text/') else 'object'
            beats.append({'at': .5, 'said': '(still)', 'idea': 'one concrete detail', 'visual': ad['tag']['piece'], 'kind': kind, 'piece': ad['tag']['piece']})
        if ad.get('steps'):
            ov.append({'piece': 'overlays/steps', 'start': .9, 'end': DUR, 'props': {'title': 'Getting a new fence', 'items': ad['steps'], 'times': [.3, .7, 1.1], 'x': 70, 'y': 860, 'accent': 'leaf'}})
            beats.append({'at': .9, 'said': '(still)', 'idea': 'how it works', 'visual': 'numbered steps', 'kind': 'diagram', 'piece': 'overlays/steps'})
        elif ad.get('ticks'):
            ov.append({'piece': 'overlays/checklist', 'start': .9, 'end': DUR, 'props': {'title': 'Composite fencing', 'items': ad['ticks'], 'times': [.3 + .4 * i for i in range(len(ad['ticks']))], 'x': 70, 'y': 880, 'accent': 'leaf'}})
            beats.append({'at': .9, 'said': '(still)', 'idea': 'facts we stand over', 'visual': 'ticking checklist', 'kind': 'object', 'piece': 'overlays/checklist'})
        ov.append(QUOTE)
        beats.append({'at': 2.2, 'said': '(still)', 'idea': 'how to get a quote', 'visual': 'For quotations contact 085 157 8500', 'kind': 'text', 'piece': 'overlays/contact-bar'})
        json.dump({'beats': beats}, open(os.path.join(d, 'plan.json'), 'w'), indent=2)
        sb = json.load(open(os.path.join(d, 'storyboard.json')))
        sb.update({'title': f'Wykes ad still | {title}', 'theme': 'lifestyle', 'zooms': [], 'transitions': [],
                   'effects': [{'name': 'golden_hour', 'at': 0, 'seconds': DUR, 'amount': .3}],
                   'captionTrack': [{'start': 0, 'end': DUR, 'hide': True}], 'overlays': ov,
                   'sections': [{'id': 'still', 'title': title, 'start': 0, 'end': DUR, 'job': 'hook'}]})
        json.dump(sb, open(os.path.join(d, 'storyboard.json'), 'w'), indent=2)
        print('ready', name)


if __name__ == '__main__':
    setup()
