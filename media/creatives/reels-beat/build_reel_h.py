"""H: start-to-finish reel in the style of the stitching reference: material in the yard, close details,
then the fitted teak job and the finished fence held on screen. Same brand overlays and ramp as A2-G."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_reels_ramp import Photo, Clip, build
D = os.path.dirname(os.path.abspath(__file__))
shots = [
    Clip(f'{D}/src_boards.mp4', 5.7, 1.0, 'The boards'),
    Clip(f'{D}/src_boards.mp4', 7.0, 3.2, 'The boards'),
    Photo('sets/S3_50mm-closeups_1.jpg', '50mm boards', (0.35, 0.5), push=(1.12, 0.14, 0.06), seed=1),
    Photo('clive3/P03_black-post-closeup.jpg', 'The posts', (0.4, 0.4), push=(1.08, 0.12, 0.06), seed=2),
    Clip(f'{D}/src_walk.mp4', 4.5, 3.2, 'Fitted on site'),
    Photo('sets/S1_teak-job_2.jpg', 'Fitted on site', (0.35, 0.5), seed=3),
    Photo('sets/S1_teak-job_4.jpg', 'Finished', seed=4),
    Photo('sets/S1_teak-job_3.jpg', None, push=(1.0, 0.06, 0.06), seed=5),
]
durs = [0.55, 1.6, 0.5, 0.55, 1.5, 0.75, 0.95, 3.0]
stills = '--stills' in sys.argv
build('wykes-H_start-to-finish', shots, durs, 'FROM OUR YARD TO YOUR GARDEN', trans=('zoom', 'whip_l', 'zoom', 'whip_r'), stills=stills)
