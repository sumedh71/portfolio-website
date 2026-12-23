import random, math, re
random.seed(4)
W,H,HY,VX=1600,1000,560,800
def LT(a): return f'rgba(240,212,164,{a})'
SIL='#2a1c0c'; INK='#1e1409'; WOOL='#80613a'; WATER='#5d4322'
o=[]; A=o.append
def P(pts): return ' '.join(f'{x:.1f} {y:.1f}' for x,y in pts)

def farmhouse(x,b):
    s=[]
    s.append(f'<path d="M{x+18} {b-78} v-14 h8 v20z" fill="{INK}"/>')  # chimney
    s.append(f'<path d="M{x-38} {b} V{b-56} H{x+38} V{b}Z" fill="{SIL}"/>')
    s.append(f'<path d="M{x-44} {b-54} L{x} {b-88} L{x+44} {b-54}Z" fill="{INK}"/>')
    s.append(f'<path d="M{x-44} {b-54} L{x} {b-88} L{x+44} {b-54}" fill="none" stroke="{LT(.3)}" stroke-width="1.2"/>')
    for wx,wy in ((-24,-46),(14,-46),(-24,-24),(14,-24),(-6,-72)):
        s.append(f'<rect x="{x+wx}" y="{b+wy}" width="10" height="13" fill="{LT(.32)}"/><path d="M{x+wx+5} {b+wy} v13 M{x+wx} {b+wy+6.5} h10" stroke="{SIL}" stroke-width="1"/>')
    s.append(f'<path d="M{x-44} {b-30} L{x-38} {b-34} H{x+38} L{x+44} {b-30}Z" fill="{INK}"/>')  # porch roof
    s.append(f'<path d="M{x-40} {b-30} V{b} M{x-14} {b-30} V{b} M{x+14} {b-30} V{b} M{x+40} {b-30} V{b}" stroke="{LT(.35)}" stroke-width="1.3"/>')
    s.append(f'<rect x="{x-5}" y="{b-22}" width="9" height="22" fill="{INK}" stroke="{LT(.3)}"/>')
    s.append(f'<path d="M{x-40} {b-10} H{x-14} M{x+14} {b-10} H{x+40}" stroke="{LT(.25)}" stroke-width="1"/>')
    for i in range(4):
        s.append(f'<circle class="puff" style="animation-delay:{-i*1.6}s" cx="{x+22}" cy="{b-96}" r="4" fill="{LT(.25)}"/>')
    return ''.join(s)
def barn(x,b):
    s=[]
    s.append(f'<path d="M{x+55} {b} V{b-42} L{x+98} {b-30} V{b}Z" fill="{SIL}"/><path d="M{x+52} {b-62} L{x+102} {b-34} L{x+98} {b-30} L{x+55} {b-56}Z" fill="{INK}"/>')
    s.append(f'<rect x="{x+64}" y="{b-26}" width="26" height="26" fill="{INK}"/>')
    s.append(f'<path d="M{x-55} {b} V{b-60} H{x+55} V{b}Z" fill="{SIL}"/>')
    s.append(f'<path d="M'+' M'.join(f'{x+i} {b} V{b-60}' for i in range(-49,55,6))+f'" stroke="{LT(.07)}" stroke-width="1"/>')
    s.append(f'<path d="M{x-61} {b-58} L{x-50} {b-86} L{x} {b-104} L{x+50} {b-86} L{x+61} {b-58}Z" fill="{INK}"/>')
    s.append(f'<path d="M{x-61} {b-58} L{x-50} {b-86} L{x} {b-104} L{x+50} {b-86} L{x+61} {b-58}" fill="none" stroke="{LT(.38)}" stroke-width="1.4"/>')
    s.append(f'<rect x="{x-18}" y="{b-42}" width="36" height="42" fill="{INK}" stroke="{LT(.45)}" stroke-width="1.4"/>')
    s.append(f'<path d="M{x-18} {b-42} L{x} {b} L{x+18} {b-42} M{x-18} {b} L{x} {b-42} L{x+18} {b} M{x} {b-42} V{b}" stroke="{LT(.4)}" stroke-width="1.1" fill="none"/>')
    s.append(f'<rect x="{x-10}" y="{b-84}" width="20" height="18" fill="{INK}" stroke="{LT(.42)}" stroke-width="1.2"/><path d="M{x-10} {b-84} L{x+10} {b-66} M{x+10} {b-84} L{x-10} {b-66}" stroke="{LT(.35)}"/>')
    s.append(f'<path d="M{x-4} {b-92} h8 M{x} {b-92} v6" stroke="{LT(.4)}" stroke-width="1.4"/>')
    for wx in (-42,32):
        s.append(f'<rect x="{x+wx}" y="{b-44}" width="10" height="12" fill="{INK}" stroke="{LT(.35)}"/><path d="M{x+wx} {b-44} l10 12 m0 -12 l-10 12" stroke="{LT(.25)}"/>')
    s.append(f'<path d="M{x-7} {b-104} V{b-118} H{x+7} V{b-104}Z" fill="{SIL}"/><path d="M{x-10} {b-117} L{x} {b-126} L{x+10} {b-117}Z" fill="{INK}"/>')
    s.append(f'<path d="M{x-4} {b-114} V{b-106} M{x} {b-114} V{b-106} M{x+4} {b-114} V{b-106}" stroke="{LT(.3)}"/>')
    s.append(f'<path d="M{x} {b-126} V{b-142} M{x-7} {b-134} H{x+7}" stroke="{LT(.5)}" stroke-width="1"/>')
    s.append(f'<path d="M{x-6} {b-142} c2 -4 6 -5 8 -2 l3 -3 l1 3 l-2 2 c1 3 -2 4 -6 4z" fill="{LT(.55)}"/>')
    return ''.join(s)
def silo(x,b,h,w):
    s=[f'<path d="M{x-w} {b} V{b-h} A{w} {w*.9} 0 0 1 {x+w} {b-h} V{b}Z" fill="{SIL}"/>']
    s.append(f'<path d="M{x-w} {b-h} A{w} {w*.9} 0 0 1 {x+w} {b-h}" fill="none" stroke="{LT(.35)}" stroke-width="1.2"/>')
    s.append('<path d="'+' '.join(f'M{x-w} {y} H{x+w}' for y in range(b-h+8,b,9))+f'" stroke="{LT(.1)}"/>')
    s.append(f'<path d="M{x+w-4} {b} V{b-h-2} M{x+w-1} {b} V{b-h}" stroke="{LT(.25)}" stroke-width=".8"/>')
    s.append(f'<rect x="{x-w}" y="{b-h}" width="{w*.6}" height="{h}" fill="{LT(.05)}"/>')
    return ''.join(s)
