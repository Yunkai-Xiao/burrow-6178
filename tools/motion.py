"""Decode the master. Detect freezes, missing frames and outlier cuts."""
from pathlib import Path
import csv, hashlib
import av
import numpy as np

root = Path(__file__).resolve().parents[1]
frames = []
with av.open(str(root/'07_output/Burrow.mp4')) as movie:
    for frame in movie.decode(video=0):
        frames.append(frame.reformat(width=192,height=108,format='gray').to_ndarray())
assert len(frames)==432
motion = np.abs(np.diff(np.array(frames,dtype=np.float32),axis=0)).mean(axis=(1,2))
cuts = [49,109,169,241,313,385]
with (root/'08_preview/reports/motion.csv').open('w',encoding='utf8',newline='') as fp:
    writer=csv.writer(fp)
    writer.writerow(['frame','mean_luma','std_luma','delta_to_previous','cut'])
    for i,x in enumerate(frames,1):
        assert x.std()>10 and x.mean()>15 and x.mean()<240,i
        writer.writerow([i,round(float(x.mean()),3),round(float(x.std()),3),
                         round(float(motion[i-2]),4) if i>1 else '',i in cuts])
print('cut deltas',[(f,round(float(motion[f-2]),2)) for f in cuts])
print('largest within shots',sorted([(round(float(v),3),i) for i,v in enumerate(motion,2) if i not in cuts],reverse=True)[:10])
print('repeats',np.where(motion==0)[0]+2)
assert not (motion==0).any()

