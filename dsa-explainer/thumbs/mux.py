import sys,subprocess,re,json
sys.path.insert(0,'/home/user/Remotion-edit/dsa-explainer/scripts')
from pathlib import Path
from build_video import loudnorm_two_pass
pairs=[('dsa_ch1v3','ch1-v3'),('dsa_ch2v3','ch2-v3'),('dsa_ch3v2','ch3-v2'),('dsa_ch4v2','ch4-v2'),('dsa_ch5v2','ch5-v2'),('dsa_ch6v2','ch6-v2'),('dsa_ch7v2','ch7-v2'),('dsa_ch8v3','ch8-v3'),('dsa_ch9v3','ch9-v3'),('dsa_ch10v2','ch10-v2')]
for v,m in pairs:
    out=Path(f'/home/user/sfxfix/{m}-sfx.mp4')
    if out.exists(): continue
    tmp=Path(f'/home/user/sfxfix/{m}-tmp.mp4')
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'/mnt/project-files/dsa/{m}.mp4','-i',f'/home/user/sfxfix/{v}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','pcm_s16le',str(tmp.with_suffix('.mov'))],check=True)
    loudnorm_two_pass(tmp.with_suffix('.mov'),out)
    tmp.with_suffix('.mov').unlink()
    print('muxed',m,flush=True)
