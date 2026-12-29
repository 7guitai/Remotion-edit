sm=lambda v,ms:(lambda k,c:(c[k:]-c[:-k])[:N]/k)(int(ms*48),np.cumsum(np.pad(v,(int(ms*24)+1,int(ms*24)+1),'edge')))
op=sm(op,120)[:,None];gate=sm(gate,30)[:,None];lift=np.ones(N);lift[int(S['end']*SR):int(S['gag']*SR)]=1.35;lift=sm(lift,300)[:,None]
bgm=(bgm*op+dull*1.1*(1-op))*gate*lift
env=np.convolve(np.abs(voice).max(1)[::480],np.ones(12)/12,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,1-.35*np.clip(env/.06,0,1))[:,None]
m=voice+sfx*db(-1.5)*(duck*.6+.4)+bed*1.0+bgm*db(-28.5)*duck
m=np.tanh(m*1.05)[:e]
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt((x[:e]**2).mean())+1e-9),1);print('voice',r(voice),'sfx',r(sfx*db(-1.5)),'bed',r(bed),'bgm',r(bgm*db(-28.5)))
