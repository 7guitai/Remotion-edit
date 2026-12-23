"""セリフ・歌・伴奏を作り、out/audio.wav と out/timeline.js（口パクと進行）を書き出す。
VOICEVOX エンジンが :50021 で動いていること。"""
import io, json, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly

SR = 48000; URL = 'http://127.0.0.1:50021'
OUT = Path(__file__).parent / 'out'; OUT.mkdir(exist_ok=True)
GIRL, SING, SCORE, CAT = 8, 3008, 6000, 58     # 春日部つむぎ / 同（歌） / 楽譜の解釈 / 猫使ビィ
BPM = 140; BEAT = 60 / BPM; E8 = BEAT / 2; FR = 93.75
rng = np.random.default_rng(7)

def post(path, body=None, **q):
    r = urllib.request.Request(f'{URL}/{path}?{urllib.parse.urlencode(q)}', method='POST',
        data=json.dumps(body).encode() if body is not None else b'', headers={'Content-Type': 'application/json'})
    return urllib.request.urlopen(r).read()
def wav(b):
    sr, x = wavfile.read(io.BytesIO(b)); x = x.astype(float) / 32768
    return resample_poly(x if x.ndim == 1 else x.mean(1), SR, sr)

def talk(text, sp=GIRL, **kw):
    q = json.loads(post('audio_query', text=text, speaker=sp))
    q.update(prePhonemeLength=.03, postPhonemeLength=.08); q.update(kw)
    x = wav(post('synthesis', q, speaker=sp)); s = q['speedScale']; t = .03 / s; m = []
    for a in q['accent_phrases']:
        for mo in a['moras'] + ([a['pause_mora']] if a['pause_mora'] else []):
            c = (mo['consonant_length'] or 0) / s; v = mo['vowel_length'] / s
            m.append([t + c * .6, t + c + v, mo['vowel'] if mo['vowel'] != 'pau' else 'N']); t += c + v
    return x, m

N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
key = lambda s: N[s[:-1]] + 12 * (int(s[-1]) + 1)
def sing(score):
    """score: 'カナ:音名:8分の数'。R は休み。先頭に1拍の休みを足す"""
    notes = [dict(key=None, lyric='', frame_length=round(2 * E8 * FR))]; pos = 2.0
    for tok in score.split():
        ly, *r = tok.split(':'); L = float(r[-1])
        a = round(pos * E8 * FR); pos += L; b = round(pos * E8 * FR)
        notes.append(dict(key=None if ly == 'R' else key(r[0]), lyric='' if ly == 'R' else ly, frame_length=b - a))
    notes.append(dict(key=None, lyric='', frame_length=30))
    q = json.loads(post('sing_frame_audio_query', {'notes': notes}, speaker=SCORE))
    x = wav(post('frame_synthesis', q, speaker=SING)); m = []; f = 0
    for p in q['phonemes']:
        n = p['frame_length']
        if p['phoneme'] in list('aiueoN'): m.append([f / FR - .03, (f + n) / FR, p['phoneme']])
        f += n
    return x, [[a - 2 * E8, b - 2 * E8, v] for a, b, v in m]

VERSE = '''ク:A4:1 ロ:G4:1 ネ:A4:1 コ:C5:2 シ:D5:1 ポ:C5:1 R:1
ユ:B4:1 ラ:B4:1 ユ:B4:1 ラ:D5:2 ユ:C5:1 レ:B4:1 テ:G4:1
ア:G4:1 シ:G4:1 オ:G4:1 ト:B4:2 ケ:A4:1 シ:G4:1 テ:E4:1
ド:A4:1 コ:A4:1 エ:A4:1 イ:C5:1 ク:E5:1 ノ:C5:2 R:1
ツ:A4:1 キ:A4:1 ノ:C5:1 ヒ:C5:2 カ:D5:1 リ:C5:1 オ:A4:1
ヒ:B4:1 ト:B4:1 ク:D5:1 チ:D5:2 ナ:E5:1 メ:D5:1 テ:B4:1
ニャ:G4:1 ン:G4:1 ニャ:C5:1 ン:C5:1 ニャ:E5:1 ン:E5:1 デ:D5:1 ヨ:D5:1
ガ:E5:1 ア:D5:1 ケ:C5:2 ル:C5:3 R:1'''
OUTRO = '''ニャ:A4:1 ン:A4:1 ニャ:C5:1 ン:C5:1 ニャ:D5:1 ン:D5:1 R:2
モ:B4:1 オ:B4:1 イ:D5:1 R:1 カ:D5:1 イ:E5:2 R:1
ニャ:C5:1 ン:C5:1 ニャ:D5:1 ン:D5:1 ニャ:E5:1 ン:E5:1 R:2
マ:C5:1 タ:D5:1 ア:E5:1 シ:D5:2 タ:C5:3'''
VCH = ['F', 'G', 'Em', 'Am', 'F', 'G', 'FG', 'C']; OCH = ['F', 'G', 'Am', 'FG', 'C']
CH = dict(F=(41, [65, 69, 72, 76]), G=(43, [62, 67, 71, 74]), Em=(40, [64, 67, 71, 74]), Am=(45, [64, 69, 72, 76]), C=(36, [64, 67, 72, 79]))

