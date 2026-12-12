"""Read-only Gen4 OCV hypothesis. Python 3.10+, no device, network or binary output.
Run python ocv_segments.py DIRECTORY with the DTSI files listed in the companion report.
All offsets are zero-based uint16 indices relative to fg-profile-data, never SRAM addresses.
"""
from pathlib import Path
import hashlib, json, math, re, statistics, struct, sys

# Each block has three intercepts (unsigned /2048 V) and nine signed
# mantissas. The corresponding exponents occupy OTHER words' high bits.
EXP = {62:(48,52,56), 75:(61,65,69), 88:(76,80,84),
       163:(134,138,142), 177:(147,151,155), 190:(160,164,168)}
ASSOC = {1:{0:163,25:177,50:190}, 2:{0:62,25:75,50:88}}
FILES = {}
def source(path):
    raw = path.read_bytes()
    FILES[path.name] = hashlib.sha256(raw).hexdigest()
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", raw.decode("utf-8-sig"), flags=re.S)

def words(text):
    blocks = re.findall(r"qcom,fg-profile-data\s*=\s*\[([^]]*)\]", text)
    if len(blocks)!=1:
        raise ValueError("Expected one Gen4 block")
    return struct.unpack("<208H",bytes.fromhex(blocks[0]))

def qg(text,branch,temp):
    blocks=re.findall(r"qcom,pc-temp-v%d-lut\s*\{(.*?)\};"%branch,text,re.S)
    if len(blocks)!=1:
        raise ValueError("Expected one QG table")
    def field(name):
        return list(map(int,re.findall(r"-?\d+",re.search(
            r"qcom,lut-"+name+r"\s*=\s*([^;]+)",blocks[0])[1])))
    t,s,v=map(field,["col-legend","row-legend","data"])
    if len(v)!=len(t)*len(s) or len(set(s))!=len(s) or not all(0<=x<=10000 for x in s):
        raise ValueError("Invalid LUT")
    return sorted((x/10000,v[k*len(t)+t.index(temp)]/10) for k,x in enumerate(s))

def signed(n,bits):
    return (n+(1<<(bits-1)))%(1<<bits)-(1<<(bits-1))

def decode(w,start,part,wrong=False):
    a=start+4*part
    e=EXP[start][part]
    idx=(e,e+2,e+3) if start==75 else (e,e+1,e+2)
    if wrong:
        idx=(a+1,a+2,a+3)
    return [w[a]/2048]+[math.ldexp(signed(w[a+d],11)/512,signed(w[k]>>11,5))
                        for d,k in enumerate(idx,1)]

def mv(c,x):
    return 1000*(c[0]+x*(c[1]+x*(c[2]+x*c[3])))

# Fixed experimental cuts, NOT claimed to be firmware breakpoints.
def part(x,cut=.07):
    return 2 if x<cut else 1 if x<.5 else 0

def stats(errors):
    return dict(n=len(errors),mae_mV=round(statistics.mean(map(abs,errors)),3),
                max_abs_mV=round(max(map(abs,errors)),3))

def compare(w,start,points,wrong=False):
    c=[decode(w,start,j,wrong) for j in range(3)]
    def error(x,y):
        return mv(c[part(x)],x)-y
    return {name:stats([error(x,y) for x,y in points if lo<=x<=hi])
            for name,lo,hi in [('central',.1,.9),('all',0,1),('low',0,.06)]}

def cubic(points):
    # Local least squares in a normalized coordinate, converted to global SOC.
    l,h=points[0][0],points[-1][0]
    if len(points)<4 or h<=l:
        raise ValueError("Insufficient independent points")
    z=[((x-l)/(h-l),y/1000) for x,y in points]
    m=[[sum(x**(i+j) for x,y in z) for j in range(4)]+
       [sum(y*x**i for x,y in z)] for i in range(4)]
    for i in range(4):
        k=max(range(i,4),key=lambda j:abs(m[j][i]))
        m[i],m[k]=m[k],m[i]
        m[i]=[a/m[i][i] for a in m[i]]
        for k in range(4):
            if k!=i:
                m[k]=[a-m[k][i]*b for a,b in zip(m[k],m[i])]
    return [sum(m[j][-1]*math.comb(j,i)*(-l)**(j-i)/(h-l)**j
                for j in range(i,4)) for i in range(4)]

