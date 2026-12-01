import os,json,http.client
T=[tuple(q+d if 0<=q+d<64 and(q%8<7 if d%4==1 else q%8>0)else-1 for d in(9,7,-7,-9))for q in range(64)]
A=tuple(3*(q//8)+(2 if 2<=q%8<6 else 0)for q in range(64))
K=tuple(10-((abs(2*(q//8)-7)+abs(2*(q%8)-7))//2)for q in range(64))
H=0x8080808080808080;F=0x0101010101010101
W=((9,~H),(7,~F),(-7,~H),(-9,~F))
M=100000
TT={};KL=[[None,None]for _ in range(128)];NN=[0]
class Ab(Exception):pass
def bt(x):
 o=[]
 while x:o.append((x&-x).bit_length()-1);x&=x-1
 return o
def cp(mm,mk,fo,oc,s):
 r=0
 for pc,ds in((mm,W[:2]if s==0 else W[2:]),(mk,W)):
  for d,g in ds:
   m=((pc&g)<<d)&fo if d>0 else((pc&g)>>-d)&fo
   if(((m&g)<<d)&~oc if d>0 else((m&g)>>-d)&~oc):r|=(m>>d)&pc if d>0 else(m<<-d)&pc
 return r
def mu(B,s,k,q,t,cp,cr):
 i=s*2+k;B[i]^=1<<q|1<<t
 if cr:B[i]^=1<<t;B[i+1]^=1<<t
 for m,bi in cp:B[bi]^=1<<m
def df(B,s,k,q,p,cp,R):
 fo=B[2-2*s]|B[3-2*s];oc=B[0]|B[1]|B[2]|B[3]
 ds=(0,1,2,3)if k else((0,1)if s==0 else(2,3));mv=0;la=7-7*s
 fm=2-2*s;fk=3-2*s
 for i in ds:
  m=T[q][i]
  if m>=0:
   l=T[m][i]
   if l>=0 and(fo>>m)&1 and not(oc>>l)&1:
    mv=1;bi=fm if(B[fm]>>m)&1 else fk;cr=not k and l//8==la
    mu(B,s,k,q,l,((m,bi),),cr)
    if cr:R.append((p+(l,),cp+((m,bi),),1,l,k))
    else:df(B,s,k,l,p+(l,),cp+((m,bi),),R)
    mu(B,s,k,q,l,((m,bi),),cr)
 if not mv and len(p)>1:R.append((p,cp,0,q,k))
def ge(B,s):
 mm,mk=B[s*2],B[s*2+1]
 oc=B[0]|B[1]|B[2]|B[3];fo=B[2-2*s]|B[3-2*s];R=[]
 C=cp(mm,mk,fo,oc,s)
 if C:
  for q in bt(C):df(B,s,(mk>>q)&1,q,(q,),(),R)
  if R:return R
 o=[]
 for q in bt(mm|mk):
  k=(mk>>q)&1
  for i in((0,1,2,3)if k else((0,1)if s==0 else(2,3))):
   t=T[q][i]
   if t>=0 and not(oc>>t)&1:o.append(((q,t),(),not k and t//8==7-7*s,t,k))
 return o
def ev(B,s):
 v=0;n=0
 for x,Tb,sg,bs in((B[0],A,1,100),(B[1],K,1,130),(B[2],A,-1,100),(B[3],K,-1,130)):
  for q in bt(x):v+=sg*(bs+Tb[q if sg>0 else 63-q]);n+=1
 v+=v*(24-n)//48
 return v if s==0 else-v
def od(mv,s,p,tm):
 def sc(m):
  pth,cp,cr,t,k=m;v=0
  if pth==tm:v+=100000
  if cp:
   v+=1000
   for md,bi in cp:v+=130 if bi==3-2*s else 100
  if cr:v+=500
  if pth in KL[p]:v+=4000
  return v
 mv.sort(key=sc,reverse=True)
def se(B,s,d,a,b,p):
 NN[0]+=1
 if NN[0]>=20000:raise Ab
 ky=(*B,s);e=TT.get(ky);tm=e[3]if e else None
 if e and e[0]>=d:
   if e[2]==0:return e[1]
   if e[2]==1 and e[1]>=b or e[2]==2 and e[1]<=a:return e[1]
 mv=ge(B,s)
 if not mv:return-M+p
 if d<=0 and not mv[0][1]:return ev(B,s)
 od(mv,s,p,tm);bs=-M*2;bm=None;ao=a
 for i,m in enumerate(mv):
  pa,cp,cr,t,k=m;mu(B,s,k,pa[0],t,cp,cr)
  if i==0:v=-se(B,s^1,d-1,-b,-a,p+1)
  else:
   v=-se(B,s^1,d-1,-a-1,-a,p+1)
   if a<v<b:v=-se(B,s^1,d-1,-b,-a,p+1)
  mu(B,s,k,pa[0],t,cp,cr)
  if v>bs:bs=v;bm=pa
  if v>a:a=v
  if a>=b:
   if not cp:
    if KL[p][0]!=pa:KL[p][1]=KL[p][0];KL[p][0]=pa
   break
 fl=1 if bs>=b else(2 if bs<=ao else 0)
 if len(TT)>250000:TT.clear()
 TT[ky]=(d,bs,fl,bm);return bs
def ms(pa):return ''.join(chr(97+q%8)+str(q//8+1)for q in pa)
def ch(B,s,lg):
 mv=ge(B,s);ss=[ms(m[0])for m in mv]
 if len(mv)==1:return ss[0]
 TT.clear();NN[0]=0;bs=mv[0][0]
 for d in range(1,12):
  try:
   se(B,s,d,-M*2,M*2,0);e=TT.get((*B,s))
   if e and e[0]==d:bs=e[3]
  except Ab:break
 return ms(bs)
def pa(po):
 z=po.split();B=[0,0,0,0]
 for i,ch in enumerate(z[0]):
  j='bBwW'.find(ch)
  if j>=0:B[j]|=1<<2*i+((i//4)&1)
 return B,z[1]!='b'
def po(cn,pth,o):
 cn.request('POST',pth,json.dumps(o),{'Content-Type':'application/json'});r=cn.getresponse();return r.status,json.loads(r.read()or b'{}')
def cc():
 e=os.environ['MAKEFUN_ENV_URL'].split(':');return http.client.HTTPConnection(e[1][2:],int(e[2]),timeout=30)
def main():
 cn=cc()
 while True:
  try:st,g=po(cn,'/game',{})
  except:cn=cc();st,g=po(cn,'/game',{})
  if g.get('status')=='done':break
  while g.get('status')=='your_move':
   B,s=pa(g['position']);mv=ch(B,s,g.get('legal_moves')or[])
   st,g2=po(cn,'/move',{'game':g['game'],'move':mv})
   if st==400:
    for al in g.get('legal_moves')or[]:
     st,g2=po(cn,'/move',{'game':g['game'],'move':al})
     if st!=400:break
    else:st,g2=po(cn,'/game',{})
   g=g2
main()