DUR = 60; mix = {k: np.zeros((SR * DUR, 2)) for k in ('voice', 'band', 'se')}
def put(bus, x, t, g=1., pan=0.):
    i = int(t * SR); n = min(len(x), SR * DUR - i)
    mix[bus][i:i+n, 0] += x[:n] * g * min(1, 1 - pan); mix[bus][i:i+n, 1] += x[:n] * g * min(1, 1 + pan)
tt = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
flt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def kick(): t = tt(.28); return np.sin(2*np.pi*(48*t + 7*(1-np.exp(-t*32)))) * np.exp(-t*13)
def clap():
    t = tt(.22); e = sum(np.where(t >= d, np.exp(-(t-d)*(26 if d == .022 else 120)), 0) for d in (0, .011, .022))
    return flt(rng.normal(size=len(t)), [900, 5200], 'bandpass') * e * .6
def hat(d=.05): t = tt(d * 2.5); return flt(rng.normal(size=len(t)), 8000, 'highpass') * np.exp(-t / d * 2.5) * .35
def epiano(m, d):
    t = tt(d + .35); f = hz(m)
    x = np.sin(2*np.pi*f*t + 1.6*np.exp(-t*7)*np.sin(2*np.pi*f*t)) + .25*np.sin(2*np.pi*f*4*t)*np.exp(-t*18)
    return x * np.exp(-t*2.2) * np.clip((d+.3-t)/.25, 0, 1) * np.clip(t/.004, 0, 1)
def bass(m, d):
    t = tt(d); f = hz(m); x = sum(np.sin(2*np.pi*f*k*t)/k*np.exp(-t*2.2*k) for k in range(1, 7))
    return x * np.clip((d-t)/.03, 0, 1) * np.clip(t/.004, 0, 1)
def bell(m, d=.9): t = tt(d); f = hz(m); return (np.sin(2*np.pi*f*t) + .4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9)) * np.exp(-t*5) * np.clip(t/.002, 0, 1)

def band(t0, chords, fill_end=True):
    for b, c in enumerate(chords):
        T = t0 + b * 4 * BEAT; last = fill_end and b == len(chords) - 1
        for h, cc in enumerate((c, c) if c != 'FG' else ('F', 'G')):
            root, v = CH[cc]
            if last:
                if h == 0:
                    for i, m in enumerate(v): put('band', epiano(m, 1.8), T + i*.018, .10, (i-1.5)*.25)
                    put('band', bass(root+12 if root < 40 else root, 1.2), T, .30); put('band', kick(), T, .7)
                    for i, m in enumerate((84, 88, 91, 96)): put('band', bell(m), T + i*E8/2, .07, .3)
                continue
            for s in (0, 1.5, 3):       # 跳ねる和音
                for i, m in enumerate(v): put('band', epiano(m, .22), T + (h*4 + s)*E8, .075, (i-1.5)*.3)
            for s in range(4): put('band', bass(root + (12 if s % 2 else 0), E8*.85), T + (h*4+s)*E8, .27)
            put('band', bell(v[(b + h) % 4] + 12), T + (h*4 + 3.5)*E8, .05, .5)
        if last: continue
        for s in (0, 3, 4): put('band', kick(), T + s*E8, .75)
        for s in (2, 6): put('band', clap(), T + s*E8, .55)
        for s in range(16): put('band', hat(.09 if s % 4 == 2 else .035), T + s*E8/2, .32 if s % 2 == 0 else .16, -.25)

mouth, cues = [], {}
def say(name, t, text, **kw):
    x, m = talk(text, **kw); put('voice', x, t, .95); mouth.extend([[a+t, b+t, v] for a, b, v in m])
    cues[name] = [t, t + len(x)/SR]; return t + len(x)/SR
def meow(name, t, text, g=.75, **kw):
    x, m = talk(text, CAT, **kw); put('voice', x, t, g, .15); cues[name] = [t, t + len(x)/SR]; return t + len(x)/SR
def song(name, t, score, ch):
    x, m = sing(score); x /= np.abs(x).max(); put('voice', x, t - 2*E8, .72)
    mouth.extend([[a+t, b+t, v] for a, b, v in m]); band(t, ch); cues[name] = [t, t + 4*BEAT*len(ch)]; return cues[name][1]
