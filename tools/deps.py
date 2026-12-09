import os,re,sys,collections
E=os.environ.get('ELSE_ABS', os.path.expanduser('~/scratch/owl-contrib/src/pd-else/Abstractions'))
M=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'merda', 'Modules')
abst={}
for r,_,fs in os.walk(E):
    for f in fs:
        if f.endswith('.pd') and not f.endswith('-help.pd'): abst.setdefault(f[:-3], os.path.join(r,f))
VAN=set(r'''inlet inlet~ outlet outlet~ t f s r + - * / sel route loadbang pack unpack trigger list bang b float symbol moses change clip int i pd del delay max min mtof ftom +~ *~ -~ /~ sig~ line~ osc~ phasor~ dbtorms rmstodb pow == != > < >= <= && || spigot swap metro send receive value v wrap abs sqrt exp log s~ r~ throw~ catch~ send~ receive~ tabread~ tabread4~ tabwrite~ tabread tabwrite tabosc4~ array table clip~ lop~ hip~ bp~ vcf~ noise~ delwrite~ delread~ delread4~ vd~ samplerate~ block~ switch~ snapshot~ env~ threshold~ expr expr~ fexpr~ cos~ wrap~ abs~ sqrt~ exp~ log~ pow~ max~ min~ mod div random makefilename print select text declare cnv bng tgl nbx hsl vsl hradio vradio vu file key keyup keyname line vline~ bang~ rfft~ rifft~ fft~ ifft~ rpole~ rzero~ czero~ cpole~ rzero_rev~ czero_rev~ biquad~ samphold~ readsn~ writesn~ pipe openpanel savepanel value until stripnote makenote notein ctlin poly clone !=~ ==~ >~ <~ atan2~ mtof~ ftom~ dbtorms~ rmstodb~ sin cos atan tan cputime realtime timer list\ trim'''.split())
GUI=re.compile(r'^(knob|button|canvas\..*|midi\.learn|popmenu|receiver|sender|dollsym|insert|format|message|note|loadbanger|lb|initmess|default|hot|changed|delete|dispatch|args|nmess|route2|swap2|store|var|pic|keyboard|scope~|meter~|gui|openfile|setdsp~|presets.*)$')
def objs(p):
    t=open(p,errors='replace').read()
    return [m.group(1) for m in re.finditer(r'#X obj -?[\d.]+ -?[\d.]+ ([^\s;,]+)',t)]
def expand(p,seen,cls):
    for o in objs(p):
        n=o.split('/',1)[1] if o.startswith('else/') else o
        n=n.rstrip(',')
        if n in VAN: continue
        if n in abst:
            if n not in seen: seen.add(n); expand(abst[n],seen,cls)
        else: cls.add(n)
for f in sorted(os.listdir(M)):
    if not f.endswith('.pd') or f.endswith('-help.pd') or f.startswith('about'): continue
    seen=set(); cls=set(); expand(os.path.join(M,f),seen,cls)
    gui=sorted(c for c in cls if GUI.match(c)); dsp=sorted(c for c in cls if not GUI.match(c))
    print('%s\tC:%s\tabs:%s\tgui/editor:%s'%(f[:-3],' '.join(dsp),' '.join(sorted(seen)),' '.join(gui)))
