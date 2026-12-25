"""python memory.py wcwidth|wcwidth_blood|none imp|use: peak KiB before the import, after it, after use; import time."""
import sys,resource,time
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
R=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
w=sys.argv[2]
import collections
r0=R(); t=time.perf_counter()
m=__import__(sys.argv[1]) if sys.argv[1]!='none' else None
t1=(time.perf_counter()-t)*1e3; r1=R()
if m and w=='use':
    s='Hello, 世界! café \U0001f469\u200d\U0001f4bb naïve \x1b[31mred\x1b[0m '*2000
    m.width(s); m.wcswidth(s); m.wrap(s,60); m.clip(s,5,500); collections.deque(m.iter_graphemes(s),0); m.strip_sequences(s); m.wcwidth('字'); m.width(s,term_program='kitty'); list(m.iter_line_breaks(s))
print(f'{r0:.0f} {r1:.0f} {R():.0f} {t1:.1f}')
