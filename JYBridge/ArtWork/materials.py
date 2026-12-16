import numpy as np,struct
from pathlib import Path
dst=Path(__file__).resolve().parent.parent/'Saved'/'Grain'
dst.mkdir(parents=True,exist_ok=True)
R=np.random.default_rng(1976)
n=2048
X=np.arange(n,dtype=np.float32)[None,:]/n
Y=X.T
def field(k,h=None):
 h=h or k
 m=R.normal(size=(h,k)).astype('f')
 a=X*k;b=Y*h;i=a.astype('i');j=b.astype('i');a-=i;b-=j
 a=a*a*(3-2*a);b=b*b*(3-2*b)
 return ((1-b)*((1-a)*m[j,i]+a*m[j,(i+1)%k])+b*((1-a)*m[(j+1)%h,i]+a*m[(j+1)%h,(i+1)%k]))
def save(name,v,col):
 a=np.clip(v[:,:,None]*np.array(col[::-1],dtype='f'),0,255).astype('uint8')
 (dst/(name+'.tga')).write_bytes(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,n,n,24,32)+a.tobytes())
large=field(4)*.44+field(10)*.27+field(24)*.18+field(48)*.13+field(96)*.085+field(210)*.065+field(500)*.035
dust=R.normal(size=(n,n)).astype('f')
vein=field(8)+large*.31
crack=(abs(vein)<.023)*(large<-.04)
wall=1+.14*large+.038*dust+.06*field(162,8)-.24*(large<-.38)-.16*(large<-.53)-.43*crack
save('Lime',wall,(184,158,125))
save('Brick',wall*.93+.055*dust,(104,92,78))
grain=field(7,82)
wood=1+.083*dust+.16*grain+.1*large+.12*field(8,416)+.067*np.sin(1130*Y+grain*4+large*9)-.27*(large<-.52)
save('Timber',wood,(117,67,41))
save('Lacquer',wood,(116,35,24))
save('Elm',wood,(145,90,53))
save('Beam',wood,(64,38,29))
stage=1+.047*dust+.047*large+.036*field(24)+.024*(np.sin(2*np.pi*X*673)+np.sin(2*np.pi*Y*766))-.085*(large<-.54)
save('Silk',stage,(247,215,158))
def seam(t):
 return np.where(abs((t+.5)%1-.5)<.009,.42,np.where(abs((t+.5)%1-.5)<.019,.87,1))
floor=(.93+.07*dust+.16*large+.058*field(16,16))*seam(Y*8+large*.008)*seam(X*4+.5*(np.floor(Y*8)%2)+large*.006)
save('Pavers',floor,(107,95,82))
save('Tiles',1+.25*large+.09*dust-.23*crack,(112,101,86))