def windpump(x,b,s,dur):
    t=b-130*s; R=24*s
    g=[f'<path d="M{x-16*s} {b} L{x-3*s} {t+6*s} M{x+16*s} {b} L{x+3*s} {t+6*s}" stroke="{SIL}" stroke-width="{2.4*s:.2f}"/>']
    br=[]
    for k in range(5):
        y0=b-k*24*s; y1=b-(k+1)*24*s
        w0=16*s-(13*s)*(b-y0)/(130*s); w1=16*s-(13*s)*(b-y1)/(130*s)
        br.append(f'M{x-w0:.1f} {y0:.1f} L{x+w1:.1f} {y1:.1f} M{x+w0:.1f} {y0:.1f} L{x-w1:.1f} {y1:.1f} M{x-w1:.1f} {y1:.1f} H{x+w1:.1f}')
    g.append(f'<path d="{" ".join(br)}" stroke="{SIL}" stroke-width="{1*s:.2f}"/>')
    g.append(f'<path d="M{x} {t} H{x-46*s} M{x-30*s} {t-10*s} L{x-50*s} {t-12*s} L{x-50*s} {t+12*s} L{x-30*s} {t+9*s}Z" stroke="{SIL}" stroke-width="{1.6*s:.2f}" fill="{SIL}"/>')
    bl=[]
    for k in range(18):
        a=math.radians(k*20); a2=a+math.radians(11)
        p=[(x+7*s*math.cos(a),t+7*s*math.sin(a)),(x+R*math.cos(a),t+R*math.sin(a)),(x+R*math.cos(a2),t+R*math.sin(a2)),(x+7*s*math.cos(a2),t+7*s*math.sin(a2))]
        bl.append('M'+P(p)+'Z')
    g.append(f'<g class="spin" style="animation-duration:{dur}s"><circle cx="{x}" cy="{t}" r="{R+1:.1f}" fill="none"/><path d="{" ".join(bl)}" fill="{SIL}" stroke="{LT(.22)}" stroke-width=".6"/><circle cx="{x}" cy="{t}" r="{R*.62:.1f}" fill="none" stroke="{LT(.2)}" stroke-width=".7"/><circle cx="{x}" cy="{t}" r="{3.2*s:.1f}" fill="{INK}" stroke="{LT(.4)}" stroke-width=".7"/></g>')
    return ''.join(g)

# ---------- figures ----------
def leg(x,top,ln,w,fill,cls,foot=0):
    f=f'<rect x="{x-w/2+.2:.1f}" y="{-1.6}" width="{w+foot:.1f}" height="1.8" fill="{INK}"/>' if foot else f'<rect x="{x-w/2:.1f}" y="-1.6" width="{w:.1f}" height="1.6" fill="{INK}"/>'
    return f'<g class="lg {cls}"><rect x="{x-w/2:.1f}" y="{top}" width="{w}" height="{-top}" fill="{fill}"/>{f}</g>'
def tail(d,cls='tail'):
    return f'<g class="{cls}">{d}</g>'
def cow():
    s=[leg(-22,-20,20,4,INK,'a'),leg(12,-20,20,4,INK,'b')]
    s.append(tail(f'<path d="M-30 -36 Q-35 -28 -33 -15" stroke="{SIL}" stroke-width="1.6" fill="none"/><ellipse cx="-33" cy="-14" rx="1.8" ry="3" fill="{INK}"/>'))
    s.append(f'<path d="M-30 -30 C-31 -38 -26 -42 -18 -41 L10 -41 C15 -41 19 -40 22 -37 C26 -39 31 -40 35 -38 L41 -31 C42 -28 40 -26 37 -26 L32 -27 C29 -25 25 -22 21 -20 C17 -18 13 -17 9 -17 L-22 -17 C-28 -17 -30 -23 -30 -30 Z" fill="{SIL}"/>')
    s.append(f'<g fill="{LT(.15)}"><ellipse cx="-14" cy="-33" rx="7" ry="4.5"/><ellipse cx="3" cy="-29" rx="5" ry="4"/><ellipse cx="-24" cy="-24" rx="3" ry="3.4"/><path d="M36 -31 L41 -31 C42 -28 40 -26 37 -26 L34 -27z"/></g>')
    s.append(f'<ellipse cx="-9" cy="-16" rx="4" ry="2.6" fill="{WOOL}"/><ellipse cx="31" cy="-39" rx="3.6" ry="1.6" transform="rotate(-25 31 -39)" fill="{INK}"/>')
    s.append(f'<path d="M33 -40 q.5 -4 4 -4.5" stroke="{LT(.55)}" stroke-width="1.1" fill="none"/><circle cx="35.5" cy="-34" r=".9" fill="{LT(.7)}"/>')
    s.append(f'<path d="M-26 -40.4 C-10 -41.6 8 -41.6 20 -39" stroke="{LT(.25)}" fill="none" stroke-width=".8"/>')
    s+= [leg(-16,-20,20,4,SIL,'b'),leg(6,-20,20,4,SIL,'a')]
    return ''.join(s)
def sheep():
    s=[leg(-9,-14,14,2.4,INK,'a'),leg(10,-14,14,2.4,INK,'b')]
    s.append(f'<g fill="{WOOL}"><ellipse cx="0" cy="-20" rx="17" ry="8.5"/><circle cx="-12" cy="-23" r="7"/><circle cx="-4" cy="-26" r="7.5"/><circle cx="5" cy="-26" r="7"/><circle cx="12" cy="-22" r="6.5"/><circle cx="-14" cy="-17" r="5"/></g>')
    s.append(f'<path d="M-10 -27 a3 3 0 0 1 5 0 M0 -30 a3 3 0 0 1 5 0 M-3 -21 a3 3 0 0 1 5 0 M7 -22 a3 3 0 0 1 5 0 M-13 -20 a3 3 0 0 1 5 0" stroke="{LT(.22)}" fill="none" stroke-width=".8"/>')
    s.append(f'<ellipse cx="20" cy="-22" rx="5.6" ry="4" transform="rotate(25 20 -22)" fill="{INK}"/><ellipse cx="16.5" cy="-25.5" rx="3" ry="1.3" transform="rotate(-20 16.5 -25.5)" fill="{INK}"/><circle cx="21" cy="-23.5" r=".7" fill="{LT(.7)}"/>')
    s+=[leg(-4,-14,14,2.4,INK,'b'),leg(5,-14,14,2.4,INK,'a')]
    return ''.join(s)
def horse():
    s=[leg(-21,-31,31,3.4,INK,'a',1.2),leg(16,-31,31,3.4,INK,'b',1.2)]
    s.append(tail(f'<path d="M-26 -46 C-34 -44 -37 -32 -33 -19 C-31 -28 -30 -36 -24 -42 Z" fill="{INK}"/>'))
    s.append(f'<path d="M-27 -37 C-28 -46 -20 -50 -10 -49 L10 -49 C15 -49 18 -51 20 -55 L27 -68 C29 -71 33 -72 35 -70 L44 -59 C45 -57 44 -55 42 -55 L36 -56 C33 -55 31 -52 29 -48 L24 -39 C22 -33 18 -31 13 -31 L-20 -31 C-25 -31 -27 -33 -27 -37 Z" fill="{SIL}"/>')
    s.append(f'<path d="M31 -71 l1.2 -5.5 l2.4 4.6z" fill="{SIL}"/><path d="M33 -71 C28 -66 24 -60 19 -53" stroke="{INK}" stroke-width="3.2" fill="none" stroke-linecap="round"/>')
    s.append(f'<path d="M30 -68 l-3 3 M27 -63 l-3 3 M24 -59 l-3 3" stroke="{INK}" stroke-width="1"/><circle cx="36" cy="-65" r=".9" fill="{LT(.7)}"/>')
    s.append(f'<path d="M-24 -46 C-14 -49.5 4 -49.5 14 -48.5" stroke="{LT(.25)}" fill="none" stroke-width=".8"/><path d="M37 -63 L44 -59" stroke="{LT(.3)}" stroke-width=".7"/>')
    s+=[leg(-15,-31,31,3.4,SIL,'b',1.2),leg(10,-31,31,3.4,SIL,'a',1.2)]
    return ''.join(s)
