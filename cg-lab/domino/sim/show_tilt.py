import json,math,sys
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'data/sim.json'))
fr=d['frames']; N=len(d['dominoes'])
def ang(q): return round(2*math.degrees(math.asin(min(1,abs(q[5])))))
for fi in list(range(0,len(fr),max(1,len(fr)//12)))+[len(fr)-1]:
    print(f"{fi/d['rec_hz']:.2f}", [ang(fr[fi][k]) for k in range(N)], 'marble x', round(fr[fi][-1][0],3))
