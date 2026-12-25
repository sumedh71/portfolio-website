# Generates assets/farm.svg, the town/farm background (Hwy 6 / Dundas St, Waterdown). Run: python3 tools/background/generate.py
import os
HERE=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE,'farm_helpers.py')).read())
import random, math, re
random.seed(21)
o=[]; A=o.append
DARK='#33220e'; BRICK='#3b2712'; SIGN='#1a1108'; ROOF='#24180b'; SIDE='#2a1c0c'; WALL='#3f2a13'; PALE='#4c3418'
SANS="'Helvetica Neue',Arial,sans-serif"; SERIF="Besley,Georgia,serif"; HEAVY="'Arial Black','Helvetica Neue',Arial,sans-serif"
HZ=505; VPX=800; K=210
def yz(s): return HZ+K*s
def sz(y): return (y-HZ)/K
def pt(X,s,h=0): return (VPX+X*s, yz(s)-h*s)
def back(s,D): return 1/(1/s+D/K)
def poly(pts,fill,extra=''): return f'<path d="M{P(pts)}Z" fill="{fill}"{extra}/>'
exec(open(os.path.join(HERE,'farm_light.py')).read())
def text_w(txt,size,fam=SANS,ls=0):  # generous estimate of rendered width (bold faces)
    t=re.sub(r'&[a-z#0-9]+;','M',txt)
    k=.7 if fam==HEAVY else (.64 if fam==SERIF else .6)
    return sum((.36 if ch in " .,'il1|!" else (1.45 if ch in 'MW@' else (1.2 if ch.isupper() or ch.isdigit() else (1.3 if ch in 'mw' else 1))))*k*size for ch in t)+ls*len(t)
def T(x,y,txt,size,fam=SANS,w=700,a=.75,anchor='middle',ls=0,style='',fill=None,fit=None):
    adj=''
    if fit and text_w(txt,size,fam,ls)>fit: adj=f' textLength="{fit:.1f}" lengthAdjust="spacingAndGlyphs"'
    glow=halo(x,y-size*.35,(fit or text_w(txt,size,fam,ls))*.72,size*1.5,.42) if a>=.9 and size>=6.5 and anchor=='middle' and not fill else ''
    return glow+f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{fill or LT(a)}" text-anchor="{anchor}" letter-spacing="{ls}"{adj}{style}>{txt}</text>'
def lit(): return random.random()<.55
def rim(x):
    sh=''.join(re.findall(r'<!--S-->(.*?)<!--/S-->',x)); x=re.sub(r'<!--S-->.*?<!--/S-->','',x)
    return sh+f'<g filter="url(#{rim_of(x)})">{x}</g>'
def W_(x,y,w,h,on=None,mull=1,frame=True):
    on=lit() if on is None else on
    s=f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{LT(.33) if on else INK}"/>'
    if mull==1: s+=f'<path d="M{x+w/2:.1f} {y:.1f} v{h:.1f} M{x:.1f} {y+h/2:.1f} h{w:.1f}" stroke="{SIL}" stroke-width=".5"/>'
    elif mull==2: s+=f'<path d="M{x:.1f} {y+h/2:.1f} h{w:.1f}" stroke="{SIL}" stroke-width=".5"/>'
    if frame: s+=f'<path d="M{x-.8:.1f} {y+h+.4:.1f} h{w+1.6:.1f}" stroke="{LT(.3)}" stroke-width=".8"/>'
    return s
def bricks(x,y,w,h,step=3):
    return '<path d="'+' '.join(f'M{x:.1f} {yy:.1f} h{w:.1f}' for yy in [y+step*i for i in range(1,int(h/step))])+f'" stroke="{LT(.04)}" stroke-width=".45"/>'
def siding(x,y,w,h,step=2.2):
    return '<path d="'+' '.join(f'M{x:.1f} {yy:.1f} h{w:.1f}' for yy in [y+step*i for i in range(1,int(h/step))])+f'" stroke="{LT(.055)}" stroke-width=".4"/>'

# ======================= BUILDING SYSTEM =======================
# a building = front elevation drawn in local units (x 0..w, y 0..-h), plus a receding side face and roof in perspective
def building(X0,s,w,h,D,front,roof='flat',rh=0,sidefill=SIDE,roofill=ROOF,side_extra=None,roof_extra=''):
    X1=X0+w; sb=back(s,D); out=[box_shadow(X0,X1,s,h+rh*.6)]; near=s>.5
    vis = 'L' if X0>0 else ('R' if X1<0 else None)
    if roof=='flat':
        out.append(poly([pt(X0,s,h),pt(X1,s,h),pt(X1,sb,h),pt(X0,sb,h)],roofill))
        out.append(f'<path d="M{P([pt(X0,s,h),pt(X1,s,h)])}" stroke="{LT(.25)}" stroke-width="{.8*s:.2f}"/>')
        if near: out.append(poly([pt(X0,s,h),pt(X1,s,h),pt(X1,sb,h),pt(X0,sb,h)],'url(#gT)'))
        out.append(roof_extra)
    elif roof=='side':  # ridge runs left-right, halfway back
        sm=back(s,D/2)
        out.append(poly([pt(X0,s,h),pt(X1,s,h),pt(X1,sm,h+rh),pt(X0,sm,h+rh)],roofill))
        out.append(f'<path d="M{P([pt(X0,sm,h+rh),pt(X1,sm,h+rh)])}" stroke="{LT(.22)}" stroke-width="{.7*s:.2f}"/><path d="M{P([pt(X0,s,h),pt(X1,s,h)])}" stroke="{LT(.3)}" stroke-width="{.8*s:.2f}"/>')
        if near: out.append(poly([pt(X0,s,h),pt(X1,s,h),pt(X1,sm,h+rh),pt(X0,sm,h+rh)],'url(#gT)'))
        out.append(roof_extra)
    elif roof=='front': # ridge runs into depth
        xm=X0+w/2
        out.append(poly([pt(X0,s,h),pt(xm,s,h+rh),pt(xm,sb,h+rh),pt(X0,sb,h)],roofill))
        out.append(poly([pt(X1,s,h),pt(xm,s,h+rh),pt(xm,sb,h+rh),pt(X1,sb,h)],'#2b1d0d'))
        out.append(f'<path d="M{P([pt(xm,s,h+rh),pt(xm,sb,h+rh)])}" stroke="{LT(.2)}" stroke-width="{.6*s:.2f}"/>')
        if near: out.append(poly([pt(X0,s,h),pt(xm,s,h+rh),pt(X1,s,h),pt(X1,sb,h),pt(xm,sb,h+rh),pt(X0,sb,h)],'url(#gT)'))
        out.append(roof_extra)
    if vis:
        if sidefill==SIDE: sidefill=f'url(#sd{vis})'
        Xs = X0 if vis=='L' else X1
        if roof=='side':
            sm=back(s,D/2)
            out.append(poly([pt(Xs,s,0),pt(Xs,s,h),pt(Xs,sm,h+rh),pt(Xs,sb,h),pt(Xs,sb,0)],sidefill))
        else:
            out.append(poly([pt(Xs,s,0),pt(Xs,s,h),pt(Xs,sb,h),pt(Xs,sb,0)],sidefill))
        # side windows in perspective
        if side_extra!='none' and h>14:
            rows=max(1,int(h/16)); n=max(1,int(D/14))
            for r in range(rows):
                h0=6+r*15;
                if h0+8>h: break
                for k in range(n):
                    d0=(k+.35)/n*D; d1=d0+5
                    sa=back(s,d0); sb2=back(s,d1)
                    out.append(poly([pt(Xs,sa,h0),pt(Xs,sb2,h0),pt(Xs,sb2,h0+8),pt(Xs,sa,h0+8)],LT(.22) if lit() else INK))
    skin=(f'<rect y="{-h}" width="{w}" height="{h}" fill="url(#gW)"/>' if near and w>=60 else '')+f'<rect y="{-h}" width="{w}" height="{h}" fill="url(#ao)"/>'
    glow=halo(w/2,-h*.4,w*.62,h*.75,.3) if '0.33)' in front else ''
    if '0.34)' in front or '0.35)' in front: glow+=halo(w/2,1.5,w*.5,6,.4)      # shop light spilling on the pavement
    out.append(f'<g transform="translate({VPX+X0*s:.2f} {yz(s):.2f}) scale({s:.4f})">{front}{skin}{glow}</g>')
    return ''.join(out)

# ---------------- front elevations ----------------
def f_house2(w,h,rh):  # two-storey side-gable, porch, shutters
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{random.choice((WALL,PALE,BRICK))}"/>']
    g.append(siding(0,-h,w,h) if random.random()<.5 else bricks(0,-h,w,h))
    g.append(f'<path d="M0 {-h} h{w}" stroke="{INK}" stroke-width="1.4"/>')
    for wx in (w*.14,w*.62):
        for wy in (-h+5,-h/2+3):
            g.append(W_(wx,wy,w*.2,h*.26)+f'<rect x="{wx-2.2:.1f}" y="{wy:.1f}" width="1.8" height="{h*.26:.1f}" fill="{INK}"/><rect x="{wx+w*.2+.4:.1f}" y="{wy:.1f}" width="1.8" height="{h*.26:.1f}" fill="{INK}"/>')
    dx=w*.42
    g.append(f'<rect x="{dx:.1f}" y="{-13}" width="{w*.14:.1f}" height="13" fill="{INK}" stroke="{LT(.3)}" stroke-width=".5"/><circle cx="{dx+w*.12:.1f}" cy="-6.5" r=".5" fill="{LT(.7)}"/>')
    g.append(f'<path d="M{dx-6:.1f} -15 H{dx+w*.14+6:.1f} L{dx+w*.14+4:.1f} -17.5 H{dx-4:.1f}Z" fill="{INK}"/><path d="M{dx-5:.1f} -15 V0 M{dx+w*.14+5:.1f} -15 V0" stroke="{LT(.35)}" stroke-width=".8"/>')
    g.append(f'<path d="M{dx-7:.1f} 0 h{w*.14+14:.1f} v-1.5 h-{w*.14+14:.1f}z" fill="{LT(.2)}"/>')
    if random.random()<.6: g.append(f'<circle cx="{dx-3:.1f}" cy="-12" r=".8" fill="{LT(.85)}"/>')
    return ''.join(g)
def f_ontario(w,h):  # Ontario Gothic cottage: centre gable with pointed window, verandah
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{random.choice((BRICK,PALE))}"/>'+bricks(0,-h,w,h)]
    g.append(f'<path d="M{w/2-9} {-h} L{w/2} {-h-14} L{w/2+9} {-h}Z" fill="{ROOF}"/><path d="M{w/2-9} {-h} L{w/2} {-h-14} L{w/2+9} {-h}" fill="none" stroke="{LT(.4)}" stroke-width=".8"/>')
    g.append(f'<path d="M{w/2-2.4} {-h+1} v-5 l2.4 -3.6 l2.4 3.6 v5z" fill="{LT(.33) if lit() else INK}"/>')
    g.append(f'<path d="M{w/2-8} {-h-1} q2 2 4 0 q2 2 4 0 q2 2 4 0 q2 2 4 0" fill="none" stroke="{LT(.35)}" stroke-width=".5"/>')
    g.append(W_(w*.12,-h*.72,w*.16,h*.42)+W_(w*.72,-h*.72,w*.16,h*.42))
    g.append(f'<rect x="{w/2-3.4}" y="{-h*.6:.1f}" width="6.8" height="{h*.6:.1f}" fill="{INK}"/><path d="M{w/2-4.4} {-h*.6:.1f} h8.8 v-2 h-8.8z" fill="{LT(.3)}"/>')
    g.append(f'<path d="M-2 {-h*.48:.1f} H{w+2} L{w} {-h*.58:.1f} H0Z" fill="{ROOF}"/>'+''.join(f'<path d="M{x:.1f} {-h*.48:.1f} V0" stroke="{LT(.35)}" stroke-width=".7"/>' for x in (1,w*.33,w*.67,w-1)))
    g.append(f'<path d="M0 -5 H{w}" stroke="{LT(.25)}" stroke-width=".5"/><path d="'+' '.join(f'M{x:.1f} -5 V0' for x in [2+i*2.4 for i in range(int((w-4)/2.4))])+f'" stroke="{LT(.15)}" stroke-width=".4"/>')
    return ''.join(g)
def f_bungalow(w,h):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{random.choice((WALL,PALE))}"/>'+siding(0,-h,w,h,1.8)]
    gw=w*.38
    g.append(f'<rect x="{w-gw-2:.1f}" y="{-h+4}" width="{gw:.1f}" height="{h-4}" fill="{INK}"/><path d="'+' '.join(f'M{w-gw-2:.1f} {yy:.1f} h{gw:.1f}' for yy in [-h+4+i*2.8 for i in range(1,int((h-4)/2.8))])+f'" stroke="{LT(.18)}" stroke-width=".45"/>')
    g.append(W_(w*.06,-h+4,w*.3,h*.45,None,2)+f'<rect x="{w*.4:.1f}" y="{-h+4}" width="4.6" height="{h-4}" fill="{INK}" stroke="{LT(.3)}" stroke-width=".4"/>')
    g.append(f'<path d="M{w-gw*.5-2:.1f} {-h+1} l-1.5 -1 h3z" fill="{LT(.8)}"/>')
    return ''.join(g)
def f_victorian(w,h,rh):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{random.choice((WALL,PALE,BRICK))}"/>'+siding(0,-h,w,h,1.6)]
    g.append(f'<path d="M-1 {-h} L{w/2} {-h-rh} L{w+1} {-h}Z" fill="{random.choice((WALL,PALE))}"/>'+f'<path d="M-1 {-h} L{w/2} {-h-rh} L{w+1} {-h}" fill="none" stroke="{LT(.4)}" stroke-width=".9"/>')
    g.append(f'<path d="M{w/2-6} {-h-3} q3 3 6 0 q3 3 6 0" fill="none" stroke="{LT(.4)}" stroke-width=".55"/><circle cx="{w/2}" cy="{-h-rh*.45:.1f}" r="2.6" fill="{LT(.3) if lit() else INK}"/>')
    g.append(f'<path d="M2 {-h*.52:.1f} h{w*.46:.1f} v{h*.52-4:.1f} h-{w*.46:.1f}z" fill="{INK}"/>'+W_(4,-h*.48,w*.12,h*.32,None,0,False)+W_(4+w*.16,-h*.48,w*.12,h*.32,None,0,False))
    g.append(W_(w*.15,-h+5,w*.18,h*.28)+W_(w*.6,-h+5,w*.18,h*.28))
    g.append(f'<rect x="{w*.64:.1f}" y="{-14}" width="{w*.18:.1f}" height="14" fill="{INK}" stroke="{LT(.35)}" stroke-width=".5"/><path d="M{w*.55:.1f} -16 H{w+1} V-17.6 H{w*.55:.1f}Z" fill="{ROOF}"/><path d="M{w*.56:.1f} -16 V0 M{w:.1f} -16 V0" stroke="{LT(.4)}" stroke-width=".7"/>')
    return ''.join(g)
def f_town(w,h,n):  # townhouse row
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{BRICK}"/>'+bricks(0,-h,w,h)]
    u=w/n
    for i in range(n):
        x=i*u
        g.append(f'<path d="M{x:.1f} {-h} V0" stroke="{INK}" stroke-width=".8"/>')
        g.append(W_(x+u*.15,-h+4,u*.3,h*.25)+W_(x+u*.55,-h+4,u*.3,h*.25)+W_(x+u*.15,-h*.45,u*.3,h*.25))
        g.append(f'<rect x="{x+u*.58:.1f}" y="-12" width="{u*.26:.1f}" height="12" fill="{INK}" stroke="{LT(.3)}" stroke-width=".4"/><path d="M{x+u*.52:.1f} -13 h{u*.38:.1f}" stroke="{LT(.35)}" stroke-width="1"/>')
        if random.random()<.5: g.append(f'<rect x="{x+u*.2:.1f}" y="-4" width="3" height="4" fill="{SIL}" stroke="{LT(.2)}" stroke-width=".3"/>')
    return ''.join(g)
def f_apartment(w,h):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{PALE}"/>'+bricks(0,-h,w,h)]
    fl=int(h/11)
    for r in range(fl):
        y=-h+3+r*11
        for k in range(int(w/12)):
            x=3+k*12
            g.append(W_(x,y,6,6,None,1,False))
            if r>0 and k%2==0: g.append(f'<path d="M{x-1} {y+7.4} h9 v-2.6" stroke="{LT(.35)}" stroke-width=".5" fill="none"/>')
    g.append(f'<rect x="{w/2-5}" y="-9" width="10" height="9" fill="{LT(.3)}"/><path d="M{w/2-7} -10 h14" stroke="{LT(.4)}" stroke-width="1.4"/>')
    return ''.join(g)
def f_church(w,h,rh):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{DARK}"/>'+bricks(0,-h,w,h,3.6)]
    g.append(f'<path d="M-1 {-h} L{w/2} {-h-rh} L{w+1} {-h}Z" fill="{DARK}"/><path d="M-1 {-h} L{w/2} {-h-rh} L{w+1} {-h}" fill="none" stroke="{LT(.3)}" stroke-width=".8"/>')
    g.append(f'<circle cx="{w/2}" cy="{-h-rh*.35:.1f}" r="4.4" fill="{LT(.3)}"/><path d="M{w/2-4.4} {-h-rh*.35:.1f} h8.8 M{w/2} {-h-rh*.35-4.4:.1f} v8.8" stroke="{SIL}" stroke-width=".5"/>')
    for x in (w*.15,w*.75): g.append(f'<path d="M{x:.1f} -8 v-14 l2.5 -4 l2.5 4 v14z" fill="{LT(.28)}"/>')
    g.append(f'<path d="M{w/2-5} 0 v-14 l5 -6 l5 6 v14z" fill="{INK}" stroke="{LT(.35)}" stroke-width=".5"/>')
    return ''.join(g)
def f_shop(w,h,name,size,fam=SERIF,awn=True,floors=2,datestone=None,col=None):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{col or random.choice((BRICK,DARK,WALL))}"/>'+bricks(0,-h,w,h,2.6)]
    g.append(f'<rect x="-1.4" y="{-h-4}" width="{w+2.8}" height="4.2" fill="{INK}"/><path d="M-1.4 {-h+.2} h{w+2.8}" stroke="{LT(.3)}" stroke-width=".6"/>')
    g.append(''.join(f'<rect x="{x:.1f}" y="{-h+.2}" width="1.4" height="2.4" fill="{INK}"/>' for x in [1+i*(w-3)/6 for i in range(7)]))
    if datestone: g.append(f'<path d="M{w/2-8} {-h-4} L{w/2} {-h-9} L{w/2+8} {-h-4}Z" fill="{INK}"/>'+T(w/2,-h-4.8,datestone,2.6,SERIF,700,.5))
    n=max(2,int(w/11))
    for fl in range(floors-1):
        for i in range(n):
            x=(w/n)*i+(w/n-5)/2; y=-h+5+fl*13
            g.append(f'<path d="M{x:.1f} {y+9:.1f} v-7 a2.5 2.5 0 0 1 5 0 v7z" fill="{LT(.32) if lit() else INK}"/><path d="M{x-.8:.1f} {y+9.6:.1f} h6.6" stroke="{LT(.3)}" stroke-width=".7"/><path d="M{x-.6:.1f} {y+1:.1f} a3.1 3.1 0 0 1 6.2 0" fill="none" stroke="{LT(.25)}" stroke-width=".5"/>')
    g.append(f'<rect x="1.5" y="-23" width="{w-3}" height="7" fill="{SIGN}"/><path d="M1.5 -23 h{w-3}" stroke="{LT(.3)}" stroke-width=".4"/>'+T(w/2,-17.6,name,size,fam,700,.85,ls=.2,fit=w-8))
    if awn:
        g.append(f'<path d="M1 -16 H{w-1} L{w+1.5} -11 H-1.5Z" fill="{INK}"/><path d="'+' '.join(f'M{x:.1f} -16 l{(x-w/2)/w*2.5:.2f} 5' for x in [1.5+i*2.6 for i in range(int((w-2)/2.6))])+f'" stroke="{LT(.13)}" stroke-width="1"/>')
    g.append(f'<rect x="2.5" y="-10" width="{w*.4:.1f}" height="8.5" fill="{LT(.34)}"/><rect x="{w*.6-2.5:.1f}" y="-10" width="{w*.4:.1f}" height="8.5" fill="{LT(.34)}"/><rect x="{w/2-2.6:.1f}" y="-11" width="5.2" height="11" fill="{INK}"/>')
    g.append(f'<path d="M2.5 -1.5 h{w-5}" stroke="{INK}" stroke-width="1.2"/>')
    return ''.join(g)
def f_carnegie(w,h):  # classical library-turned-gallery
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{PALE}"/>'+bricks(0,-h,w,h,3.4)]
    g.append(f'<path d="M{w*.22:.1f} {-h} L{w/2} {-h-10} L{w*.78:.1f} {-h}Z" fill="{PALE}" stroke="{LT(.4)}" stroke-width=".7"/>')
    g.append(f'<rect x="{w*.22:.1f}" y="{-h}" width="{w*.56:.1f}" height="3" fill="{INK}"/>'+T(w/2,-h+2.4,'WATERDOWN LIBRARY',2.5,SERIF,700,.75,ls=.4,fit=w*.52))
    for i in range(4):
        x=w*.26+i*w*.16
        g.append(f'<rect x="{x:.1f}" y="{-h+3}" width="2.4" height="{h-7}" fill="{LT(.4)}"/><path d="M{x+.6:.1f} {-h+3} v{h-7} M{x+1.8:.1f} {-h+3} v{h-7}" stroke="{PALE}" stroke-width=".3"/>')
    g.append(f'<path d="M{w/2-3} -4 v-12 a3 3 0 0 1 6 0 v12z" fill="{INK}"/>'+W_(w*.06,-h*.7,w*.12,h*.44,None,1)+W_(w*.82,-h*.7,w*.12,h*.44,None,1))
    g.append(f'<path d="M{w*.2:.1f} -4 h{w*.6:.1f} M{w*.18:.1f} -2 h{w*.64:.1f} M{w*.16:.1f} 0 h{w*.68:.1f}" stroke="{LT(.3)}" stroke-width=".8"/>')
    return ''.join(g)
def f_museum(w,h):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{BRICK}"/>'+bricks(0,-h,w,h,2.6)]
    g.append(f'<path d="M-1 {-h} L{w/2} {-h-9} L{w+1} {-h}Z" fill="{INK}"/><path d="M-1 {-h} L{w/2} {-h-9} L{w+1} {-h}" fill="none" stroke="{LT(.35)}" stroke-width=".6"/>')
    for x in (w*.1,w*.32,w*.58,w*.8): g.append(W_(x,-h+4,w*.1,10)+W_(x,-15,w*.1,10))
    g.append(f'<rect x="{w*.3:.1f}" y="-7" width="{w*.4:.1f}" height="5" fill="{SIGN}"/>'+T(w/2,-3.6,'FLAMBOROUGH ARCHIVES',1.9,SERIF,700,.75,fit=w*.36))
    return ''.join(g)
def f_townhall(w,h):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{DARK}"/>'+bricks(0,-h,w,h,3.2)]
    for i in range(6):
        x=4+i*(w-8)/6+1
        g.append(f'<path d="M{x:.1f} {-h*.55:.1f} v-{h*.28:.1f} a2.6 2.6 0 0 1 5.2 0 v{h*.28:.1f}z" fill="{LT(.3)}"/>')
        if i not in (2,3): g.append(f'<path d="M{x:.1f} -4 v-{h*.28:.1f} a2.6 2.6 0 0 1 5.2 0 v{h*.28:.1f}z" fill="{LT(.3) if lit() else INK}"/>')
    g.append(f'<path d="M0 {-h*.5:.1f} h{w}" stroke="{LT(.25)}" stroke-width=".8"/><path d="M{w/2-5} 0 v-12 a5 5 0 0 1 10 0 v12z" fill="{INK}" stroke="{LT(.35)}" stroke-width=".5"/>')
    cx=w/2
    g.append(f'<rect x="{cx-7}" y="{-h-26}" width="14" height="26" fill="{DARK}"/><circle cx="{cx}" cy="{-h-19}" r="4" fill="{LT(.55)}"/><path d="M{cx} {-h-19} v-3 M{cx} {-h-19} l2 .8" stroke="{INK}" stroke-width=".6"/>')
    g.append(f'<path d="M{cx-8} {-h-26} h16 M{cx-8} {-h-12} h16" stroke="{LT(.3)}" stroke-width=".7"/><path d="M{cx-8} {-h-26} C{cx-8} {-h-37} {cx+8} {-h-37} {cx+8} {-h-26}Z" fill="{ROOF}"/><path d="M{cx} {-h-36} v-8 M{cx-3} {-h-41} h6" stroke="{LT(.5)}" stroke-width=".7"/>')
    g.append(T(cx,-h+4.6,'MEMORIAL HALL',2.6,SERIF,700,.7,ls=.4,fit=w*.5))
    return ''.join(g)
