"""The film's clock. The voice is cut between its nine parts and gets a breath there; F(a) turns a time in the voice into a time in the film."""
import json,re,sys
W=json.load(open('words.json')); LEAD,GAP,END=1.2,1.6,118.
FIRST=['Every','Looking','Eight','An','Dont','Need','And','Some','All']; n=lambda s:re.sub(r'[^A-Za-z0-9]','',s)
P=[0.]; CUT=[]
want=[('Looking','for'),('Eight','messages'),('An','email'),('Dont','feel'),('Need','to'),('And','that'),('Some','emails'),('All','your')]; i=1
for a,b in want:
    while not(n(W[i]['word'])==a and n(W[i+1]['word'])==b): i+=1
    P.append(W[i]['start']); CUT.append((W[i-1]['end']+W[i]['start'])/2); i+=1
F=lambda a:round(a+LEAD+GAP*sum(c<=a+1e-6 for c in CUT),3)
T=[0.]+[round(F(p)-1.1,3) for p in P[1:]]+[END]
def w(part,word,k=0):
    """film time of the k-th time a word is said in a part"""
    lo,hi=P[part],(P+[999])[part+1]; return F([x['start'] for x in W if lo-.01<=x['start']<hi-.01 and n(x['word']).lower()==word][k])
B=dict(T=T,work=w(0,'work'),family=w(0,'family'),bills=w(0,'bills'),hol=w(0,'holidays'),now=w(0,'now'),one=w(0,'one'),every=w(0,'every',1),
 ask=w(1,'the',1),askend=w(1,'week')+.5,enter=w(1,'enter'),
 sum=w(2,'press'),lines=w(2,'few'),meet=w(2,'meeting')-.3,save=w(2,'click'),
 tr=w(3,'translate'),read=w(3,'read'),
 say=w(4,'speak'),words=w(4,'your'),wr=w(4,'then'),wre=w(4,'for')+1.1,
 sug=w(5,'suggested'),t1=w(5,'friendly'),t2=w(5,'formal'),t3=w(5,'brief'),chg=w(5,'change'),send=w(5,'send'),
 inv=w(6,'invoice'),amt=w(6,'type'),look=w(6,'looks'),scan=w(6,'scanned',1),
 snz=w(7,'snooze'),back=w(7,'come'),later=w(7,'later'),rem=w(7,'reminder'),soon=w(7,'too'),undo=w(7,'undo'),
 own=w(8,'own'),net=w(8,'without'),simple=w(8,'your',2)-.3)
if __name__=='__main__':
    open('beats.js','w').write('const B='+json.dumps(B)+';\n'); json.dump(B,open('beats.json','w'))
    # the sound: nine pieces of the voice, each moved to its place
    c=[0]+CUT+[W[-1]['end']+.15]; f=[]
    for k in range(9): f.append(f"[1]atrim={c[k]:.3f}:{c[k+1]:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={c[k+1]-c[k]-.05:.3f}:d=0.05,adelay={int((c[k]+LEAD+GAP*k)*1000)}:all=1[a{k}]")
    open('audio.txt','w').write(';'.join(f)+';'+''.join(f'[a{k}]' for k in range(9))+'amix=9:normalize=0,apad,loudnorm=I=-16:TP=-1.5:LRA=11[a]')
    print(json.dumps(B))