def pig():
    s=[leg(-13,-9,9,3,INK,'a'),leg(12,-9,9,3,INK,'b')]
    s.append(f'<path d="M-20 -14 C-21 -24 -12 -27 0 -27 C10 -27 16 -24 19 -19 L24 -18 C25 -16 25 -13 24 -12 L18 -11 C15 -8 10 -7 4 -7 L-14 -7 C-18 -7 -20 -10 -20 -14 Z" fill="{WOOL}"/>')
    s.append(f'<path d="M12 -24 l3 -5 l2 5z" fill="{SIL}"/><ellipse cx="24" cy="-15" rx="1.2" ry="2.8" fill="none" stroke="{SIL}"/><circle cx="17" cy="-20" r=".8" fill="{INK}"/>')
    s.append(f'<path d="M-20 -18 c-3 -1 -4 2 -2 3 c2 1 1 -3 -1 -2" stroke="{SIL}" fill="none"/><path d="M-16 -24 C-6 -27 6 -27 12 -25" stroke="{LT(.25)}" fill="none" stroke-width=".7"/>')
    s+=[leg(-8,-9,9,3,SIL,'b'),leg(7,-9,9,3,SIL,'a')]
    return ''.join(s)
def dog():
    s=[leg(-11,-13,13,2,INK,'a'),leg(9,-13,13,2,INK,'b')]
    s.append(tail(f'<path d="M-14 -16 Q-20 -17 -22 -23" stroke="{SIL}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'))
    s.append(f'<path d="M-14 -14 C-14 -18 -10 -19 -4 -19 L8 -19 L12 -24 C13 -26 16 -26 17 -24 L21 -21 C22 -20 21 -19 20 -19 L16 -18 L13 -13 C12 -11 10 -11 8 -11 L-12 -11 C-14 -11 -14 -12 -14 -14 Z" fill="{SIL}"/>')
    s.append(f'<path d="M13 -25 l1 -4 l2 3z" fill="{SIL}"/><path d="M9 -18 L13 -13 L11 -11 L8 -12z M19 -21 l2 0" fill="{LT(.35)}" stroke="{LT(.35)}" stroke-width=".6"/>')
    s+=[leg(-7,-13,13,2,SIL,'b'),leg(5,-13,13,2,SIL,'a')]
    return ''.join(s)
def person(tool='fork',hat='straw'):
    s=[leg(-1.5,-26,26,4.4,INK,'a',2.2),leg(1.5,-26,26,4.4,SIL,'b',2.2)]
    s.append(f'<g class="arm"><rect x="-1.6" y="-45" width="3.4" height="17" rx="1.6" fill="{INK}"/></g>')
    s.append(f'<path d="M-6.5 -26 L-6 -44 C-6 -47 -3 -48.5 0 -48.5 C3 -48.5 6 -47 6.5 -44 L7 -26 Z" fill="{SIL}"/>')
    s.append(f'<path d="M-4 -47 L-3 -38 M4 -47 L3.5 -38 M-3.5 -38 H4 V-30 H-3.5Z M-6.8 -27 H7" stroke="{LT(.32)}" stroke-width=".8" fill="none"/>')
    s.append(f'<circle cx="1.5" cy="-52.5" r="4.2" fill="{SIL}"/><path d="M5.2 -53 l1.6 1.4 l-1.4 .5" fill="{SIL}"/>')
    if hat=='straw':
        s.append(f'<ellipse cx="1.5" cy="-55.6" rx="8.6" ry="1.7" fill="{WOOL}"/><path d="M-2.6 -55.6 C-2.6 -61 5.6 -61 5.6 -55.6Z" fill="{WOOL}"/><path d="M-2.4 -57 H5.4" stroke="{INK}" stroke-width="1"/>')
    else:
        s.append(f'<path d="M-2.8 -54.6 C-3 -60 6 -60 5.8 -54.6 H9.4 L9 -53.6 H-2.8Z" fill="{INK}"/>')
    if tool=='fork':
        s.append(f'<path d="M7 -36 L-16 -64" stroke="{LT(.5)}" stroke-width="1.2"/><path d="M-16 -64 l-4.5 -4 M-16 -64 l-2.5 -6 M-16 -64 l-.3 -6.5 M-20.5 -68 l-1 -1.5 M-18.5 -70 l-.6 -1.6 M-16.3 -70.5 l0 -1.8" stroke="{LT(.5)}" stroke-width=".9"/>')
        s.append(f'<path d="M3 -45 L7.5 -36" stroke="{SIL}" stroke-width="3.4" stroke-linecap="round"/>')
    elif tool=='crook':
        s.append(f'<path d="M10 0 V-62 a4 4 0 0 0 -8 0 v2" stroke="{LT(.5)}" stroke-width="1.3" fill="none"/><path d="M3 -45 L10 -36" stroke="{SIL}" stroke-width="3.4" stroke-linecap="round"/>')
    elif tool=='lead':
        s.append(f'<path d="M3 -45 L-6 -34" stroke="{SIL}" stroke-width="3.4" stroke-linecap="round"/>')
    return ''.join(s)