def hvac(X0,s,h,xs,D=16):
    out=''
    for X in xs:
        x,y=pt(X0+X,back(s,D),h); out+=f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})"><rect x="-6" y="-6" width="12" height="6" fill="{SIL}" stroke="{LT(.22)}" stroke-width=".4"/><path d="M-4 -6 v6 M-1 -6 v6 M2 -6 v6" stroke="{LT(.12)}" stroke-width=".4"/><ellipse cx="0" cy="-6.4" rx="3.6" ry="1" fill="{INK}"/></g>'
    return out
def f_freshco(w,h):  # stepped rectangular facade: tall central block, two lower steps each side
    g=[f_box(w,h,'',1,HEAVY,None,0).replace(f'<rect x="-1" y="{-h-4}" width="{w+2}" height="5" fill="{INK}"/>','')]
    for k,(x0,x1,dh) in enumerate(((w*.06,w*.94,4),(w*.18,w*.82,9),(w*.3,w*.7,15))):
        g.append(f'<rect x="{x0:.1f}" y="{-h-dh}" width="{x1-x0:.1f}" height="{dh+1}" fill="{SIL if k%2 else PALE}"/><path d="M{x0:.1f} {-h-dh} h{x1-x0:.1f}" stroke="{LT(.35)}" stroke-width=".8"/>')
    g.append(f'<rect x="{w*.33:.1f}" y="{-h-12}" width="{w*.34:.1f}" height="18" fill="{SIGN}"/>'+T(w/2,-h+1,'FRESHCO',17,HEAVY,900,.92))
    g.append(T(w*.08,-h+10,'GROCERY',3.4,SANS,800,.5,'start',ls=.6)+T(w*.92,-h+10,'PHARMACY',3.4,SANS,800,.5,'end',ls=.6))
    g.append(f'<rect x="{w*.08:.1f}" y="-20" width="{w*.84:.1f}" height="4" fill="{INK}"/>')
    for i in range(2):
        x=w*(.3+.4*i)-9; g.append(f'<rect x="{x:.1f}" y="-14" width="18" height="14" fill="{LT(.35)}"/><path d="M{x+9:.1f} -14 v14" stroke="{SIL}" stroke-width=".6"/>')
    g.append(''.join(f'<rect x="{w*.12+k*16:.1f}" y="-13" width="11" height="9" fill="{LT(.25)}"/>' for k in range(3))+''.join(f'<rect x="{w*.88-11-k*16:.1f}" y="-13" width="11" height="9" fill="{LT(.25)}"/>' for k in range(3)))
    return ''.join(g)
def f_ctire(w,h):  # tall central parapet arch with the triangle mark, service bays to one side
    g=[f_box(w,h,'',1,HEAVY,None,0).replace(f'<rect x="-1" y="{-h-4}" width="{w+2}" height="5" fill="{INK}"/>','')]
    g.append(f'<rect x="-1" y="{-h-3}" width="{w+2}" height="4" fill="{INK}"/>')
    cx=w*.42; pw=w*.4
    g.append(f'<path d="M{cx-pw/2:.1f} {-h} V{-h-16} Q{cx:.1f} {-h-34} {cx+pw/2:.1f} {-h-16} V{-h}Z" fill="{PALE}" stroke="{LT(.35)}" stroke-width=".8"/>')
    g.append(f'<path d="M{cx-9:.1f} {-h-22} L{cx:.1f} {-h-6} L{cx+9:.1f} {-h-22}Z" fill="{LT(.8)}" stroke="{INK}" stroke-width=".8"/><path d="M{cx-4.6:.1f} {-h-19.6} h9.2" stroke="{INK}" stroke-width="1.8"/><path d="M{cx:.1f} {-h-21.4} v6" stroke="{INK}" stroke-width=".9"/>')
    g.append(f'<rect x="{cx-pw*.44:.1f}" y="{-h+1}" width="{pw*.88:.1f}" height="14" fill="{SIGN}"/>'+T(cx,-h+12,'CANADIAN TIRE',11.6,HEAVY,900,.92,fit=pw*.84))
    for i in range(4):
        x=w*.7+i*16; g.append(f'<rect x="{x:.1f}" y="-17" width="13" height="17" fill="{INK}"/><path d="'+' '.join(f'M{x:.1f} {-17+j*2.4:.1f} h13' for j in range(1,7))+f'" stroke="{LT(.14)}" stroke-width=".4"/>')
    g.append(T(w*.86,-21,'AUTO SERVICE',3.2,SANS,800,.55,ls=.5)+T(w*.1,-h+10,'GARDEN CENTRE',3,SANS,800,.45,'start',ls=.5))
    g.append(f'<rect x="{w*.04:.1f}" y="-22" width="{w*.18:.1f}" height="22" fill="none" stroke="{LT(.3)}" stroke-width=".6"/><path d="'+' '.join(f'M{w*.04+j*3:.1f} -22 v22' for j in range(1,int(w*.18/3)))+f'" stroke="{LT(.18)}" stroke-width=".4"/>')
    for i in range(2):
        x=cx-20+i*24; g.append(f'<rect x="{x:.1f}" y="-14" width="16" height="14" fill="{LT(.35)}"/><path d="M{x+8:.1f} -14 v14" stroke="{SIL}" stroke-width=".6"/>')
    return ''.join(g)
def f_shoppers(w,h):  # flat box with a raised entrance tower and the mortar-and-pestle mark
    g=[f_box(w,h,'',1,HEAVY,None,0)]
    g.append(f'<rect x="{w*.06:.1f}" y="{-h-12}" width="{w*.3:.1f}" height="{h+12}" fill="{PALE}"/><path d="M{w*.06:.1f} {-h-12} h{w*.3:.1f}" stroke="{LT(.35)}" stroke-width=".8"/><rect x="{w*.12:.1f}" y="-14" width="{w*.18:.1f}" height="14" fill="{LT(.35)}"/>')
    g.append(f'<g transform="translate({w*.21:.1f} {-h-3})"><path d="M-4 -4 h8 l-1.2 4 h-5.6z" fill="{LT(.8)}"/><path d="M1 -5 l4 -5" stroke="{LT(.8)}" stroke-width="1.4"/></g>')
    g.append(f'<rect x="{w*.4:.1f}" y="{-h+2}" width="{w*.56:.1f}" height="10" fill="{SIGN}"/>'+T(w*.68,-h+9.4,'Shoppers Drug Mart',6.8,SANS,800,.92,fit=w*.52))
    g.append(''.join(f'<rect x="{w*.42+k*13:.1f}" y="-13" width="10" height="9" fill="{LT(.25)}"/>' for k in range(int(w*.5/13))))
    return ''.join(g)
def f_walmart(w,h):
    g=[f_box(w,h,'',1,HEAVY,None,0).replace(f'<rect x="-1" y="{-h-4}" width="{w+2}" height="5" fill="{INK}"/>','')]
    g.append(f'<rect x="-1" y="{-h-2}" width="{w+2}" height="3" fill="{INK}"/>')
    for cx,lbl in ((w*.24,'Grocery'),(w*.74,'Home &amp; Pharmacy')):
        g.append(f'<path d="M{cx-26:.1f} 0 V{-h-10} H{cx+26:.1f} V0Z" fill="{PALE}"/><path d="M{cx-26:.1f} {-h-10} h52" stroke="{LT(.35)}" stroke-width=".8"/><rect x="{cx-14:.1f}" y="-15" width="28" height="15" fill="{LT(.35)}"/><path d="M{cx:.1f} -15 v15 M{cx-14:.1f} -17 h28" stroke="{SIL}" stroke-width=".7"/>'+T(cx,-h-2,lbl,3.6,SANS,700,.75))
    g.append(f'<rect x="{w*.36:.1f}" y="{-h+1}" width="{w*.28:.1f}" height="15" fill="{SIGN}"/>'+T(w*.47,-h+12.4,'Walmart',11.4,SANS,800,.95))
    sx,sy=w*.6,-h+6.4
    g.append(f'<g transform="translate({sx:.1f} {sy:.1f})" fill="{LT(.9)}">'+''.join(f'<rect x="-.8" y="-4.4" width="1.6" height="3.2" rx=".8" transform="rotate({a})"/>' for a in range(0,360,60))+'</g>')
    g.append(T(w*.5,-h+16.6,'SUPERCENTRE',3,SANS,800,.55,ls=.8))
    g.append(f'<rect x="{w*.9:.1f}" y="-16" width="{w*.08:.1f}" height="16" fill="{INK}"/>'+T(w*.94,-18,'PICKUP',2.6,SANS,800,.6,ls=.3))
    return ''.join(g)
def f_timpad(w,h):
    return (f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{BRICK}"/>'+bricks(0,-h,w,h)+f'<path d="M-3 {-h} L2 {-h-6} H{w-2} L{w+3} {-h}Z" fill="{INK}"/><rect x="{w*.14:.1f}" y="{-h-6}" width="{w*.72:.1f}" height="6" fill="{SIGN}"/>'
            +T(w/2,-h-1.3,'Tim Hortons',5.6,"'Brush Script MT','Snell Roundhand',Georgia,serif",700,.9,style=' font-style="italic"',fit=w*.68)
            +''.join(f'<rect x="{4+k*10}" y="{-h+4}" width="7" height="8" fill="{LT(.33)}"/>' for k in range(int((w-6)/10)))
            +f'<path d="M{w} -11 h6 v11" fill="none" stroke="{INK}" stroke-width="1.6"/><rect x="{w+1}" y="-9" width="4" height="4" fill="{LT(.5)}"/>'
            +f'<path d="M-6 0 V-16 M-14 -16 h16 v-9 h-16z" stroke="{INK}" stroke-width=".8" fill="{SIGN}"/>'+T(-6,-19,'DRIVE',2.4,SANS,800,.7)+T(-6,-16.6,'THRU',2.4,SANS,800,.7))
def f_box(w,h,name,size,fam=HEAVY,sub=None,doors=2):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{SIL}"/>'+'<path d="'+' '.join(f'M{x} {-h} v{h}' for x in range(4,int(w),6))+f'" stroke="{LT(.045)}" stroke-width=".5"/>']
    g.append(f'<rect x="-1" y="{-h-4}" width="{w+2}" height="5" fill="{INK}"/><rect x="{w/2-len(name)*size*.36:.1f}" y="{-h-1}" width="{len(name)*size*.72:.1f}" height="{size*1.25:.1f}" fill="{SIGN}"/>'+T(w/2,-h+size*.95-1,name,size,fam,900,.9,fit=w-4))
    if sub: g.append(T(w*.12,-h+size+5,sub,2.6,SANS,700,.45,'start'))
    for i in range(doors):
        x=w*(i+1)/(doors+1)-7
        g.append(f'<rect x="{x:.1f}" y="-12" width="14" height="12" fill="{LT(.35)}"/><path d="M{x+7:.1f} -12 v12" stroke="{SIL}" stroke-width=".6"/><path d="M{x-2:.1f} -13 h18 v-2 h-18z" fill="{INK}"/>')
    return ''.join(g)
def f_school(w,h):  # unlabelled school: long ribbon windows, canopy, gym block
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{BRICK}"/>'+bricks(0,-h,w,h,2.8)]
    g.append(f'<rect x="{w*.66:.1f}" y="{-h-10}" width="{w*.3:.1f}" height="{h+10}" fill="{WALL}"/><path d="M{w*.66:.1f} {-h-10} h{w*.3:.1f}" stroke="{LT(.3)}" stroke-width=".7"/>'+''.join(f'<rect x="{w*.68+i*6:.1f}" y="{-h-6}" width="4" height="3" fill="{LT(.25)}"/>' for i in range(int(w*.3/6))))
    for yy in (-h+4,-h*.45):
        g.append(f'<rect x="3" y="{yy:.1f}" width="{w*.6:.1f}" height="7" fill="{LT(.3)}"/><path d="'+' '.join(f'M{x:.1f} {yy:.1f} v7' for x in [3+i*5 for i in range(int(w*.6/5)+1)])+f'" stroke="{SIL}" stroke-width=".6"/>')
    g.append(f'<rect x="{w*.3:.1f}" y="-10" width="14" height="10" fill="{LT(.3)}"/><path d="M{w*.3-4:.1f} -11 h22 v-2 h-22z" fill="{INK}"/><path d="M{w*.3+7:.1f} -10 v10" stroke="{SIL}" stroke-width=".6"/>')
    return ''.join(g)
def f_shed(w,h):  # steel machine shed
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{PALE}"/><path d="'+' '.join(f'M{x:.1f} {-h} v{h}' for x in [i*1.6 for i in range(int(w/1.6))])+f'" stroke="{LT(.07)}" stroke-width=".5"/>']
    g.append(f'<rect x="{w*.18:.1f}" y="{-h*.8:.1f}" width="{w*.3:.1f}" height="{h*.8:.1f}" fill="{INK}"/><rect x="{w*.56:.1f}" y="{-h*.8:.1f}" width="{w*.3:.1f}" height="{h*.8:.1f}" fill="{SIL}"/><path d="M{w*.56:.1f} {-h*.8:.1f} l{w*.3:.1f} {h*.8:.1f} m0 {-h*.8:.1f} l{-w*.3:.1f} {h*.8:.1f}" stroke="{LT(.2)}" stroke-width=".5"/>')
    return ''.join(g)
def grainbin(x,b,s,r=10,h=22):
    g=f'<rect x="{-r}" y="{-h}" width="{2*r}" height="{h}" fill="{PALE}"/><path d="'+' '.join(f'M{-r} {-y} h{2*r}' for y in range(2,h,2))+f'" stroke="{LT(.09)}" stroke-width=".5"/>'
    g+=f'<path d="M{-r-1} {-h} L0 {-h-r*.8:.1f} L{r+1} {-h}Z" fill="{ROOF}"/><rect x="-1.6" y="{-h-r*.8-2:.1f}" width="3.2" height="2.6" fill="{SIL}"/>'
    g+=f'<path d="M{r*.6:.1f} 0 V{-h-2} M{r*.6+1.6:.1f} 0 V{-h-2}" stroke="{LT(.3)}" stroke-width=".35"/><rect x="{-r*.8:.1f}" y="-5" width="4" height="5" fill="{INK}"/><rect x="{-r}" y="{-h}" width="{r*.5:.1f}" height="{h}" fill="{LT(.05)}"/>'
    return f'<g transform="translate({x:.1f} {b:.1f}) scale({s:.3f})">{g}</g>'

# ======================= SCENE =======================
# sun, sky details
SX,SY=800,448
A(f'<circle cx="{SX}" cy="{SY}" r="240" fill="url(#sunb)"/>')
A(f'<circle class="sun" cx="{SX}" cy="{SY}" r="58" fill="url(#sund)"/><circle cx="{SX}" cy="{SY}" r="57.5" fill="none" stroke="#f3dcae" stroke-width="1" opacity=".35"/>')
for y,x0,x1 in ((436,690,930),(458,640,880),(472,760,1010)):
    A(f'<path d="M{x0} {y} H{x1}" stroke="#5d3e1a" stroke-width="2.6" stroke-linecap="round" opacity=".5"/>')
plane=f'<path d="M-14 0 H10 C13 0 14 -1 14 -1.6 C14 -2.4 12 -2.6 10 -2.6 H-11 L-14 -6 H-16 L-14 -1Z M-2 -1.6 L-7 3 H-5 L2 -1.6Z" fill="{INK}"/>'
A(f'<g class="fly" style="animation-duration:120s;animation-delay:-30s"><g transform="translate(0 300) scale(.7)"><rect x="-330" y="-2.6" width="314" height="1.3" fill="url(#trail)"/><rect x="-330" y="-.2" width="314" height="1.3" fill="url(#trail)"/>{plane}</g></g>')
flock=''.join(at(f'<g class="flap" style="animation-delay:{d}s"><path d="M-7 0 Q-3.5 -4 0 0 Q3.5 -4 7 0" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linecap="round"/></g>',x,y,s) for x,y,d,s in ((0,0,0,1),(-18,7,-.2,.9),(-32,-5,-.35,.85),(-50,12,-.1,.8),(-64,3,-.25,.75)))
A(f'<g class="fly" style="animation-duration:70s"><g transform="translate(0 385)">{flock}</g></g>')
A(f'<g class="fly rev" style="animation-duration:95s;animation-delay:-50s"><g transform="translate(0 410) scale(-.7 .7)">{flock}</g></g>')

# escarpment
ridge=[(0,468),(90,460),(200,464),(320,456),(430,461),(560,466),(680,472),(760,476),(860,474),(980,464),(1080,456),(1150,450),(1166,444),(1176,450),(1260,456),(1380,460),(1500,454),(1600,460)]
A(f'<path d="M0 {HZ+6} L{P(ridge)} L1600 {HZ+6}Z" fill="#4f3518"/><path d="M{P(ridge)}" fill="none" stroke="{LT(.16)}" stroke-width="1.2"/>')
face=' '.join(f'M{x} {min(r[1] for r in ridge if abs(r[0]-x)<130)+3:.1f} l{random.uniform(-2,2):.1f} {random.uniform(8,16):.1f}' for x in range(4,1600,7))
cr=[]
for x in range(0,1600,6):
    if 1140<x<1190: continue
    ry=min(r[1] for r in ridge if abs(r[0]-x)<130); rr=random.uniform(3,6); cr.append(f'<circle cx="{x}" cy="{ry-rr*.4:.1f}" r="{rr:.1f}"/>')
A(f'<g fill="#3d2912">{"".join(cr)}</g>')
A(f'<path d="M1164 444 h12" stroke="{LT(.4)}" stroke-width=".8"/><path d="M1167 444 v-5 M1172 444 v-4.4" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/><circle cx="1167" cy="438" r="1" fill="{INK}"/><circle cx="1172" cy="438.6" r="1" fill="{INK}"/>')
A(f'<path d="M0 {HZ+6} L0 488 C200 482 420 492 600 496 S1000 494 1200 486 1500 482 1600 486 L1600 {HZ+6}Z" fill="#48311a"/>')
A(f'<g fill="#3a2711" opacity=".85">'+''.join(f'<circle cx="{x}" cy="{489+random.uniform(-2,8):.1f}" r="{random.uniform(3,5.5):.1f}"/>' for x in range(0,1600,5))+'</g>')
A(f'<path d="M0 490 L{P(ridge)} L1600 490Z" fill="url(#gK)"/><path d="M0 {HZ+1} L{P(ridge)} L1600 {HZ+1}Z" fill="url(#hzR)"/>')
# faint lattice transmission towers marching along the far ridge (west), with catenary lines; Waterdown water tower
def far_tower(x,y,k):
    return (f'<g transform="translate({x} {y}) scale({k})" opacity=".55"><path d="M-5 0 L-1.3 -46 L0 -52 L1.3 -46 L5 0" stroke="{INK}" stroke-width=".9" fill="none"/>'
            +'<path d="'+' '.join(f'M{-5+3.7*j/5:.2f} {-9.2*j:.1f} L{5-3.7*(j+1)/5:.2f} {-9.2*(j+1):.1f} M{5-3.7*j/5:.2f} {-9.2*j:.1f} L{-5+3.7*(j+1)/5:.2f} {-9.2*(j+1):.1f}' for j in range(5))+f'" stroke="{INK}" stroke-width=".35"/>'
            +f'<path d="M-11 -40 H11 M-8 -47 H8" stroke="{INK}" stroke-width=".8"/></g>')
FT=[(70,462,.62),(190,465,.7),(330,458,.78)]
A(''.join(far_tower(*t) for t in FT))
A('<path d="'+' '.join(f'M{a[0]+dx*a[2]:.1f} {a[1]-40*a[2]:.1f} Q{(a[0]+b[0])/2+dx*b[2]:.1f} {(a[1]-40*a[2]+b[1]-40*b[2])/2+5:.1f} {b[0]+dx*b[2]:.1f} {b[1]-40*b[2]:.1f}' for a,b in zip([(-60,466,.55)]+FT,FT+[(470,461,.86)]) for dx in (-10,10))+f'" stroke="{INK}" stroke-width=".3" fill="none" opacity=".55"/>')
def far_wt(x,y,k,label):
    g=(f'<path d="M-6 0 L-4.4 -40 C-4.4 -44 -13 -46 -15 -50 V-58 H15 V-50 C13 -46 4.4 -44 4.4 -40 L6 0Z" fill="{SIL}"/>'
       +'<path d="'+' '.join(f'M{-5.6+j*1.6:.1f} 0 L{-4.1+j*1.17:.1f} -40' for j in range(1,8))+f'" stroke="{LT(.14)}" stroke-width=".35"/>'
       +f'<path d="M-6 0 L-4.4 -40 C-4.4 -44 -13 -46 -15 -50 V-58" fill="none" stroke="{LT(.25)}" stroke-width=".4"/><rect x="-15" y="-58" width="30" height="8" fill="{SIL}"/>'
       +'<path d="'+' '.join(f'M{xx} -58 v8' for xx in range(-13,15,3))+f'" stroke="{LT(.12)}" stroke-width=".35"/><path d="M-16 -58 H16 M-15 -50 H15" stroke="{LT(.3)}" stroke-width=".5"/><path d="M-15 -58 Q0 -62 15 -58" fill="{INK}"/><path d="M0 -61 v-4" stroke="{INK}" stroke-width=".5"/><circle cx="0" cy="-65.5" r=".8" fill="{LT(.8)}" class="blink"/>'
       +f'<rect x="-3.4" y="-10" width="6.8" height="10" fill="{INK}"/>'+T(0,-52.4,label,3.2,SANS,700,.6,ls=.4))
    return f'<g transform="translate({x} {y}) scale({k})" opacity=".85">{g}</g>'
def _old_wt(x,y,k,label):
    g=(f'<path d="M-9 0 L-6 -44 M9 0 L6 -44 M-3 0 L-2 -44 M3 0 L2 -44 M-8 -15 L8 -15 M-7 -30 L7 -30" stroke="{INK}" stroke-width="1"/>'
       f'<path d="M-13 -44 C-13 -40 -8 -37 0 -37 C8 -37 13 -40 13 -44 V-56 H-13Z" fill="{SIL}"/><path d="M-14 -56 L0 -63 L14 -56Z" fill="{INK}"/><path d="M-15 -44 H15" stroke="{LT(.3)}" stroke-width=".5"/>'
       +T(0,-48.4,label,3.6,SERIF,700,.6,ls=.4))
    return f'<g transform="translate({x} {y}) scale({k})" opacity=".8">{g}</g>'
def wt_lattice(label):
    g=[]
    t=-112
    g.append(f'<path d="M-22 0 L-14 {t} M22 0 L14 {t} M-7 0 L-5 {t} M7 0 L5 {t}" stroke="{SIL}" stroke-width="2.2"/>')
    g.append(f'<path d="'+' '.join(f'M{-22+8*(-y0)/112:.1f} {y0} L{22-8*(-y1)/112:.1f} {y1} M{22-8*(-y0)/112:.1f} {y0} L{-22+8*(-y1)/112:.1f} {y1}' for y0,y1 in ((0,-37),(-37,-74),(-74,-112)))+f'" stroke="{SIL}" stroke-width=".8"/><path d="M-4 0 V{t}" stroke="{INK}" stroke-width="2.6"/>')
    g.append(f'<path d="M-30 {t} C-30 {t+8} -18 {t+14} 0 {t+14} C18 {t+14} 30 {t+8} 30 {t} V{t-26} H-30Z" fill="{SIL}"/><path d="M-32 {t-26} L0 {t-42} L32 {t-26}Z" fill="{INK}"/><path d="M0 {t-42} v-6" stroke="{LT(.5)}"/>')
    g.append(f'<path d="M-34 {t} H34 M-34 {t-6} H34" stroke="{LT(.3)}" stroke-width=".8"/>'+''.join(f'<path d="M{xx} {t} v-6" stroke="{LT(.25)}" stroke-width=".6"/>' for xx in range(-34,35,5)))
    g.append(f'<rect x="-30" y="{t-26}" width="10" height="26" fill="{LT(.06)}"/>'+T(0,t-11,label,8.5,SERIF,700,.7,ls=1.2)+f'<circle cx="30" cy="{t-29}" r="1.3" fill="{LT(.8)}" class="blink"/>')
    return ''.join(g)
