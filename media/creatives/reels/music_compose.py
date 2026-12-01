"""Original upbeat acoustic-pop bed for the Wykes fence reels. Written here, rendered with FluidR3_GM.
108 BPM, key of G: G - D - Em - C, two passes (8 bars, ~17.8 s) plus a final hit."""
import mido, sys

TPB = 480
BPM = float(sys.argv[3]) if len(sys.argv) > 3 else 108
bars = int(sys.argv[2]) if len(sys.argv) > 2 else 8
out = sys.argv[1] if len(sys.argv) > 1 else 'bed.mid'

mid = mido.MidiFile(ticks_per_beat=TPB)
events = []  # (tick, channel, msgtype, a, b)

def note(ch, t_beats, dur_beats, pitch, vel):
    t = int(t_beats * TPB); d = max(1, int(dur_beats * TPB))
    events.append((t, ch, 'on', pitch, vel)); events.append((t + d, ch, 'off', pitch, 0))

# chords (G D Em C)
prog = [
    {'root': 43, 'tri': [55, 59, 62, 67]},   # G
    {'root': 38, 'tri': [54, 57, 62, 66]},   # D
    {'root': 40, 'tri': [55, 59, 64, 67]},   # Em
    {'root': 36, 'tri': [55, 60, 64, 67]},   # C
]
CH_DRUM, CH_BASS, CH_GTR, CH_PAD, CH_HOOK, CH_KEYS = 9, 0, 1, 2, 3, 4
programs = {CH_BASS: 33, CH_GTR: 25, CH_PAD: 89, CH_HOOK: 12, CH_KEYS: 4}

hook = [  # marimba motif per bar: (beat, len, pitch)
    [(0.5, .5, 74), (1.0, .5, 71), (1.5, .5, 74), (2.5, .5, 76), (3.0, 1.0, 74)],
    [(0.5, .5, 73), (1.0, .5, 69), (1.5, .5, 73), (2.5, .5, 74), (3.0, 1.0, 69)],
    [(0.5, .5, 71), (1.0, .5, 67), (1.5, .5, 71), (2.5, .5, 74), (3.0, 1.0, 76)],
    [(0.5, .5, 72), (1.0, .5, 76), (1.5, .5, 79), (2.5, .5, 76), (3.0, 1.0, 74)],
]

for b in range(bars):
    c = prog[b % 4]; t0 = b * 4
    full = b >= 1
    # pad: whole bar, soft
    for p in c['tri'][:3]:
        note(CH_PAD, t0, 4, p, 42)
    # drums
    for beat in range(4):
        if full or beat in (0, 2):
            note(CH_DRUM, t0 + beat, .2, 36, 100 if beat in (0, 2) else 70)       # kick (four on the floor, lighter on 2/4)
        if full and beat in (1, 3):
            note(CH_DRUM, t0 + beat, .2, 39, 86)                                  # clap
            note(CH_DRUM, t0 + beat, .2, 38, 50)                                  # snare under it
        for e in (0, .5):
            note(CH_DRUM, t0 + beat + e, .1, 42, 62 if e else 48)                 # closed hats on 8ths
    if full and b % 2 == 1:
        note(CH_DRUM, t0 + 3.5, .4, 46, 60)                                       # open hat lift
    if full:
        for s in (.25, .75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75):
            note(CH_DRUM, t0 + s, .1, 70, 38)                                     # shaker 16ths
    # bass: root on 1, octave pops, pickup
    if full:
        r = c['root']
        for beat, off, v in [(0, 0, 96), (1.5, 12, 80), (2, 0, 90), (3, 7, 82), (3.5, 12, 76)]:
            note(CH_BASS, t0 + beat, .45, r + off, v)
    # strummed guitar: down-up pattern
    if full:
        pat = [(0, 'd', 82), (1, 'd', 70), (1.5, 'u', 60), (2.5, 'u', 64), (3, 'd', 74), (3.5, 'u', 60)]
        for beat, dirn, v in pat:
            ps = c['tri'] if dirn == 'd' else list(reversed(c['tri']))
            for i, p in enumerate(ps):
                note(CH_GTR, t0 + beat + i * .02, .45, p, v - i * 3)
    # electric piano stabs on the off-beats, second pass only
    if b >= 4:
        for beat in (.5, 2.5):
            for p in c['tri'][1:]:
                note(CH_KEYS, t0 + beat, .3, p + 12, 52)
    # hook: second bar on
    if b >= 1:
        for beat, ln, p in hook[b % 4]:
            note(CH_HOOK, t0 + beat, ln, p, 78)

# final hit
tend = bars * 4
note(CH_DRUM, tend, .5, 49, 90); note(CH_DRUM, tend, .3, 36, 100)
for p in prog[0]['tri']:
    note(CH_GTR, tend, 2.5, p, 80); note(CH_PAD, tend, 3, p, 50)
note(CH_BASS, tend, 2, 43, 96)
note(CH_HOOK, tend, 1.5, 79, 80)

track = mido.MidiTrack(); mid.tracks.append(track)
track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
for ch, prg in programs.items():
    track.append(mido.Message('program_change', channel=ch, program=prg, time=0))
vols = {CH_BASS: 100, CH_GTR: 78, CH_PAD: 70, CH_HOOK: 80, CH_KEYS: 60, CH_DRUM: 100}
for ch, v in vols.items():
    track.append(mido.Message('control_change', channel=ch, control=7, value=v, time=0))
    track.append(mido.Message('control_change', channel=ch, control=91, value=50 if ch in (CH_GTR, CH_PAD, CH_HOOK, CH_KEYS) else 20, time=0))
track.append(mido.Message('control_change', channel=CH_GTR, control=10, value=44, time=0))
track.append(mido.Message('control_change', channel=CH_HOOK, control=10, value=84, time=0))
events.sort(key=lambda e: (e[0], 0 if e[2] == 'off' else 1))
last = 0
for t, ch, kind, a, b in events:
    msg = mido.Message('note_on' if kind == 'on' else 'note_off', channel=ch, note=a, velocity=b, time=t - last)
    track.append(msg); last = t
mid.save(out)
print(out, f'{(tend + 3) * 60 / BPM:.1f}s')
