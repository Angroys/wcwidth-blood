"""Compares the rest of the package with wcwidth 0.9.6: python tests/compare_rest.py [SEED] [TEXTS] [tables]"""
import sys, random, itertools
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import compare_width as F
from compare_width import rnd, text, check, terms, bad, known, o
import wcwidth_blood as b
import secrets
import wcwidth.sgr_state, wcwidth.linebreak, wcwidth.hyperlink, wcwidth.escape_sequences


N=int(sys.argv[2]) if len(sys.argv)>2 else 30000
words=['foo','bar-baz','a','--','--foo','x-','  ',' ','\n','\r\n','\t','字幕','你好世界','hello,','(see','"q"','e.g.','supercalifragilistic','1,000.50','$5','\u200b','\xa0','👨\u200d👩\u200d👧','é','\x1b[31m','\x1b[0m','\x1b[1;4;38;5;9m','\x1b]8;;http://a.b/c\x1b\\','\x1b]8;;\x1b\\','\x1b]8;id=9;http://x\x07','\x1b]8;k=v;http://x\x07','\x1b]8;;\x07','\x1b]66;s=2;big\x07','\x1b','\x85','\u2028','\x0b','\x1b[3C','\x1b[2D','กขค']
def wtext():
    return ''.join(rnd.choice(words)+(' ' if rnd.random()<.5 else '') for _ in range(rnd.randint(0,14)))
def fixed(f):
    def g(*a,**k):
        n=[0]
        def h(_=None): n[0]+=1; return '%08x'%n[0]
        old=secrets.token_hex; secrets.token_hex=h
        try: return f(*a,**k)
        finally: secrets.token_hex=old
    return g
def tables():
    import importlib
    for m in 'ambiguous grapheme linebreak mc overrides term_programs vs15 vs16 wide zero'.split():
        x=importlib.import_module('wcwidth.table_'+m); y=importlib.import_module('wcwidth_blood.table_'+m)
        for k in vars(x):
            if k[0]!='_' and k not in ('annotations','IntEnum','LineBreak'):
                assert getattr(y,k)==getattr(x,k),(m,k)
                assert repr(getattr(y,k))==repr(getattr(x,k)) or isinstance(getattr(x,k),(frozenset,dict)),(m,k)
    import wcwidth.table_grapheme_overrides as go, wcwidth_blood.table_grapheme_overrides as gb
    import wcwidth._constants as K, wcwidth_blood._constants as Kb
    for t in K.KNOWN_TERMINALS:
        assert go.get(t)==gb.get(t); assert K.get_term_overrides(t)==Kb.get_term_overrides(t)
    for k in K.__all__:
        if not callable(getattr(K,k)): assert getattr(K,k)==getattr(Kb,k),k
    assert o.list_term_programs()==b.list_term_programs()
    import wcwidth.control_codes as c1, wcwidth_blood.control_codes as c2
    for k in vars(c1):
        if k.isupper() and k[0]!='_': assert getattr(c1,k)==getattr(c2,k)
    import wcwidth.linebreak as l1, wcwidth_blood.linebreak as l2, wcwidth.grapheme as g1, wcwidth_blood.grapheme as g2
    for c in range(0x110000):
        assert l1.linebreak_class.__wrapped__(c)==l2.linebreak_class.__wrapped__(c),c
        assert g1._grapheme_cluster_break.__wrapped__(c)==g2._grapheme_cluster_break(c),hex(c)
    print('tables equal')