def ftree(x,y,k=1,kind=None):
    kind=kind or random.choice(('d','d','c','p'))
    if kind=='c': return f'<path d="M{x:.1f} {y-7*k:.1f} l{2.4*k:.1f} {6*k:.1f} h{-1.6*k:.1f} v{1*k:.1f} h{-1.6*k:.1f} v{-1*k:.1f} h{-1.6*k:.1f}z"/>'
    if kind=='p': return f'<path d="M{x-.3*k:.1f} {y:.1f} v{-2.4*k:.1f} h{.6*k:.1f} v{2.4*k:.1f}z"/><ellipse cx="{x:.1f}" cy="{y-4.6*k:.1f}" rx="{1.3*k:.1f}" ry="{3*k:.1f}"/>'
    return f'<path d="M{x-.35*k:.1f} {y:.1f} v{-2.6*k:.1f} h{.7*k:.1f} v{2.6*k:.1f}z"/><circle cx="{x:.1f}" cy="{y-4.4*k:.1f}" r="{2.3*k:.1f}"/><circle cx="{x-1.4*k:.1f}" cy="{y-3.4*k:.1f}" r="{1.4*k:.1f}"/>'
def ry(x): return min(r[1] for r in ridge if abs(r[0]-x)<130)
A(f'<g transform="translate(128 {ry(128)+3:.0f}) scale(.26)" opacity=".8">{wt_lattice("")}</g>')
HF=[]
# Waterdown on the ridge: rooftops, a steeple, a low apartment block, glowing windows
x=8
while x<470:
    if 112<x<146: x+=36; continue
    w_=random.uniform(6,10); h_=random.uniform(3.5,6); y_=ry(x)+random.uniform(-1,2)
    HF.append(f'<path d="M{x:.1f} {y_:.1f} v{-h_:.1f} l{w_/2:.1f} {-h_*.6:.1f} l{w_/2:.1f} {h_*.6:.1f} v{h_:.1f}z" fill="{random.choice(("#3a2812","#442e15","#33230f"))}"/>')
    if random.random()<.45: HF.append(f'<rect x="{x+w_*.3:.1f}" y="{y_-h_*.6:.1f}" width="1.3" height="1.1" fill="{LT(.45)}"/>')
    if random.random()<.25: HF.append(f'<circle cx="{x+w_+2:.1f}" cy="{y_-3:.1f}" r="{random.uniform(2.5,4.5):.1f}" fill="#33230f"/>')
    x+=w_+random.uniform(1,5)
cx_=262; cy_=ry(cx_)
HF.append(f'<path d="M{cx_-8} {cy_} v-8 h16 v8z M{cx_-9} {cy_-8} l9 -6 l9 6z" fill="#3a2812"/><path d="M{cx_+4} {cy_} v-14 h5 v14z" fill="#33230f"/><path d="M{cx_+3.4} {cy_-14} l3.1 -14 l3.1 14z" fill="#33230f"/><path d="M{cx_+6.5} {cy_-28} v-3 M{cx_+5.2} {cy_-30} h2.6" stroke="{LT(.4)}" stroke-width=".5"/>')
ax=400; ay=ry(ax); HF.append(f'<rect x="{ax}" y="{ay-15}" width="24" height="15" fill="#3d2a13"/>'+''.join(f'<rect x="{ax+2+c*4.4:.1f}" y="{ay-13+r*3.6:.1f}" width="2.2" height="1.6" fill="{LT(.35) if random.random()<.5 else INK}"/>' for r in range(4) for c in range(5)))
# ridge-top farmsteads east of town
for fx in (540,660,850,1010,1240,1330,1520):
    fy=ry(fx)
    HF.append(f'<g transform="translate({fx} {fy:.1f}) scale(.55)"><path d="M-10 0 V-10 L-6 -16 H6 L10 -10 V0Z" fill="#3a2812"/><path d="M-6 -16 L0 -20 L6 -16" fill="#33230f"/><rect x="12" y="-24" width="5" height="24" fill="#4a3318"/><path d="M12 -24 a2.5 2 0 0 1 5 0" fill="#33230f"/><path d="M-22 0 V-7 l5 -4 l5 4 V0Z" fill="#442e15"/><rect x="-19" y="-5" width="1.6" height="1.4" fill="{LT(.4)}"/></g>')
# long lines of hedgerow and windbreak trees running down the face of the ridge
HF.append('<g fill="#3a2711">'+''.join(ftree(x0+k*4.4+random.uniform(-1,1),ry(x0)+8+k*1.9,random.uniform(.8,1.1)) for x0 in (30,330,480,760,940,1120,1300,1450) for k in range(9))+'</g>')
# east half of the ridge: a hamlet with a church, a school, a general store and a grain elevator; a limestone quarry cut into the face
x=880
while x<1400:
    if 990<x<1090 or 1395<x<1445: x+=12; continue
    w_=random.uniform(6,10); h_=random.uniform(3.5,6); y_=ry(x)+random.uniform(-1,2)
    if random.random()<.75:
        HF.append(f'<path d="M{x:.1f} {y_:.1f} v{-h_:.1f} l{w_/2:.1f} {-h_*.6:.1f} l{w_/2:.1f} {h_*.6:.1f} v{h_:.1f}z" fill="{random.choice(("#3a2812","#442e15","#33230f"))}"/>')
        if random.random()<.45: HF.append(f'<rect x="{x+w_*.3:.1f}" y="{y_-h_*.6:.1f}" width="1.3" height="1.1" fill="{LT(.45)}"/>')
    else: HF.append('<g fill="#33230f">'+ftree(x+w_/2,y_,random.uniform(.9,1.2))+'</g>')
    x+=w_+random.uniform(2,8)
cx_=1186; cy_=ry(cx_)
HF.append(f'<path d="M{cx_-10} {cy_} v-7 h14 v7z M{cx_-11} {cy_-7} l8 -5 l8 5z" fill="#3a2812"/><path d="M{cx_+4} {cy_} v-12 h5 v12z" fill="#33230f"/><path d="M{cx_+3.4} {cy_-12} l3.1 -11 l3.1 11z" fill="#33230f"/><path d="M{cx_+6.5} {cy_-23} v-3 M{cx_+5.2} {cy_-25} h2.6" stroke="{LT(.4)}" stroke-width=".5"/><rect x="{cx_-7}" y="{cy_-5}" width="1.4" height="2.4" fill="{LT(.4)}"/><rect x="{cx_-3}" y="{cy_-5}" width="1.4" height="2.4" fill="{LT(.4)}"/>')
sx_=930; sy_=ry(sx_); HF.append(f'<rect x="{sx_}" y="{sy_-7}" width="30" height="7" fill="#3d2a13"/>'+''.join(f'<rect x="{sx_+2+k*3.6:.1f}" y="{sy_-5}" width="2.2" height="1.6" fill="{LT(.32)}"/>' for k in range(7))+f'<rect x="{sx_+26}" y="{sy_-11}" width="6" height="11" fill="#3a2812"/>')
gx_=1268; gy_=ry(gx_); HF.append(f'<rect x="{gx_}" y="{gy_-6}" width="12" height="6" fill="#442e15"/><path d="M{gx_-1} {gy_-6} h14 l-2 -3 h-10z" fill="#33230f"/><rect x="{gx_+2}" y="{gy_-4}" width="3" height="2" fill="{LT(.45)}"/><rect x="{gx_+7}" y="{gy_-4}" width="3" height="2" fill="{LT(.45)}"/>')
ex_=1470; ey_=ry(ex_); HF.append(f'<path d="M{ex_} {ey_} v-22 h7 v22z M{ex_+7} {ey_} v-15 h5 v15z M{ex_+12} {ey_} v-15 h5 v15z" fill="#3d2a13"/><path d="M{ex_-1} {ey_-22} h9 l-4.5 -4z" fill="#33230f"/><path d="M{ex_+3.5} {ey_-26} L{ex_+22} {ey_-10}" stroke="#33230f" stroke-width=".8"/><path d="M{ex_+7} {ey_-11} h10 M{ex_+7} {ey_-6} h10" stroke="{LT(.12)}" stroke-width=".4"/>')
qx0,qx1=1000,1086
for k in range(4):
    ya=ry((qx0+qx1)/2)+3+k*3.2
    HF.append(f'<path d="M{qx0+k*5} {ya:.1f} H{qx1-k*4} l-2 3 H{qx0+k*5+2}z" fill="{("#6a4e29","#5e4523","#6a4e29","#5a4121")[k]}"/>')
HF.append(f'<path d="M{qx0+10} {ry(qx0)+15:.1f} h6 l1 -2 h3 v2" stroke="#2a1b0b" stroke-width=".9" fill="none"/><rect x="{qx0+30}" y="{ry(qx0)+9:.1f}" width="5" height="2.2" fill="#2a1b0b"/><circle cx="{qx0+31}" cy="{ry(qx0)+11.6:.1f}" r=".9" fill="#2a1b0b"/><circle cx="{qx0+34}" cy="{ry(qx0)+11.6:.1f}" r=".9" fill="#2a1b0b"/>')
# distant fields below the ridge: strips of crop rows, alternating tones, farm lanes
y0,y1=488,505
x=0
while x<1600:
    w_=random.uniform(50,120); tone=random.choice(('#4a3219','#41301a','#4e361b','#3f2b15'))
    HF.append(f'<rect x="{x:.1f}" y="{y0+3}" width="{w_:.1f}" height="{y1-y0-2}" fill="{tone}" opacity=".85"/>')
    if random.random()<.6: HF.append('<path d="'+' '.join(f'M{x+1:.1f} {yy:.1f} h{w_-2:.1f}' for yy in [y0+5+j*2.2 for j in range(7)])+f'" stroke="{LT(.05)}" stroke-width=".5"/>')
    HF.append('<g fill="#33230f">'+''.join(ftree(x+w_+random.uniform(-.5,.5),y0+6+j*2.8,random.uniform(.55,.75)) for j in range(5))+'</g>')
    if random.random()<.35: HF.append(f'<path d="M{x+3:.1f} {y1-2} H{x+w_-3:.1f}" stroke="#2e2010" stroke-width=".4" stroke-dasharray="1 2"/>')
    x+=w_
# a sideroad along the foot of the ridge with a couple of slow cars, and a line of wooden poles
HF.append(f'<path d="M0 {y0+2.5} H1600" stroke="#2e2010" stroke-width="2.2"/><path d="M0 {y0+2.5} H1600" stroke="{LT(.15)}" stroke-width=".3" stroke-dasharray="5 5"/>')
HF.append('<path d="'+' '.join(f'M{px} {y0+1.4} v-9 M{px-2} {y0-6} h4' for px in range(10,1600,46))+f'" stroke="#33230f" stroke-width=".7"/><path d="'+' '.join(f'M{px} {y0-6.6} Q{px+23} {y0-4.6} {px+46} {y0-6.6}' for px in range(10,1560,46))+f'" stroke="#33230f" stroke-width=".3" fill="none"/>')
for d_,b_ in ((1,'-20'),(-1,'-60')):
    car=f'<path d="M-4 0 v-1.6 l1.2 -1.2 h4.6 l1.4 1.2 h1 v1.6z" fill="#2a1b0b"/><rect x="{3.6 if d_>0 else -4.6}" y="-1.6" width="1" height=".7" fill="{LT(.8)}"/>'
    HF.append(f'<g class="fly{" rev" if d_<0 else ""}" style="animation-duration:120s;animation-delay:{b_}s"><g transform="translate(0 {y0+2.4})">{car}</g></g>')
# far barns and silos sitting out in the fields
for fx in (40,230,470,690,1110,1290,1470):
    fy=y1-1
    HF.append(f'<g transform="translate({fx} {fy}) scale(.7)"><path d="M-8 0 V-8 L-5 -12 H5 L8 -8 V0Z" fill="#3a2812"/><path d="M-3 0 v-4 h3 v4z" fill="{INK}"/><rect x="10" y="-16" width="4" height="16" fill="#4c3418"/><path d="M10 -16 a2 1.6 0 0 1 4 0" fill="#33230f"/><circle cx="-14" cy="-4" r="4" fill="#33230f"/></g>')
# a second, nearer band of fields between the foot of the ridge and the edge of town
for (ya,yb,wmin,wmax) in ((506,516,70,150),(516,527,90,190)):
    x=random.uniform(-40,0)
    while x<1600:
        w_=random.uniform(wmin,wmax); tone=random.choice(('#4a3219','#43301a','#4f361a','#3f2b15','#47311a'))
        HF.append(f'<rect x="{x:.1f}" y="{ya}" width="{w_:.1f}" height="{yb-ya}" fill="{tone}"/>')
        m=random.random()
        if m<.5: HF.append('<path d="'+' '.join(f'M{x+1:.1f} {yy:.1f} h{w_-2:.1f}' for yy in [ya+1.6+j*2 for j in range(int((yb-ya)/2))])+f'" stroke="{LT(.05)}" stroke-width=".5"/>')
        HF.append('<g fill="#33230f">'+''.join(ftree(x+w_+random.uniform(-.5,.5),ya+3.4+j*2.6,random.uniform(.65,.9)) for j in range(int((yb-ya)/2.6)))+'</g>')
        if random.random()<.18:
            bx=x+w_*random.uniform(.2,.7)
            HF.append(f'<g transform="translate({bx:.1f} {yb-1}) scale(.85)"><path d="M-8 0 V-8 L-5 -12 H5 L8 -8 V0Z" fill="#3a2812"/><rect x="9" y="-15" width="4" height="15" fill="#4c3418"/><path d="M-20 0 V-6 l4 -3 l4 3 V0Z" fill="#442e15"/><circle cx="-24" cy="-4" r="4" fill="#33230f"/></g>')
        x+=w_
    HF.append(f'<path d="M0 {yb} H1600" stroke="#33230f" stroke-width=".8"/>')
def fhouse(x,y,k):
    w_=random.uniform(7,11)*k; h_=random.uniform(3.6,5)*k; r_=h_*.55; c=random.choice(("#3a2812","#442e15","#3d2a13","#33230f"))
    o=f'<path d="M{x:.1f} {y:.1f} v{-h_:.1f} l{w_/2:.1f} {-r_:.1f} l{w_/2:.1f} {r_:.1f} v{h_:.1f}z" fill="{c}"/>'
    if random.random()<.4: o+=f'<rect x="{x+w_:.1f}" y="{y-h_*.7:.1f}" width="{w_*.45:.1f}" height="{h_*.7:.1f}" fill="#33230f"/>'
    for _ in range(random.choice((0,1,1,2))): o+=f'<rect x="{x+random.uniform(.15,.7)*w_:.1f}" y="{y-h_*.65:.1f}" width="{1.1*k:.1f}" height="{1*k:.1f}" fill="{LT(.42)}"/>'
    return o,w_*(1.5 if '#33230f"/>' in o[-40:] else 1)
FILL=[]
for (ya,yb,k) in ((493,503,.7),(508,515,.85),(519,526,1.0)):
    x=random.uniform(0,30)
    while x<1600:
        if random.random()<.45:   # a cluster: a few houses along a lane with trees between
            n=random.randint(3,7); yy=random.uniform(ya+1,yb)
            FILL.append(f'<path d="M{x-4:.1f} {yy+.6:.1f} h{n*14*k:.1f}" stroke="#2e2010" stroke-width="{.9*k:.1f}"/>')
            for _ in range(n):
                hs_,ww=fhouse(x,yy+random.uniform(-.6,.6),k); FILL.append(hs_); x+=ww+random.uniform(1.5,4)*k
                if random.random()<.55: FILL.append('<g fill="#2e1f0d">'+ftree(x+1.5*k,yy+random.uniform(-.5,.8),random.uniform(.8,1.2)*k)+'</g>'); x+=4*k
            x+=random.uniform(30,90)
        else:                     # a woodlot or a few trees, then open field
            if random.random()<.6:
                FILL.append('<g fill="#2e1f0d">'+''.join(ftree(x+j*random.uniform(2.6,3.6)*k,random.uniform(ya+1,yb),random.uniform(.8,1.25)*k) for j in range(random.randint(4,11)))+'</g>')
            x+=random.uniform(40,120)
# scattered homes and tree clumps down the face of the ridge
x=random.uniform(0,20)
while x<1600:
    if 990<x<1090: x+=10; continue
    yy=random.uniform(ry(x)+8,482); k=.55+.3*(yy-460)/25
    if random.random()<.5:
        for _ in range(random.randint(1,3)):
            hs_,ww=fhouse(x,yy,k); FILL.append(hs_); x+=ww+random.uniform(1,3)
    FILL.append('<g fill="#33230f">'+''.join(ftree(x+j*3*k,yy+random.uniform(-1,1),random.uniform(.8,1.2)*k) for j in range(random.randint(1,4)))+'</g>')
    x+=random.uniform(18,45)
HF.append(''.join(FILL))
A(''.join(HF))
A(f'<rect x="0" y="486" width="1600" height="42" fill="#f0d4a4" fill-opacity=".06"/>')
# a modern wind turbine far off on the escarpment horizon
A(f'<g transform="translate(1420 456) scale(.8)" opacity=".7"><path d="M-1.6 0 L-.7 -62 H.7 L1.6 0Z" fill="{SIL}"/><rect x="-1.6" y="-64" width="5" height="2.6" rx="1" fill="{SIL}"/><g transform="translate(0 -62.6)"><g class="spin" style="animation-duration:7s">'
  +''.join(f'<path d="M0 0 C1.4 -8 .8 -22 0 -30 C-.6 -22 -1.2 -8 0 0Z" fill="{SIL}" transform="rotate({a})"/>' for a in (0,120,240))+f'<circle r="1.4" fill="{INK}"/></g></g></g>')
# radio towers on the escarpment
A(f'<path d="M300 458 L303 410 L306 458 M301 440 h4 M302 425 h2" stroke="{INK}" stroke-width=".8" fill="none"/><circle cx="303" cy="409" r="1.2" class="blink" fill="{LT(.8)}"/>')

# ground: patchwork farm fields everywhere, then the town's own ground clustered in the middle
FIELD_TONES=('#4b3318','#43301a','#4f361a','#3f2b15','#47311a','#523819')
def cluster_hw(s): return 330+330*s          # half-width of the town on screen at depth s
def field_tex(X,X1,s0,s1,mode):
    dk=[];lt=[]
    def ok(x,s): return not (abs(x-800)<cluster_hw(s)-10 and s<.9) and -20<x<1620
    if mode<.45:      # standing crop: stalk ticks along every second row
        for k in range(2,int((X1-X)/9),2):
            n=int(6+14*s1)
            for j in range(n):
                s=1/(1/s0+(1/s1-1/s0)*(j+random.random()*.6)/n); x,y=pt(X+k*9,s)
                if not ok(x,s): continue
                h=random.uniform(2.2,3.6)*s
                dk.append(f'M{x:.1f} {y:.1f}v{-h:.1f}')
                if random.random()<.45: lt.append(f'M{x:.1f} {y-h*.6:.1f}l{1.4*s:.1f} {-h*.35:.1f}')
    else:             # hay / pasture: scattered tufts, denser close up
        n=int((X1-X)/300*(26+70*s1)*(1.25 if mode>=.8 else .8))
        for j in range(n):
            s=1/(1/s0+(1/s1-1/s0)*random.random()); x,y=pt(X+random.uniform(3,X1-X-3),s)
            if not ok(x,s): continue
            h=random.uniform(1.8,3.2)*s; d=1.1*s
            dk.append(f'M{x-d:.1f} {y:.1f}l{d*.4:.1f} {-h:.1f}M{x:.1f} {y:.1f}v{-h*1.15:.1f}M{x+d:.1f} {y:.1f}l{-d*.4:.1f} {-h:.1f}')
            if random.random()<.3: lt.append(f'M{x:.1f} {y-h*.9:.1f}h{.9*s:.1f}')
    o_=''
    if dk: o_+=f'<path d="{"".join(dk)}" stroke="#2a1c0c" stroke-opacity=".6" stroke-width="{.35+.4*(s0+s1)/2:.2f}" stroke-linecap="round" fill="none"/>'
    if lt: o_+=f'<path d="{"".join(lt)}" stroke="{LT(.11)}" stroke-width="{.3+.3*(s0+s1)/2:.2f}" stroke-linecap="round" fill="none"/>'
    return o_
def field_cells(sbands,Xstep,Xspan):
    out=[];hedges=[]
    for s0,s1 in zip(sbands,sbands[1:]):
        X=-Xspan+random.uniform(0,Xstep)
        while X<Xspan:
            w=Xstep*random.uniform(.7,1.4); X1=X+w
            quad=[pt(X,s0),pt(X1,s0),pt(X1,s1),pt(X,s1)]
            out.append(poly(quad,random.choice(FIELD_TONES)))
            mode=random.random()
            # rows thin out with distance so they stay at least ~3 px apart on screen; packed tighter they merge into a
            # solid light band at the horizon on 1x displays
            if mode<.45:   # rows running toward the horizon
                n=int(w/9); step=max(1,math.ceil(3/(9*s0)))
                out.append('<path d="'+' '.join(f'M{P([pt(X+k*9,s0+.004),pt(X+k*9,s1-.004)])}' for k in range(step,n,step))+f'" stroke="{LT(.06)}" stroke-width=".7"/>')
            elif mode<.8:  # rows running across
                n=max(2,min(8,int((yz(s1)-yz(s0))/3)))
                out.append('<path d="'+' '.join(f'M{P([pt(X+2,1/(1/s0+(1/s1-1/s0)*k/n)),pt(X1-2,1/(1/s0+(1/s1-1/s0)*k/n))])}' for k in range(1,n))+f'" stroke="{LT(.06)}" stroke-width=".7"/>')
            if s0>=.27: out.append(field_tex(X,X1,s0,s1,mode))
            if random.random()<.55: hedges.append((X1,s0,s1))
            X=X1
    return out,hedges
def hedge(X,s0,s1):
    out=[]; n=26
    for k in range(n+1):
        s=1/(1/s0+(1/s1-1/s0)*k/n); x,y=pt(X,s)
        if abs(x-800)<cluster_hw(s) and s<.9: continue
        out.append(f'<circle cx="{x:.1f}" cy="{y-4*s:.1f}" r="{random.uniform(3.5,5.5)*s:.1f}"/>')
    return out
cells,hd=field_cells([.1,.16,.27,.40,.56,.68,.86],300,3200)
A(''.join(cells))
hc=[]
for X,s0,s1 in hd: hc+=hedge(X,s0,s1)
A(bushes(hc))
A(f'<rect x="0" y="521" width="1600" height="170" fill="url(#gF)"/>')
# the town's ground, clustered around Main St
ss=[.1+.02*i for i in range(39)]
left=[(800-cluster_hw(s),yz(s)) for s in ss]; right=[(800+cluster_hw(s),yz(s)) for s in reversed(ss)]
A(f'<path d="M{P(left+right)}Z" fill="#47301a"/>')
A(bushes([''.join(f'<circle cx="{x+random.uniform(-3,3):.1f}" cy="{y-3:.1f}" r="{random.uniform(3,6)*sz(y):.1f}"/>' for x,y in left[::1]+right[::1])]))



def tower(x,y,s):
    g=(f'<path d="M-9 0 L-2.4 -96 M9 0 L2.4 -96 M-2.4 -96 L0 -112 L2.4 -96" stroke="{INK}" stroke-width="1.6" fill="none"/>'
       +'<path d="'+' '.join(f'M{-9+6.6*k/6:.1f} {-16*k} L{9-6.6*(k+1)/6:.1f} {-16*(k+1)} M{9-6.6*k/6:.1f} {-16*k} L{-9+6.6*(k+1)/6:.1f} {-16*(k+1)}' for k in range(6))+f'" stroke="{INK}" stroke-width=".6"/>'
       +f'<path d="M-22 -84 H22 M-16 -100 H16 M-22 -84 L-2.6 -92 M22 -84 L2.6 -92" stroke="{INK}" stroke-width="1.2"/>'
       +''.join(f'<path d="M{xx} {yy} v5" stroke="{LT(.35)}" stroke-width=".8"/>' for xx,yy in ((-21,-84),(21,-84),(-15,-100),(15,-100))))
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">{g}</g>'
TW=[]
for X,ss_ in ((-1300,(.22,.3,.42,.6,.9)),(1350,(.22,.3,.42,.6,.9))):
    pts_=[pt(X,q) for q in ss_]
    for (x,y),q in zip(pts_,ss_): TW.append(tower(x,y,q))
    wires=[]
    for (a,b),(qa,qb) in zip(zip(pts_,pts_[1:]),zip(ss_,ss_[1:])):
        for dx,h in ((-21,79),(21,79),(-15,95),(15,95)):
            xa,ya=a[0]+dx*qa,a[1]-h*qa; xb,yb=b[0]+dx*qb,b[1]-h*qb
            wires.append(f'M{xa:.1f} {ya:.1f} Q{(xa+xb)/2:.1f} {(ya+yb)/2+10*qb:.1f} {xb:.1f} {yb:.1f}')
    TW.append(f'<path d="{" ".join(wires)}" stroke="{INK}" stroke-width=".55" fill="none"/>')
A(''.join(TW))