def tractor():
    s=[]
    def wheel(cx,cy,r,spokes):
        sp=' '.join(f'M{cx} {cy} L{cx+r*.78*math.cos(math.radians(a)):.1f} {cy+r*.78*math.sin(math.radians(a)):.1f}' for a in range(0,360,360//spokes))
        tr=' '.join(f'M{cx+r*math.cos(math.radians(a)):.1f} {cy+r*math.sin(math.radians(a)):.1f} L{cx+(r-2.4)*math.cos(math.radians(a)):.1f} {cy+(r-2.4)*math.sin(math.radians(a)):.1f}' for a in range(0,360,20))
        return f'<g class="whl"><circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/><path d="{tr}" stroke="{LT(.25)}" stroke-width=".8"/><circle cx="{cx}" cy="{cy}" r="{r*.78:.1f}" fill="none" stroke="{LT(.3)}" stroke-width=".8"/><path d="{sp}" stroke="{LT(.35)}" stroke-width="1"/><circle cx="{cx}" cy="{cy}" r="{r*.2:.1f}" fill="{SIL}" stroke="{LT(.4)}" stroke-width=".6"/></g>'
    # hay wagon
    s.append(f'<path d="M-32 -10 H-26" stroke="{INK}" stroke-width="1.6"/>')
    s.append(f'<path d="M-82 -27 C-82 -40 -40 -42 -36 -27Z" fill="{WOOL}"/><path d="M-78 -31 q20 -6 40 0 M-74 -36 q14 -4 30 0" stroke="{SIL}" stroke-width=".8" fill="none"/>')
    s.append(f'<rect x="-84" y="-27" width="50" height="13" fill="{SIL}"/><path d="M-84 -27 H-34 M-84 -20 H-34" stroke="{LT(.3)}" stroke-width=".8"/>')
    s.append(wheel(-74,-7,7,6)); s.append(wheel(-44,-7,7,6))
    # tractor body
    s.append(f'<path d="M-6 -24 H26 C30 -24 32 -21 32 -17 V-11 H-6Z" fill="{SIL}"/><path d="M28 -22 V-12 M25 -22 V-12 M22 -22 V-12" stroke="{LT(.3)}" stroke-width=".7"/>')
    s.append(f'<path d="M18 -24 V-37 h3 V-24" fill="{INK}"/><path d="M-6 -24 H26" stroke="{LT(.35)}" stroke-width=".9"/>')
    for i in range(4):
        s.append(f'<circle class="puff" style="animation-delay:{-i*.7}s;animation-duration:2.8s" cx="19.5" cy="-40" r="2.5" fill="{LT(.28)}"/>')
    s.append(f'<path d="M-30 -18 C-30 -34 -2 -34 -2 -18Z" fill="{INK}"/><path d="M-18 -28 V-20 H-10" stroke="{SIL}" stroke-width="2.6" fill="none"/>')
    s.append(f'<path d="M4 -24 L0 -33 M-3 -34 H4" stroke="{LT(.45)}" stroke-width="1.3"/>')
    # driver
    s.append(f'<path d="M-20 -26 L-19 -42 C-19 -45 -11 -45 -10 -42 L-8 -28Z" fill="{SIL}"/><path d="M-11 -40 L-1 -33" stroke="{SIL}" stroke-width="3" stroke-linecap="round"/>')
    s.append(f'<path d="M-12 -28 H-2 V-20" stroke="{SIL}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    s.append(f'<circle cx="-14" cy="-49" r="4" fill="{SIL}"/><path d="M-18.4 -51 C-18.4 -56 -10 -56 -9.8 -51 H-6 L-6.4 -50 H-18.4Z" fill="{INK}"/>')
    s.append(wheel(-16,-15,15,8)); s.append(wheel(25,-7,7,6))
    s.append(f'<path d="M-32 -18 C-32 -36 0 -36 0 -18" fill="none" stroke="{LT(.3)}" stroke-width="1"/>')
    return ''.join(s)

def walker(content,y,s,dur,delay,cls='walk'):
    return f'<g class="{cls}" style="animation-duration:{dur}s;animation-delay:{delay}s"><g transform="translate(0 {y}) scale({s})"><g class="bd">{content}</g></g></g>'
def at(content,x,y,s=1,extra=''):
    return f'<g transform="translate({x} {y}) scale({s})"{extra}>{content}</g>'

# chickens and a farmer feeding them, by the farmhouse
hen=f'<path d="M-5 -6 C-6 -10 -2 -12 2 -11 L4 -14 C5 -16 7 -16 8 -14 L9 -12.5 L11 -12 L9 -11 C8 -7 5 -4 1 -4 L-3 -4 C-6 -4 -7 -6 -5 -6 Z" fill="{SIL}"/><path d="M-5 -7 L-9 -12 L-8 -9 L-10 -8 L-6 -5z" fill="{INK}"/><path d="M5 -15.5 l1 -1.5 l1 1.2 l1 -.8 v1.4" stroke="{LT(.5)}" stroke-width=".9" fill="none"/><path d="M0 -4 v4 M3 -4 v4" stroke="{INK}" stroke-width=".8"/>'

# ======================= PEOPLE (articulated, profile walk cycle) =======================
# A person is drawn 100 units tall, feet on y=0, facing +x. Joints are nested groups; each joint turns with a SMIL
# rotate whose angles come from adult gait curves (hip, knee, ankle, shoulder, elbow). The body's rise and fall and
# the walking speed are solved from the leg geometry so the planted foot neither floats nor slides.
HIP_Y=48; THIGH=23; SHIN=21.5; SOLE=3.3; HEEL=-3.4; TOE=9.8; SHOULDER=(-.6,-78.5); UPPER=20; FORE=15
GAIT={  # (fraction of the cycle from this leg's heel strike, degrees; clockwise = limb swings back)
 'hip':  [(0,-22),(.12,-17),(.3,-2),(.5,13),(.62,6),(.75,-11),(.87,-24)],
 'knee': [(0,3),(.15,15),(.4,4),(.6,36),(.72,60),(.86,22)],
 'ankle':[(0,-6),(.1,5),(.4,-8),(.58,17),(.7,4),(.86,-5)],
 'sh':   [(0,15),(.5,-16)],
 'el':   [(0,-9),(.5,-28)],
}
def _cr(table,u):  # periodic Catmull-Rom through (t,v) keys
    ts=[t for t,_ in table]; vs=[v for _,v in table]; n=len(ts); u%=1
    j=max(i for i in range(n) if ts[i]<=u)
    t0,t1=ts[j],(ts[(j+1)%n] if j+1<n else 1+ts[0])
    f=(u-t0)/(t1-t0)
    p0,p1,p2,p3=vs[(j-1)%n],vs[j],vs[(j+1)%n],vs[(j+2)%n]
    return .5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)
def _rot(x,y,a):
    a=math.radians(a); return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
def _foot_pts(h,k,an):
    kx,ky=_rot(0,THIGH,h); ax,ay=_rot(0,SHIN,h+k); ax+=kx; ay+=ky
    return [(ax+_rot(px,SOLE,h+k+an)[0], ay+_rot(px,SOLE,h+k+an)[1]) for px in (HEEL,TOE)]
GN=32  # samples per cycle
def gait_solve(carry=False):
    """returns per-sample angles for both legs/arms, body drop (to keep the lowest sole on the ground) and the stride"""
    S=[]
    for i in range(GN):
        u=i/GN; row={}
        for side,ph in (('n',0),('f',.5)):   # near (right) leg strikes at 0, far leg half a cycle later
            for j in ('hip','knee','ankle','sh','el'): row[j+side]=_cr(GAIT[j],u+ph)   # each arm swings back as its own leg swings forward
        lows=[]
        for side in 'nf':
            pts=_foot_pts(row['hip'+side],row['knee'+side],row['ankle'+side]); lows.append((max(p[1] for p in pts),side,pts))
        low=max(lows); row['drop']=HIP_Y-low[0]; row['stance']=low[1]; row['stx']=min(p[0] for p in low[2])
        S.append(row)
    # stride (one full cycle = two steps): the gap between the ankles at each heel strike, summed
    def ankle_x(r,q): return -THIGH*math.sin(math.radians(r['hip'+q]))-SHIN*math.sin(math.radians(r['hip'+q]+r['knee'+q]))
    stride=(ankle_x(S[0],'n')-ankle_x(S[0],'f'))+(ankle_x(S[GN//2],'f')-ankle_x(S[GN//2],'n'))
    return S,stride
GAIT_S,STRIDE=gait_solve()
def _vals(key,S,extra=''):
    return ';'.join(f'{S[i%GN][key]:.1f}{extra}' for i in range(GN+1))
def _rotanim(key,S,dur,begin):
    return f'<animateTransform attributeName="transform" type="rotate" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" calcMode="linear" values="{_vals(key,S," 0 0")}"/>'
def _shade(hexc,k):  # darken a #rrggbb toward ink for far-side limbs
    r,g,b=(int(hexc[i:i+2],16) for i in (1,3,5)); return '#%02x%02x%02x'%(int(r*k),int(g*k),int(b*k))
def _leg(c,far,anim):
    pants=_shade(c['pants'],.72) if far else c['pants']; boot=_shade(c['boots'],.8) if far else c['boots']
    hl='' if far else LT(.16)
    thigh=f'<path d="M-4.7 -1.5 C-5.2 6 -4.2 15 -3.3 23.2 L3.3 23.2 C3.9 15 5.2 6 4.9 -1.5Z" fill="{pants}"/>'
    shin=f'<path d="M-3.3 -.6 C-4.5 5 -3.6 12 -2.5 19.6 L2.3 20.6 C2.7 13 3.5 5.5 3.3 -.6Z" fill="{pants}"/>'
    boot=(f'<path d="M-2.9 -3.6 L-3 1.2 L-3.6 3.3 L8.9 3.3 C10.4 3.3 10.6 1.4 9.3 .7 L4.6 -1.2 L2.7 -3.6Z" fill="{boot}"/>'
          f'<path d="M-3.5 2.6 H9.4" stroke="{LT(.22) if not far else INK}" stroke-width=".7"/>')
    if not far:
        thigh+=f'<path d="M.4 1 C.6 9 .5 16 .3 22.6" stroke="{hl}" stroke-width=".45" fill="none"/>'
        shin+=f'<path d="M.2 .5 C.3 7 .1 13 -.1 19" stroke="{hl}" stroke-width=".45" fill="none"/><path d="M-2.4 17.4 H2.4" stroke="{LT(.12)}" stroke-width=".5"/>'
    a_h,a_k,a_a=anim
    return (f'<g transform="translate(0 {-HIP_Y})"><g>{a_h}{thigh}<g transform="translate(0 {THIGH})"><g>{a_k}{shin}'
            f'<g transform="translate(0 {SHIN})"><g>{a_a}{boot}</g></g></g></g></g></g>')
def _arm(c,far,anim,carry=None):
    top=_shade(c['top'],.72) if far else c['top']; skin=_shade(c['skin'],.78) if far else c['skin']
    upper=f'<path d="M-3 -1.8 C-3.6 6 -3.1 13 -2.5 20.2 L2.5 20.2 C2.9 13 3.5 6 2.8 -2.2Z" fill="{top}"/>'
    fore=(f'<path d="M-2.4 -.4 C-2.5 6 -2.2 11 -2 15 L2 15 C2.2 11 2.5 6 2.4 -.4Z" fill="{top}"/>'
          f'<path d="M-2.1 13.2 H2.1" stroke="{LT(.18) if not far else INK}" stroke-width=".6"/>'
          +(carry or '')+f'<path d="M-1.8 15 C-2.3 18 -1.7 21.3 -.1 22.2 C1.7 21.9 2.5 19 2 15Z" fill="{skin}"/><path d="M1.6 15.6 C2.8 16.6 3 18.2 2.2 19" stroke="{skin}" stroke-width="1.1" fill="none" stroke-linecap="round"/>')
    a_s,a_e=anim
    return (f'<g transform="translate({SHOULDER[0]} {SHOULDER[1]})"><g>{a_s}{upper}<g transform="translate(0 {UPPER})"><g>{a_e}{fore}</g></g></g></g>')
def _head(c):
    skin=c['skin']; hair=c['hair']
    g=(f'<path d="M-3.4 -86 L-3.6 -77.5 L2.8 -77.5 L2.6 -84.2Z" fill="{_shade(skin,.85)}"/>'
       f'<path d="M-6 -91 C-6.5 -97 -2 -100.5 2.5 -100 C6 -99.6 6.8 -96.5 6.4 -93.6 L6.6 -92.4 L8.3 -89.5 Q8.6 -88.7 7.8 -88.5 L6.9 -88.3 Q7.3 -87.4 6.9 -86.9 Q7.2 -86.1 6.6 -85.6 Q6.5 -84 5 -83.4 Q2.6 -82.6 .6 -83.6 L-.2 -84 Q-2.5 -84.4 -4.2 -85.6 C-5.8 -87 -6 -89 -6 -91Z" fill="{skin}"/>'
       f'<ellipse cx="-.9" cy="-90.3" rx="1.35" ry="2.2" fill="{_shade(skin,.86)}"/><path d="M-1.3 -91.6 q.9 .8 .3 2.2" stroke="{_shade(skin,.7)}" stroke-width=".35" fill="none"/>'
       f'<path d="M3.6 -93.4 h2" stroke="{hair}" stroke-width=".6" stroke-linecap="round"/><ellipse cx="4.6" cy="-92.2" rx=".55" ry=".45" fill="{INK}"/>'
       f'<path d="M6.3 -86.6 h-1" stroke="{_shade(skin,.7)}" stroke-width=".35"/>')
    hat=c.get('hat')
    if hat=='cap':
        g+=(f'<path d="M-6.3 -91.6 C-6.6 -98.6 -1.5 -101.6 3 -101 C5.8 -100.6 6.9 -98.4 6.8 -95.6 L-6.3 -95.2Z" fill="{c["hatc"]}"/>'
            f'<path d="M5.6 -96 C8.4 -96 11.2 -95.4 12.2 -94.6 C10.4 -94.1 7.6 -94.1 5.4 -94.4Z" fill="{_shade(c["hatc"],.8)}"/>'
            f'<path d="M-6.4 -95.3 C-2 -95.9 2.5 -96 6.8 -95.6" stroke="{LT(.2)}" stroke-width=".45" fill="none"/><path d="M-6 -91 C-6.2 -93 -6 -94.4 -5.4 -95" stroke="{hair}" stroke-width="1.2" fill="none"/>')
    elif hat=='straw':
        g+=(f'<path d="M-4.8 -96.6 C-5 -102 4.8 -102.6 5.2 -96.6Z" fill="{c["hatc"]}"/>'
            f'<path d="M-11.5 -96 C-6 -97.6 6 -97.8 12.4 -96.2 C13 -95.6 12 -95 10.5 -95.1 C4 -95.8 -4 -95.8 -10.6 -95 C-12 -95 -12.4 -95.6 -11.5 -96Z" fill="{c["hatc"]}"/>'
            f'<path d="M-4.9 -97.6 C-1 -98.4 2 -98.4 5.2 -97.7" stroke="{_shade(c["hatc"],.55)}" stroke-width="1" fill="none"/><path d="M-11 -95.6 C-4 -96.4 4 -96.5 12 -95.8" stroke="{LT(.25)}" stroke-width=".4" fill="none"/>')
    elif hat=='pony':
        g+=(f'<path d="M-6.4 -90 C-7.4 -97.6 -2.6 -101.4 2.8 -100.6 C6 -100.2 7 -97.6 6.6 -95.2 C4.6 -97.4 1 -97.6 -1.4 -96 C-2.6 -94.4 -3 -92 -3.2 -89.6 C-4.4 -88.6 -5.6 -88.6 -6.4 -90Z" fill="{hair}"/>'
            f'<path d="M-6 -94.6 C-9.6 -94 -11 -90 -10.4 -85.4 C-9.8 -82.4 -8.6 -81.4 -8 -82 C-8.8 -85 -8.2 -89.4 -5.6 -92.2Z" fill="{hair}"/><path d="M-6.4 -94.6 l1.4 -.4 l.3 1.4 l-1.3 .3z" fill="{c["hatc"]}"/>')
    else:
        g+=f'<path d="M-6.3 -90.4 C-7 -97.4 -2.2 -101 2.8 -100.4 C5.8 -100 6.9 -98 6.6 -95.6 C4.4 -96.8 1.2 -97 -1 -96 C-2.4 -94.6 -2.8 -92.4 -3 -90.2 C-4.4 -89.2 -5.6 -89.2 -6.3 -90.4Z" fill="{hair}"/>'
    return g
def _torso(c):
    top=c['top']
    return (f'<path d="M-5 -52 H5.2 L5.6 -45.6 Q.2 -43.6 -5.3 -45.8Z" fill="{c["pants"]}"/>'
            f'<path d="M-3.9 -81.4 C0 -83 4 -82.4 5.5 -79.4 C7 -75.4 6.9 -68 5.7 -60.4 L5.3 -49.6 L-5.1 -49.6 L-5.5 -60 C-6.8 -68 -7 -76.4 -3.9 -81.4Z" fill="{top}"/>'
            f'<path d="M-3.2 -81.6 C-.6 -80 2.2 -80.2 4 -81.8 L4.8 -80.2 C2.4 -78.4 -1.6 -78.6 -3.8 -80.2Z" fill="{_shade(top,.8)}"/>'
            f'<path d="M5 -79 C5.9 -72 5.8 -62 5.2 -50.2" stroke="{LT(.2)}" stroke-width=".45" fill="none"/>'
            f'<path d="M-5.2 -52.2 H5.4" stroke="{_shade(top,.7)}" stroke-width="1.1"/><path d="M1.2 -73 h3.6 v3.4 h-3.6z" fill="none" stroke="{_shade(top,.72)}" stroke-width=".45"/>'
            f'<path d="M-6.4 -72 C-6.6 -66 -6 -60 -5.4 -55" stroke="{LT(.1)}" stroke-width=".5" fill="none"/>')
def _carry_svg(carry):
    if carry=='bucket':
        return (f'<g transform="translate(0 21.4)"><path d="M-3.2 .2 Q0 -3.4 3.2 .2" stroke="{INK}" stroke-width=".5" fill="none"/>'
                f'<path d="M-3.4 .6 H3.4 L2.8 7.6 H-2.8Z" fill="{LT(.42)}" stroke="{INK}" stroke-width=".4"/><path d="M-3.2 1.8 H3.2" stroke="{LT(.7)}" stroke-width=".4"/></g>')
    if carry=='pot':   # held level in both hands at the waist; drawn on the near forearm, turned back upright
        return (f'<g transform="translate(0 13) rotate(86)"><path d="M-6 -1 H6 L4.9 7.4 H-4.9Z" fill="#3b2712" stroke="{INK}" stroke-width=".4"/><path d="M-6.4 -1.1 H6.4" stroke="{LT(.3)}" stroke-width=".9"/>'
                f'<g fill="#2c1d0c"><circle cx="-3" cy="-4.4" r="3.8"/><circle cx="2.8" cy="-5" r="4.2"/><circle cx="0" cy="-9" r="3.8"/></g><circle cx="-1.2" cy="-9.8" r="1.5" fill="{LT(.12)}"/></g>')
    return None
CARRY_POSE={'bucket':dict(eln=-4),'pot':dict(shn=-6,eln=-80,shf=-4,elf=-82)}
def _body(c,J,carry):
    """J(key) gives a joint's animation element, or a fixed-angle marker"""
    return (_arm(c,True,(J('shf'),J('elf')))+_leg(c,True,(J('hipf'),J('kneef'),J('anklef')))+_torso(c)+_head(c)
            +_leg(c,False,(J('hipn'),J('kneen'),J('anklen')))+_arm(c,False,(J('shn'),J('eln')),_carry_svg(carry)))
def _fixed_body(c,row,carry):
    body=_body(c,lambda k: f'__ROT{row[k]:.2f}__',carry)
    return re.sub(r'<g>__ROT(-?[\d.]+)__',lambda m: f'<g transform="rotate({m.group(1)})">',body)
def person_walk(c,dur,begin,carry=None):
    S=GAIT_S
    if carry=='bucket': S=[dict(r,shn=r['shn']*.25+3,eln=-4) for r in S]   # the loaded arm hangs nearly straight
    if carry=='pot': S=[dict(r,**CARRY_POSE['pot']) for r in S]
    bob=f'<animateTransform attributeName="transform" type="translate" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" calcMode="linear" values="{";".join(f"0 {S[i%GN][chr(100)+'rop']:.2f}" for i in range(GN+1))}"/>'
    body=_body(c,lambda k: _rotanim(k,S,dur,begin),carry)
    return f'<g><g>{bob}<g transform="rotate(2 0 -48)">{body}</g></g></g>'
def person_pose(c,row,carry=None,lean=2):
    if carry=='pot': row=dict(row,**CARRY_POSE['pot'])
    return f'<g transform="translate(0 {row["drop"]:.2f})"><g transform="rotate({lean} 0 -48)">{_fixed_body(c,row,carry)}</g></g>'
def person_stand(c,carry=None):
    st={'hipn':-3,'kneen':2,'anklen':1,'hipf':4,'kneef':3,'anklef':-6,'shn':4,'eln':-8,'shf':-2,'elf':-10}
    st.update(CARRY_POSE.get(carry,{}))
    if carry=='bucket': st['shn']=2
    st['drop']=HIP_Y-max(max(p[1] for p in _foot_pts(st['hip'+q],st['knee'+q],st['ankle'+q])) for q in 'nf')
    return person_pose(c,st,carry,1)
def person_front(c,carry=None):
    """standing, facing the viewer: the moment of turning round"""
    skin,top,pants,boots,hair=c['skin'],c['top'],c['pants'],c['boots'],c['hair']
    g=[]
    for sx in (-1,1):   # legs and boots
        g.append(f'<path d="M{sx*1} -50 L{sx*8.4} -50 L{sx*7.6} -26 L{sx*6.8} -4 L{sx*2.2} -4 L{sx*1.6} -26Z" fill="{pants if sx>0 else _shade(pants,.85)}"/>')
        g.append(f'<path d="M{sx*1.8} -4.6 L{sx*7.2} -4.6 L{sx*7.6} -.2 Q{sx*4.6} .6 {sx*1.4} -.2Z" fill="{boots}"/>')
    g.append(f'<path d="M-8.6 -52 H8.6 L8.4 -46 H-8.4Z" fill="{pants}"/>')
    g.append(f'<path d="M-10.6 -79.6 C-5 -82.2 5 -82.2 10.6 -79.6 L9.8 -60 L9.2 -49.4 H-9.2 L-9.8 -60Z" fill="{top}"/>'
             f'<path d="M-3.4 -81.6 L0 -76.6 L3.4 -81.6" fill="none" stroke="{_shade(top,.7)}" stroke-width="1"/><path d="M0 -76.6 V-50" stroke="{LT(.18)}" stroke-width=".5"/>'
             f'<path d="M-9.3 -52.2 H9.3" stroke="{_shade(top,.7)}" stroke-width="1.1"/>')
    if carry=='pot':
        for sx in (-1,1): g.append(f'<path d="M{sx*10.4} -79 C{sx*13.4} -72 {sx*13} -62 {sx*9} -58 L{sx*5} -57 L{sx*5.6} -60.6 L{sx*8.4} -62 C{sx*9.6} -66 {sx*9.4} -72 {sx*7.6} -77Z" fill="{top if sx>0 else _shade(top,.85)}"/>')
        g.append(f'<path d="M-6 -60 H6 L4.8 -52.4 H-4.8Z" fill="#3b2712" stroke="{INK}" stroke-width=".4"/><g fill="#2c1d0c"><circle cx="-3" cy="-64" r="4"/><circle cx="2.6" cy="-65" r="4.4"/><circle cx="0" cy="-69" r="4"/></g>')
        g.append(f'<ellipse cx="-5.6" cy="-58.4" rx="1.8" ry="1.4" fill="{skin}"/><ellipse cx="5.6" cy="-58.4" rx="1.8" ry="1.4" fill="{skin}"/>')
    else:
        for sx in (-1,1):
            g.append(f'<path d="M{sx*10.2} -79.6 C{sx*12.6} -76 {sx*12.8} -66 {sx*12.4} -56 L{sx*12} -44 L{sx*8.8} -44 L{sx*9.2} -56 L{sx*8.6} -72Z" fill="{top if sx>0 else _shade(top,.85)}"/>'
                     f'<path d="M{sx*8.9} -44 C{sx*8.7} -40.6 {sx*9.6} -37.4 {sx*10.6} -37 C{sx*11.8} -37.6 {sx*12.4} -40.6 {sx*12} -44Z" fill="{skin}"/>')
            if carry=='bucket' and sx>0: g.append(f'<path d="M7.6 -36 Q10.6 -39.6 13.6 -36" stroke="{INK}" stroke-width=".5" fill="none"/><path d="M7.2 -35.6 H14 L13.4 -28.6 H7.8Z" fill="{LT(.42)}" stroke="{INK}" stroke-width=".4"/>')
    g.append(f'<path d="M-2.8 -84 L-3 -78.6 H3 L2.8 -84Z" fill="{_shade(skin,.85)}"/>')
    g.append(f'<path d="M0 -100.2 C4.4 -100.2 6.4 -96.6 6.2 -92.6 C6 -88 3.8 -83.4 0 -83.4 C-3.8 -83.4 -6 -88 -6.2 -92.6 C-6.4 -96.6 -4.4 -100.2 0 -100.2Z" fill="{skin}"/>'
             f'<ellipse cx="-6.3" cy="-91.4" rx="1" ry="1.9" fill="{_shade(skin,.86)}"/><ellipse cx="6.3" cy="-91.4" rx="1" ry="1.9" fill="{_shade(skin,.86)}"/>'
             f'<ellipse cx="-2.3" cy="-92.4" rx=".55" ry=".45" fill="{INK}"/><ellipse cx="2.3" cy="-92.4" rx=".55" ry=".45" fill="{INK}"/><path d="M-3.3 -93.8 h2 M1.3 -93.8 h2" stroke="{hair}" stroke-width=".5"/>'
             f'<path d="M0 -92 v3.2 h-.8" stroke="{_shade(skin,.72)}" stroke-width=".4" fill="none"/><path d="M-1.6 -86.4 q1.6 .7 3.2 0" stroke="{_shade(skin,.6)}" stroke-width=".4" fill="none"/>')
    hat=c.get('hat')
    if hat=='cap': g.append(f'<path d="M-6.5 -93.4 C-6.8 -99.8 -3.4 -101.8 0 -101.8 C3.4 -101.8 6.8 -99.8 6.5 -93.4Z" fill="{c["hatc"]}"/><path d="M-6.2 -94 C-3 -92.2 3 -92.2 6.2 -94 C5.6 -92 2.6 -91 0 -91 C-2.6 -91 -5.6 -92 -6.2 -94Z" fill="{_shade(c["hatc"],.8)}"/>')
    elif hat=='straw': g.append(f'<path d="M-4.8 -96.6 C-5 -102.4 5 -102.4 4.8 -96.6Z" fill="{c["hatc"]}"/><ellipse cx="0" cy="-96.2" rx="12" ry="1.6" fill="{c["hatc"]}"/><path d="M-4.8 -97.6 H4.8" stroke="{_shade(c["hatc"],.55)}" stroke-width="1"/>')
    elif hat=='pony': g.append(f'<path d="M-6.6 -90 C-7.2 -98 -3.8 -101 0 -101 C3.8 -101 7.2 -98 6.6 -90 C6 -94 4 -96.6 0 -96.8 C-4 -96.6 -6 -94 -6.6 -90Z" fill="{hair}"/>')
    else: g.append(f'<path d="M-6.5 -90.6 C-7 -98.2 -3.6 -101 0 -101 C3.6 -101 7 -98.2 6.5 -90.6 C6 -94.6 3.8 -96.4 0 -96.6 C-3.8 -96.4 -6 -94.6 -6.5 -90.6Z" fill="{hair}"/>')
    return ''.join(g)

# ======================= HORSE HEAD (looking out over a stall's half door) =======================
def horse_head(coat,mane,blaze=False):
    """profile horse head and upper neck facing +x, poll at (0,0), about 40 units from poll to muzzle"""
    g=(f'<path d="M-2 1.6 C3.6 -2.4 10 -.4 16 4.8 C23.6 10 31.4 14.6 36.8 18.6 C39.8 20.8 40 25.6 37 27 C35 28.4 32.2 28 30.2 27.1 C28.6 28.8 26 29.4 24 28 C20.2 26 16.4 25 13 25 C8 25.4 4.2 23 3.6 18 C4 26 6.8 33 9 43 L-9 43 C-8 31 -5.6 14 -2 1.6Z" fill="{coat}"/>'
       # crest of the neck and mane falling on the far side
       f'<path d="M-1.8 1 C-5.2 11 -7.4 25 -8.4 43 L-12.2 43 C-12.6 40 -11.4 38.6 -12.4 36 C-12.8 33 -11.2 31.8 -12 29 C-12.2 26 -10.4 25 -11 22 C-11 19 -9.2 18.4 -9.6 15.4 C-9.4 12.6 -7.6 12 -7.8 9.4 C-7.4 6.6 -5.6 6 -5.4 3.6 C-4.6 1.6 -3 .4 -1.8 1Z" fill="{mane}"/>'
       f'<path d="M-6.4 8 C-7.6 16 -8.8 26 -9.6 38" stroke="{LT(.12)}" stroke-width=".6" fill="none"/>'
       # ears: near ear upright, far ear just behind it
       f'<path d="M-3.4 2 C-4.8 -3.4 -4.2 -8 -2.6 -10.4 C-1 -7.6 .4 -3 .8 1.4Z" fill="{_shade(coat,.75)}"/>'
       f'<path d="M-.6 1.4 C-1.6 -4.4 -.6 -9.2 1.4 -11.6 C2.8 -8.4 3.8 -3.6 3.6 1.6Z" fill="{coat}"/><path d="M.6 -.6 C.3 -4.4 1 -7.6 1.6 -9" stroke="{_shade(coat,.6)}" stroke-width=".7" fill="none"/>'
       # forelock
       f'<path d="M1 .4 C4.6 1.4 7 4 7.4 8.6 C5.4 6.4 3.4 5.4 1.2 5.6 C.4 4 .3 2 1 .4Z" fill="{mane}"/>'
       # cheek (masseter), eye with brow, nostril, mouth, chin groove
       f'<path d="M4.6 11.4 C9.6 10.4 13.4 14.6 12.8 20.4 C12.4 23.4 9.4 25 6.4 24" stroke="{LT(.14)}" stroke-width=".8" fill="none"/>'
       f'<path d="M10.6 6.4 C12 5.4 14 5.6 15.2 6.8" stroke="{_shade(coat,.6)}" stroke-width=".9" fill="none"/><ellipse cx="13" cy="8.2" rx="1.7" ry="1.15" transform="rotate(30 13 8.2)" fill="#140d05"/><circle cx="13.5" cy="7.8" r=".35" fill="{LT(.7)}"/>'
       f'<path d="M34.4 21.6 C36 21.4 37.2 22.6 36.8 24.2" stroke="#140d05" stroke-width="1" fill="none"/><path d="M30.4 27 C31.8 26.6 33.4 26.4 35 26.6" stroke="#140d05" stroke-width=".6" fill="none"/>'
       f'<path d="M24.6 27.6 C26.4 27 27.8 27.2 28.8 27.8" stroke="{_shade(coat,.6)}" stroke-width=".5" fill="none"/>'
       # rim light along the forehead and nose
       f'<path d="M-1.6 1.4 C4 -2 10 0 16 4.8 C23.6 10 31.4 14.6 36.8 18.6" stroke="{LT(.32)}" stroke-width=".7" fill="none"/>'
       # halter: noseband, cheekpiece to the poll, throatlatch
       f'<path d="M23.4 11.6 C25.6 16.6 26.2 22.6 25.4 27.6" stroke="{LT(.42)}" stroke-width="1.1" fill="none"/>'
       f'<path d="M24.2 18.6 C18 17.6 12 15.6 6 10 C3.6 7.4 1.6 4 .8 1.6" stroke="{LT(.42)}" stroke-width="1" fill="none"/><circle cx="24.2" cy="18.8" r=".9" fill="{LT(.55)}"/>'
       f'<path d="M3.6 6.8 C3 11 3.4 15.4 4.4 18.6" stroke="{LT(.32)}" stroke-width=".8" fill="none"/>')
    if blaze: g+=f'<path d="M8.4 3.4 C14 6.4 22 12 30 17.6 C32.6 19.6 34 21 34.4 22.2 C31.4 21 29 19.4 26.6 17.8 C20 13.4 13 9 8.4 5.6 C7.6 4.6 7.6 3.8 8.4 3.4Z" fill="{LT(.38)}"/>'
    return g

# ======================= TRACTOR (front-end loader) seen head-on and from behind =======================
def loader_front():
    s=[]
    for sx in (-1,1):   # big rear tyres, then front tyres just inside them
        s.append(f'<rect x="{sx*25-4.6 if sx>0 else -29.6}" y="-24" width="9.2" height="24" rx="3" fill="{INK}"/>'
                 +''.join(f'<path d="M{sx*25-4.2 if sx>0 else -29.2} {-22+k*3.2} h8.4" stroke="{LT(.16)}" stroke-width=".6"/>' for k in range(7)))
        s.append(f'<rect x="{sx*15-3 if sx>0 else -18}" y="-14" width="6" height="14" rx="2" fill="{INK}"/>'+''.join(f'<path d="M{sx*15-2.6 if sx>0 else -17.6} {-12.4+k*2.6} h5.2" stroke="{LT(.16)}" stroke-width=".5"/>' for k in range(5)))
        s.append(f'<path d="M{sx*21} -21 C{sx*21} -26 {sx*29} -26 {sx*29} -21" fill="none" stroke="{SIL}" stroke-width="2.2"/>')   # mudguards
    s.append(f'<path d="M-6 -12 V-28 H6 V-12Z" fill="{SIL}"/><path d="M-4.6 -26 h9.2 M-4.6 -23.6 h9.2 M-4.6 -21.2 h9.2 M-4.6 -18.8 h9.2 M-4.6 -16.4 h9.2" stroke="{INK}" stroke-width=".6"/>')   # grille
    s.append(f'<rect x="-8.4" y="-29" width="3" height="2.2" fill="{LT(.85)}"/><rect x="5.4" y="-29" width="3" height="2.2" fill="{LT(.85)}"/>')
    s.append(f'<path d="M-13 -28 V-52 H13 V-28Z" fill="{INK}"/><path d="M-11 -30 V-49 H11 V-30Z" fill="{LT(.22)}"/>')   # cab and windscreen
    s.append(f'<path d="M-4.6 -30 C-4.6 -35 4.6 -35 4.6 -30Z" fill="{INK}"/><circle cx="0" cy="-38" r="3.1" fill="{INK}"/><path d="M-3.6 -39.6 C-3.6 -43.4 3.6 -43.4 3.6 -39.6Z" fill="{INK}"/><path d="M-5 -40 H5" stroke="{INK}" stroke-width="1"/>')   # driver: shoulders, head, cap
    s.append(f'<rect x="-15" y="-55" width="30" height="3.4" fill="{SIL}"/><circle cx="-13" cy="-56" r="1.2" fill="{LT(.8)}" class="blink"/><path d="M-13 -46 h-4 v5 M13 -46 h4 v5" stroke="{INK}" stroke-width=".8" fill="none"/><rect x="-18.2" y="-42" width="2.6" height="4" fill="{LT(.45)}"/><rect x="15.6" y="-42" width="2.6" height="4" fill="{LT(.45)}"/>')
    s.append(f'<path d="M8 -50 V-56" stroke="{INK}" stroke-width="1.6"/>')   # exhaust stack
    for sx in (-1,1): s.append(f'<path d="M{sx*14} -34 L{sx*21} -16 L{sx*21} -6" stroke="{SIL}" stroke-width="2.6" fill="none" stroke-linejoin="round"/>')   # loader arms
    s.append(f'<path d="M-24 -9 H24 L25.5 0 H-25.5Z" fill="{SIL}" stroke="{LT(.35)}" stroke-width=".5"/><path d="M-24 -9 H24" stroke="{LT(.45)}" stroke-width=".7"/>'
             +''.join(f'<path d="M{x} 0 v1.2" stroke="{INK}" stroke-width="1.2"/>' for x in range(-22,23,5)))   # bucket with teeth
    return ''.join(s)
def loader_rear():
    s=[]
    for sx in (-1,1):
        s.append(f'<rect x="{sx*25-5 if sx>0 else -30}" y="-26" width="10" height="26" rx="3.2" fill="{INK}"/>'+''.join(f'<path d="M{sx*25-4.6 if sx>0 else -29.6} {-24+k*3.3} h9.2" stroke="{LT(.18)}" stroke-width=".6"/>' for k in range(7)))
        s.append(f'<path d="M{sx*20} -23 C{sx*20} -29 {sx*30} -29 {sx*30} -23" fill="none" stroke="{SIL}" stroke-width="2.4"/>')
        s.append(f'<path d="M{sx*21} -30 L{sx*23} -14" stroke="{SIL}" stroke-width="2.2"/>')   # loader arms seen past the cab
    s.append(f'<path d="M-13 -22 V-52 H13 V-22Z" fill="{INK}"/><path d="M-11 -26 V-49 H11 V-26Z" fill="{LT(.2)}"/>')   # cab, rear window
    s.append(f'<path d="M-5 -26 C-5 -31.6 5 -31.6 5 -26Z" fill="{INK}"/><circle cx="0" cy="-35" r="3.2" fill="{INK}"/><path d="M-3.6 -36.6 C-3.6 -40.4 3.6 -40.4 3.6 -36.6Z" fill="{INK}"/>')   # back of the driver
    s.append(f'<rect x="-15" y="-55" width="30" height="3.4" fill="{SIL}"/><circle cx="-13" cy="-56" r="1.2" fill="{LT(.8)}" class="blink"/><path d="M8 -50 V-57" stroke="{INK}" stroke-width="1.6"/>')
    s.append(f'<rect x="-12" y="-21" width="24" height="9" fill="{SIL}"/><rect x="-11" y="-19.6" width="2.6" height="2" fill="{LT(.55)}"/><rect x="8.4" y="-19.6" width="2.6" height="2" fill="{LT(.55)}"/>'
             f'<path d="M-6 -10 H6 M0 -12 V-6 M-2.4 -6 h4.8" stroke="{INK}" stroke-width="1.4"/><circle cx="0" cy="-7.4" r="1.1" fill="{LT(.4)}"/>')   # rear housing, tail lights, three-point hitch and PTO
    return ''.join(s)