def quantize(c):
    if not 0<=round(c[0]*2048)<65536:
        raise ValueError("Intercept overflow")
    out=[round(c[0]*2048)/2048]
    for v in c[1:]:
        for e in range(-16,16):
            m=round(v*512/2**e)
            if -1024<=m<1024:
                out.append(m*2**e/512)
                break
        else:
            raise ValueError("Coefficient overflow")
    return out

def inverse(points):
    # Leave-one-out errors. No extrapolation from one segment to another.
    errors=[]
    for j in range(3):
        data=[p for p in points if part(p[0])==j]
        for k,(x,y) in enumerate(data):
            c=cubic(data[:k]+data[k+1:])
            errors.append((x,mv(c,x)-y,mv(quantize(c),x)-y))
    fit=[quantize(cubic([p for p in points if part(p[0])==j])) for j in range(3)]
    series=[mv(fit[part(k/10000)],k/10000) for k in range(10001)]
    return dict(loo_raw=stats([y for x,y,z in errors]),
                loo_quantized=stats([z for x,y,z in errors]),
                loo_central=stats([z for x,y,z in errors if .1<=x<=.9]),
                worst_soc_pct=round(max(errors,key=lambda e:abs(e[2]))[0]*100,2),
                descending_steps=sum(a>b for a,b in zip(series,series[1:])),
                jumps_mV=[round(mv(fit[j-1],x)-mv(fit[j],x),3) for j,x in [(2,.07),(1,.5)]])

def continuous(points,cut):
    # Interpolate a missing internal knot.
    def knot(x):
        a,b=max(p for p in points if p[0]<=x)
        c,d=min(p for p in points if p[0]>=x)
        return (b if a==c else b+(x-a)*(d-b)/(c-a))/1000
    pieces=[]
    for l,h in [(0,cut),(cut,.5),(.5,1)]:
        a,d=knot(l),knot(h)
        if a>d:
            raise ValueError("Nonmonotone knots")
        rows=[]
        for x,y in points:
            if l<x<h:
                t=(x-l)/(h-l)
                rows.append((3*t*(1-t)**2,3*t*t*(1-t),y/1000-a*(1-t)**3-d*t**3))
        aa,ab,bb,ay,by=[sum(v) for v in zip(*[(p*p,p*q,q*q,p*r,q*r) for p,q,r in rows])]
        det=aa*bb-ab*ab
        clip=lambda x:min(d,max(a,x))
        # Quadratic objective on a<=b<=c<=d. Test interior and all three edges.
        tied=clip((ay+by)/(aa+2*ab+bb))
        opts=[(a,clip((by-ab*a)/bb)),(clip((ay-ab*d)/aa),d),(tied,tied)]
        b,c=(ay*bb-by*ab)/det,(by*aa-ay*ab)/det
        if a<=b<=c<=d:
            opts.append((b,c))
        b,c=min(opts,key=lambda z:sum((p*z[0]+q*z[1]-r)**2 for p,q,r in rows))
        local=[a,3*(b-a),3*(a-2*b+c),d-3*c+3*b-a]
        coef=quantize([sum(local[j]*math.comb(j,i)*(-l)**(j-i)/(h-l)**j
                           for j in range(i,4)) for i in range(4)])
        # Rounding can undo monotonicity. Raise only the linear term as needed.
        _,u,v,r=coef
        xs=[l,h]
        if r and l<-v/(3*r)<h:
            xs.append(-v/(3*r))
        minimum=min(u+2*v*x+3*r*x*x for x in xs)
        if minimum<0:
            target=u-minimum
            step=2**(math.floor(math.log2(abs(target)))-9) if target else 2**-25
            coef[1]=math.ceil(target/step)*step
        if pieces:
            coef[0]+=math.ceil((mv(pieces[-1],l)-mv(coef,l))*2.048)/2048
        if quantize(coef)!=coef:
            raise ValueError("Unrepresentable constrained fit")
        pieces.append(coef)
    return pieces[::-1]