# --- street grid ---
STREETS=[.16,.27,.40,.56,.68]   # east-west streets (s at centre line)
def st_half(s): return 21*s*s
SIDEX=[-560,-300,300,560]          # north-south side streets
MAINW=26
MED=2.6; BAY=12.5; LANE=18.75   # median edge, left-turn bay line, through-lane centre (each side of the centreline)
def road_band(s,fill='#33230f'):
    y=yz(s); t=st_half(s)
    return f'<rect x="0" y="{y-t:.1f}" width="1600" height="{2*t:.1f}" fill="{fill}"/><path d="M0 {y-t:.1f} H1600 M0 {y+t:.1f} H1600" stroke="{LT(.2)}" stroke-width="{max(.3,.9*s):.2f}"/><path d="M0 {y-t+1.1*s:.1f} H1600 M0 {y+t-1.1*s:.1f} H1600" stroke="{SHADE}" stroke-opacity=".4" stroke-width="{1.6*s:.2f}"/><rect x="0" y="{y-t:.1f}" width="1600" height="{2*t:.1f}" fill="url(#gR)"/>'
def ns_road(X,w,s0,s1,fill='#33230f'):
    return poly([pt(X-w,s0),pt(X+w,s0),pt(X+w,s1),pt(X-w,s1)],fill)

# Spencer Creek, crossing town between streets .40 and .56
cs=.455
def creek():
    y=yz(cs); out=[]
    xs=list(range(-20,1641,16))
    top=[(x,y-3.2+2.4*math.sin(x/90)) for x in xs]; bot=[(x,y+4.6+2.4*math.sin(x/90)) for x in xs]
    mid=lambda d: P([(x,y+d+2.4*math.sin(x/90)) for x in xs])
    out.append(f'<path d="M{P(top)} L{P(list(reversed(bot)))}Z" fill="url(#crk)"/>')
    # the bank and its bushes mirrored in the water, broken up by the current
    out.append(f'<path d="M{mid(-.6)}" fill="none" stroke="{SIL}" stroke-opacity=".5" stroke-width="3" stroke-dasharray="7 2 4 3 9 2"/><path d="M{mid(1.3)}" fill="none" stroke="{SIL}" stroke-opacity=".3" stroke-width="1.4" stroke-dasharray="5 6 3 8"/>')
    # sky light on the ripples, and a faint moving net of caustics in the shallows
    out.append(f'<path class="flow" d="M{mid(2.2)}" fill="none" stroke="{LT(.42)}" stroke-width=".6" stroke-dasharray="8 6 3 23" style="animation-duration:6s"/>')
    net=lambda a,q: ''.join(f'M{x:.0f} {y+a+2.4*math.sin(x/90):.1f}q2 {q} 4 0t4 0t4 0' for x in range(0,1600,16))
    out.append(f'<path class="sway2" d="{net(2.6,1.5)}" fill="none" stroke="{LT(.3)}" stroke-width=".45" stroke-dasharray="6 4" style="animation-duration:2.6s"/><path class="sway2" d="{net(3.5,-1.3)}" fill="none" stroke="{LT(.24)}" stroke-width=".4" stroke-dasharray="5 3" style="animation-duration:3.7s;animation-direction:alternate-reverse"/>')
    out.append(f'<path d="M{P(bot)}" fill="none" stroke="{SHADE}" stroke-opacity=".5" stroke-width=".9"/>')
    out.append(bushes([''.join(f'<circle cx="{x:.0f}" cy="{y-4+2.4*math.sin(x/90)+random.uniform(-1,1):.1f}" r="{random.uniform(2.5,4.5):.1f}"/>' for x in range(0,1600,9) if not any(abs(x-(VPX+X*cs))<14 for X in [0]+SIDEX))]))
    return ''.join(out)

# --- building lots generator for each block row ---
NAMED_HWY = {   # north side of Highway 6 (commercial strip), X ranges
}
def row_lots(s, avoid, rng, kinds):
    """fill X range with lots, returning list of (X0,w)"""
    lots=[]; X=rng[0]
    while X<rng[1]:
        w=random.choice(kinds)
        if any(X< a1 and X+w> a0 for a0,a1 in avoid):
            # jump past the obstacle
            for a0,a1 in avoid:
                if X< a1 and X+w> a0: X=a1+random.uniform(3,8)
            continue
        lots.append((X,w)); X+=w+random.uniform(6,16)
    return lots
def house_any(X0,s,w):
    t=random.random()
    if t<.45:
        h=random.choice((30,34)); return building(X0,s,w,h,24,f_house2(w,h,12),'side',12)
    if t<.68:
        h=18; return building(X0,s,w,h,22,f_bungalow(w,h),'side',8)
    if t<.86:
        h=32; rh=16; return building(X0,s,w,h,26,f_victorian(w,h,rh),'front',rh)
    h=26; return building(X0,s,w,h,22,f_town(w,h,max(2,int(w/18))),'side',8)
def yard(X0,s,w):
    out=[]
    if random.random()<.7:
        tx=X0+w+random.uniform(2,5)
        out.append(tree(tx,s,random.uniform(9,14)))
    if random.random()<.35:
        x,y=pt(X0+w*.75,s); out.append(f'<g transform="translate({x:.1f} {y+3*s:.1f}) scale({s:.3f})">{car_front(random.choice(("sedan","suv","pickup")))}</g>')
    if random.random()<.5:
        x0,y=pt(X0-3,s); x1,_=pt(X0+w+3,s)
        out.append(f'<path d="M{x0:.1f} {y+2*s:.1f} H{x1:.1f}" stroke="{LT(.18)}" stroke-width="{2.4*s:.2f}" stroke-dasharray="{.6*s:.2f} {1.6*s:.2f}"/>')
    if random.random()<.45:
        x,y=pt(X0-2,s); out.append(f'<g transform="translate({x:.1f} {y+4*s:.1f}) scale({s:.3f})"><path d="M0 0 V-9" stroke="{INK}" stroke-width="1"/><rect x="-2.4" y="-12" width="5" height="3.4" rx="1.2" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".3"/></g>')
    return ''.join(out)
def canopy(x,s,r):   # sun through the thin edge of the crown, and (close up) a scatter of lit leaves
    c=lambda cx,cy,q: f'M{cx-q:.1f} {cy:.1f}a{q:.1f} {q:.1f} 0 1 1 {2*q:.1f} 0a{q:.1f} {q:.1f} 0 1 1 {-2*q:.1f} 0'
    g=f'<path fill-rule="nonzero" d="{c(0,-r*1.6,r)}{c(-r*.6,-r*1.2,r*.7)}{c(r*.6,-r*1.25,r*.72)}" fill="{leafy(x,r)}"/>'
    if s>.8: g+='<path d="'+''.join(f'M{r*q*math.cos(a):.1f} {-r*1.5+r*q*.95*math.sin(a):.1f}h.1' for q,a in ((LR.uniform(.3,1),LR.uniform(0,6.28)) for _ in range(16)))+f'" stroke="#a8763a" stroke-opacity=".3" stroke-width="{r*.1:.2f}" stroke-linecap="round"/>'
    return g
def tree(X,s,r,kind=None):
    x,y=pt(X,s); kind=kind or random.choice(('maple','maple','spruce','oak'))
    if kind=='spruce':
        g=f'<path d="M0 {-r*2.6:.1f} L{r*.7:.1f} -3 H{-r*.7:.1f}Z" fill="{leafy(x,r)}"/><path d="M0 {-r*1.8:.1f} l{r*.5:.1f} {r*.5:.1f} M0 {-r*1.2:.1f} l{-r*.55:.1f} {r*.55:.1f}" stroke="{LT(.06)}" stroke-width=".6"/><path d="M0 -3 V0" stroke="{INK}" stroke-width="1.6"/>'
    else:
        dur=random.uniform(5,8) if s>.6 else 0      # only near trees sway: further off it is less than a pixel
        g=(f'<path d="M-1.2 0 L-.8 {-r:.1f} H.8 L1.2 0Z" fill="{INK}"/><g'+(f' class="sway" style="animation-duration:{dur:.1f}s"' if s>1 else '')+'>'
           f'{canopy(x,s,r)}</g>')
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">{tree_shadow(X,s,r)}{g}</g>'

# ---- car sprites ----
def car_front(kind='sedan',rear=False): return f'<g transform="scale({FC})">{_car_front(kind,rear)}</g>'
def _car_front(kind='sedan',rear=False):
    w={'sedan':28,'suv':30,'pickup':31,'van':30,'truck':36}[kind]; h={'sedan':19,'suv':24,'pickup':25,'van':25,'truck':36}[kind]
    hw=w/2; g=[]
    g.append(f'<rect x="{-hw+2}" y="-4" width="5" height="4" fill="{INK}"/><rect x="{hw-7}" y="-4" width="5" height="4" fill="{INK}"/>')
    body=f'M{-hw} -3 V{-h*.45:.1f} L{-hw+2} {-h*.55:.1f} L{-hw*.72:.1f} {-h:.1f} H{hw*.72:.1f} L{hw-2} {-h*.55:.1f} L{hw} {-h*.45:.1f} V-3Z'
    g.append(f'<path d="{body}" fill="{random.choice((SIL,DARK,INK,"#4a3217"))}"/>')
    g.append(f'<path d="M{-hw*.66:.1f} {-h*.93:.1f} H{hw*.66:.1f} L{hw*.82:.1f} {-h*.58:.1f} H{-hw*.82:.1f}Z" fill="{LT(.2)}"/>')
    if not rear:
        g.append(halo(0,-h*.4,hw+6,8,.8)); g.append(f'<rect x="{-hw+1.5}" y="{-h*.44:.1f}" width="5" height="2.4" fill="{LT(.9)}"/><rect x="{hw-6.5}" y="{-h*.44:.1f}" width="5" height="2.4" fill="{LT(.9)}"/>')
        g.append(f'<rect x="{-hw*.45:.1f}" y="{-h*.44:.1f}" width="{hw*.9:.1f}" height="3.4" fill="{INK}"/><path d="M{-hw*.45:.1f} {-h*.44+1.1:.1f} h{hw*.9:.1f} M{-hw*.45:.1f} {-h*.44+2.2:.1f} h{hw*.9:.1f}" stroke="{LT(.25)}" stroke-width=".35"/>')
    else:
        g.append(f'<rect class="brk" x="{-hw+1}" y="{-h*.46:.1f}" width="5.6" height="2.8" fill="{LT(.55)}"/><rect class="brk" x="{hw-6.6}" y="{-h*.46:.1f}" width="5.6" height="2.8" fill="{LT(.55)}"/>')
    g.append(f'<rect x="-3.6" y="{-h*.3:.1f}" width="7.2" height="3" fill="{LT(.5)}"/><path d="M{-hw} -5.5 h{w}" stroke="{LT(.25)}" stroke-width=".6"/>')
    g.append(f'<rect x="{-hw-2.4}" y="{-h*.6:.1f}" width="2.6" height="1.8" fill="{INK}"/><rect x="{hw-.2}" y="{-h*.6:.1f}" width="2.6" height="1.8" fill="{INK}"/>')
    if kind=='pickup' and rear: g.append(f'<path d="M{-hw} {-h*.55:.1f} h{w}" stroke="{LT(.3)}" stroke-width=".6"/>')
    if kind=='truck':
        g.append(f'<rect x="{-hw}" y="{-h}" width="{w}" height="{h*.6:.1f}" fill="{SIL}"/><path d="M0 {-h} v{h*.6:.1f}" stroke="{LT(.2)}" stroke-width=".6"/>' if rear else '')
    return ''.join(g)
def wheel(cx,cy,r):
    sp=' '.join(f'M{cx} {cy} L{cx+r*.6*math.cos(math.radians(a)):.2f} {cy+r*.6*math.sin(math.radians(a)):.2f}' for a in range(0,360,72))
    return f'<g class="whl"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/><circle cx="{cx}" cy="{cy}" r="{r*.62:.2f}" fill="{SIL}" stroke="{LT(.35)}" stroke-width=".5"/><path d="{sp}" stroke="{LT(.35)}" stroke-width=".6"/></g>'
def lights(fx,fy,rx,ry):
    return halo(fx-1,fy+1,9,6,.8)+halo(rx+1,ry+1,5,4,.4)+f'<rect x="{fx-2.4}" y="{fy}" width="2.4" height="2" fill="{LT(.9)}"/><rect x="{rx}" y="{ry}" width="1.8" height="2.4" fill="{LT(.5)}"/>'
VS=.5; FC=.4   # side-view and head-on car sprites, relative to the old oversize sprites
def side(kind): return f'<g transform="scale({VS})">{_side(kind)}</g>'
def _side(kind):
    c=random.choice((SIL,DARK,INK,'#4a3217'))
    if kind=='sedan':
        return (f'<path d="M-30 -6 V-12 C-30 -15 -27 -16 -22 -16 L-14 -24 C-12 -25.5 -9 -26 -5 -26 H6 C9 -26 11 -25 13 -23 L19 -16 C26 -15.5 31 -14 31 -10 V-6Z" fill="{c}"/>'
                f'<path d="M-12 -17 L-6 -23.4 H-1 V-17Z M1 -17 V-23.4 H6 C8 -23.4 9 -23 10 -22 L15 -17Z" fill="{LT(.22)}"/><path d="M0 -17 V-7 M-14 -12 h3 M3 -12 h3 M-30 -10 H31" stroke="{LT(.25)}" stroke-width=".5"/>'+lights(31,-13,-30,-13)+wheel(-19,-5,5)+wheel(19,-5,5))
    if kind=='suv':
        return (f'<path d="M-30 -6 V-17 C-30 -20 -29 -22 -27 -24 L-25 -26 C-24 -27 -22 -27.5 -18 -27.5 H2 C6 -27.5 8 -26.6 11 -24 L18 -18 C26 -17 30 -15 30 -11 V-6Z" fill="{c}"/>'
                f'<path d="M-26 -18 L-23.6 -25 H-14 V-18Z M-12 -18 V-25.4 H1.6 C4 -25.4 6 -24.6 8 -23 L13 -18Z" fill="{LT(.22)}"/><path d="M-26 -28.4 H0" stroke="{LT(.4)}" stroke-width=".7"/><path d="M-30 -12 H30" stroke="{LT(.3)}" stroke-width=".5"/><path d="M27 -14 h3.4" stroke="{LT(.95)}" stroke-width="1.4"/><path d="M-30 -15 h3" stroke="{LT(.6)}" stroke-width="1.2"/>'+wheel(-18,-5,6)+wheel(18,-5,6))
    if kind=='suv_old':
        return (f'<path d="M-30 -6 V-24 C-30 -27 -28 -28 -24 -28 H8 C11 -28 13 -27 15 -24 L20 -17 C27 -16 30 -14 30 -10 V-6Z" fill="{c}"/>'
                f'<path d="M-27 -18 V-25 H-14 V-18Z M-12 -18 V-25 H2 V-18Z M4 -18 V-25 H8 C10 -25 11 -24.4 12 -23 L16 -18Z" fill="{LT(.2)}"/><path d="M-28 -29 H8" stroke="{LT(.35)}" stroke-width=".8"/>'+lights(30,-13,-30,-15)+wheel(-18,-5,5.6)+wheel(18,-5,5.6))
    if kind=='pickup':
        return (f'<path d="M-34 -6 V-17 H-4 V-27 H8 C11 -27 12 -26 13 -24 L18 -17 C26 -16 30 -14 30 -10 V-6Z" fill="{c}"/>'
                f'<path d="M-2 -18 V-25 H7 C9 -25 10 -24.4 11 -23 L15 -18Z" fill="{LT(.22)}"/><path d="M-34 -17 H-4 M-34 -14 H-4 M-34 -10 H30" stroke="{LT(.25)}" stroke-width=".5"/>'+lights(30,-13,-34,-15)+wheel(-22,-5,5.5)+wheel(19,-5,5.5))
    if kind=='van':
        return (f'<path d="M-30 -6 V-26 C-30 -29 -28 -30 -24 -30 H6 C14 -30 20 -24 24 -17 C29 -16 31 -14 31 -10 V-6Z" fill="{c}"/>'
                f'<path d="M-27 -19 V-27 H-12 V-19Z M-10 -19 V-27 H4 V-19Z M6 -19 V-27 C12 -27 16 -23 19 -19Z" fill="{LT(.22)}"/><path d="M-30 -11 H31 M4 -19 V-8" stroke="{LT(.22)}" stroke-width=".5"/>'+lights(31,-13,-30,-14)+wheel(-19,-5,5.2)+wheel(19,-5,5.2))
    if kind=='bus':
        s=f'<path d="M-62 -6 V-34 C-62 -36 -60 -37 -56 -37 H24 C28 -37 30 -35 30 -32 V-24 C34 -23 36 -21 36 -17 V-6Z" fill="{SIL}"/>'
        s+=''.join(f'<rect x="{x}" y="-32" width="8" height="9" fill="{LT(.22)}"/>' for x in range(-58,20,10))
        s+=f'<path d="M-62 -20 H36 M-62 -17 H36" stroke="{INK}" stroke-width=".8"/><rect x="22" y="-32" width="6" height="26" fill="{INK}" stroke="{LT(.3)}" stroke-width=".4"/><path d="M-56 -38 h3 M20 -38 h3" stroke="{LT(.8)}" stroke-width="1.4"/>'
        return s+lights(36,-14,-62,-14)+wheel(-44,-5,5.4)+wheel(20,-5,5.4)
    if kind=='semi':
        s=f'<rect x="-108" y="-38" width="104" height="30" fill="{PALE}"/><path d="'+' '.join(f'M{x} -38 v30' for x in range(-104,-4,6))+f'" stroke="{LT(.06)}" stroke-width=".6"/><path d="M-108 -38 h104 M-108 -8 h104" stroke="{LT(.3)}" stroke-width=".6"/>'
        s+=f'<path d="M0 -6 V-30 C0 -33 2 -34 6 -34 H18 C22 -34 24 -32 25 -28 L28 -18 C32 -17 34 -15 34 -12 V-6Z" fill="{DARK}"/><path d="M14 -20 V-30 H20 C21.6 -30 22.4 -29 23 -27 L25 -20Z" fill="{LT(.22)}"/><rect x="4" y="-44" width="2.4" height="14" fill="{INK}"/><path d="M-4 -8 H2" stroke="{INK}" stroke-width="2"/>'
        s+=''.join(f'<circle class="puff" style="animation-delay:{-i*.5}s;animation-duration:2s" cx="5.2" cy="-46" r="2" fill="{LT(.22)}"/>' for i in range(4))
        return s+lights(34,-14,-108,-12)+wheel(-96,-5,5)+wheel(-84,-5,5)+wheel(-22,-5,5)+wheel(-10,-5,5)+wheel(24,-5,5.4)
def flipped(svg): return f'<g transform="scale(-1 1)">{svg}</g>'

# ---- SMIL motion helper (shared clock, so lights and cars stay in step) ----
CYC=24
def kt(ts,dur): return ';'.join(f'{t/dur:.4f}' for t in ts)
def mover(points,scales,times,dur,begin,layers):
    """points/scales/times: keyframes; layers: list of (svg, [(t,visible)...]) for discrete sprite swaps"""
    k=kt(times,dur); B=f'begin="{begin}s" dur="{dur}s" repeatCount="indefinite"'
    s=f'<g><animateMotion {B} calcMode="linear" keyTimes="{k}" values="{";".join(f"{x:.1f},{y:.1f}" for x,y in points)}"/>'
    s+=f'<g><animateTransform attributeName="transform" type="scale" {B} calcMode="linear" keyTimes="{k}" values="{";".join(f"{v:.4f}" for v in scales)}"/>'
    for svg,vis in layers:
        if vis is None: s+=svg; continue
        s+=f'<g opacity="{vis[0][1]}"><animate attributeName="opacity" {B} calcMode="discrete" keyTimes="{kt([t for t,_ in vis],dur)}" values="{";".join(str(v) for _,v in vis)}"/>{svg}</g>'
    return s+'</g></g>'
# A car that drives in depth can't change its place in the SVG paint order, so it is drawn once per depth slot and
# each copy is shown only while the car is at that slot's depth (its scale is its depth). Slots sit in the paint order
#   L1: beyond the far signal mast and street blades   H: highway depth   L3: in front of everything on the near verge
SLOTS={'L1':[],'H':[],'L3':[]}
LAYER_BOUNDS=(('L1',.80),('H',1.15),('L3',99))
def layered(points,scales,times,dur,begin,layers):
    def s_at(t):
        for i in range(len(times)-1):
            if times[i]<=t<=times[i+1]:
                if times[i+1]==times[i]: return scales[i+1]
                return scales[i]+(scales[i+1]-scales[i])*(t-times[i])/(times[i+1]-times[i])
        return scales[-1]
    slot=lambda v: next(n for n,b in LAYER_BOUNDS if v<b)
    dt=.04; n=int(round(dur/dt))
    seq=[slot(s_at(k*dt)) for k in range(n)]
    body=mover(points,scales,times,dur,begin,layers)
    B=f'begin="{begin}s" dur="{dur}s" repeatCount="indefinite"'
    for name,_ in LAYER_BOUNDS:
        on=[1 if q==name else 0 for q in seq]
        if not any(on): continue
        if all(on): SLOTS[name].append(body); continue
        ch=[(0,on[0])]+[(k*dt,on[k]) for k in range(1,n) if on[k]!=on[k-1]]
        SLOTS[name].append(f'<g opacity="{ch[0][1]}"><animate attributeName="opacity" {B} calcMode="discrete" keyTimes="{kt([t for t,_ in ch],dur)}" values="{";".join(str(v) for _,v in ch)}"/>{body}</g>')
    return ''

# ---- people: a few farm hands and nursery staff, walking, pausing and turning round ----
GAIT_DUR=1.1; PK=.15   # one stride cycle in seconds; a 100-unit figure is 15 scene units tall (about 2x life, matching the cars and doors)
FARMER=dict(skin='#a07a4c',hair='#2a1c0c',top='#5a4222',pants='#33261a',boots='#1e1409',hat='cap',hatc='#2a1c0c')
HAND=dict(skin='#9a7448',hair='#2a1c0c',top='#4a3418',pants='#3a2a16',boots='#1e1409',hat='straw',hatc='#8a6a3e')
YOUTH=dict(skin='#a47c4e',hair='#24180b',top='#3f2a13',pants='#2f2414',boots='#1e1409',hat=None,hatc='#2a1c0c')
GROWER=dict(skin='#a87f50',hair='#3a2610',top='#6b4f2a',pants='#2f2416',boots='#24180b',hat='pony',hatc='#80613a')
CLERK=dict(skin='#9c7649',hair='#2a1c0c',top='#5e4524',pants='#33261a',boots='#1e1409',hat='cap',hatc='#3b2712')
def stroller(c,s,X0,plan,carry=None):
    """plan: ('to',X) walk there, ('wait',sec) stand, ('turn',) face about; it must end where it began, facing the same way"""
    v=STRIDE*PK/GAIT_DUR   # scene units per second that keep the planted foot still
    X=X0; t=0; pts=[pt(X,s)]; ts=[0]; vis=[]   # vis: (time, layer name)
    face=1 if next(q for q in plan if q[0]=='to')[1]>X0 else -1
    for q in plan:
        if q[0]=='to':
            vis.append((t,'wR' if face>0 else 'wL')); t+=abs(q[1]-X)/v; X=q[1]; pts.append(pt(X,s)); ts.append(t)
        elif q[0]=='wait':
            vis.append((t,'sR' if face>0 else 'sL')); t+=q[1]; pts.append(pt(X,s)); ts.append(t)
        else:
            vis.append((t,'F')); t+=.5; face=-face; pts.append(pt(X,s)); ts.append(t)
    assert abs(X-X0)<1e-6
    dur=round(t,2); ts[-1]=dur
    beg=f'{-random.uniform(0,GAIT_DUR):.2f}'
    walk=person_walk(c,GAIT_DUR,beg,carry); stand=person_stand(c,carry)
    sprites={'wR':walk,'wL':flipped(walk),'sR':stand,'sL':flipped(stand),'F':person_front(c,carry)}
    layers=[]
    for name,svg in sprites.items():
        tl=[(0,0)]+[(tt,1 if nm==name else 0) for tt,nm in vis]
        tl=[(tt,v_) for i,(tt,v_) in enumerate(tl) if i==0 or tl[i-1][1]!=v_ or tt==0]
        if tl[0][0]==0 and len(tl)>1 and tl[1][0]==0: tl=tl[1:]
        if not any(v_ for _,v_ in tl): continue
        layers.append((svg,tl))
    return f'<g filter="url(#rim)">{mover(pts,[s*PK]*len(pts),ts,dur,f"{-random.uniform(0,dur):.1f}",layers)}</g>'

