"""Compare what was heard with the script, treating 1,100 / $60 / 2017 the same as the spelled-out words."""
import re,difflib
U={w:i for i,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
T={w:(i+2)*10 for i,w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split())}
def val(ws):
    tot=cur=0; last=0
    for w in ws:
        if w in U: 
            if last and last>=10 and (U[w]>=10 or last<20): cur=cur*100   # twenty seventeen
            cur+=U[w]; last=U[w]
        elif w in T:
            if 0<last<100: cur*=100
            cur+=T[w]; last=T[w]
        elif w=='hundred': cur=max(1,cur)*100; last=0
        elif w=='thousand': tot+=max(1,cur)*1000; cur=0; last=0
        elif w.isdigit(): cur=cur*(1000 if len(w)==3 and cur and last==-3 else 1)+int(w); last=0
    return tot+cur
def norm(s):
    s=s.lower().replace('’',"'").replace('%',' percent ').replace('wi-fi','wifi').replace('a.m.','am').replace("okay","ok"); s=re.sub(r'(?<=\d)\s*,\s*(?=\d{3})','',s); s=re.sub(r"(\d+)(st|nd|rd|th)\b",r'\1',s); s=re.sub(r"\bfirst\b",'one',s) ; s=re.sub(r"\bsecond\b",'two',s)
    out=[];run=[]
    for w in re.findall(r"[a-z']+|\d+",s)+['']:
        w=w.replace("'",'')
        if w in U or w in T or w in('hundred','thousand') or w.isdigit(): run.append(w); continue
        if w=='and' and run and run[-1]=='hundred': continue
        if run: out.append(f'#{val(run)}'); run=[]
        if w and w not in('dollar','dollars','bucks'): out.append(w)
    return out
def score(heard,want):
    a,b=norm(want),norm(heard)
    if ''.join(a)==''.join(b): return 0
    return sum(max(i2-i1,j2-j1) for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal')
if __name__=='__main__':
    for h,w in [("You were 1100 last year.","You were eleven hundred last year!"),("$1,850","eighteen fifty"),("since 2019","Since twenty nineteen!"),("from 2009","from two thousand nine"),("$450,000","four hundred fifty thousand dollars"),("9 hundred and 50!","Nine hundred and fifty!"),("951","Nine fifty-one"),("$40 a month","forty dollars a month"),("in 180 years","in a hundred and eighty years"),("the door dash","the DoorDash"),("seventy","seventeen")]: print(score(h,w),norm(h),norm(w))
