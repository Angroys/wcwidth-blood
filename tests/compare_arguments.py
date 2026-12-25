"""Calls each function with wrong and odd arguments, next to wcwidth 0.9.6, and prints what differs."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import wcwidth as o, wcwidth_blood as b
from itertools import product
def run(f,*a,**k):
    try: return f(*a,**k)
    except BaseException as e: return type(e).__name__, str(e)
class S(str): pass
vals=[None,1,'é','é\ud800',b'x',S('é'),2.5,2**70,-2**70,[],True,'a','ignore','strict',(),object]
n=d=0
fs='wcwidth wcswidth wcstwidth width strip_sequences propagate_sgr ljust rjust center clip iter_graphemes iter_graphemes_reverse grapheme_boundary_before wrap iter_sequences'.split()
kws=dict(width='control_codes tabsize ambiguous_width term_program',ljust='dest_width fillchar control_codes ambiguous_width term_program',center='text dest_width x',clip='start end fillchar tabsize ambiguous_width propagate_sgr control_codes overtyping term_program',wrap='width control_codes tabsize ambiguous_width term_program line_break max_lines placeholder propagate_sgr initial_indent')
seen={}
def go(name,f,g,a,k):
    global n,d
    r=[run(lambda:(lambda z:list(z) if hasattr(z,'__next__') else z)(h(*a,**k))) for h in (f,g)]
    n+=1
    if r[0]!=r[1]:
        same=isinstance(r[0],tuple) and isinstance(r[1],tuple) and r[0][:1]==r[1][:1]
        d+=1; q=(name,ascii(r[0])[:60],same)
        seen[q]=seen.get(q,0)+1
        if seen[q]<3: print('text' if same else 'REAL',name,ascii(a),k,ascii(r[0])[:150],'|',ascii(r[1])[:150])
for f in fs:
    A,B=getattr(o,f),getattr(b,f)
    go(f,A,B,(),{})
    for v in vals: go(f,A,B,(v,),{})
    for v,w in product(['é','ab',S('é')],vals):
        if w==2**70 and f in('ljust','rjust','center'): continue
        go(f,A,B,(v,w),{})
    go(f,A,B,('é',1,'x',2,3,4,5),{}); go(f,A,B,('é',),{'nope':1})
    for k in kws.get(f,'').split():
        for w in vals: go(f,A,B,('é\x1b[31mb',3) if f!='width' and k not in('dest_width','start','width') else ('é\x1b[31mb',),{k:w})
print(n,d)