def watertower(X,s):
    x,b=pt(X,s); g=[]
    t=-112
    g.append(f'<path d="M-22 0 L-14 {t} M22 0 L14 {t} M-7 0 L-5 {t} M7 0 L5 {t}" stroke="{SIL}" stroke-width="2.2"/>')
    g.append(f'<path d="'+' '.join(f'M{-22+8*(-y0)/112:.1f} {y0} L{22-8*(-y1)/112:.1f} {y1} M{22-8*(-y0)/112:.1f} {y0} L{-22+8*(-y1)/112:.1f} {y1}' for y0,y1 in ((0,-37),(-37,-74),(-74,-112)))+f'" stroke="{SIL}" stroke-width=".8"/><path d="M-4 0 V{t}" stroke="{INK}" stroke-width="2.6"/>')
    g.append(f'<path d="M-30 {t} C-30 {t+8} -18 {t+14} 0 {t+14} C18 {t+14} 30 {t+8} 30 {t} V{t-26} H-30Z" fill="{SIL}"/><path d="M-32 {t-26} L0 {t-42} L32 {t-26}Z" fill="{INK}"/><path d="M0 {t-42} v-6" stroke="{LT(.5)}"/>')
    g.append(f'<path d="M-34 {t} H34 M-34 {t-6} H34" stroke="{LT(.3)}" stroke-width=".8"/>'+''.join(f'<path d="M{xx} {t} v-6" stroke="{LT(.25)}" stroke-width=".6"/>' for xx in range(-34,35,5)))
    g.append(f'<rect x="-30" y="{t-26}" width="10" height="26" fill="{LT(.06)}"/>'+T(0,t-11,'DUNDAS',8.5,SERIF,700,.7,ls=1.2)+f'<circle cx="30" cy="{t-29}" r="1.3" fill="{LT(.8)}" class="blink"/>')
    return f'<g transform="translate({x:.1f} {b:.1f}) scale({s*1.75:.3f})">{"".join(g)}</g>'

# ---------------- draw town, back to front ----------------
R0,R1=690,740
hwy_s0,hwy_s1=sz(R0),sz(R1)
WB_Y,EB_Y=R0+22,R1-3
DRAWN=STREETS[:4]   # the big-box row fronts onto its parking lot, not a fifth street
for s in DRAWN: A(road_band(s))
for X in SIDEX: A(ns_road(X,10,.12,.86))
A(ns_road(0,MAINW,.1,2.6,'#2e2010')); A(ns_road(0,MAINW,.1,.86,'url(#gR)')); A(ns_road(0,MAINW,.1,.86,'url(#road)'))
A(creek())
rowbase=[.12]+[s-st_half(s)/K-.012 for s in STREETS[1:]]
# named places, set back from the farms: heritage downtown deep in town, the big stores mid-town
downtown={
 2:[(-262,[('Royal Coachman',46,44,5.2,SERIF,dict(datestone='1841')),('Home Hardware',42,40,5.6,HEAVY,{}),('Pizza Pizza',34,36,5.6,SANS,{})]),
    (36,[('RBC Royal Bank',44,42,5.4,SANS,{}),('Canada Post',40,38,5.6,SANS,{}),('Dollarama',40,34,6,HEAVY,{})])],
 1:[(-190,[('LCBO',38,38,9,SERIF,{}),('The Beer Store',50,34,6,SANS,{})]),
    (36,[('Scotiabank',50,40,7,SANS,{})])],
}
civic={2:[(-120,'townhall',80,40),(166,'carnegie',54,34)],1:[(-300,'church',40,34),(96,'museum',52,32),(170,'school',150,22)],
       3:[(-220,'mcd',60,18),(30,'shoppers',190,38),(246,'petro',120,0)],
       4:[(-520,'freshco',360,54),(-152,'timfront',72,22),(50,'ctire',380,56),(448,'walmart',380,50)]}
def f_petro(w):
    g=[f'<rect x="0" y="-30" width="{w}" height="7" fill="{SIL}"/><path d="M0 -30 h{w}" stroke="{LT(.4)}" stroke-width=".8"/>'+T(w/2,-24.8,'PETRO-CANADA',5.6,SANS,800,.85,ls=.8,fit=w-6)]
    g.append(f'<path d="M12 -23 V0 M{w-12} -23 V0" stroke="{INK}" stroke-width="3"/>')
    for k in range(3):
        x=30+k*30; g.append(f'<g transform="translate({x} 0)"><rect x="-5" y="-16" width="10" height="16" fill="{INK}"/><rect x="-3.4" y="-13" width="6.8" height="4.4" fill="{LT(.4)}"/><path d="M5 -10 q4 0 4 5 v4" stroke="{LT(.3)}" stroke-width=".6" fill="none"/></g>')
    g.append(f'<path d="M{w+8} 0 V-34" stroke="{INK}" stroke-width="2"/><rect x="{w-2}" y="-58" width="20" height="26" fill="{SIGN}" stroke="{LT(.35)}" stroke-width=".6"/>'+T(w+8,-50,'REG',3.6,SANS,700,.5)+T(w+8,-42,'149.9',5,SANS,800,.85)+T(w+8,-35.6,'DIESEL 162.9',2.6,SANS,700,.5,fit=18))
    return ''.join(g)
def f_timmies(w,h):
    return (f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{BRICK}"/>'+bricks(0,-h,w,h)+f'<path d="M-3 {-h} L3 {-h-8} H{w-3} L{w+3} {-h}Z" fill="{INK}"/><rect x="{w*.18:.1f}" y="{-h-8}" width="{w*.64:.1f}" height="8" fill="{SIGN}"/>'
            +T(w/2,-h-1.6,'Tim Hortons',7.4,"'Brush Script MT','Snell Roundhand',Georgia,serif",700,.9,style=' font-style="italic"',fit=w*.6)
            +''.join(f'<rect x="{4+k*13}" y="{-h+4}" width="9" height="11" fill="{LT(.33)}"/>' for k in range(int((w-6)/13)))+f'<rect x="{w/2-3.5:.1f}" y="-11" width="7" height="11" fill="{INK}"/>'
            +f'<path d="M{w+10} 0 V-34" stroke="{INK}" stroke-width="2"/><ellipse cx="{w+10}" cy="-42" rx="15" ry="8" fill="{SIGN}" stroke="{LT(.45)}" stroke-width=".7"/>'+T(w+10,-40.4,'Tim Hortons',5,"'Brush Script MT',Georgia,serif",700,.85,style=' font-style="italic"',fit=26))
def f_mcd(w,h):
    return (f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{BRICK}"/>'+bricks(0,-h,w,h)+f'<path d="M-2 {-h} L3 {-h-7} H{w-3} L{w+2} {-h}Z" fill="{INK}"/>'+T(w/2,-h-1.4,"McDonald's",5.6,SANS,800,.85,fit=w-8)
            +''.join(f'<rect x="{4+k*11}" y="{-h+4}" width="8" height="10" fill="{LT(.33)}"/>' for k in range(int((w-6)/11)))
            +f'<path d="M-10 0 V-40" stroke="{INK}" stroke-width="2.4"/><rect x="-24" y="-62" width="28" height="22" rx="2" fill="{SIGN}" stroke="{LT(.4)}" stroke-width=".6"/><path d="M-19 -43 V-52 C-19 -60 -13 -60 -11.6 -52 L-10 -46 L-8.4 -52 C-7 -60 -1 -60 -1 -52 V-43" stroke="{LT(.8)}" stroke-width="2.2" fill="none"/>')
def farmstead(X,s,flip=False):
    out=[]
    x,y=pt(X,s)
    out.append(building(X+70 if not flip else X-110,s,40,28,12,f_house2(40,28,12),'side',12))
    out.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({s*.5:.3f})">{barn(0,0)}{silo(-82 if flip else 82,0,100,11)}</g>')
    for k in range(3): out.append(tree(X+(-40 if not flip else 40)-k*14*(1 if not flip else -1),s+.01,11,'maple'))
    return ''.join(out)
FARMS={1:[(150,False),(1450,True)],2:[(110,False),(1490,True)],3:[(70,False),(1520,True)],4:[(40,False)]}
rowdraw=[]
for i,s in enumerate(rowbase):
    avoid=[(-MAINW-6,MAINW+6)]+[(X-16,X+16) for X in SIDEX]
    items=[]
    for X0,lst in downtown.get(i,[]):
        X=X0
        for name,w,h,size,fam,kw in lst:
            items.append((X,w,'shop',(name,h,size,fam,kw))); X+=w+.8
        avoid.append((X0-2,X+2))
    for X0,kind,w,h in civic.get(i,[]):
        items.append((X0,w,kind,h)); avoid.append((X0-(86 if kind=='timmies' else 6),X0+w+(30 if kind in ('petro','timmies') else 6)))
    for xs_,flip in FARMS.get(i,[]): items.append(((xs_-800)/s,0,'farm',flip))
    hw=cluster_hw(s)-14
    rng=(-hw/s,hw/s)
    for X0,w in row_lots(s,avoid,rng,(36,40,44,48,52,58)):
        if X0+w>rng[1]: continue
        if i==0: items.append((X0,w,'tiny',None))
        else: items.append((X0,w,'apt' if random.random()<.07 and i>1 else 'house',None))
    rowdraw.append((s,items))

# traffic on the east-west town streets: keep to the right-hand lane, stop at Main St, then carry on
def street_cars(k):
    s=STREETS[k]; y=yz(s); t=st_half(s)
    out=[]
    sc_=s*.95
    # stop signs on the sidewalk at the corner where each direction stops: eastbound on the near side, westbound far side
    stop_sign=lambda X,q: f'<g transform="translate({pt(X,q)[0]:.1f} {yz(q):.1f}) scale({s:.3f})"><path d="M0 0 V-16" stroke="{INK}" stroke-width="1"/><path d="M-2.4 -22 h4.8 l1.7 1.7 v4.8 l-1.7 1.7 h-4.8 l-1.7 -1.7 v-4.8z" fill="{LT(.6)}"/></g>'
    far_sign=stop_sign(MAINW+4,s-t/K-.006); near_sign=stop_sign(-MAINW-4,s+t/K+.006)
    out.append(far_sign)
    for d in (1,-1):
        kind=random.choice(('sedan','suv','van','pickup','sedan'))
        ly=y+t*.55 if d==1 else y-t*.2
        stop=(800-(MAINW+5)*s-31*VS*sc_) if d==1 else (800+(MAINW+5)*s+31*VS*sc_)
        start=-150 if d==1 else 1750; end=1750 if d==1 else -150
        dur=random.choice((30,34,38)); v=110
        t1=abs(stop-start)/v; t2=t1+2.2; t3=t2+abs(end-stop)/v
        pts=[(start,ly),(stop,ly),(stop,ly),(end,ly),(end,ly)]; ts=[0,t1,t2,min(t3,dur),dur]
        svg=side(kind) if d==1 else flipped(side(kind))
        out.append(mover(pts,[sc_]*5,ts,dur,f'{-random.uniform(0,dur):.1f}',[(svg,None)]))
    out.append(near_sign)
    return ''.join(out)
for ri,(s,items) in enumerate(rowdraw):
    if ri==3: A(f'<rect x="0" y="505" width="1600" height="{yz(s)-505:.1f}" fill="url(#hzT)"/>')
    if ri==2:   # Waterdown water tower: in the block between the second and third streets, clear of the side roads and the McDonald's sign
        wx,wy=pt(-440,.33); A(rim(far_wt(wx,wy,1.02,'WATERDOWN')))
    items.sort(key=lambda it: -abs(it[0]+it[1]/2))
    for X0,w,kind,meta in items:
        if kind=='tiny':
            x,y=pt(X0,s); ww=w*s; hh=random.choice((22,28,32))*s; rh=random.choice((9,12))*s
            A(f'<path d="M{x:.1f} {y:.1f} v{-hh:.1f} l{ww/2:.1f} {-rh:.1f} l{ww/2:.1f} {rh:.1f} v{hh:.1f}z" fill="{DARK}"/>'+''.join(f'<rect x="{x+ww*(.15+.4*k):.1f}" y="{y-hh*.7:.1f}" width="{ww*.18:.1f}" height="{hh*.3:.1f}" fill="{LT(.3)}"/>' for k in range(2) if random.random()<.6))
            if random.random()<.6: A(f'<circle cx="{x+ww+2*s:.1f}" cy="{y-10*s:.1f}" r="{random.uniform(6,10)*s:.1f}" fill="#33220f"/>')
        elif kind=='farm': A(farmstead(X0,s,meta))
        elif kind=='house': A(house_any(X0,s,w)); A(yard(X0,s,w))
        elif kind=='apt': A(building(X0,s,w*1.3,48,40,f_apartment(w*1.3,48),'flat'))
        elif kind=='shop':
            name,h,size,fam,kw=meta
            A(building(X0,s,w,h,38,f_shop(w,h,name,size,fam,**kw),'flat'))
        elif kind=='townhall': A(building(X0,s,w,meta,46,f_townhall(w,meta),'flat'))
        elif kind=='carnegie': A(building(X0,s,w,meta,40,f_carnegie(w,meta),'flat'))
        elif kind=='museum': A(building(X0,s,w,meta,36,f_museum(w,meta),'side',10))
        elif kind=='mcd': A(building(X0,s,w,meta,24,f_mcd(w,meta),'flat'))
        elif kind=='timmies':
            A(building(X0,s,w,meta,24,f_timmies(w,meta),'flat'))
            for k in range(3):
                x,y=pt(X0-14-k*24,s+.012); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s*.9:.3f})"><g class="inch" style="animation-delay:{-k*1.5}s">{flipped(side(("sedan","suv","van")[k]))}</g></g>')
        elif kind=='shoppers': A(rim(building(X0,s,w,meta,30,f_shoppers(w,meta),'flat',roof_extra=hvac(X0,s,meta,(60,90,120),14))))
        elif kind=='petro': A(f'<g transform="translate({pt(X0,s)[0]:.1f} {pt(X0,s)[1]:.1f}) scale({s:.3f})">{f_petro(w)}</g>'); x,y=pt(X0+50,s+.01); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">{side("pickup")}</g>')
        elif kind=='freshco':
            sF=s+.012
            A(rim(building(X0,sF,w,meta,30,f_freshco(w,meta),'flat',roof_extra=hvac(X0,sF,meta,(22,48,250,276),14))))
        elif kind=='ctire':
            sF=s+.012
            A(rim(building(X0,sF,w,meta,30,f_ctire(w,meta),'flat',roof_extra=hvac(X0,sF,meta,(20,46,200,226,252,278),14))))
        elif kind=='walmart':
            sF=s+.012
            A(rim(building(X0,sF,w,meta,34,f_walmart(w,meta),'flat',roof_extra=hvac(X0,sF,meta,(30,60,150,180,260,290),14))))
        elif kind=='timfront':
            sF=s+.034
            A(rim(building(X0,sF,w,meta,26,f_timmies(w,meta),'flat',roof_extra=hvac(X0,sF,meta,(20,44),10))))
            for k in range(4):
                x,y=pt(X0-16-k*24,sF+.012); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({sF*.86:.3f})"><g class="inch" style="animation-delay:{-k*1.5}s">{flipped(side(("sedan","suv","van","pickup")[k]))}</g></g>')
        elif kind=='timpad':
            sF=s+.03
            A(rim(building(X0,sF,w,meta,20,f_timpad(w,meta),'flat',roof_extra=hvac(X0,sF,meta,(26,),10))))
            for k in range(4):
                x,y=pt(X0+w+12-k*22,sF+.016); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({sF*.82:.3f})"><g class="inch" style="animation-delay:{-k*1.5}s">{flipped(side(("sedan","suv","van","pickup")[k]))}</g></g>')
        elif kind=='church':
            A(building(X0,s,w,meta,60,f_church(w,meta,24),'front',24))
            tx=X0+w+2; A(building(tx,s,14,62,14,f'<rect x="0" y="-62" width="14" height="62" fill="{DARK}"/>'+bricks(0,-62,14,62,3.6)+f'<circle cx="7" cy="-50" r="3.6" fill="{LT(.5)}"/><path d="M7 -50 v-2.6 M7 -50 l2 1" stroke="{INK}" stroke-width=".6"/><path d="M4 -40 v-5 a3 3 0 0 1 6 0 v5z" fill="{INK}"/><path d="M-1 -62 L7 -108 L15 -62Z" fill="{ROOF}"/><path d="M7 -108 v-8 M4 -113 h6" stroke="{LT(.55)}" stroke-width=".9"/>','flat',side_extra='none'))
        elif kind=='school':
            A(building(X0,s,w,meta,70,f_school(w,meta),'flat',roof_extra=''.join(f'<rect x="{pt(X0+20+k*30,back(s,30),meta)[0]:.1f}" y="{pt(X0+20+k*30,back(s,30),meta)[1]-4*s:.1f}" width="{8*s:.1f}" height="{4*s:.1f}" fill="{SIL}"/>' for k in range(4))))
            fx,fy=pt(X0-8,s); A(f'<g transform="translate({fx:.1f} {fy:.1f}) scale({s:.3f})"><path d="M0 0 V-62" stroke="{LT(.45)}" stroke-width="1"/><g class="wave"><path d="M0 -61 h18 v9 h-18z" fill="{LT(.55)}"/><path d="M0 -61 h4.5 v9 h-4.5z M13.5 -61 h4.5 v9 h-4.5z" fill="{SIL}"/><path d="M9 -59 l1.3 2.4 l1.8 -.9 l-.5 3 l-2.6 .9 l-2.6 -.9 l-.5 -3 l1.8 .9z" fill="{SIL}"/></g></g>')
    # parking in front of the big stores
    if ri==4:
        for X0,X1 in ((-520,-160),(60,420),(460,820)):
            for k in range(5):
                Xp=X0+(X1-X0)*(k+.5)/5; x,y=pt(Xp,s+.034)
                A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})"><path d="M0 0 V-58" stroke="{INK}" stroke-width=".9"/><path d="M-9 -58 H9" stroke="{INK}" stroke-width=".9"/><path d="M-12 -59.4 h6 v2.6 h-6z M6 -59.4 h6 v2.6 h-6z" fill="{INK}"/><path d="M-11.4 -56.8 h4.8 M6.6 -56.8 h4.8" stroke="{LT(.8)}" stroke-width=".9"/>'
                  +(f'<g class="wave"><rect x="1" y="-50" width="5" height="11" fill="{LT(.35)}"/><path d="M1 -47 h5" stroke="{SIL}" stroke-width=".5"/></g>' if k%2==0 else '')+f'<path d="M-3 0 h6 v-3 h-6z" fill="{LT(.3)}"/></g>')
            for fr in (.42,.78):
                x,y=pt(X0+(X1-X0)*fr,s+.03)
                A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s*1.2:.3f})"><path d="M-10 0 V-7 H10 V0 M-10 -3.5 H10" stroke="{LT(.4)}" stroke-width=".8" fill="none"/><rect x="-10" y="-11" width="20" height="3" fill="{SIGN}"/>'+T(0,-8.8,'CARTS',2.2,SANS,800,.6)+''.join(f'<path d="M{-8+i*3} -1 l1 -4 h4 l-1 3 h-4" stroke="{LT(.4)}" stroke-width=".5" fill="none"/>' for i in range(5))+'</g>')
            x,y=pt(X0+(X1-X0)*.3,s+.03); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})"><path d="M-14 0 h28 v-2 h-28z" fill="{LT(.25)}"/></g>'+tree(X0+(X1-X0)*.3,s+.03,6,'maple'))
            for k in range(12):
                if random.random()<.7:
                    x,y=pt(X0+(X1-X0)*(k+.5)/12,s+.024); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s*.9:.3f})">{car_front(random.choice(("sedan","suv","pickup","van")),random.random()<.5)}</g>')
    y=yz(s)+2*s
    hw=cluster_hw(s)
    A(f'<path d="M{800-hw:.0f} {y:.1f} H{800+hw:.0f}" stroke="{LT(.12)}" stroke-width="{1.6*s:.2f}"/>')
    # people on this sidewalk, then the street in front of it
    if ri<len(DRAWN): A(street_cars(ri))

# highway north verge: a subdivision backs onto the highway behind an acoustic wall
A(f'<rect x="0" y="{yz(.86):.1f}" width="1600" height="{R0-yz(.86):.1f}" fill="#3e2a14"/>')
def f_rear(w,h):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{PALE}"/>'+siding(0,-h,w,h,2)]
    g.append(W_(w*.15,-h+4,w*.22,h*.24,None,1)+W_(w*.6,-h+4,w*.22,h*.24,None,1))
    g.append(f'<rect x="{w*.15:.1f}" y="-13" width="{w*.34:.1f}" height="12" fill="{LT(.3)}"/><path d="M{w*.32:.1f} -13 v12" stroke="{SIL}" stroke-width=".6"/>')
    g.append(f'<rect x="{w*.66:.1f}" y="-9" width="4" height="3" fill="{SIL}"/><path d="M{w*.7:.1f} {-h} v{h}" stroke="{LT(.12)}" stroke-width=".5"/>')
    return ''.join(g)
def f_condo(w,h,fl):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h}" fill="{PALE}"/>',f'<rect x="{w*.62:.1f}" y="{-h}" width="{w*.38:.1f}" height="{h}" fill="{SIL}"/>']
    fh=h/fl
    for i in range(fl):
        y=-h+i*fh+2
        g.append(f'<rect x="2" y="{y:.1f}" width="{w-4}" height="{fh-4.4:.1f}" fill="{LT(.28) if random.random()<.5 else INK}"/>'+'<path d="'+' '.join(f'M{x:.1f} {y:.1f} v{fh-4.4:.1f}' for x in [2+j*(w-4)/6 for j in range(1,6)])+f'" stroke="{SIL}" stroke-width=".5"/>')
        g.append(f'<rect x="{w*.1:.1f}" y="{y+fh-4.6:.1f}" width="{w*.4:.1f}" height="2.6" fill="none" stroke="{LT(.55)}" stroke-width=".5"/><path d="M0 {y+fh-2:.1f} h{w}" stroke="{LT(.3)}" stroke-width=".8"/>')
    g.append(f'<rect x="{w*.2:.1f}" y="{-h-6}" width="{w*.3:.1f}" height="6" fill="{SIL}"/><path d="M-1 {-h} h{w+2}" stroke="{LT(.4)}" stroke-width="1"/>')
    return ''.join(g)
A(rim(building(-742,.79,58,78,12,f_condo(58,78,6),'flat',side_extra='none')))
A(rim(building(694,.79,52,64,12,f_condo(52,64,5),'flat',side_extra='none')))
sv=.835; hw=cluster_hw(sv)-20
X=-hw/sv
while X< hw/sv-40:
    if abs(X+20)<70: X+=46; continue
    if int(X)%3==0:
        A(building(X,sv,40,20,30,f_rear(40,20),'front',14))
    else:
        A(building(X,sv,40,20,30,f_rear(40,20),'side',10))
    cx_,cy_=pt(X+(30 if int(X)%2 else 9),back(sv,10),27); A(f'<rect x="{cx_:.1f}" y="{cy_-9*sv:.1f}" width="{4*sv:.1f}" height="{9*sv:.1f}" fill="{BRICK}" stroke="{LT(.15)}" stroke-width=".4"/><rect x="{cx_-.6:.1f}" y="{cy_-10*sv:.1f}" width="{5.2*sv:.1f}" height="{1.4*sv:.1f}" fill="{INK}"/>')
    X+=46
sw=.856; hw=cluster_hw(sw)
for side_ in (-1,1):
    X0,X1=(-hw/sw,-MAINW-14) if side_<0 else (MAINW+14,hw/sw)
    a_=pt(X0,sw); b_=pt(X1,sw)
    for x in [a_[0]+20+k*58 for k in range(int((b_[0]-a_[0]-20)/58)+1)]:
        A(f'<path d="M{x:.1f} {a_[1]-4:.1f} V{a_[1]-34:.1f} q0 -3 6 -3 h4" stroke="{INK}" stroke-width="1" fill="none"/><path d="M{x+8:.1f} {a_[1]-38:.1f} h6 l-1 2 h-4z" fill="{INK}"/><path d="M{x+9:.1f} {a_[1]-35.6:.1f} h4" stroke="{LT(.75)}" stroke-width=".9"/>'+halo(x+11,a_[1]-35.4,9)+halo(x+11,a_[1]-1,15,4,.45))
    A(f'<rect x="{a_[0]:.1f}" y="{a_[1]-19*sw:.1f}" width="{b_[0]-a_[0]:.1f}" height="{19*sw:.1f}" fill="#5a4222"/>')
    A('<path d="'+' '.join(f'M{x:.1f} {a_[1]-20*sw:.1f} v{20*sw:.1f}' for x in [a_[0]+k*17 for k in range(int((b_[0]-a_[0])/17)+1)])+f'" stroke="{SIL}" stroke-width="1.6"/>')
    A(f'<path d="M{a_[0]:.1f} {a_[1]-19*sw:.1f} H{b_[0]:.1f} M{a_[0]:.1f} {a_[1]-12.5*sw:.1f} H{b_[0]:.1f} M{a_[0]:.1f} {a_[1]-6*sw:.1f} H{b_[0]:.1f}" stroke="{LT(.16)}" stroke-width=".6"/>')
    A(bushes([''.join(f'<circle cx="{x:.1f}" cy="{a_[1]-1:.1f}" r="{random.uniform(2,3.6):.1f}"/>' for x in [a_[0]+k*5 for k in range(int((b_[0]-a_[0])/5))] if random.random()<.6)]))