def whoosh(t, d=.35, up=True, g=.25):
    x = rng.normal(size=int(d*SR)); y = np.zeros_like(x); n = 12; L = len(x)//n
    y = flt(x, [500, 4200], 'bandpass') * np.sin(np.linspace(0, np.pi, len(x)))**2; put('se', y, t, g)
def pop(t, f=420, g=.35): u = tt(.12); put('se', np.sin(2*np.pi*(f*u + 1800*u*u))*np.exp(-u*30), t, g)
def thump(t, g=.5): u = tt(.16); put('se', np.sin(2*np.pi*(90*u + 3*(1-np.exp(-u*40))))*np.exp(-u*24), t, g)

# ---- 進行 ----
t = say('test', .45, 'あー、あー。', speedScale=1.05, pitchScale=.02, intonationScale=1.1)
t = say('hear', t + .15, 'ねえ、聞こえてる？', speedScale=1.1, pitchScale=.03, intonationScale=1.4)
t = say('intro', t + .3, 'この子の歌、作ってきたんだ！', speedScale=1.18, pitchScale=.03, intonationScale=1.4)
t = meow('nya1', t + .12, 'にゃ？', pitchScale=.1, intonationScale=1.6)
c = t + .25; cues['count'] = [c, c + 4*BEAT]
for i, w in enumerate(('ワン', 'ツー')):
    say(f'c{i}', c + i*BEAT*2 - .03, w + '！', speedScale=1.25, pitchScale=.04, intonationScale=1.2)
for i in range(4): put('band', hat(.05), c + i*BEAT, .8)
whoosh(c - .1); whoosh(c + 3.2*BEAT)
v = c + 4*BEAT; e = song('verse', v, VERSE, VCH)
p = e - 1.15 * BEAT; cues['peek'] = [p, p]; whoosh(p, .3); pop(p + .22)
t = meow('nya2', e - .1, 'にゃーん', g=.95, pitchScale=.08, intonationScale=1.5)
t = say('block', t + .02, 'ちょ、ちょっと！見えない、見えない！', speedScale=1.32, pitchScale=.05, intonationScale=1.6)
cues['jump'] = [t + .15, t + .75]; whoosh(t + .12, .5); thump(t + .75); pop(t + .8, 600, .25)
t = say('moh', t + 1.0, 'もう。じゃあ、一緒に！', speedScale=1.15, pitchScale=.03, intonationScale=1.4)
o = t + .12 + BEAT
for i in range(1): put('band', clap(), o - BEAT, .5); put('band', clap(), o - BEAT/2, .5)
e = song('outro', o, OUTRO, OCH)
cues['nyas'] = []
for b in (0, 2):
    for k in (6,): T = o + (b*8 + k)*E8; meow(f'no{b}', T, 'にゃ！', g=.7, pitchScale=.12, speedScale=1.3)
t = say('bye', o + 4*4*BEAT + 1.15, 'えへへ。また、聴いてね！', speedScale=1.05, pitchScale=.03, intonationScale=1.3)
t = meow('nya3', t + .05, 'にゃ。', pitchScale=.05)
end = t + .7

def rev(x, w=.12):                        # 軽い残響
    n = int(.9*SR); ir = rng.normal(size=(n, 2)) * np.exp(-np.arange(n)/SR*6.5)[:, None]; ir[:int(.012*SR)] = 0
    from scipy.signal import fftconvolve
    ir /= np.sqrt((ir**2).sum(0)); return x + w * np.stack([fftconvolve(x[:, i], ir[:, i])[:len(x)] for i in (0, 1)], 1)
vo = rev(mix['voice'], .10); env = np.convolve(np.abs(mix['voice'].mean(1)), np.ones(4800)/4800, 'same')
bd = rev(mix['band'], .16) * (1 - .3*np.clip(env/.08, 0, 1))[:, None]
y = vo + bd * .95 + rev(mix['se'], .1); y = y[:int(end*SR)]
y = np.tanh(y * 1.15); y *= .89 / np.abs(y).max()
fo = int(.35*SR); y[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(OUT/'audio.wav', SR, (y*32767).astype(np.int16))
mouth.sort(); r3 = lambda o: round(o, 3) if isinstance(o, float) else [r3(i) for i in o] if isinstance(o, list) else {k: r3(i) for k, i in o.items()} if isinstance(o, dict) else o
TL = dict(dur=end, beat=BEAT, mouth=mouth, cues=cues)
(OUT/'timeline.js').write_text('window.TL=' + json.dumps(r3(TL), ensure_ascii=False))
print(round(end, 2)); [print(k, r3(list(v))) for k, v in cues.items()]
