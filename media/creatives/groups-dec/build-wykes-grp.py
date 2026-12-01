"""County-tagged group versions of the CS post covers: same design, pin says 'Fitting in <area>'.
usage: python3 projects/build-wykes-grp.py CODE:cs0N:Area [...]"""
import importlib.util, os, sys, copy
ROOT = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('p', os.path.join(ROOT, 'build-wykes-posts.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
base = {k.replace('post-', '').split('-')[0]: v for k, v in m.stills.ADS.items()}
ads = {}
for arg in sys.argv[1:]:
    code, cs, area = arg.split(':', 2)
    d = copy.deepcopy(base[cs]); d['tag']['props']['place'] = f'Fitting in {area}'
    ads[f'grp-{code.lower()}-{cs}'] = d
m.stills.ADS = ads; m.stills.setup()
print(' '.join(ads))