for X in range(-1400,1400,60):
    x,_=pt(X,.87)
    if abs(x-800)<cluster_hw(.87): continue
    if random.random()<.6: A(tree(X+random.uniform(-10,10),.87,8,random.choice(('maple','spruce'))))
x,y=pt(120,.88)
A(f'<g transform="translate({x:.1f} {y:.1f}) scale(.9)"><path d="M-22 0 V-12 M22 0 V-12" stroke="{INK}" stroke-width="2"/><rect x="-30" y="-36" width="60" height="24" rx="2" fill="{SIGN}" stroke="{LT(.5)}" stroke-width=".8"/>'+T(0,-29,'Welcome to',4,SERIF,700,.7,fit=50)+T(0,-20.5,'WATERDOWN',7,SERIF,800,.9,ls=.6,fit=52)+T(0,-15,'CITY OF HAMILTON',2.6,SANS,700,.6,ls=.5,fit=50)+'</g>')

# ---------------- south of the highway: open farmland ----------------
A(f'<rect x="0" y="{R1}" width="1600" height="{1000-R1}" fill="#402b14"/>')
cells,hd=field_cells([1.16,1.45,1.9,2.7],240,1500)
A(''.join(cells))
A(bushes([''.join(sum([[f'<circle cx="{pt(X,1/(1/s0+(1/s1-1/s0)*k/22))[0]:.1f}" cy="{pt(X,1/(1/s0+(1/s1-1/s0)*k/22))[1]-5*s0:.1f}" r="{random.uniform(3,4.5)*(1/(1/s0+(1/s1-1/s0)*k/22)):.1f}"/>' for k in range(23)] for X,s0,s1 in hd if abs(X)>80 and s1<1.5],[]))]))
A(f'<rect x="0" y="{R1}" width="1600" height="{1000-R1}" fill="url(#gF)"/>')
A(f'<rect x="0" y="{R1}" width="1600" height="7" fill="#4a3318"/>')
A(f'<path d="'+' '.join(f'M{random.uniform(0,1600):.0f} {random.uniform(R1+1,R1+6):.1f} h1.2' for _ in range(240))+f'" stroke="{LT(.2)}" stroke-width="1"/>')
A(poly([pt(-MAINW,hwy_s1),pt(MAINW,hwy_s1),pt(MAINW,2.7),pt(-MAINW,2.7)],'#2e2010')); A(ns_road(0,MAINW,hwy_s1,2.7,'url(#gR)'))
A(f'<path d="M{P([pt(-.6,hwy_s1+.07),pt(-.6,2.7)])} M{P([pt(.6,hwy_s1+.07),pt(.6,2.7)])}" stroke="{LT(.5)}" stroke-width=".7"/><path d="M{P([pt(-MAINW+1,hwy_s1+.06),pt(-MAINW+1,2.7)])} M{P([pt(MAINW-1,hwy_s1+.06),pt(MAINW-1,2.7)])}" stroke="{LT(.32)}" stroke-width=".7"/>')
for s0,s1 in ((hwy_s1+.012,hwy_s1+.06),):
    for k in range(9):
        X=-MAINW+3+k*5.6
        A(poly([pt(X,s0),pt(X+3,s0),pt(X+3,s1),pt(X,s1)],LT(.4)))
A(f'<path d="M{P([pt(0,hwy_s1+.07),pt(MAINW,hwy_s1+.07)])}" stroke="{LT(.6)}" stroke-width="1.6"/>')
A(f'<path d="M{P([pt(-MAINW-4,1.1),pt(-MAINW-4,2.7)])} M{P([pt(MAINW+4,1.1),pt(MAINW+4,2.7)])}" stroke="{LT(.12)}" stroke-width="2"/>')

# the highway itself
A(f'<rect x="0" y="{R0}" width="1600" height="{R1-R0}" fill="#2e2010"/>')
A(f'<rect x="0" y="{R0}" width="1600" height="{R1-R0}" fill="url(#gR)"/><path d="M0 {R0+.8} H1600 M0 {R1-.6} H1600" stroke="{SHADE}" stroke-opacity=".5" stroke-width="2"/>')
A(f'<ellipse cx="800" cy="{R0+6}" rx="620" ry="5" fill="url(#wet)"/><ellipse cx="800" cy="{R1-6}" rx="720" ry="6" fill="url(#wet)"/>')   # damp edges catching the low sun
A(f'<path d="M0 {R0+2} H1600 M0 {R1-2} H1600" stroke="{LT(.5)}" stroke-width="1"/>')
xL,_=pt(-MAINW,1); xR,_=pt(MAINW,1)
A(f'<path d="M0 {(R0+R1)/2-1} H{xL-20:.0f} M{xR+20:.0f} {(R0+R1)/2-1} H1600 M0 {(R0+R1)/2+1} H{xL-20:.0f} M{xR+20:.0f} {(R0+R1)/2+1} H1600" stroke="{LT(.55)}" stroke-width=".8"/>')
# main crossroad continues through + crosswalks + stop bars
A(poly([pt(-MAINW,hwy_s0),pt(MAINW,hwy_s0),pt(MAINW,hwy_s1),pt(-MAINW,hwy_s1)],'#2e2010')); A(ns_road(0,MAINW,hwy_s0,hwy_s1,'url(#gR)'))
for s0,s1 in ((hwy_s0-.05,hwy_s0-.012),(hwy_s1+.012,hwy_s1+.06)):
    for k in range(9):
        X=-MAINW+3+k*5.6
        A(poly([pt(X,s0),pt(X+3,s0),pt(X+3,s1),pt(X,s1)],LT(.4)))
for X0,X1,sb in ((-MAINW,0,hwy_s0-.06),(0,MAINW,hwy_s1+.07)):
    A(f'<path d="M{P([pt(X0,sb),pt(X1,sb)])}" stroke="{LT(.6)}" stroke-width="1.6"/>')
for k in range(-30,30):  # crosswalks across the highway, either side of intersection
    pass
for xs_ in (xL-14,xR+4):
    A(''.join(f'<rect x="{xs_:.1f}" y="{R0+3+i*4.6:.1f}" width="10" height="2.4" fill="{LT(.38)}"/>' for i in range(10)))
# centre line of the crossroad (double yellow, in tone) and lane edges
A(f'<path d="M{P([pt(-.6,.12),pt(-.6,.70)])} M{P([pt(.6,.12),pt(.6,.70)])}" stroke="{LT(.5)}" stroke-width=".7"/>')
A(f'<path d="M{P([pt(-MAINW+1,.12),pt(-MAINW+1,hwy_s0-.05)])} M{P([pt(MAINW-1,.12),pt(MAINW-1,hwy_s0-.05)])} M{P([pt(-MAINW+1,hwy_s1+.06),pt(-MAINW+1,2.6)])} M{P([pt(MAINW-1,hwy_s1+.06),pt(MAINW-1,2.6)])}" stroke="{LT(.32)}" stroke-width=".7"/>')
# stop bars on the highway lanes ahead of the zebra crossings
A(f'<path d="M{xL-18:.1f} {(R0+R1)/2+2:.1f} V{R1-3} M{xR+18:.1f} {R0+3} V{(R0+R1)/2-2:.1f}" stroke="{LT(.62)}" stroke-width="2.4"/>')
# right-turn slip lanes with triangular channelizing islands and hazard markers at the four corners
NEAR=[]
def island(pts_,mk):
    g=poly(pts_,LT(.24),f' stroke="{LT(.55)}" stroke-width=".8"')
    x,y=mk
    g+=f'<g transform="translate({x:.1f} {y:.1f})"><path d="M0 0 V-9" stroke="{INK}" stroke-width="1"/><rect x="-2.2" y="-15" width="4.4" height="7" fill="{LT(.8)}" stroke="{INK}" stroke-width=".4"/><path d="M-2.2 -10 l4.4 -3 M-2.2 -13 l3 -2 M-1 -8 l3.2 -2.2" stroke="{INK}" stroke-width=".9"/></g>'
    return g
for sx in (-1,1):
    # south corners (near the viewer): slip lane curves from highway onto the crossroad
    xe=pt(sx*MAINW,hwy_s1+.1)[0]; y0=R1+2
    NEAR.append(island([(xe+sx*8,y0+3),(xe+sx*40,y0+3),(xe+sx*9,yz(hwy_s1+.1))],(xe+sx*14,y0+8)))
    # north corners (far side): smaller
    xn=pt(sx*MAINW,hwy_s0-.06)[0]
    A(island([(xn+sx*5,R0-3),(xn+sx*26,R0-3),(xn+sx*5,yz(hwy_s0-.09))],(xn+sx*9,R0-4)))
# W-beam guardrails with reflector posts along the shoulders approaching the intersection
def guardrail(x0,x1,y,k=1):
    g=f'<path d="M{x0} {y-6*k:.1f} H{x1}" stroke="{LT(.55)}" stroke-width="{2.4*k:.1f}"/><path d="M{x0} {y-6.6*k:.1f} H{x1}" stroke="{SIL}" stroke-width="{.5*k:.1f}"/>'
    g+=''.join(f'<path d="M{x:.1f} {y:.1f} V{y-7*k:.1f}" stroke="{INK}" stroke-width="{1.4*k:.1f}"/><rect x="{x-.8*k:.1f}" y="{y-6.9*k:.1f}" width="{1.6*k:.1f}" height="{1.6*k:.1f}" fill="{LT(.9)}"/>' for x in range(int(min(x0,x1)),int(max(x0,x1))+1,int(16*k)))
    return g
A(guardrail(xL-320,xL-80,R1+12,1.2)+guardrail(xR+80,xR+320,R1+12,1.2))
for sx in (-1,1):
    a_,b_=pt(sx*(MAINW+7),hwy_s1+.025),pt(sx*(MAINW+7),1.3)   # starts on the verge, clear of the highway lanes
    NEAR.append(f'<path d="M{a_[0]:.1f} {a_[1]-7:.1f} L{b_[0]:.1f} {b_[1]-8:.1f}" stroke="{LT(.55)}" stroke-width="2.6"/>'+''.join(f'<path d="M{pt(sx*(MAINW+7),q)[0]:.1f} {yz(q):.1f} v{-8*q:.1f}" stroke="{INK}" stroke-width="1.4"/><rect x="{pt(sx*(MAINW+7),q)[0]-.9:.1f}" y="{yz(q)-8*q:.1f}" width="1.8" height="1.8" fill="{LT(.9)}"/>' for q in (1.145,1.185,1.225,1.265,1.3)))
# left-turn arrows
# painted for the driver: southbound ones (far side, left of the median) read upside down to us
BAYX=(MED+BAY)/2
for X,s_,d in ((-BAYX,.75,-1),(-BAYX,.79,-1),(BAYX,1.24,1),(BAYX,1.3,1)):
    x,y=pt(X,s_); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s_*d*.7:.2f} {s_*.32*d:.2f})"><path d="M0 0 V-10 Q0 -14 -4 -14 H-7 M-5 -17 L-8 -14 L-5 -11" stroke="{LT(.7)}" stroke-width="1.8" fill="none"/></g>')
for X,s_,d in ((-LANE,.77,-1),(LANE,1.27,1)):   # straight-through arrows in the through lanes
    x,y=pt(X,s_); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s_*d*.7:.2f} {s_*.32*d:.2f})"><path d="M0 0 V-14 M-3 -11 L0 -15 L3 -11" stroke="{LT(.7)}" stroke-width="1.8" fill="none"/></g>')


hw86=cluster_hw(.88)
A(f'<rect x="{800-hw86:.0f}" y="{R0-4}" width="{2*hw86:.0f}" height="4" fill="{LT(.18)}"/><path d="M{800-hw86:.0f} {R0} H{800+hw86:.0f}" stroke="{LT(.45)}" stroke-width="1"/>')
A(f'<path d="'+' '.join(f'M{x:.0f} {R0-random.uniform(1,4):.1f} h1.2' for x in [random.uniform(0,800-hw86) for _ in range(40)]+[random.uniform(800+hw86,1600) for _ in range(40)])+f'" stroke="{LT(.2)}" stroke-width="1"/>')
# raised concrete medians on the crossroad, both approaches
for s0,s1 in ((.70,hwy_s0-.075),(hwy_s1+.085,1.32)):
    A(poly([pt(-2.6,s0),pt(2.6,s0),pt(2.6,s1),pt(-2.6,s1)],LT(.22)))
    A(f'<path d="M{P([pt(-2.6,s0),pt(-2.6,s1)])} M{P([pt(2.6,s0),pt(2.6,s1)])}" stroke="{LT(.5)}" stroke-width=".6"/>')
# left-turn bays: dashed lane lines beside the median, and on the highway approaches
A(f'<path d="M{P([pt(-BAY,.70),pt(-BAY,hwy_s0-.06)])} M{P([pt(BAY,hwy_s1+.07),pt(BAY,1.32)])}" stroke="{LT(.45)}" stroke-width=".7" stroke-dasharray="4 4"/>')
yc=(R0+R1)/2
A(f'<path d="M{xL-180:.0f} {yc+8} H{xL-16:.0f} M{xR+16:.0f} {yc-8} H{xR+180:.0f}" stroke="{LT(.45)}" stroke-width=".8" stroke-dasharray="9 7"/>')
for x0,y0,d in ((xL-60,yc+4,1),(xR+60,yc-4,-1)):
    A(f'<g transform="translate({x0:.0f} {y0}) scale({d} {.5*d})"><path d="M-10 0 H6 M2 -4 L6 0 L2 4 M-2 0 V-8" stroke="{LT(.45)}" stroke-width="1.4" fill="none"/></g>')

SH=[]; SF=[]
# ---- traffic signals (SMIL, shared 24 s cycle) ----
# Highway: green 0-12, amber 12-14, red 14-24.  Crossroad: red 0-14, green 14-22, amber 22-24.
def lamp(cx,cy,r,on):  # on = list of (t0,t1) intervals lit within CYC
    ts=[0]; vals=[]
    pts=sorted(set([0]+[a for a,b in on]+[b for a,b in on]))
    for t in pts:
        if t>=CYC: continue
        v=any(a<=t<b for a,b in on)
        vals.append((t,LT(.95) if v else '#1a1108'))
    on_=[(t_,int(v!='#1a1108')) for t_,v in vals]
    glow=f'<circle cx="{cx}" cy="{cy}" r="{r*4.2:.1f}" fill="url(#gl)" opacity="{on_[0][1]}"><animate attributeName="opacity" begin="0s" dur="{CYC}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt([t_ for t_,_ in on_],CYC)}" values="{";".join(str(v) for _,v in on_)}"/></circle>'
    return glow+f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{vals[0][1]}"><animate attributeName="fill" begin="0s" dur="{CYC}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt([t for t,_ in vals],CYC)}" values="{";".join(v for _,v in vals)}"/></circle>'
def signal_head(x,y,s,phase):  # phase 'hwy' or 'cross'; face seen head-on
    on = {'hwy':[(14,24)],'cross':[(0,14)]}[phase], {'hwy':[(12,14)],'cross':[(22,24)]}[phase], {'hwy':[(0,12)],'cross':[(14,22)]}[phase]
    g=f'<rect x="-3.4" y="-1" width="6.8" height="20" rx="1.4" fill="{INK}" stroke="{LT(.3)}" stroke-width=".4"/>'
    g+=lamp(0,3,2.1,on[0])+lamp(0,9,2.1,on[1])+lamp(0,15,2.1,on[2])
    g+=''.join(f'<path d="M-3 {yy-2.6} h6" stroke="{INK}" stroke-width="1.2"/>' for yy in (3,9,15))
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">{g}</g>'
def signal_back(x,y,s):  # a head facing away from us: plain housing and backplate, no lamps
    g=f'<rect x="-3.4" y="-1" width="6.8" height="20" rx="1.4" fill="{INK}" stroke="{LT(.22)}" stroke-width=".4"/><path d="M-2 4 h4 M-2 10 h4 M-2 16 h4" stroke="{LT(.1)}" stroke-width=".5"/><path d="M0 -1 v-2" stroke="{INK}" stroke-width="1"/>'
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">{g}</g>'
def signal_profile(x,y,s,phase,face):  # side-on head for the highway; visors point at the traffic it serves
    on = {'hwy':[(14,24)],'cross':[(0,14)]}[phase], {'hwy':[(12,14)],'cross':[(22,24)]}[phase], {'hwy':[(0,12)],'cross':[(14,22)]}[phase]
    g=f'<rect x="-1.6" y="-1" width="3.2" height="20" rx=".8" fill="{INK}" stroke="{LT(.25)}" stroke-width=".35"/>'
    for k,yy in enumerate((3,9,15)):
        g+=f'<path d="M{face*1.6} {yy-2.4} l{face*2.6} -.6 v1" stroke="{INK}" stroke-width=".9" fill="none"/>'
        g+=lamp(face*1.7,yy,.9,on[k]).replace('<circle','<circle')
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f})">{g}</g>'
# far-right mast: heads hang over the northbound lanes and face us (northbound drivers look at them)
# near-left mast: heads hang over the southbound lanes and face away from us
A('@@SH@@')
A('@@L1@@')
for X,s_,arm,heads,facing in ((MAINW+6,hwy_s0-.02,-1,(LANE,BAYX),True),(-MAINW-6,hwy_s1+.03,1,(-LANE,-BAYX),False)):
    x,y=pt(X,s_); L=48; SH.append(pole_shadow(x,y,2.6*s_,64))
    if not facing: A('@@H@@')
    A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s_:.3f})"><path d="M0 0 V-64 H{arm*L}" stroke="{INK}" stroke-width="2.2" fill="none"/><path d="M0 -58 L{arm*16} -64" stroke="{INK}" stroke-width="1"/><rect x="-2.4" y="-30" width="4.8" height="7" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".3"/><path d="M-1.4 -27 l1.4 -2 l1.4 2 M0 -29 v4" stroke="{LT(.7)}" stroke-width=".5" fill="none"/></g>')
    for Xh in heads:
        hx=pt(Xh,s_)[0]
        A(signal_head(hx,y-64*s_,s_,'cross') if facing else signal_back(hx,y-64*s_,s_))
    # side-on head on the pole for the highway: far-right corner serves westbound (traffic from the right), near-left serves eastbound
    A(signal_profile(x,y-46*s_,s_*.8,'hwy',1 if facing else -1))
A(''.join(NEAR))   # near-verge islands and rails: in front of the highway traffic
# street name blade signs
x,y=pt(MAINW+8,hwy_s0-.06); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(.8)"><path d="M0 0 V-40" stroke="{INK}" stroke-width="1.4"/><rect x="-1" y="-44" width="40" height="7" fill="{SIGN}" stroke="{LT(.4)}" stroke-width=".5"/>'+T(19,-38.8,'Dundas St',5,SANS,700,.85,fit=36)+f'<rect x="1" y="-36" width="30" height="7" fill="{SIGN}" stroke="{LT(.4)}" stroke-width=".5"/>'+T(16,-30.8,'Hwy 6',5,SANS,700,.85,fit=26)+'</g>')
# King's Highway shield + distance sign + speed sign on south verge
def hwy_shield(x,b,s=1):
    g=(f'<path d="M0 0 V-30" stroke="{INK}" stroke-width="1.6"/><path d="M-11 -44 h22 v12 c0 6 -6 10 -11 12 c-5 -2 -11 -6 -11 -12z" fill="{LT(.75)}" stroke="{INK}" stroke-width=".8"/>'
       f'<path d="M-7 -48 l2 4 l5 -3 l5 3 l2 -4 l-3 -1 l-4 1.6 l-4 -1.6z" fill="{LT(.75)}" stroke="{INK}" stroke-width=".6"/>'+T(0,-30,'6',13,SERIF,800,fill=INK)+T(0,-44.6,"KING'S HIGHWAY",2.2,SANS,700,fill=INK,fit=19))
    return f'<g transform="translate({x} {b}) scale({s})">{g}</g>'
SF.extend(pole_shadow(x_,y_,w_,h_,.7) for x_,y_,w_,h_ in ((545,R1+34,9,30),(1430,R1+34,9,30),(1309,R1+44,46,30),(180,R1+30,12,26))); A(hwy_shield(545,R1+34)); A(hwy_shield(1430,R1+34))
A(f'<path d="M1288 {R1+44} V{R1+20} M1330 {R1+44} V{R1+20}" stroke="{INK}" stroke-width="1.6"/><rect x="1280" y="{R1-2}" width="58" height="25" fill="{SIGN}" stroke="{LT(.5)}" stroke-width=".8"/>'
  +T(1285,R1+8,'Waterdown',6.2,SANS,700,.85,'start',fit=36)+T(1333,R1+8,'2',6.2,SANS,700,.85,'end')+T(1285,R1+18,'Hamilton',6.2,SANS,700,.85,'start',fit=36)+T(1333,R1+18,'15',6.2,SANS,700,.85,'end'))
A(f'<path d="M180 {R1+30} V{R1+12}" stroke="{INK}" stroke-width="1.4"/><rect x="171" y="{R1-10}" width="18" height="22" fill="{LT(.7)}" stroke="{INK}" stroke-width=".7"/>'+T(180,R1-4,'MAXIMUM',2.8,SANS,800,fill=INK)+T(180,R1+8.4,'80',10,SANS,800,fill=INK))
# hydro poles along north verge of highway + along crossroad (perspective)
poles=[x for x in range(30,1700,170)]
wires=[]
for i,px in enumerate(poles):
    if abs(px-800)<60: continue
    A(f'<path d="M{px+(1 if px<800 else -1)*.9} {R0-4} V{R0-73}" stroke="{LT(.32)}" stroke-width=".5"/>')
    SH.append(pole_shadow(px,R0-2,2.6,84))
    A(f'<path d="M{px} {R0-2} V{R0-74}" stroke="{INK}" stroke-width="2.4"/><path d="M{px-12} {R0-68} H{px+12} M{px-8} {R0-60} H{px+8}" stroke="{INK}" stroke-width="1.6"/><path d="M{px-11} {R0-68} v-3 M{px} {R0-68} v-3 M{px+11} {R0-68} v-3" stroke="{LT(.45)}" stroke-width="1"/><rect x="{px+2}" y="{R0-56}" width="6" height="8" rx="1.5" fill="{SIL}"/>')
A(''.join(f'<path d="M{px} {R0-66} L{px+26} {R0-2}" stroke="{INK}" stroke-width=".6"/><rect x="{px+24}" y="{R0-3}" width="4" height="2" fill="{INK}"/><path d="M{px-2} {R0-56} h-6 v9 h6" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".4"/>' for k,px in enumerate(poles) if abs(px-800)>=60 and k%2==0))
for i in range(len(poles)-1):
    a,b=poles[i],poles[i+1]
    for dx in (-11,0,11):
        wires.append(f'M{a+dx} {R0-71} Q{(a+b)/2+dx} {R0-61} {b+dx} {R0-71}')
A(f'<path d="{" ".join(wires)}" stroke="{INK}" stroke-width=".6" fill="none"/>')
A(''.join(f'<path d="M{bx} {R0-65} c1 -3 4 -3 5 0 l1.4 -.4 l-1.2 1.2 c-1 1.4 -4 1.4 -5.2 -.8z" fill="{INK}"/>' for bx in (412,420,431,1130,1139)))
A(''.join(f'<circle cx="{px+dx}" cy="{R0-71.4}" r="1.3" fill="{LT(.6)}" stroke="{INK}" stroke-width=".4"/>' for px in poles if abs(px-800)>=60 for dx in (-11,0,11)))
TOWNP=[round(rowbase[i]+.004,3) for i in (1,2,3,4)]+[.75]   # just in front of each row of building fronts
for s_ in TOWNP+[1.4,1.85,2.4]:
    for X in (-MAINW-12,MAINW+12):
        x,y=pt(X,s_); d=-1 if X<0 else 1; (SH if s_<1.2 else SF).append(pole_shadow(x,y,2.6*s_,74))
        extra=(f'<rect x="{-d*2-2.5}" y="-58" width="5" height="9" rx="1.6" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".4"/>' if s_ in (TOWNP[1],TOWNP[3],1.4,2.4) else '')
        extra+=(f'<path d="M0 -66 L{d*22} 0" stroke="{INK}" stroke-width=".5"/><rect x="{d*22-1.5}" y="-1" width="3" height="2" fill="{INK}"/>' if s_ in (TOWNP[2],TOWNP[4],1.85) else '')
        A(f'<g transform="translate({x:.1f} {y:.1f}) scale({s_:.3f})" filter="url(#rim)"><path d="M0 0 V-74" stroke="{INK}" stroke-width="2.4"/><path d="M-10 -68 H10" stroke="{INK}" stroke-width="1.6"/>'+''.join(f'<circle cx="{xx}" cy="-70" r="1.2" fill="{LT(.6)}" stroke="{INK}" stroke-width=".3"/>' for xx in (-9,0,9))+extra+'</g>')
