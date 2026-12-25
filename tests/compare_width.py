"""Compares wcwidth-blood with wcwidth 0.9.6, which must be installed: python tests/compare_width.py [SEED] [TEXTS]

All characters, all clusters of terminals, then random texts for the width and cluster functions. `known` counts two
places where the original is wrong: see the README.
"""
import random, sys, itertools
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import wcwidth as o, wcwidth_blood._wcwidth_c as b
import wcwidth.table_grapheme_overrides as go, wcwidth.table_grapheme as G
import wcwidth._constants as K
terms=list(o.list_term_programs())
rnd=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 1)
clusters=sorted(set(itertools.chain.from_iterable(go.get(t) for t in K.KNOWN_TERMINALS)))
special=[0x200d,0xfe0f,0xfe0e,0x1f1e6,0x1f1ff,0x1f3fb,0x1f3ff,0x94d,0x300,0x93f,0x1f468,0x2764,0x231a,0x23f0,0,1,7,8,9,10,13,14,27,127,0x85,0xad,0x600,0x1100,0x1161,0x11a8,0xac00,0xac01,0xd800,0x25cc,0x2028]
ranges=[r for t in (K._ZERO_WIDTH_TABLE,K._WIDE_EASTASIAN_TABLE,K._AMBIGUOUS_TABLE,K._CATEGORY_MC_TABLE,G.GRAPHEME_PREPEND,G.INCB_CONSONANT,G.INCB_LINKER,G.EXTENDED_PICTOGRAPHIC) for r in rnd.sample(list(t),min(60,len(t)))]
esc=['\x1b[31m','\x1b[0m','\x1b[1;5C','\x1b[5C','\x1b[2D','\x1b[4G','\x1b[G','\x1b[0G','\x1b[C','\x1b[99999999999C','\x1b]8;;http://x\x07','\x1b]8;;\x07','\x1b]8;id=1;u\x1b\\','\x1b]66;s=2;ab\x07','\x1b]66;w=3:s=2;字\x1b\\','\x1b]66;s=9;x\x07','\x1b]66;q=1:n=-3;y','\x1b]66;','\x1b(B','\x1b(','\x1bP1\x07','\x1b_x','\x1b[2J','\x1b[1;2H','\x1b[?1049h','\x1b7','\x1b8','\x1b','\x1b[','\x1b[38;5:1m','\x1b[38;2;1;2;3m','\x1b[48:2::1:2:3m','\x1b[ q','\x1b#8','\x1b$ (B','\x1b[1 C','\x1b[?5D','\x1b[;3C','\x1b[٣C','\x1b[٣m','\x1b]0;t\x1bx\x07','\x1b^p\x1b\\', '\x1b[4;', '\x1b\x1b[3C','\x1b[21;38m','\x1b[1;m','\x1b[1 m','\x1b[>4m']
def ch():
    k=rnd.random()
    if k<.3: return chr(rnd.choice(special))
    if k<.55:
        lo,hi=rnd.choice(ranges)[:2]; return chr(rnd.randint(lo,hi))
    if k<.8: return chr(rnd.randint(32,126))
    if k<.9: return rnd.choice(clusters)
    if k<.95: return chr(rnd.randrange(0x110000))
    return rnd.choice(clusters)[:rnd.randint(1,4)]
def text(e=.15,m=12):
    return ''.join(rnd.choice(esc) if rnd.random()<e else ch() for _ in range(rnd.randint(0,m)))
def run(f,*a,**k):
    try: r=f(*a,**k)
    except Exception as x: return type(x).__name__,str(x)
    if hasattr(r,'__next__'):
        try: return list(r)
        except Exception as x: return type(x).__name__,str(x)
    return r
bad={}; known={}
def check(name,f,g,*a,**k):
    x,y=run(f,*a,**k),run(g,*a,**k)
    if (x!=y or type(x)!=type(y)):
        if x==('IndexError','list index out of range'): known['index']=known.get('index',0)+1; return
        if (x==2147483647 or x==a[0]) and any(q in a[0] for q in ('[0G','[0;')) and name in('width','ljust','rjust','center'): known['hpa']=known.get('hpa',0)+1; return
        n=bad[name]=bad.get(name,0)+1
        if n<=6: print(name,ascii(a),k,'\n   orig',ascii(x)[:300],'\n   ours',ascii(y)[:300])
if __name__=='__main__':
    for c in range(0x110000):
        for w in (1,2):
            if o._c_wcwidth(chr(c),'auto',w)!=b.wcwidth(chr(c),'auto',w): bad['cp']=bad.get('cp',0)+1
    for t in clusters:
        for term in rnd.sample(terms,4): check('cluster',o.wcstwidth,b.wcstwidth,t,term_program=term)
    N=int(sys.argv[2]) if len(sys.argv)>2 else 60000
    for i in range(N):
        t=text(0 if i%2 else .15, 40 if i%7==0 else 10); w=rnd.choice((1,2)); term=rnd.choice([False,True,None]+terms+terms)
        check('wcswidth',o.wcswidth,b.wcswidth,t,rnd.choice([None,None,3,-1,0,99]),'auto',w)
        check('wcstwidth',o.wcstwidth,b.wcstwidth,t,rnd.choice([None,None,3,-1]),'auto',w,term)
        check('width',o.width,b.width,t,control_codes=rnd.choice(['parse','ignore','strict','x',None]),tabsize=rnd.choice([8,8,4,1,0,-3]),ambiguous_width=w,term_program=term)
        s,e=rnd.randint(-1,12),rnd.choice([None,rnd.randint(-1,15)])
        check('graphemes',o.iter_graphemes,b.iter_graphemes,t,s,e)
        check('reverse',o.iter_graphemes_reverse,b.iter_graphemes_reverse,t,s,e)
        check('boundary',o.grapheme_boundary_before,b.grapheme_boundary_before,t,s+1)
    print('done',bad,known)
