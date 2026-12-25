# Light and surface for the background: the 2D stand-ins for the campsite's shading. Loaded by generate.py after its palette.
# Everything here is laid over the drawing without touching the seeded `random` stream, so the layout never moves.
# The sun sits on the horizon at x=800, straight behind the town, so on the ground every shadow runs outward from (800, HZ).
LR=random.Random(77)              # its own stream, for leaves and glints only
SHADE='#140b03'

# ---- filmic tone curve, baked into the colours (no filter) ----
def _lin(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def _enc(c): return 12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055
def _aces(x): return x*(2.51*x+.03)/(x*(2.43*x+.59)+.14)
FILM_MIX,FILM_EXP=.45,1.17        # exposure keeps the sky brown (#5d3e1a) where it is: darker sinks a little, lighter lifts and rolls off
def film(r,g,b):
    c=[_lin(v/255) for v in (r,g,b)]; Y=.2126*c[0]+.7152*c[1]+.0722*c[2]
    if Y<=0: return r,g,b
    k=1+FILM_MIX*(_aces(Y*FILM_EXP)/Y-1)     # scale all three channels by luminance, so the hue stays put
    return tuple(max(0,min(255,round(255*_enc(min(1,v*k))))) for v in c)
def film_svg(svg):
    def hx(m):
        h=m.group(1)
        if h.lower()=='5d3e1a': return m.group(0)      # the page's own sky colour
        return '#%02x%02x%02x'%film(*(int(h[i:i+2],16) for i in (0,2,4)))
    svg=re.sub(r'(?<=")#([0-9a-fA-F]{6})(?=["])',hx,svg)
    svg=re.sub(r'(?<=;)#([0-9a-fA-F]{6})(?=["; ])',hx,svg)
    return re.sub(r'rgba\((\d+),(\d+),(\d+),',lambda m:'rgba(%d,%d,%d,'%film(*map(int,m.groups())),svg)

# ---- shared definitions: each filter once, always on a small tile, never on the scene ----
def _grad(id_,stops,geo='x1="0" y1="0" x2="0" y2="1"',tag='linearGradient'):
    return f'<{tag} id="{id_}" {geo}>'+''.join(f'<stop offset="{o_}" stop-color="{c}" stop-opacity="{a}"/>' for o_,c,a in stops)+f'</{tag}>'
_TONE='<feComponentTransfer><feFuncR type="discrete" tableValues=".07 .95"/><feFuncG type="discrete" tableValues=".04 .8"/><feFuncB type="discrete" tableValues=".01 .56"/><feFuncA type="table" tableValues="1 .3 0 .3 1"/></feComponentTransfer>'
_RRRR='1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0'
def _pat(id_,filt,tf,op):
    return f'<pattern id="{id_}" width="200" height="200" patternUnits="userSpaceOnUse" patternTransform="{tf}"><rect width="200" height="200" filter="url(#{filt})" opacity="{op}"/></pattern>'
LEAF=((0,'#23170a',1),(.55,'#2a1b0b',1),(.82,'#4b3014',1),(1,'#8a5c28',1))
SUNC='#ffdf9c'; EMB='#eeae58'
def light_defs():
    box='x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"'
    d=[f'<filter id="grn" {box}><feTurbulence type="fractalNoise" baseFrequency=".05" numOctaves="4" seed="3" stitchTiles="stitch"/><feColorMatrix values="{_RRRR}"/>{_TONE}</filter>',
       # a noise bump map lit from the top of the picture, where the sun is: lit ridges, shaded hollows and a few glints
       f'<filter id="rlf" {box}><feTurbulence type="fractalNoise" baseFrequency=".09 .13" numOctaves="4" seed="8" stitchTiles="stitch" result="n"/>'
       f'<feDiffuseLighting in="n" surfaceScale="2.2" lighting-color="white" result="d"><feDistantLight azimuth="270" elevation="30"/></feDiffuseLighting>'
       f'<feSpecularLighting in="n" surfaceScale="2.2" specularConstant=".35" specularExponent="14" lighting-color="white" result="s"><feDistantLight azimuth="270" elevation="30"/></feSpecularLighting>'
       f'<feComposite in="d" in2="s" operator="arithmetic" k2="1" k3=".6"/><feColorMatrix values="{_RRRR}"/>{_TONE}</filter>',
       _pat('gF','grn','scale(1.6 .42)',.2),_pat('gW','grn','scale(.42)',.13),_pat('gR','rlf','scale(.2 .13)',.1),_pat('gT','rlf','scale(.3 .2)',.1),_pat('gK','rlf','scale(.7 .5)',.1),
       _grad('shv',((0,SHADE,.55),(.45,SHADE,.26),(1,SHADE,0))),
       _grad('shc',((0,SHADE,.42),(.55,SHADE,.27),(1,SHADE,0)),'',"radialGradient"),
       _grad('ao',((0,SHADE,.42),(.16,SHADE,.1),(.34,SHADE,0),(.72,SHADE,0),(1,SHADE,.4))),
       _grad('sdL',((0,'#5a4020',1),(.5,'#38260f',1),(1,'#231708',1)),'x1="0" y1="0" x2="1" y2=".15"'),
       _grad('sdR',((0,'#5a4020',1),(.5,'#38260f',1),(1,'#231708',1)),'x1="1" y1="0" x2="0" y2=".15"'),
       _grad('gl',((0,'#ffdc98',.6),(.22,'#f8c878',.26),(.55,EMB,.08),(1,EMB,0)),'',"radialGradient"),
       _grad('sunb',((0,'#ffe2a6',.34),(.24,'#ffdc98',.3),(.36,'#f6cd86',.17),(.58,'#eebc70',.07),(1,EMB,0)),'',"radialGradient"),
       _grad('sund',((0,'#f6dca6',1),(.6,'#ebca90',1),(1,'#dcb374',1)),'cx=".5" cy=".42" r=".6"',"radialGradient"),
       _grad('win',((0,'#ffe0a4',.5),(.6,'#f4cd8c',.37),(1,'#e9b872',.26)),'cx=".5" cy=".35" r=".75"',"radialGradient"),
       # shop glass: lit from inside, with the bright band of the evening sky slanting across it
       _grad('sg',((0,'#f0d4a4',.27),(.3,'#ffe2ac',.38),(.36,'#fff0cc',.52),(.46,'#fff0cc',.5),(.5,'#ffe2ac',.36),(1,'#eebc78',.4)),'x1="0" y1="0" x2="1" y2=".7"'),
       # leaves: dark in the middle, sun coming through the thin edge on the sun's side
       _grad('lfL',LEAF,'cx=".3" cy=".7" r=".78"',"radialGradient"),
       _grad('lfR',LEAF,'cx=".7" cy=".7" r=".78"',"radialGradient"),
       _grad('bu',((0,'#7d5526',1),(.2,'#4a3215',1),(.55,'#2e1f0d',1),(1,'#1f1408',1))),
       _grad('crk',((0,'#a97b3f',1),(.4,'#7c5a2d',1),(1,'#4a3317',1))),
       _grad('road',((0,SUNC,.3),(.3,SUNC,.1),(1,SUNC,0))),
       _grad('wet',((0,SUNC,.3),(.35,SUNC,.13),(1,SUNC,0)),'',"radialGradient")]
    return ''.join(d)

# ---- pieces ----
def halo(x,y,rx,ry=None,op=1): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry or rx:.1f}" fill="url(#gl)"'+(f' opacity="{op}"' if op!=1 else '')+'/>'
def _reach(X,s,h,L=.75):          # where the shadow of a point h above (X,s) lands, as a screen offset from its foot
    d=min(h*L/K,.34/s); s2=1/(1/s-d); return X*(s2-s),K*(s2-s),s2
def box_shadow(X0,X1,s,h):
    s2=_reach(0,s,h)[2]; e=1.6
    soft=poly([pt(X0-e,s),pt(X1+e,s),pt(X1+3*e,s2),pt(X0-3*e,s2)],'url(#shv)',' opacity=".45"')
    x0,y=pt(X0-1,s); x1,_=pt(X1+1,s)
    if s<.7 or X1-X0<60: soft=''
    return '<!--S-->'+soft+poly([pt(X0,s),pt(X1,s),pt(X1,1/(1/s2+.03/s)),pt(X0,1/(1/s2+.03/s))],'url(#shv)',' opacity=".75"')+f'<path d="M{x0:.1f} {y+.5*s:.1f} H{x1:.1f}" stroke="{SHADE}" stroke-opacity=".45" stroke-width="{1.7*s:.2f}"/><!--/S-->'
def pole_shadow(x,y,w,h,op=.8):   # x,y foot on screen; w screen width; h height in world units
    s=sz(y); dx,dy,_=_reach((x-VPX)/s,s,h)
    return f'<path d="M{x-w/2:.1f} {y:.1f}H{x+w/2:.1f}L{x+dx+w*.9:.1f} {y+dy:.1f}H{x+dx-w*.9:.1f}Z" fill="url(#shv)" fill-opacity="{op}"/>'
def tree_shadow(X,s,r):           # in the tree's own units, drawn before it
    dx,dy,_=_reach(X,s,r*2.3); dx/=s; dy/=s
    return (f'<path d="M-1 0H1L{dx*.6+1.4:.1f} {dy*.6:.1f}H{dx*.6-1.4:.1f}Z" fill="{SHADE}" fill-opacity=".3"/>'
            f'<ellipse cx="{dx*.6:.1f}" cy="{dy*.6:.1f}" rx="{r*1.15+abs(dx)*.3:.1f}" ry="{dy*.5:.1f}" fill="url(#shc)"/>')
def spot_shadow(x,y,rx,ry,op=1): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#shc)"'+(f' opacity="{op}"' if op!=1 else '')+'/>'
def bushes(circles):              # a dark mass, then the tops the sun catches: two shapes, however many bushes
    svg=''.join(circles); arc=lambda x,y,r,a: f'M{x-r*.86*math.cos(a):.1f} {y-r*.86*math.sin(a):.1f}A{r*.86:.1f} {r*.86:.1f} 0 0 1 {x+r*.86*math.cos(a+(.35 if x<VPX else -.35)):.1f} {y-r*.86*math.sin(a+(.35 if x<VPX else -.35)):.1f}'
    cs=[tuple(map(float,m)) for m in re.findall(r'cx="([-\d.]+)" cy="([-\d.]+)" r="([\d.]+)"',svg)]; w=sum(c[2] for c in cs)/max(1,len(cs))
    #r'cx="([-\d.]+)" cy="([-\d.]+)" r="([\d.]+)"',lambda m:(lambda x,y,r:f'cx="{x:.1f}" cy="{y-r*.16:.1f}" r="{r*.66:.1f}"')(*map(float,m.groups())),svg)
    return f'<g fill="#2a1b0b">{svg}</g><path d="{"".join(arc(*c,.35) for c in cs)}" stroke="#b98340" stroke-opacity=".22" stroke-width="{w*.5:.2f}" fill="none"/><path d="{"".join(arc(*c,.7) for c in cs)}" stroke="#e0ab62" stroke-opacity=".34" stroke-width="{w*.16:.2f}" fill="none"/>'
def leafy(x,r): return 'url(#lfL)' if x<VPX else 'url(#lfR)'
def rim_of(x):                    # rim filter whose lit edge also turns toward the sun
    m=re.search(r'M(-?[\d.]+) ',x) or re.search(r'translate\((-?[\d.]+)',x)
    return 'rimL' if m and float(m.group(1))<VPX else 'rimR'
def _rim(id_,dx):
    return (f'<filter id="{id_}" x="-4%" y="-6%" width="108%" height="112%" color-interpolation-filters="sRGB"><feOffset in="SourceAlpha" dx="{dx}" dy="1.1" result="o"/><feComposite in="SourceAlpha" in2="o" operator="out" result="e"/>'
            f'<feFlood flood-color="#ffe3ac" flood-opacity=".68"/><feComposite in2="e" operator="in" result="r"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="r"/></feMerge></filter>')

# ---- fewer, larger shapes ----
# The browser re-sorts every shape on every animated frame, so neighbouring shapes that look the same are written as one path,
# and a lone shape's `opacity` becomes `fill-opacity` (which needs no layer of its own). The picture does not change.
_ATTR=re.compile(r'([\w:-]+)="([^"]*)"')
def _n(v): return f'{v:.2f}'.rstrip('0').rstrip('.')
def _oval(cx,cy,rx,ry): return f'M{_n(cx-rx)} {_n(cy)}a{_n(rx)} {_n(ry)} 0 1 1 {_n(2*rx)} 0a{_n(rx)} {_n(ry)} 0 1 1 {_n(-2*rx)} 0z'
def _clockwise(d):                 # signed area of a path made of straight pieces; None when it is not that simple
    x=y=x0=y0=0; a=0
    for c,args in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        v=[float(q) for q in re.findall(r'-?(?:\d+\.?\d*|\.\d+)',args)]
        if c in 'Zz': a+=x*y0-x0*y; x,y=x0,y0; continue
        if c not in 'MLlhHvV': return None
        step=1 if c in 'hHvV' else 2
        for i in range(0,len(v),step):
            if c=='M' and i==0: x,y=v[0],v[1]; x0,y0=x,y; continue
            nx,ny={'M':lambda:(v[i],v[i+1]),'L':lambda:(v[i],v[i+1]),'l':lambda:(x+v[i],y+v[i+1]),'h':lambda:(x+v[i],y),'H':lambda:(v[i],y),'v':lambda:(x,y+v[i]),'V':lambda:(x,v[i])}[c]()
            a+=x*ny-nx*y; x,y=nx,ny
    return a>0
def _shape(tag,at):                # (path data, the rest of the attributes) for a shape that may be joined to its neighbours, else None
    at=dict(at); f=at.get('fill','')
    if any(k in at for k in ('class','style','transform','id','opacity','filter','rx')) and not (tag=='ellipse' and not any(k in at for k in ('class','style','transform','id','opacity','filter'))): return None
    if f.startswith('url(#') and not re.match(r'url\(#g[FWRTK]\)',f): return None
    if at.get('stroke','').startswith('url('): return None
    n=lambda k: float(at.pop(k,0))
    if tag=='circle': r=n('r'); d=_oval(n('cx'),n('cy'),r,r)
    elif tag=='ellipse': d=_oval(n('cx'),n('cy'),n('rx'),n('ry'))
    elif tag=='rect':
        x,y,w,h=n('x'),n('y'),n('width'),n('height'); d=f'M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}z'
    else:
        d=at.pop('d')
        if not d.startswith('M'): return None
        if f!='none' and _clockwise(d) is not True: return None
    if 'stroke-dasharray' in at: return None
    return d,tuple(sorted(at.items()))
def merge_shapes(svg):
    out=[]; run=None               # run = [tag text, data, attributes, count]
    def flush():
        nonlocal run
        if run: out.append(run[0] if run[3]==1 else '<path d="'+run[1]+'"'+''.join(f' {k}="{v}"' for k,v in run[2])+'/>')
        run=None
    for tok in re.findall(r'<[^>]*>|[^<]+',svg):
        m=re.match(r'<(circle|ellipse|rect|path) ([^>]*)/>$',tok)
        if m:
            at=_ATTR.findall(m.group(2)); D=dict(at)
            if 'opacity' in D and 'stroke' not in D and 'fill' in D and 'fill-opacity' not in D and not any(k in D for k in ('class','style')):
                tok=re.sub(r'(?<= )opacity="','fill-opacity="',tok); at=_ATTR.findall(tok)
            sh=_shape(m.group(1),at)
            if sh:
                if run and run[2]==sh[1]: run[1]+=sh[0]; run[3]+=1; continue
                flush(); run=[tok,sh[0],sh[1],1]; continue
        flush(); out.append(tok)
    flush(); return ''.join(out)

# Still groups that only move and scale their drawing are written out in place: every transformed group costs the browser a
# little on each frame. Anything animated, filtered, turned or mirrored keeps its group.
_NUM=re.compile(r'-?(?:\d+\.?\d*|\.\d+)'); _SHAPES=('path','rect','circle','ellipse')
_LEN={'M':'xy','L':'xy','T':'xy','m':'dd','l':'dd','t':'dd','H':'x','V':'y','h':'d','v':'d','C':'xyxyxy','c':'dddddd','S':'xyxy','s':'dddd','Q':'xyxy','q':'dddd','A':'ddnnnxy','a':'ddnnndd'}
def _path_to(d,tx,ty,s):
    out=[]
    for c,args in re.findall(r'([A-Za-z])([^A-Za-z]*)',d):
        if c in 'Zz': out.append('z'); continue
        k=_LEN[c]; v=_NUM.findall(args); assert len(v)%len(k)==0,(c,args)
        out.append(c+' '.join(v[i] if (q:=k[i%len(k)])=='n' else _n(float(v[i])*s+(tx if q=='x' else ty if q=='y' else 0)) for i in range(len(v))))
    return ''.join(out)
def _tf(t):                        # (x, y, scale) for a plain move-and-scale, else None
    x=y=0; s=1
    if re.sub(r'(translate|scale)\([^)]*\)|\s','',t): return None
    for name,args in re.findall(r'(\w+)\(([^)]*)\)',t):
        v=[float(q) for q in _NUM.findall(args)]
        if name=='translate': x+=v[0]*s; y+=(v[1] if len(v)>1 else 0)*s
        else:
            if v[0]<=0 or (len(v)>1 and v[1]!=v[0]): return None
            s*=v[0]
    return x,y,s
def _parse(svg):
    root=['',[],[]]; st=[root]
    for tok in re.findall(r'<[^>]*>|[^<]+',svg):
        if tok[0]!='<': st[-1][2].append(tok)
        elif tok[1]=='/': st.pop()
        else:
            tag=re.match(r'<([\w:]+)',tok).group(1); nd=[tag,_ATTR.findall(tok),[]]; st[-1][2].append(nd)
            if not tok.endswith('/>'): st.append(nd)
    return root
def _open(tag,at,end='>'): return f'<{tag}'+''.join(f' {k}="{v}"' for k,v in at)+end
def _raw(nd):
    if isinstance(nd,str): return nd
    return _open(nd[0],nd[1])+''.join(map(_raw,nd[2]))+f'</{nd[0]}>' if nd[2] else _open(nd[0],nd[1],'/>')
def _on_screen(d,m):               # keep only the pieces of a path that can be seen
    keep=[]
    for sub in re.findall(r'M[^M]*',d):
        x=y=0; xs=[];ys=[]
        for c,args in re.findall(r'([A-Za-z])([^A-Za-z]*)',sub):
            if c in 'Zz': continue
            k=_LEN[c]; v=[float(q) for q in _NUM.findall(args)]
            for i in range(0,len(v),len(k)):
                g=v[i:i+len(k)]; x0,y0=x,y
                if c in 'Hh': x=g[0]+(x0 if c=='h' else 0)
                elif c in 'Vv': y=g[0]+(y0 if c=='v' else 0)
                elif c in 'Aa': x,y=(g[5],g[6]) if c=='A' else (x0+g[5],y0+g[6]); q=2*max(g[0],g[1]); xs+=[x-q,x+q]; ys+=[y-q,y+q]
                else:
                    P_=[(g[j]+(x0 if c.islower() else 0),g[j+1]+(y0 if c.islower() else 0)) for j in range(0,len(g),2)]; xs+=[p[0] for p in P_]; ys+=[p[1] for p in P_]; x,y=P_[-1]
                xs.append(x); ys.append(y)
        if max(xs)>=-m and min(xs)<=1600+m and max(ys)>=-m and min(ys)<=1000+m: keep.append(sub)
    return ''.join(keep)
FLAT=(0,0,1)
def _bake(nd,T,line,page=False):              # line: (is there an inherited stroke, its width)
    if isinstance(nd,str): return nd
    tag,at,kids=nd; D=dict(at); tx,ty,s=T; here=(D.get('stroke','' if not line[0] else 'x') not in ('','none'),float(D.get('stroke-width',line[1])))
    wrap=lambda x: x if T==(0,0,1) else f'<g transform="translate({_n(tx)} {_n(ty)})'+('' if s==1 else f' scale({s:.4g})')+f'">{x}</g>'
    if tag=='g':
        t=_tf(D.get('transform','')); moving=any(not isinstance(k,str) and k[0].startswith('animate') for k in kids)
        if t is None or moving or any(k in D for k in ('class','style','filter','id')):     # keeps its own frame; its inside starts afresh
            return wrap(_open('g',at)+''.join(_bake(k,(0,0,1),here) for k in kids)+'</g>')
        T2=(tx+t[0]*s,ty+t[1]*s,s*t[2]); rest=[(k,v) for k,v in at if k not in ('transform','stroke-width')]
        inner=''.join(_bake(k,T2,here,page) for k in kids)
        if page and not inner: return ''
        return _open('g',rest)+inner+'</g>' if rest else inner
    if tag not in _SHAPES or kids or any(k in D for k in ('transform','class','style','id','filter')): return wrap(_raw(nd))
    f=lambda k: float(D.get(k,0)); 
    m=4+(here[1]*s if here[0] else 0)
    if tag=='path':
        D['d']=_path_to(D['d'],tx,ty,s)
        if page and 'url(' not in D.get('fill',''): D['d']=_on_screen(D['d'],m)
        if not D['d']: return ''
    elif tag=='rect':
        D.update(x=_n(f('x')*s+tx),y=_n(f('y')*s+ty),width=_n(f('width')*s),height=_n(f('height')*s))
        for k in ('rx','ry'):
            if k in D: D[k]=_n(f(k)*s)
        if page and (f('x')>1600+m or f('x')+f('width')<-m or f('y')>1000+m): return ''
    else:
        D.update(cx=_n(f('cx')*s+tx),cy=_n(f('cy')*s+ty))
        for k in ('r','rx','ry'):
            if k in D: D[k]=_n(f(k)*s)
        q=max(f('r'),f('rx'))+m
        if page and (f('cx')>1600+q or f('cx')<-q or f('cy')>1000+q): return ''
    if here[0]: D['stroke-width']=_n(here[1]*s) if here[1]*s>=.1 else f'{here[1]*s:.3f}'.lstrip('0')
    if 'stroke-dasharray' in D: D['stroke-dasharray']=' '.join(_n(float(q)*s) for q in _NUM.findall(D['stroke-dasharray']))
    return _open(tag,D.items(),'/>')
def flatten(svg):
    i=svg.index('</defs>')+7; j=svg.rindex('</svg>')
    return svg[:i]+''.join(_bake(k,(0,0,1),(False,1),True) for k in _parse(svg[i:j])[2])+svg[j:]