pw=[]
for X in (-MAINW-12,MAINW+12):
    seq=TOWNP
    for a,b in zip(seq,seq[1:]):
        xa,ya=pt(X,a,71); xb,yb=pt(X,b,71); pw.append(f'M{xa:.1f} {ya:.1f} Q{(xa+xb)/2:.1f} {(ya+yb)/2+6*b:.1f} {xb:.1f} {yb:.1f}')
    seq=[1.4,1.85,2.4]
    for a,b in zip(seq,seq[1:]):
        xa,ya=pt(X,a,71); xb,yb=pt(X,b,71); pw.append(f'M{xa:.1f} {ya:.1f} Q{(xa+xb)/2:.1f} {(ya+yb)/2+6*b:.1f} {xb:.1f} {yb:.1f}')
A(f'<path d="{" ".join(pw)}" stroke="{INK}" stroke-width=".6" fill="none"/>')
# ---- Highway 6 traffic: queue at red, release on green, some turn from the queue ----
def depth_path(X,s0,s1,t0,t1,n=10):
    z0,z1=1/s0,1/s1; P_=[];S=[];T_=[]
    for i in range(n+1):
        f=i/n; z=z0+(z1-z0)*f; s=1/z
        P_.append(pt(X,s)); S.append(s); T_.append(t0+(t1-t0)*f)
    return P_,S,T_
def ease_in_stop(X,s0,s1,t0,t1):
    P_,S,T_=depth_path(X,s0,s1,t0,t1,12)
    T_=[t0+(t1-t0)*(1-(1-(t-t0)/(t1-t0))**1.6) for t in T_]
    return P_,S,T_
V=120; QLOG=[]; QLAST={}
def queue_car(lane,i,kind,turn=False):
    E = lane=='E'
    sc0 = 1.04 if E else .95; Y = EB_Y if E else WB_Y
    d = 1 if E else -1
    stopx = (pt(-MAINW,1)[0]-16) if E else (pt(MAINW,1)[0]+16)
    q = stopx - d*31*VS*sc0 - d*i*44
    td = 1.0 + i*1.3
    pts=[(q,Y),(q,Y),(q+d*30,Y)]; sc=[sc0,sc0,sc0]; ts=[0,td,td+1]
    sideL = side(kind) if E else flipped(side(kind))
    if not turn:
        far = 1800 if E else -200
        te = td+1+abs(far-(q+d*30))/V
        pts.append((far,Y)); sc.append(sc0); ts.append(te)
        layers=[(sideL,None)]
    else:
        cx = VPX-60 if E else VPX+60
        t=td+1+abs(cx-(q+d*30))/90
        pts.append((cx,Y)); sc.append(sc0); ts.append(t)
        if E:
            c1=(VPX-34,Y+2); c2s=hwy_s1+.03; c2=pt(-LANE,c2s)
            pts+= [c1,c2]; sc+=[sc0,c2s]; ts+=[t+.7,t+1.5]
            Pd,Sd,Td=depth_path(-LANE,c2s,2.8,t+1.5,t+6.5,8)
            front=car_front(kind)
        else:
            c1=(VPX+34,Y-1); c2s=hwy_s0-.02; c2=pt(LANE,c2s)
            pts+= [c1,c2]; sc+=[sc0,c2s]; ts+=[t+.7,t+1.5]
            Pd,Sd,Td=depth_path(LANE,c2s,.11,t+1.5,t+9,10)
            front=car_front(kind,True)
        pts+=Pd[1:]; sc+=Sd[1:]; ts+=Td[1:]
        te=ts[-1]; swap=t+1.0
        layers=[(sideL,[(0,1),(swap,0),(te,1)]),(front,[(0,0),(swap,1),(te,0)])]
    # wrap round off-screen and roll back up to the queue during the red
    entry = -260 if E else 1860
    pts.append((entry,Y)); sc.append(sc0); ts.append(te)
    # cars come back in queue order (front car first) so none drives through another; all arrive on the red
    run = abs((q-d*40)-entry)/V
    ta = max(te + run, 15.2, QLAST.get(lane,-9)+1.9); QLAST[lane]=ta
    pts.append((entry,Y)); sc.append(sc0); ts.append(ta-run)
    pts+= [(q-d*40,Y),(q,Y),(q,Y)]; sc+=[sc0]*3; ts+=[ta,ta+1.6,CYC]
    assert ta+1.6<=CYC, (lane,i,ta)
    QLOG.append((lane,i,round(td,1),round(ta,1)))
    return layered(pts,sc,ts,CYC,'0',layers)
for i,(kind,turn) in enumerate((('sedan',False),('semi',False),('suv',True))): pass
A(queue_car('E',0,'sedan')); A(queue_car('E',1,'suv')); A(queue_car('E',2,'sedan',True))
A(queue_car('W',0,'van')); A(queue_car('W',1,'sedan')); A(queue_car('W',2,'pickup',True))
# a transport truck on its own slower loop, timed to cross on the green
print("queue (lane,i,leaves,arrives back):",QLOG)
DUR=48
STOP_N=hwy_s0-.07; STOP_S=hwy_s1+.08

# A1: southbound from the far end, waits at red, turns right (west) into the far lane
P1,S1,T1=ease_in_stop(-LANE,.12,STOP_N,0,12)
turn=[(pt(-LANE,STOP_N),STOP_N,14),(pt(-LANE-2,hwy_s0+.02),hwy_s0+.02,15),((VPX-30,WB_Y),.95,16),((-200,WB_Y),.95,25),((-200,WB_Y),.95,DUR)]
pts=P1+[p for p,_,_ in turn]; sc=S1+[s for _,s,_ in turn]; ts=T1+[t for _,_,t in turn]
layered(pts,sc,ts,DUR,'0',[(car_front('suv'),[(0,1),(15.5,0)]),(flipped(side('suv')),[(0,0),(15.5,1)])])
# A2: southbound straight through (other half of the 48 s loop)
P2,S2,T2=ease_in_stop(-LANE,.12,STOP_N,0,12); P3,S3,T3=depth_path(-LANE,STOP_N,2.8,14,20,10)
layered(P2+P3+[P3[-1]],S2+S3+[S3[-1]],T2+T3+[DUR],DUR,'-24',[(car_front('pickup'),None)])
# B1/B2: northbound from the foreground, wait at the stop bar, then drive off into town
HH={'sedan':19,'van':25}; WW={'sedan':28,'van':30}
def northbound(kind,begin):
    P4,S4,T4=ease_in_stop(LANE,2.8,STOP_S,0,12); P5,S5,T5=depth_path(LANE,STOP_S,.11,14,30,12)
    pts=P4+P5+[P5[-1]]; sc=S4+S5+[S5[-1]]; ts=T4+T5+[DUR]
    svg=car_front(kind,True).replace('class="brk"','class="brk"')
    brake=f'<g opacity="0"><animate attributeName="opacity" begin="{begin}s" dur="{DUR}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt([0,10,14],DUR)}" values="0;1;0"/>'+svg.split('<rect class="brk"')[0][:0]+f'<g transform="scale({FC})">'+''.join(f'<rect x="{x}" y="{-HH[kind]*.46:.1f}" width="5.6" height="2.8" fill="{LT(1)}"/>' for x in (-WW[kind]/2+1,WW[kind]/2-6.6))+'</g></g>'
    return layered(pts,sc,ts,DUR,begin,[(svg,[(0,1),(29,0)]),(brake,None)])
A(northbound('sedan','0')); A(northbound('van','-24'))
# ---------------- the buffer between highway and farms ----------------
# overhead green guide signs on cantilevers above each approach
def guide(xp,lane_y,arm,lines_,w=74):
    g=f'<path d="M{xp} {R0-2 if arm<0 else R1+6} V{lane_y-64}" stroke="{INK}" stroke-width="3"/><path d="M{xp} {lane_y-62} H{xp+arm*60}" stroke="{INK}" stroke-width="2"/>'
    x0=xp+arm*60-(w if arm>0 else 0)
    g+=f'<rect x="{x0}" y="{lane_y-60}" width="{w}" height="26" rx="2" fill="{SIGN}" stroke="{LT(.6)}" stroke-width="1"/>'
    for k,(txt,arrow) in enumerate(lines_):
        yy=lane_y-49+k*11
        g+=T(x0+6,yy,txt,7,SANS,700,.9,'start',fit=w-22)+T(x0+w-6,yy,arrow,8,SANS,800,.9,'end')
    return g
A(guide(470,EB_Y,1,[('Hwy 6 N  Guelph','&#8592;'),('Hwy 6 S  Hamilton','&#8594;')],88))
A(guide(1130,WB_Y,-1,[('Hwy 6 N  Guelph','&#8594;'),('Hwy 6 S  Hamilton','&#8592;')],88))

RS0,RS1=1.34,1.40
GAPS=[(-MAINW-4,MAINW+4),(-345,-315),(452,478)]
def in_gap(X): return any(a<=X<=b for a,b in GAPS)
# drainage ditch along the highway, culverts under each driveway
dy=yz(1.215)
dxl,dxr=pt(-MAINW-5,1.215)[0],pt(MAINW+5,1.215)[0]
A(f'<path d="M0 {dy:.1f} H{dxl:.1f} M{dxr:.1f} {dy:.1f} H1600" stroke="#24180b" stroke-width="3"/><path d="M0 {dy-2:.1f} H{dxl:.1f} M{dxr:.1f} {dy-2:.1f} H1600" stroke="{LT(.1)}" stroke-width=".6"/>')
for X in (-330,465,-290,-135,130):
    x,y=pt(X,1.215); A(f'<ellipse cx="{x-9:.1f}" cy="{y:.1f}" rx="2.4" ry="3" fill="{INK}" stroke="{LT(.45)}" stroke-width=".8"/>')
# driveways (gravel) running back from the highway
for X,s1_ in ((-330,1.52),(465,1.58)):
    A(poly([pt(X-6,1.205),pt(X+6,1.205),pt(X+6,s1_),pt(X-6,s1_)],'#5a4121'))
    A(f'<path d="M{P([pt(X-2,1.21),pt(X-2,s1_)])} M{P([pt(X+2,1.21),pt(X+2,s1_)])}" stroke="{LT(.1)}" stroke-width=".8"/>')
# the escarpment edge: a tree-lined limestone ridge across the farmland, cut where the road goes through
ridge=[]; trees_=[]
X=-1400
while X<1400:
    X1=X+8
    if not in_gap(X) and not in_gap(X1):
        q=[pt(X,RS0),pt(X1,RS0),pt(X1,RS1),pt(X,RS1)]
        ridge.append('M'+P(q)+'Z')
        if random.random()<.8: x,y=pt(X+4,RS0); trees_.append(f'<circle cx="{x:.1f}" cy="{y-6:.1f}" r="{random.uniform(4,7):.1f}"/>')
    X=X1
A(f'<path d="{" ".join(ridge)}" fill="#5b4222"/>')
yA,yB=yz(RS0),yz(RS1)
A(f'<path d="'+' '.join(f'M0 {yA+(yB-yA)*k/5+random.uniform(-.5,.5):.1f} H1600' for k in range(1,5))+f'" stroke="{SIL}" stroke-width=".7" stroke-opacity=".7"/>')
A(f'<path d="'+' '.join(f'M{random.uniform(0,1600):.0f} {yA+(yB-yA)*random.uniform(0,.8):.1f} v{random.uniform(2,4):.1f}' for _ in range(220))+f'" stroke="{SIL}" stroke-width=".6"/>')
for a_,b_ in GAPS: A(poly([pt(a_,RS0),pt(b_,RS0),pt(b_,RS1),pt(a_,RS1)],'#402b14' if abs(a_)>40 else '#2e2010'))
A(bushes(trees_))
A(f'<path d="{" ".join(ridge)}" fill="url(#gK)"/>')
A(ns_road(0,MAINW+4,RS0,RS1,'url(#gR)')); A('@@SF@@')
# rock-cut walls either side of the road
for X in (-MAINW-4,MAINW+4):
    a_=pt(X,RS0-.02); b_=pt(X,RS1+.03); d=-1 if X<0 else 1
    if X>0: A('@@L3@@')   # cars on the near stretch of the crossroad, in front of the ridge cut
    A(f'<path d="M{a_[0]:.1f} {a_[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f} L{b_[0]+d*10:.1f} {b_[1]-12:.1f} L{a_[0]+d*8:.1f} {a_[1]-12:.1f}Z" fill="#6a4e29"/><path d="M{a_[0]:.1f} {a_[1]:.1f} L{b_[0]:.1f} {b_[1]:.1f} L{b_[0]+d*10:.1f} {b_[1]-12:.1f} L{a_[0]+d*8:.1f} {a_[1]-12:.1f}Z" fill="url(#gK)"/><path d="M{a_[0]+d*2:.1f} {a_[1]-4:.1f} L{b_[0]+d*2:.1f} {b_[1]-4:.1f} M{a_[0]+d*5:.1f} {a_[1]-8:.1f} L{b_[0]+d*6:.1f} {b_[1]-8:.1f}" stroke="{SIL}" stroke-width=".6"/>')

ES=1.27
# produce stand
x,y=pt(-160,1.25)
A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.25)"><path d="M-2 -18 L14 -26 L30 -18Z" fill="{ROOF}"/><path d="M0 -18 V0 M28 -18 V0" stroke="{INK}" stroke-width="1.4"/><rect x="1" y="-8" width="26" height="5" fill="#5a4121"/>'
  +''.join(f'<circle cx="{3+i*3.2}" cy="-9.4" r="1.6" fill="{LT(.35) if i%2 else WOOL}"/>' for i in range(8))
  +f'<path d="M36 0 L40 -14 L44 0 M37 -6 h6" stroke="{INK}" stroke-width=".8" fill="{LT(.75)}"/>'+T(40,-8,'SWEET',2.2,SANS,900,fill=INK)+T(40,-5,'CORN',2.2,SANS,900,fill=INK)+'</g>')
x,y=pt(-252,1.27); A(f'<g transform="translate({x:.1f} {y:.1f}) scale({1.27*1.1:.3f})">{side("pickup")}</g>')
# garden centre / nursery
x,y=pt(70,1.25)
hoops=''.join(f'<path d="M{k*30} 0 V-10 C{k*30} -22 {k*30+26} -22 {k*30+26} -10 V0Z" fill="{LT(.2)}" stroke="{LT(.4)}" stroke-width=".6"/><path d="'+' '.join(f'M{k*30+j*5} -1 V{-10-6*math.sin(math.pi*j*5/26):.1f}' for j in range(1,6))+f'" stroke="{LT(.2)}" stroke-width=".4"/>' for k in range(3))
pots=''.join(f'<path d="M{100+c*7+(r%2)*3} {-r*4} l2.4 -8 l2.4 8z" fill="#2a1b0b"/>' for r in range(3) for c in range(5))
A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.24)">{hoops}{pots}<path d="M90 0 V-20 M136 0 V-20" stroke="{INK}" stroke-width="1.2"/><rect x="82" y="-32" width="62" height="13" fill="{SIGN}" stroke="{LT(.5)}" stroke-width=".6"/>'+T(113,-25,'CONNON NURSERIES',3.7,SERIF,800,.9)+T(113,-20.6,'GARDEN CENTRE',2.6,SANS,700,.6,ls=.4)
  +''.join(f'<g transform="translate({px} 0)">'+''.join(f'<rect x="0" y="{-1.6*(j+1):.1f}" width="10" height="1.2" fill="#6a5030"/><path d="M1 {-1.6*j-.4:.1f} v-.4 M5 {-1.6*j-.4:.1f} v-.4 M9 {-1.6*j-.4:.1f} v-.4" stroke="#6a5030" stroke-width=".8"/>' for j in range(n))+'</g>' for px,n in ((-26,5),(-14,3)))
  +''.join(f'<path d="M{86+c*5.4+(r%2)*2.7:.1f} {-r*2.6:.1f} q-.4 -2.6 2.4 -2.6 q2.8 0 2.4 2.6z" fill="{WOOL if (r+c)%2 else LT(.35)}" stroke="{SIL}" stroke-width=".3"/>' for r in range(3) for c in range(4-r))
  +f'<path d="M144 0 L147 -10 L150 0 M145 -4 h4" stroke="{INK}" stroke-width=".6" fill="{LT(.72)}"/>'+T(147,-6.4,'MULCH',1.5,SANS,900,fill=INK)+T(147,-4.4,'3/$10',1.4,SANS,900,fill=INK)+'</g>')
# nursery staff: one carries a potted shrub along the greenhouses, one browses the pot rows
A(stroller(GROWER,1.245,76,[('to',132),('wait',2),('turn',),('to',76),('wait',3),('turn',)],'pot'))
A(stroller(CLERK,1.25,146,[('to',176),('wait',5),('turn',),('to',146),('wait',4),('turn',)]))
# rezoning lot: stripped dirt, silt fence, excavator, sign
q=[pt(225,1.23),pt(380,1.23),pt(380,1.33),pt(225,1.33)]
A(poly(q,'#5e4523')+f'<path d="'+' '.join(f'M{pt(225,1.24+.01*k)[0]+random.uniform(0,30):.1f} {pt(225,1.24+.01*k)[1]:.1f} q30 -3 60 0' for k in range(8))+f'" stroke="{SIL}" stroke-width=".6" fill="none"/>')
A(f'<path d="M{P([pt(225,1.335),pt(380,1.335)])}" stroke="{INK}" stroke-width="1.6"/>'+''.join(f'<path d="M{pt(X,1.335)[0]:.1f} {pt(X,1.335)[1]:.1f} v-7" stroke="{INK}" stroke-width=".8"/>' for X in range(225,381,12)))
# topsoil pile and orange snow fencing (lattice) on wooden stakes around the stripped lot
x,y=pt(285,1.285); A(f'<path d="M{x-26:.1f} {y:.1f} Q{x-14:.1f} {y-18:.1f} {x:.1f} {y-20:.1f} Q{x+14:.1f} {y-18:.1f} {x+30:.1f} {y:.1f}Z" fill="#5a3f1e"/><path d="M{x-14:.1f} {y-8:.1f} q8 -4 16 -2 M{x-4:.1f} {y-15:.1f} q6 -2 10 0" stroke="{SIL}" stroke-width=".6" fill="none"/>')
for X0,X1 in ((225,225),(380,380)):
    a_,b_=pt(X0,1.235),pt(X0,1.33)
    A(f'<path d="M{a_[0]:.1f} {a_[1]-1:.1f} L{b_[0]:.1f} {b_[1]-1:.1f} L{b_[0]:.1f} {b_[1]-10:.1f} L{a_[0]:.1f} {a_[1]-8:.1f}Z" fill="url(#snowf)" stroke="{LT(.5)}" stroke-width=".5"/>'+''.join(f'<path d="M{pt(X0,q)[0]:.1f} {yz(q):.1f} v{-11*q:.1f}" stroke="{INK}" stroke-width="1"/>' for q in (1.235,1.265,1.3,1.33)))
a_,b_=pt(225,1.235),pt(380,1.235)
A(f'<rect x="{a_[0]:.1f}" y="{a_[1]-9:.1f}" width="{b_[0]-a_[0]:.1f}" height="8" fill="url(#snowf)" stroke="{LT(.5)}" stroke-width=".5"/>'+''.join(f'<path d="M{pt(X,1.235)[0]:.1f} {a_[1]:.1f} v-10" stroke="{INK}" stroke-width="1"/>' for X in range(225,381,26)))
x,y=pt(330,1.3)
A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.3)"><rect x="-22" y="-9" width="30" height="7" rx="3" fill="{INK}"/><path d="M-21 -5.5 h28" stroke="{LT(.25)}" stroke-width="2.4" stroke-dasharray="1.4 1.4"/>'
  f'<path d="M-18 -9 V-22 H-4 L0 -16 V-9Z" fill="{WOOL}"/><rect x="-16" y="-20" width="8" height="6" fill="{LT(.2)}"/><path d="M-1 -16 L14 -30 L24 -18" stroke="{WOOL}" stroke-width="3" fill="none" stroke-linejoin="round"/>'
  f'<path d="M22 -20 l6 4 l-2 6 l-8 -2z" fill="{INK}"/><path d="M-1 -16 L14 -30 L24 -18" stroke="{SIL}" stroke-width=".5" fill="none"/></g>')
x,y=pt(245,1.29)
A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.28)"><path d="M-12 0 V-16 M12 0 V-16" stroke="{INK}" stroke-width="1.4"/><rect x="-17" y="-34" width="34" height="20" fill="{LT(.75)}" stroke="{INK}" stroke-width=".6"/>'
  +T(0,-29.5,'FUTURE HOME OF',3,SANS,800,fill=INK)+T(0,-25,'CLAPPISON',4.2,SERIF,800,fill=INK)+T(0,-21,'BUSINESS PARK',3.3,SERIF,800,fill=INK)+T(0,-16.6,'COMMERCIAL EXPANSION',2,SANS,700,fill=INK)+'</g>')
# rural 911 address blades at the driveways
for X,nums in ((-342,('1247','1251')),(462,('1388',))):
    x,y=pt(X,1.225)
    A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.25)">'+''.join(f'<g transform="translate({k*5} 0)"><path d="M0 0 V-10" stroke="{INK}" stroke-width=".8"/><rect x="-1.8" y="-21" width="3.6" height="11" fill="{SIGN}" stroke="{LT(.6)}" stroke-width=".4"/>'+''.join(T(0,-18.6+j*2.6,ch,2.5,SANS,800,.9) for j,ch in enumerate(n))+'</g>' for k,n in enumerate(nums))+'</g>')

# ---------------- farms ----------------
FS=1.5
def f_bankbarn(w,h,stone):
    g=[f'<rect x="0" y="{-h}" width="{w}" height="{h-stone}" fill="{WALL}"/><path d="'+' '.join(f'M{x:.1f} {-h} v{h-stone}' for x in [i*1.8 for i in range(int(w/1.8))])+f'" stroke="{LT(.07)}" stroke-width=".5"/>']
    g.append(f'<rect x="0" y="{-stone}" width="{w}" height="{stone}" fill="#5a4626"/>')
    for r in range(int(stone/3)):
        off=(r%2)*3
        g.append('<path d="'+' '.join(f'M{x+off:.1f} {-stone+r*3+.4:.1f} h4.4 v2.2 h-4.4z' for x in range(0,int(w)-4,6))+f'" fill="none" stroke="{SIL}" stroke-width=".4"/>')
    for k in range(3): g.append(f'<rect x="{w*.12+k*w*.3:.1f}" y="{-stone+3}" width="6" height="{stone-3}" fill="{INK}"/>')
    g.append(f'<rect x="{w*.3:.1f}" y="{-h+6}" width="{w*.18:.1f}" height="{h-stone-6}" fill="{INK}" stroke="{LT(.35)}" stroke-width=".6"/><path d="M{w*.3:.1f} {-h+6} l{w*.18:.1f} {h-stone-6} m0 {-(h-stone-6)} l{-w*.18:.1f} {h-stone-6}" stroke="{LT(.3)}" stroke-width=".5"/>')
    g.append(f'<rect x="{w*.7:.1f}" y="{-h+6}" width="6" height="6" fill="{INK}" stroke="{LT(.3)}" stroke-width=".4"/>')
    return ''.join(g)
A(rim(building(-470,FS,92,44,26,f_bankbarn(92,44,16),'side',20,roof_extra=''.join(f'<g transform="translate({pt(-470+k*30,back(FS,13),64)[0]:.1f} {pt(-470+k*30,back(FS,13),64)[1]:.1f}) scale({FS*.9:.3f})"><rect x="-3" y="-8" width="6" height="8" fill="{SIL}"/><path d="M-4 -8 L0 -12 L4 -8Z" fill="{INK}"/><path d="M-2 -4 h4 M-2 -6 h4" stroke="{LT(.3)}" stroke-width=".4"/></g>' for k in (1,2)))))
# solar array on the bank barn's south-facing roof slope
sol=[]
for c in range(7):
    for r in range(3):
        X0_=-466+c*12.4; X1_=X0_+11.4; d0=1.2+r*3.9; d1=d0+3.4
        q=[pt(X0_,back(FS,d0),44+20*d0/13),pt(X1_,back(FS,d0),44+20*d0/13),pt(X1_,back(FS,d1),44+20*d1/13),pt(X0_,back(FS,d1),44+20*d1/13)]
        sol.append(poly(q,'#1c1309',f' stroke="{LT(.3)}" stroke-width=".5"'))