def checked_fit(points,cut):
    c=continuous(points,cut)
    e=[]
    for k,(x,y) in enumerate(points):
        if 0<x<1:
            fit=continuous(points[:k]+points[k+1:],cut)
            e.append((x,mv(fit[part(x,cut)],x)-y))
    slopes=[]
    for (l,h),(_,a,b,d) in zip([(.5,1),(cut,.5),(0,cut)],c):
        xs=[l,h]
        if d and l<-b/(3*d)<h:
            xs.append(-b/(3*d))
        slopes.extend(a+2*b*x+3*d*x*x for x in xs)
    jumps=[mv(c[j-1],x)-mv(c[j],x) for j,x in [(2,cut),(1,.5)]]
    if min(slopes)<0 or min(jumps)<0 or max(jumps)>1000/2048:
        raise ValueError("Nonmonotone fit or excessive join")
    return dict(loo_interior=stats([y for x,y in e]),loo_central=stats([y for x,y in e if .1<=x<=.9]),
                loo_low=stats([y for x,y in e if x<.1]),worst_soc_pct=round(max(e,key=lambda r:abs(r[1]))[0]*100,2),
                all_fit=stats([mv(c[part(x,cut)],x)-y for x,y in points]),
                min_slope_mV_per_pct=round(min(slopes)*10,6),monotone=min(slopes)>=0 and min(jumps)>=0,
                jumps_mV=[round(v,4) for v in jumps])

def main(root):
    root=root.resolve()
    FILES.clear()
    pairs={}
    for name,q,g in [('alium','jun15','jun15'),('mlp','sept28','sept24')]:
        text=source(root/f'paired-{name}-qg-{q}.dtsi')
        w=words(source(root/f'paired-{name}-gen4-{g}.dtsi'))
        for b,temps in ASSOC.items():
            for t,i in temps.items():
                p=qg(text,b,t)
                row=compare(w,i,p)
                row['start']=i
                row['wrong_local_exp']=compare(w,i,p,True)['central']
                if t==25:
                    row['swap']=compare(w,ASSOC[3-b][25],p)['central']
                pairs[f'{name}_V{b}_{t}']=row
    donor=root if (root/'M703.dtsi').exists() else root.parent.parent/'bn61-rosetta-pilot'
    m=source(donor/'M703.dtsi')
    if FILES['M703.dtsi']!='070c6699d1b79d8ac95dc8e58e0eadb10c11b505166b285b51712863d4af5df5':
        raise ValueError("Unexpected M703 reference")
    inv={f'V{b}_{t}':inverse(qg(m,b,t)) for b in ASSOC for t in ASSOC[b]}
    controls={}
    for f in [donor/'J3S.dtsi',donor/'Nabu.dtsi',root/'Goertek6100.dtsi',
              *sorted((root/'controlled-pairs').glob('*.dtsi'))]:
        w=words(source(f))
        controls[f.name]=dict(endpoint_mV=[round(mv(decode(w,i,0),1),2) for i in EXP],
                              roundtrip=all(quantize(decode(w,i,j))==decode(w,i,j)
                                            for i in EXP for j in range(3)))
    for family in ['pdx203','pdx206']:
        rows=[v['endpoint_mV'] for k,v in controls.items() if family in k]
        if len(rows)!=6 or not all(all(x<y for x,y in zip(a,b)) for a,b in zip(rows,rows[1:])):
            raise ValueError("Sony progression failed")
    if len(controls)!=27 or not all(c['roundtrip'] for c in controls.values()):
        raise ValueError("Missing or inconsistent controls")
    for k,v in pairs.items():
        if k.endswith('_25') and not (v['central']['n']==41 and v['central']['mae_mV']<7
            and v['central']['mae_mV']<v['swap']['mae_mV']
            and v['central']['mae_mV']<=v['wrong_local_exp']['mae_mV']):
            raise ValueError("Regression in 25 C reference comparison")
    return dict(scope='Offline OCV hypothesis only. No physical or installation approval.',
                starts=list(EXP),comparisons=pairs,M703_loo=inv,controls=controls,
                continuous_M703={cut:{f'V{b}_{t}':checked_fit(qg(m,b,t),cut/100)
                                     for b in ASSOC for t in ASSOC[b]} for cut in range(4,11)},
                sha256=dict(FILES),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())

if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent),
                     indent=2,sort_keys=True))
