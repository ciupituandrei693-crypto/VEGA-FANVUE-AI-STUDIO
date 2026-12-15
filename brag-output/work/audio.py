import numpy as np, wave
SR=44100; BPM=120; B=60/BPM; DUR=20.0; N=int(SR*DUR)
L=np.zeros(N); R=np.zeros(N)
def add(sig,t,g=1.0,pan=0.0):
    i=int(round(t*SR)); n=min(len(sig),N-i)
    if n<=0: return
    L[i:i+n]+=sig[:n]*g*(1-max(pan,0)); R[i:i+n]+=sig[:n]*g*(1+min(pan,0))
def env(n,a,d):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)
def f(m): return 440*2**((m-69)/12)
def kick():
    n=int(.35*SR); t=np.arange(n)/SR
    ph=2*np.pi*(48*t+ (110/30)*(1-np.exp(-30*t)))
    return np.sin(ph)*np.exp(-t/.13)
def hat():
    n=int(.06*SR); x=np.random.RandomState(1).randn(n); x=np.diff(x,prepend=0); return x*np.exp(-np.arange(n)/SR/.012)
def clap():
    n=int(.18*SR); x=np.random.RandomState(2).randn(n); y=np.convolve(x,np.ones(6)/6,'same'); x=x-y
    return x*np.exp(-np.arange(n)/SR/.05)
def bass(m,d):
    n=int(d*SR); t=np.arange(n)/SR; w=2*np.pi*f(m)*t
    return (np.sin(w)+.35*np.sin(2*w)+.12*np.sin(3*w))*env(n,.008,d*.6)
def pluck(m,d=.5):
    n=int(d*SR); t=np.arange(n)/SR; w=2*np.pi*f(m)*t
    return (np.sin(w)+.4*np.sin(2*w)*np.exp(-t/.08)+.15*np.sin(3*w)*np.exp(-t/.04))*env(n,.004,.16)
def pad(ms,d):
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros(n)
    for m in ms:
        for det in (-.07,.07): o+=np.sin(2*np.pi*f(m+det)*t)+.25*np.sin(4*np.pi*f(m+det)*t)
    a=np.minimum(t/.35,1)*np.minimum((d-t)/.4,1); return o*a/len(ms)
def whoosh(d=.5):
    n=int(d*SR); x=np.random.RandomState(3).randn(n); k=np.linspace(60,6,n).astype(int); y=np.cumsum(x); y=y-np.convolve(y,np.ones(400)/400,'same')
    a=np.sin(np.pi*np.arange(n)/n)**2; return y/np.max(np.abs(y))*a
def ping(m):
    n=int(.5*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f(m)*t)+.3*np.sin(2*np.pi*f(m+12)*t))*env(n,.003,.12)
# A minor: Am F C G, one chord per bar (2s)
CH=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62])]
ARP=[[69,72,76,72,81,76,72,76],[69,72,77,72,81,77,72,77],[67,72,76,72,79,76,72,76],[67,71,74,71,79,74,71,74]]
K,H,C=kick(),hat(),clap()
for bar in range(10):
    t0=bar*4*B; root,ch=CH[bar%4]; arp=ARP[bar%4]
    intro=bar<1 or (bar==1 and False); outro=bar>=9
    add(pad(ch,4*B+.3),t0,.11)
    if bar==0:  # hook: sparse, just pad + arp + kick on 1
        add(K,t0,.75)
    for b in range(4):
        tb=t0+b*B
        if bar>=1 and not (bar==9 and b>=1):
            add(K,tb,.8)
            add(H,tb+B/2,.10,.3)
            if b%2==1: add(C,tb,.16,-.2)
        if not (bar==9 and b>=1):
            add(bass(root, B*.45),tb+ (0 if bar==0 else B/2),.34)
    if bar>=1 and bar<9:
        for i,m in enumerate(arp): add(pluck(m),t0+i*B/2,.11,.35 if i%2 else -.35)
    elif bar==0:
        for i in (0,2,4,6): add(pluck(arp[i]),t0+i*B/2,.10)
    else:
        add(pluck(81,1.2),t0,.14); add(pluck(76,1.2),t0,.10)
# effects in key, on the grid
for tc in (3,7,11,17): add(whoosh(.5),tc-.45,.10)
add(whoosh(.9),14.0,.06)
add(ping(88),9.0,.16,.2); add(ping(93),9.0+B/2,.10,.2)      # approve: E6 -> A6
add(ping(81),12.5,.16,-.1); add(ping(76),12.5+B/4,.12,-.1)  # kill switch: A5 -> E5
add(pad([45,57,64,69],3.0),17.0,.10)
M=np.stack([L,R],1)
fade=np.minimum(1,(DUR-np.arange(N)/SR)/1.2)[:,None]; M*=np.clip(fade,0,1)
M=np.tanh(M*1.6)/np.tanh(1.6)*.8
w=wave.open('audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((M*32767).astype('<i2').tobytes()); w.close()
print('peak',np.abs(M).max(),'rms',np.sqrt((M**2).mean()))