A(''.join(sol))
# lightning rods along the ridge and a weathervane at the peak
rods=''
for k,Xr in enumerate((-462,-424,-386)):
    x,y=pt(Xr,back(FS,13),64)
    if k==1:
        rods+=f'<g transform="translate({x:.1f} {y:.1f}) scale({FS:.2f})"><path d="M0 0 V-16 M-5 -10 h10 M0 -15 V-12" stroke="{INK}" stroke-width=".6"/><path d="M-6 -14 h6 l2 -2 l3 1 l-1 1.4 h-4z M-6 -14 l-1.4 -1.6 M-6 -14 l-1.4 1.6" fill="{INK}" stroke="{INK}" stroke-width=".5"/><circle cx="0" cy="-10" r=".9" fill="{LT(.6)}"/>'+T(-6.4,-9,'W',2,SANS,800,.6)+T(6.4,-9,'E',2,SANS,800,.6)+'</g>'
    else:
        rods+=f'<g transform="translate({x:.1f} {y:.1f}) scale({FS:.2f})"><path d="M0 0 V-9" stroke="{INK}" stroke-width=".5"/><circle cx="0" cy="-5" r="1.2" fill="{LT(.45)}"/></g>'
A(rods+f'<path d="M{pt(-462,back(FS,13),64)[0]:.1f} {pt(-462,back(FS,13),64)[1]-1:.1f} L{pt(-386,back(FS,13),64)[0]:.1f} {pt(-386,back(FS,13),64)[1]-1:.1f}" stroke="{INK}" stroke-width=".4"/>')
# the bank: earthen ramp up to the barn's upper doors
q=[pt(-449,FS+.004,16),pt(-432,FS+.004,16),pt(-422,FS+.09,0),pt(-459,FS+.09,0)]
A(poly(q,'#4f361a'))
# concrete stave silo with feed pipe
x,y=pt(-366,FS-.02); A(pole_shadow(x,y,20*FS*.95,92))
A(f'<g transform="translate({x:.1f} {y:.1f}) scale({FS*.95:.3f})" filter="url(#rim)"><rect x="-10" y="-92" width="20" height="92" fill="#6a5230"/><path d="'+' '.join(f'M-10 {-yy} h20' for yy in range(4,92,4))+f'" stroke="{SIL}" stroke-width=".45"/>'
  f'<path d="M-10 -92 C-10 -102 10 -102 10 -92Z" fill="#5a4626"/><rect x="-10" y="-92" width="6" height="92" fill="{LT(.06)}"/><path d="'+' '.join(f'M-10 {-yy} h20' for yy in range(8,92,10))+f'" stroke="{INK}" stroke-width="1"/><path d="M5.4 -4 V-94 M9 -4 V-94" stroke="{INK}" stroke-width=".7"/><path d="'+' '.join(f'M5.4 {-yy} h3.6' for yy in range(6,94,3))+f'" stroke="{INK}" stroke-width=".35"/><path d="'+' '.join(f'M4.4 {-yy} a2.6 2.6 0 0 1 5.6 0' for yy in range(30,94,6))+f'" stroke="{INK}" stroke-width=".4" fill="none"/><path d="M0 -100 C0 -110 -30 -104 -46 -58" stroke="{INK}" stroke-width="1.8" fill="none"/></g>')
# Quonset hut: arched ribs stepped back in depth
X0,w_,D=-300,44,30
A(box_shadow(X0,X0+w_,FS,20))
for k in range(9,-1,-1):
    sk=back(FS,D*k/9); xc,yc=pt(X0+w_/2,sk); r=w_/2*sk
    fill='#5a4222' if k else '#4f3a1e'
    A(f'<path d="M{xc-r:.1f} {yc:.1f} A{r:.1f} {r:.1f} 0 0 1 {xc+r:.1f} {yc:.1f}Z" fill="{fill}" stroke="{LT(.12)}" stroke-width=".5"/>')
xc,yc=pt(X0+w_/2,FS); r=w_/2*FS
A(f'<rect x="{xc-r*.45:.1f}" y="{yc-r*.7:.1f}" width="{r*.9:.1f}" height="{r*.7:.1f}" fill="{INK}"/><path d="'+' '.join(f'M{xc-r*.45:.1f} {yc-r*.7+i*2.4:.1f} h{r*.9:.1f}' for i in range(1,int(r*.7/2.4)))+f'" stroke="{LT(.15)}" stroke-width=".5"/>')
# farmhouse + parked flatbed trailer + pickup
A(building(-580,FS,40,30,18,f_house2(40,30,12),'side',12))
x,y=pt(-245,FS+.06)
A(f'<g transform="translate({x:.1f} {y:.1f}) scale({FS*.9:.3f})"><rect x="-40" y="-10" width="60" height="3" fill="{SIL}"/><path d="M20 -10 L28 -16 H34 V-12" stroke="{SIL}" stroke-width="2" fill="none"/><path d="M-40 -7 h60" stroke="{LT(.3)}" stroke-width=".6"/>'+wheel(-28,-4,3.6)+wheel(-18,-4,3.6)+'</g>')
x,b=pt(-395,FS+.07); A(f'<g transform="translate({x:.1f} {b:.1f}) scale({(FS+.07)*1.1:.3f})">{side("pickup")}</g>')
# cedar windbreak behind the paddock
A(''.join(pole_shadow(*pt(X,1.62),13,24,.7) for X in range(110,430,13)))
A(''.join(f'<g transform="translate({pt(X,1.62)[0]:.1f} {pt(X,1.62)[1]:.1f}) scale(1.6)"><path d="M0 -26 C4 -18 5 -8 4 0 H-4 C-5 -8 -4 -18 0 -26Z" fill="url(#lfR)"/><path d="M0 -22 l2 3 M0 -16 l-2 3 M0 -10 l2 3" stroke="{LT(.07)}" stroke-width=".6"/></g>' for X in range(110,430,13)))
# horse stable + silo + old bungalow with the long driveway
STALL=lambda k: 6+k*14
def stall_horse(k,coat,mane,blaze,facing):
    x0=STALL(k); f=.22   # head leans out over the half door; the neck drops behind it
    return (f'<g transform="translate({x0+1.4:.1f} -15.6) scale({f})">' if facing>0 else f'<g transform="translate({x0+7.6:.1f} -15.6) scale({-f} {f})">')+horse_head(coat,mane,blaze)+'</g>'
A(building(282,1.64,90,20,16,f'<rect x="0" y="-20" width="90" height="20" fill="{WALL}"/>'+siding(0,-20,90,20,2)
  +''.join(f'<rect x="{STALL(k)}" y="-15" width="9" height="15" fill="{INK}"/><path d="M{STALL(k)} -15 h9" stroke="{LT(.3)}" stroke-width=".6"/>' for k in range(6))
  +stall_horse(1,'#4a3217','#1e1409',False,1)+stall_horse(3,'#5a4222','#2a1c0c',True,-1)+stall_horse(4,'#3d2a13','#140d05',False,1)
  +''.join(f'<rect x="{STALL(k)}" y="-8" width="9" height="8" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".4"/><path d="M{STALL(k)} -8 l9 8 M{STALL(k)+9} -8 l-9 8" stroke="{LT(.22)}" stroke-width=".4"/>' for k in range(6)),'side',8,
  roof_extra=f'<path d="'+' '.join(f'M{P([pt(X,1.64,20),pt(X,back(1.64,8),28)])}' for X in range(285,372,5))+f'" stroke="{LT(.09)}" stroke-width=".7"/>'))   # standing-seam metal roof
# round bales, wrapped bales, square stack
for X,s_ in ((-200,1.62),(-170,1.66),(-140,1.6)):
    x,y=pt(X,s_); k=s_*.9; A(pole_shadow(x-2*k,y,24*k,18))
    A(f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.3f})"><rect x="-13" y="-18" width="20" height="18" fill="#4f3519"/><ellipse cx="7" cy="-9" rx="6" ry="9" fill="{WOOL}"/><ellipse cx="7" cy="-9" rx="4" ry="6" fill="none" stroke="{SIL}" stroke-width=".7"/><ellipse cx="7" cy="-9" rx="1.8" ry="2.8" fill="none" stroke="{SIL}" stroke-width=".7"/><path d="M-13 -18 h20" stroke="{LT(.25)}"/></g>')
x,y=pt(-110,1.6); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.4)">'+''.join(f'<rect x="{c*12-18}" y="{-r*6-6}" width="12" height="6" fill="{WOOL}" stroke="{SIL}" stroke-width=".5"/>' for r in range(3) for c in range(3-r))+'</g>')
for k in range(6):
    x,y=pt(262+k*16,1.98); A(pole_shadow(x+1,y,24,12)); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.85)"><rect x="-6" y="-12" width="12" height="12" rx="1" fill="{LT(.36)}"/><ellipse cx="6" cy="-6" rx="3.4" ry="6" fill="{LT(.46)}"/><path d="M-6 -9 h12 M-6 -3 h12" stroke="{LT(.3)}" stroke-width=".4"/></g>')
# the farmer carries a bucket across the barnyard between the barn and the quonset, and back
A(stroller(FARMER,1.585,-438,[('to',-332),('wait',3),('turn',),('to',-438),('wait',2.5),('turn',)],'bucket'))
# a hand walks the length of the stable, stops at a stall, and walks back
A(stroller(HAND,1.68,232,[('to',322),('wait',4),('to',392),('wait',1.5),('turn',),('to',232),('wait',2),('turn',)]))
# paddock fence (east) and field fence (west), in perspective
def fence(X0,X1,s,step=34):
    out=[];xs=list(range(int(X0),int(X1)+1,step))
    a=pt(X0,s,10); b=pt(X1,s,10); c=pt(X0,s,5); d=pt(X1,s,5)
    out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f} M{c[0]:.1f} {c[1]:.1f} L{d[0]:.1f} {d[1]:.1f}" stroke="{LT(.4)}" stroke-width="{1.4*s:.2f}"/>')
    for X in xs: x,y=pt(X,s); out.append(f'<rect x="{x-1.1*s:.1f}" y="{y-12*s:.1f}" width="{2.2*s:.1f}" height="{12*s:.1f}" fill="{INK}"/>')
    return ''.join(out)
def fence_depth(X,s0,s1,n=6):
    out=[]
    a=pt(X,s0,10); b=pt(X,s1,10); c=pt(X,s0,5); d=pt(X,s1,5)
    out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f} M{c[0]:.1f} {c[1]:.1f} L{d[0]:.1f} {d[1]:.1f}" stroke="{LT(.4)}" stroke-width="1.2"/>')
    for i in range(n+1):
        s=1/(1/s0+(1/s1-1/s0)*i/n); x,y=pt(X,s); out.append(f'<rect x="{x-1.1*s:.1f}" y="{y-12*s:.1f}" width="{2.2*s:.1f}" height="{12*s:.1f}" fill="{INK}"/>')
    return ''.join(out)
A(fence(70,430,1.7)); A(fence_depth(70,1.7,2.2)); A(fence(-760,-450,1.74)); A(fence(-410,-90,1.74)); A(fence_depth(-90,1.74,2.36))
# the break in the split-rail fence by the barn: a closed tube gate, gravel lane, civic address blade and galvanized mailbox
ga,gb=pt(-450,1.74),pt(-410,1.74)
A(poly([pt(-450,1.6),pt(-410,1.6),pt(-410,1.745),pt(-450,1.745)],'#5a4121'))
A(f'<path d="M{ga[0]:.1f} {ga[1]-11*1.74:.1f} H{gb[0]:.1f} M{ga[0]:.1f} {ga[1]-7.5*1.74:.1f} H{gb[0]:.1f} M{ga[0]:.1f} {ga[1]-4*1.74:.1f} H{gb[0]:.1f}" stroke="{LT(.6)}" stroke-width="1.6"/><path d="M{ga[0]:.1f} {ga[1]-11*1.74:.1f} L{(ga[0]+gb[0])/2:.1f} {ga[1]-4*1.74:.1f} L{gb[0]:.1f} {ga[1]-11*1.74:.1f}" stroke="{LT(.5)}" stroke-width=".9" fill="none"/>'
  +f'<rect x="{ga[0]-2.6:.1f}" y="{ga[1]-14*1.74:.1f}" width="5.2" height="{14*1.74:.1f}" fill="{INK}"/><rect x="{gb[0]-2.6:.1f}" y="{gb[1]-14*1.74:.1f}" width="5.2" height="{14*1.74:.1f}" fill="{INK}"/>')
x,y=pt(-460,1.78); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.75)"><path d="M0 0 V-12" stroke="{INK}" stroke-width=".9"/><rect x="-2" y="-24" width="4" height="12.4" fill="{SIGN}" stroke="{LT(.7)}" stroke-width=".4"/>'+''.join(T(0,-21.2+j*2.9,ch,2.8,SANS,800,.95) for j,ch in enumerate('1263'))+'</g>')
x,y=pt(-398,1.78); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.75)"><path d="M0 0 V-11" stroke="#6a5030" stroke-width="2"/><path d="M-4 -11 h8" stroke="#6a5030" stroke-width="1.4"/><path d="M-5 -12 V-15.4 a5 3.8 0 0 1 10 0 V-12Z" fill="{LT(.55)}" stroke="{INK}" stroke-width=".4"/><path d="M-5 -14 h10" stroke="{LT(.8)}" stroke-width=".4"/><path d="M3.6 -14.6 v-5 h3" stroke="{INK}" fill="none" stroke-width=".8"/></g>')
# galvanized water trough in the horse paddock
x,y=pt(220,1.9); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.7)"><path d="M-12 -7 H12 L10 0 H-10Z" fill="{LT(.45)}" stroke="{INK}" stroke-width=".5"/><path d="M-12 -7 H12" stroke="{LT(.8)}" stroke-width=".8"/><path d="M-11 -5.4 H11" stroke="{LT(.25)}" stroke-width=".5"/><path d="M-9 -3 h18 M-9 -1.2 h18" stroke="{LT(.3)}" stroke-width=".3"/></g>')

def loader():
    s_=[]
    s_.append(f'<path d="M-30 -20 H6 L10 -24 H24 C28 -24 30 -22 30 -18 V-10 H-30Z" fill="{SIL}"/><path d="M-30 -20 H24" stroke="{LT(.3)}" stroke-width=".6"/>')
    s_.append(f'<path d="M-24 -20 V-46 H2 L6 -20Z" fill="{INK}"/><path d="M-21 -23 V-43 H-1 L2 -23Z" fill="{LT(.22)}"/><circle cx="-16" cy="-34.5" r="2.8" fill="{INK}"/><path d="M-19 -35.6 h6.2 v-1.6 h-6.2z" fill="{INK}"/><path d="M-21 -23 V-27 Q-16 -31.5 -11.5 -27 V-23Z" fill="{INK}"/><path d="M-11 -43 V-23" stroke="{INK}" stroke-width="1"/><rect x="-26" y="-48" width="34" height="3" fill="{SIL}"/><circle cx="-24" cy="-49" r="1.2" fill="{LT(.8)}" class="blink"/>')
    s_.append(f'<path d="M15 -20 V-52 l2 -2 h2" stroke="{INK}" stroke-width="2.4" fill="none"/><rect x="14" y="-40" width="4.8" height="8" fill="{SIL}"/><path d="M14 -38 h4.8 M14 -35 h4.8" stroke="{LT(.2)}" stroke-width=".4"/>')
    s_.append(f'<path d="M2 -40 h5 v6" stroke="{INK}" stroke-width=".8" fill="none"/><rect x="5.6" y="-36" width="3" height="5" rx=".6" fill="{LT(.45)}" stroke="{INK}" stroke-width=".4"/><path d="M-24 -40 h-5 v6" stroke="{INK}" stroke-width=".8" fill="none"/><rect x="-30.6" y="-36" width="3" height="5" rx=".6" fill="{LT(.45)}" stroke="{INK}" stroke-width=".4"/>')
    s_.append(f'<path d="M-30 -22 C-30 -30 -2 -30 -2 -22" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".5"/><rect x="-31" y="-25" width="3" height="2.4" fill="{LT(.85)}"/><rect x="-31" y="-22.4" width="3" height="1.6" fill="{LT(.55)}"/>')
    s_.append(f'<path d="M2 -28 L34 -16 L44 -6" stroke="{SIL}" stroke-width="3.2" fill="none" stroke-linejoin="round"/><path d="M38 -16 L46 -16 L50 -2 H38Z" fill="{SIL}" stroke="{LT(.35)}" stroke-width=".5"/>')
    s_.append(wheel(-16,-12,12)+wheel(18,-7,7))
    s_.append(f'<path d="M-16 -12 m-12 0 a12 12 0 0 1 24 0" fill="none" stroke="{LT(.25)}" stroke-width="1.2" stroke-dasharray="2 2"/>')
    return ''.join(s_)
# animals and farmers, each with its own range; direction/speed/pauses picked at load
def walker(content,y,s,dur,x0,x1):
    return f'<g class="walk rnd" data-dur="{dur}" style="--a:{x0:.0f}px;--b:{x1:.0f}px;animation-duration:{dur}s;animation-delay:{-random.uniform(0,dur):.1f}s"><g transform="translate(0 {y:.1f}) scale({s:.3f})" filter="url(#rim)"><g class="dir"><g class="bd">{content}</g></g></g></g>'
items=[]
def lane_x(s,X0,X1): return pt(X0,s)[0],pt(X1,s)[0]
# horses in the paddock (east)
items.append((2.2,fence(70,430,2.2))); items.append((2.36,fence(-760,-90,2.36)))
# dairy cows on the west pasture
# farmers working: one with a pitchfork and dog, one walking a field line
# tractor working the east field
def tractor_loop():
    sA,sB,XL,XR=1.92,2.12,-330,-150
    key=[(0,XR,sA),(22,XL,sA),(22.8,XL-16,sA+.03),(24,XL-26,(sA+sB)/2),(25.2,XL-16,sB-.03),(26,XL,sB),
         (48,XR,sB),(48.8,XR+16,sB-.03),(50,XR+26,(sA+sB)/2),(51.2,XR+16,sA+.03),(52,XR,sA)]
    pts=[pt(X,q) for _,X,q in key]; sc=[q*.42 for *_,q in key]; ts=[t for t,*_ in key]
    side_=loader()
    layers=[(flipped(side_),[(0,1),(22.8,0),(51.2,1)]),(loader_front(),[(0,0),(22.8,1),(25.2,0)]),
            (side_,[(0,0),(25.2,1),(48.8,0)]),(loader_rear(),[(0,0),(48.8,1),(51.2,0)])]
    return f'<g filter="url(#rim)">{mover(pts,sc,ts,52,"-9",layers)}</g>'
items.append((2.02,tractor_loop()))
# a young hand crosses the east hayfield to the water trough and back
items.append((2.0,stroller(YOUTH,2.0,142,[('to',236),('wait',3),('turn',),('to',142),('wait',2),('turn',)])))
items.sort(key=lambda t:t[0])
for s_,svg in items: A(svg)
# foreground oak with a tire swing
ox,ob=1585,960
can=''.join(f'<circle cx="{ox+cx}" cy="{ob+cy_}" r="{r}"/>' for cx,cy_,r in ((0,-150,60),(-52,-128,44),(52,-126,46),(-28,-186,40),(30,-188,42),(0,-212,30),(-80,-108,26),(82,-104,28)))
OAK=((0,-150,60),(-52,-128,44),(52,-126,46),(-28,-186,40),(30,-188,42),(0,-212,30),(-80,-108,26),(82,-104,28))
def leaf(x,y,q,a): c,n=math.cos(a)*q,math.sin(a)*q; return f'M{x-c:.1f} {y-n:.1f}q{c-n*.8:.1f} {n+c*.8:.1f} {2*c:.1f} {2*n:.1f}q{-c+n*.8:.1f} {-n-c*.8:.1f} {-2*c:.1f} {-2*n:.1f}'
def oak_leaves(n,q0,q1,lo,hi,rim_only=False):
    out=[]
    while len(out)<n:
        cx,cy_,r=LR.choice(OAK); a=LR.uniform(0,6.283); q=LR.uniform(lo,hi)*r; X_,Y_=cx+q*math.cos(a),cy_+q*math.sin(a)
        inside=max(1-math.hypot(X_-u,Y_-v)/w for u,v,w in OAK)     # 0 at the edge of the crown, 1 deep inside
        if rim_only and (inside>.14 or (X_*-.72+Y_*-.7)<60): continue     # the sun is up and to the left of this tree
        out.append(leaf(ox+X_,ob+Y_,LR.uniform(q0,q1),LR.uniform(0,3.14)))
    return ''.join(out)
oak_dark=f'<path d="{oak_leaves(260,3.5,6,.93,1.07)}"/>'; oak_mid=oak_leaves(330,2.4,4.6,0,.9); oak_lit=oak_leaves(130,2.2,4.2,.8,1.06,True)
SF.append(tree_shadow((1585-800)/2.17,2.17,60).replace('<path','<g transform="translate(1585 960) scale(2.17)"><path')+'</g>')
hl=''.join(f'<circle cx="{ox+cx}" cy="{ob+cy_}" r="{r}"/>' for cx,cy_,r in ((-34,-194,18),(-62,-138,16),(-6,-222,12),(18,-172,14)))
A(f'<path d="M{ox-10} {ob} C{ox-8} {ob-40} {ox-6} {ob-80} {ox-4} {ob-110} L{ox-30} {ob-150} M{ox+4} {ob-110} L{ox+34} {ob-148} M{ox} {ob-120} V{ob-180}" stroke="{INK}" stroke-width="7" fill="none"/>'
  f'<path d="M{ox-14} {ob} C{ox-8} {ob-50} {ox-8} {ob-90} {ox-6} {ob-110} H{ox+6} C{ox+8} {ob-90} {ox+8} {ob-50} {ox+16} {ob}Z" fill="{INK}"/>'
  f'<g class="sway" style="will-change:transform"><g fill="#24180a">{can}{oak_dark}</g><path d="{oak_mid}" fill="#38260f"/><path d="{oak_lit}" fill="#a06a2a" fill-opacity=".55"/></g>'
  f'<g class="swing" style="transform-origin:{ox-30}px {ob-104}px"><path d="M{ox-30} {ob-104} v26" stroke="{LT(.4)}" stroke-width=".8"/><ellipse cx="{ox-30}" cy="{ob-72}" rx="7" ry="6" fill="none" stroke="{INK}" stroke-width="3"/></g>')
# mailbox at the farm lane
x,y=pt(-318,1.24); A(f'<g transform="translate({x:.1f} {y:.1f}) scale(1.6)"><path d="M0 0 V-12" stroke="{INK}" stroke-width="1.4"/><path d="M-5 -12 V-16 a5 4 0 0 1 10 0 V-12Z" fill="{SIL}" stroke="{LT(.3)}" stroke-width=".5"/><path d="M4 -15 v-5 h3" stroke="{LT(.45)}" fill="none" stroke-width=".7"/></g>')

o=[('<g>'+''.join(SLOTS[x[2:-2]])+'</g>') if x in ('@@L1@@','@@H@@','@@L3@@') else x for x in o]
o=[''.join(SH) if x=='@@SH@@' else (''.join(SF) if x=='@@SF@@' else x) for x in o]
svg=f'<svg id="farm" aria-hidden="true" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMax slice"><defs>{_rim("rimL",-.5)}{_rim("rimR",.5)}{light_defs()}<linearGradient id="hzR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0d4a4" stop-opacity=".16"/><stop offset="1" stop-color="#f0d4a4" stop-opacity=".07"/></linearGradient><linearGradient id="hzT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0d4a4" stop-opacity=".11"/><stop offset="1" stop-color="#f0d4a4" stop-opacity="0"/></linearGradient><linearGradient id="trail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f0d4a4" stop-opacity="0"/><stop offset="1" stop-color="#f0d4a4" stop-opacity=".32"/></linearGradient><pattern id="snowf" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M0 0 h3 v3 h-3z" fill="none" stroke="{LT(.55)}" stroke-width=".7"/></pattern></defs>'+''.join(o)+'</svg>'
# lit windows and shop glass get their gradients, single sprites get the rim that faces the sun, then the filmic curve goes over every colour
svg=re.sub(r'fill="rgba\(240,212,164,0\.33\)"','fill="url(#win)"',svg); svg=re.sub(r'fill="rgba\(240,212,164,0\.3[45]\)"','fill="url(#sg)"',svg)
svg=re.sub(r'translate\((-?[\d.]+)([^>]*)url\(#rim\)',lambda m:f'translate({m.group(1)}{m.group(2)}url(#{"rimL" if float(m.group(1))<VPX else "rimR"})',svg).replace('url(#rim)','url(#rimL)')
svg=merge_shapes(flatten(film_svg(re.sub(r'<!--.*?-->','',svg))))
open(os.path.join(HERE,'..','..','assets','farm.svg'),'w').write(svg); print(len(svg))
