"""Times wcwidth 0.9.6 and wcwidth-blood in one process: CPU time in ms, median of 7 to 15 runs, by turns."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import wcwidth as o, wcwidth_blood as b, time, statistics as st
only=sys.argv[1:] 
cjk='字幕を表示する。'; mix='Hello, 世界! café \U0001f469\u200d\U0001f4bb naïve '; sgr='\x1b[31mred 字\x1b[0m plain text \x1b[1;4mbold\x1b[0m '
prose='The quick brown fox jumps over the lazy dog, and the well-known 日本語 text wraps too. '
hin='हिन्दी में पाठ '
C={
'wcswidth ascii 11':lambda m:m.wcswidth('hello world'),
'wcswidth cjk 8':lambda m:m.wcswidth(cjk),
'wcswidth mixed 32':lambda m:m.wcswidth(mix),
'wcswidth ascii 1e5':lambda m,t='hello worl'*10000:m.wcswidth(t),
'wcswidth cjk 1e5':lambda m,t=cjk*12500:m.wcswidth(t),
'wcswidth mixed 1e5':lambda m,t=mix*3125:m.wcswidth(t),
'wcswidth hindi 1e5':lambda m,t=hin*6667:m.wcswidth(t),
'wcwidth cached':lambda m:m.wcwidth('字'),
'wcwidth uncached 5000 chars':lambda m,t=[chr(c) for c in range(0x4e00,0x4e00+5000)]:[m.wcwidth(c) for c in t],
'wcstwidth mixed 32 kitty':lambda m:m.wcstwidth(mix,term_program='kitty'),
'width ascii 11':lambda m:m.width('hello world'),
'width sgr 47':lambda m:m.width(sgr),
'width sgr 1e5':lambda m,t=sgr*2100:m.width(t),
'iter_graphemes mixed 32':lambda m:list(m.iter_graphemes(mix)),
'iter_graphemes mixed 1e5':lambda m,t=mix*3125:list(m.iter_graphemes(t)),
'iter_line_breaks 85':lambda m:list(m.iter_line_breaks(prose)),
'strip_sequences 47':lambda m:m.strip_sequences(sgr),
'strip_sequences 1e5':lambda m,t=sgr*2100:m.strip_sequences(t),
'ljust cjk':lambda m:m.ljust(cjk,40),
'center sgr':lambda m:m.center(sgr,60),
'clip mixed 32':lambda m:m.clip(mix,3,15),
'clip sgr 47':lambda m:m.clip(sgr,3,15),
'clip cursor moves':lambda m:m.clip('字ab\x1b[2Dcd\x1b[3Cé',0,20),
'wrap 85':lambda m:m.wrap(prose,30),
'wrap 1e5':lambda m,t=prose*1180:m.wrap(t,70),
'wrap sgr 1e4':lambda m,t=sgr*210:m.wrap(t,40),
'propagate_sgr 200 lines':lambda m,t=['\x1b[31mred 字','more text','\x1b[0m done']*67:m.propagate_sgr(t),
}
P=time.thread_time
for n,f in C.items():
    if only and not any(n.startswith(x) for x in only): continue
    t=P(); f(o); f(b); one=P()-t; k=max(1,int(.012/one))
    r=([],[])
    for i in range(15 if one<.2 else 7):
        for j,m in ((0,o),(1,b)) if i%2 else ((1,b),(0,o)):
            t=P()
            for _ in range(k): f(m)
            r[j].append((P()-t)/k*1e3)
    x,y=map(st.median,r); print(f'{n:30}{x:12.6f}{y:12.6f}  x{x/y:.2f}  min x{min(r[0])/min(r[1]):.2f}')