if __name__=='__main__':
    if "tables" in sys.argv: tables()
    ws,wb=fixed(o.wrap),fixed(b.wrap)
    for i in range(N):
        t=text(rnd.choice([0,.15,.4]),rnd.choice([5,12,30])); w=rnd.choice((1,1,2)); term=rnd.choice([False,False,True,None]+terms)
        check('strip',o.strip_sequences,b.strip_sequences,t)
        check('strip_py',o.escape_sequences.strip_sequences,b.escape_sequences.strip_sequences,t)
        check('seqs',o.iter_sequences,b.iter_sequences,t)
        ls=[text(.4,6) for _ in range(rnd.randint(0,4))]
        check('propagate',o.propagate_sgr,b.propagate_sgr,ls)
        check('propagate_py',o.sgr_state.propagate_sgr,b.sgr_state.propagate_sgr,ls)
        check('breaks',lambda *a,**k:[(x.index,x.mandatory) for x in o.iter_line_breaks(*a,**k)],lambda *a,**k:[(x.index,x.mandatory) for x in b.iter_line_breaks(*a,**k)],t,hyphens=rnd.random()<.7)
        mode=rnd.choice(['parse','parse','ignore','strict','x'])
        for f in ('ljust','rjust','center'):
            check(f,getattr(o,f),getattr(b,f),t,rnd.randint(-2,40),rnd.choice([' ','字','.','ab','','\ud800','a\udfff']),control_codes=mode,ambiguous_width=w,term_program=term)
            check('py'+f,getattr(o.align,f),getattr(b.align,f),t,rnd.randint(-2,40),rnd.choice([' ','字','ab']),control_codes=mode,ambiguous_width=w,term_program=term)
        check('pywcs',o._wcswidth.wcswidth,b._wcswidth.wcswidth,t,rnd.choice([None,3,-1]),'auto',w)
        check('pywcst',o._wcswidth.wcstwidth,b._wcswidth.wcstwidth,t,rnd.choice([None,3,-1]),'auto',w,term)
        g1,g2=o.grapheme,b.grapheme; k=rnd.randint(1,9)
        check('pyg',g1.iter_graphemes,g2.iter_graphemes,t,rnd.randint(-1,4),rnd.choice([None,7,-1]))
        check('pyr',g1.iter_graphemes_reverse,g2.iter_graphemes_reverse,t,rnd.randint(-1,4),rnd.choice([None,7,-1]))
        check('pyb',g1.grapheme_boundary_before,g2.grapheme_boundary_before,t,k)
        if t: check('pyf',g1._find_cluster_start,g2._find_cluster_start,t,min(k,len(t)))
        check('pywidth',o._width.width,b._width.width,t,control_codes=mode,tabsize=rnd.choice([8,8,4,1,0,-3]),ambiguous_width=w,term_program=term)
        kw=dict(fillchar=rnd.choice([' ',' ','.','字','ab','']),tabsize=rnd.choice([8,8,3,0,-1]),ambiguous_width=w,propagate_sgr=rnd.random()<.7,control_codes=mode,overtyping=rnd.choice([None,None,True,False]),term_program=term)
        for x in t.replace('99999999999','30'), wtext():
            check('clip',o.clip,b.clip,x,rnd.randint(-1,8),rnd.choice([-1,-1,-2]+list(range(20))),**kw)
        kw=dict(width=rnd.choice([1,2,3,5,8,12,20,70,0]),control_codes=mode if rnd.random()<.3 else 'parse',tabsize=rnd.choice([8,4]),expand_tabs=rnd.random()<.6,replace_whitespace=rnd.random()<.6,ambiguous_width=w,term_program=term,
           line_break=rnd.choice(['unicode','unicode','ascii']),initial_indent=rnd.choice(['','','* ','字 ']),subsequent_indent=rnd.choice(['','','  ']),fix_sentence_endings=rnd.random()<.2,break_long_words=rnd.random()<.8,break_on_hyphens=rnd.random()<.7,drop_whitespace=rnd.random()<.7,max_lines=rnd.choice([None,None,None,1,2,3,0]),placeholder=rnd.choice([' [...]','…','']),propagate_sgr=rnd.random()<.7)
        for x in t.replace('99999999999','30'), wtext(): check('wrap',ws,wb,x,**kw)
        s=rnd.choice(F.esc)
        for x in t,s:
            r=[F.run(m.HyperlinkParams.parse,x) for m in (o,b)]
            assert (r[0] and tuple(r[0]))==(r[1] and tuple(r[1])),(x,r)
            k=rnd.randint(0,5); r=[F.run(m.Hyperlink.parse,x,k) for m in (o,b)]
            assert repr(r[0])==repr(r[1]),(x,k,r)
            assert o.Hyperlink.find_close(x,k)==b.Hyperlink.find_close(x,k),(x,k)
            assert o.sgr_state._parse_sgr_params(x)==b.sgr_state._parse_sgr_params(x) if '5:1;' not in x else 1,(x,)
        raw=''.join(rnd.choice(['s','w','n','d','v','h','q','=','=','=',':',':','1','2','7','99','-','+',' ','_','٣','x','ss']) for _ in range(rnd.randint(0,12)))
        for m in ('parse','strict'):
            r=[F.run(z.TextSizingParams.from_params,raw,m) for z in (o,b)]
            assert repr(r[0])==repr(r[1]),(raw,m,r)
    print('done',bad,known)
