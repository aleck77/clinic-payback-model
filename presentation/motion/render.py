#!/usr/bin/env python3
"""Editable, deterministic Clinic Payback motion composition. Python stdlib + FFmpeg."""
from __future__ import annotations
import argparse, hashlib, html, json, os, re, subprocess, tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIR = Path(__file__).resolve().parent
FPS, SIZE = 30, 1080

BG, INK, SOFT, LINE, TILE = '#F4F2EE', '#25333B', '#435560', '#D6D1C9', '#ECE8E2'
TEAL, AMBER, GREY = '#087D73', '#D38929', '#667985'
NS = {'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load():
    claims_file=DIR/'claims.json'
    claims = json.loads(claims_file.read_text(encoding='utf-8'))
    assert claims['case_id']=='clinic-payback' and claims['data_classification']=='synthetic training data'
    db={c['id']:c for c in claims['claims']}
    assert len(db)==6 and all(c['evidence'] for c in db.values())
    book=(DIR.parent.parent/claims['sources']['workbook']).resolve(strict=True)
    assert sha(book)=='3211bb434d38c4cb5779a9a1ae472afa58d7c73a2682bb39f68afb2d4598022d', 'unreviewed workbook'
    def rowdata(z,n):
        return {c.get('r'):c.findtext('m:v',None,NS) for c in ET.fromstring(z.read(f'xl/worksheets/sheet{n}.xml')).findall('.//m:c',NS)}
    with ZipFile(book) as z:
        a,b=rowdata(z,1),rowdata(z,16)
    history=[float(a[f'N{r}']) for r in range(3,15)]
    pay=db['payback']['values']
    assert history[-1]==pay['historical_close_p12_eur']
    options=(
        ('base_p','Base',GREY,'P',4,''),
        ('fifth_clinician_p','Fifth clinician','#705393','T',5,'10 8'),
        ('aov_plus_3_materials_minus_3_p','AOV +3% / Cost -3%',TEAL,'Q',5,''),
        ('aov_plus_5_materials_minus_5_p','AOV +5% / Cost -5%','#A45F21','R',5,''),
    )
    styles=[]; curves=[]
    for key,label,color,col,weight,dash in options:
        seq=[history[-1]]+[float(b[f'{col}{j}']) for j in range(3,15)]
        first=12+next(i for i,v in enumerate(seq) if v>=0)
        assert first==pay[key], (key,first,pay[key])
        styles.append((label,color,col,weight,dash))
        curves.append((seq,first))
    return db,(history,styles,curves),{'workbook':sha(book),'claims':sha(claims_file),'storyboard':sha(DIR/'storyboard.md'),'renderer':sha(Path(__file__))}

def qa_scenario(path, series):
    """Apply one isolated preview curve after the release workbook is validated."""
    import math
    raw = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(raw,dict):
        raise SystemExit('QA scenario JSON must be an object.')
    if (raw.get('schema_version'), raw.get('scenario'), raw.get('periods')) != (1, 'aov_plus_3_materials_minus_3_p', list(range(13,25))):
        raise SystemExit('Invalid QA scenario identity or periods.')
    balance, rates = raw.get('balance'), raw.get('rates')
    def nums(x, length):
        return isinstance(x,list) and len(x)==length and all(type(v) in (float,int) and math.isfinite(v) for v in x)
    if not nums(balance,12) or not nums(rates,2) or any(abs(v)>1 for v in rates):
        raise SystemExit('Invalid QA balances or rates.')
    hist, styles, curves = series
    seq = [hist[-1], *balance]
    first = next((p for p,v in enumerate(seq,12) if v>=0), None)
    if first is None or type(raw.get('payback')) is not int or first != raw['payback']:
        raise SystemExit('QA payback does not match the first nonnegative balance.')
    def fmt(x):
        return f'{x:+.0%}' if x else '0%'
    styles, curves = list(styles), list(curves)
    styles[2]=(f'AOV {fmt(rates[0])} / Cost {fmt(rates[1])}', *styles[2][1:])
    curves[2]=(seq,first)
    return hist, styles, curves

def read_config(path):
    conf=json.loads(path.read_text(encoding='utf-8'))
    assert conf['schema_version']==1
    assert len(conf['scenes'])==6
    minimum=[5,5,6,6,4,5]
    boundaries=[0]
    copy=[]
    for scene, min_seconds in zip(conf['scenes'],minimum):
        seconds=scene['seconds']
        label=scene['label']; title=scene['title']
        assert isinstance(seconds,int) and min_seconds<=seconds<=20, 'duration must preserve animation plus reading hold'
        assert 1<=len(label)<=31 and 1<=len(title)<=35 and all(c.isprintable() for c in label+title), 'use short single-line headings'
        copy.append((label,title))
        boundaries.append(boundaries[-1]+FPS*seconds)
    return tuple(boundaries),tuple(copy)

def ease(t,a,b):
    v=max(0,min(1,(t-a)/(b-a)))
    return v*v*(3-2*v)

def txt(x,y,s,size=34,color=INK,w=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{w}" text-anchor="{anchor}">{html.escape(str(s))}</text>'

def r(x,y,w,h,fill,rx=0):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(0,w):.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}"/>'

def line(x,y,x2,y2,c=LINE,w=2,dash=''):
    extra=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<path d="M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}" fill="none" stroke="{c}" stroke-width="{w}"{extra}/>'

def circle(x,y,rad,c):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rad}" fill="{c}"/>'

def group(s,opacity=1,dy=0):
    return f'<g opacity="{opacity:.4f}" transform="translate(0 {dy:.2f})">{s}</g>'

def appear(s,t,a,b):
    e=ease(t,a,b)
    return group(s,e,15*(1-e))

def wrap(scene,body):
    return wrap_frame(scene+1, COPY[scene][0], COPY[scene][1], body)

def wrap_frame(idx,label,title,b):
 top=txt(80,87,label,26,SOFT,700)+txt(80,170,title,49,INK,600)
 foot=line(80,989,1000,989)+txt(80,1040,'Synthetic training data',28,SOFT,400)+txt(1000,1040,f'{idx:02d} / 06',28,SOFT,700,'end')
 return '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080" font-family="DejaVu Sans">'+r(0,0,1080,1080,BG)+top+b+foot+'</svg>'
def scene1(t, claims):
 v=claims['p15_baseline']['values']; cap=v['regular_slots']; req=round(v['requests']); gap=round(v['unserved'])
 assert req==cap+gap and cap%5==0
 b=txt(80,255,f'P{v["period"]} forecast  /  One tile = 5 requests',31,SOFT,400)
 capacity_tiles=cap//5
 total_tiles=(req+4)//5
 for i in range(total_tiles):
  x=80+(i%19)*49; y=306+(i//19)*49
  b+=r(x,y,36,36,'#E6E0D9',8)
  delay=.18+i*(1.9/capacity_tiles) if i<capacity_tiles else 2.28+(i-capacity_tiles)*(.75/(total_tiles-capacity_tiles))
  weight=1 if i<total_tiles-1 else (req%5 or 5)/5
  tile=r(x,y,36*weight,36,TEAL if i<capacity_tiles else '#A45F21',8)
  b+=group(tile,ease(t,delay,delay+.20),0)
 for j,(val,label,col) in enumerate(((req,'Forecast requests',INK),(cap,'Regular slots',TEAL),(gap,'Unserved requests','#A45F21'))):
  x=80+j*314
  k=r(x,649,292,126,TILE,14)+txt(x+20,712,val,52,col,700)+txt(x+20,753,label,26,SOFT,400)
  b+=appear(k,t,.45+j*.97,1.05+j*1.1)
 price=[(round(v['aov_eur']),'AOV per visit'),(round(v['materials_eur']),'Materials per visit')]
 for j,(val,l) in enumerate(price):
  x=80+j*470
  b+=appear(r(x,818,452,104,TILE,14)+txt(x+22,883,f'€{val}',44,INK,700)+txt(x+162,881,l,27,SOFT,400),t,3.20,3.85)
 return wrap_frame(1, COPY[0][0], COPY[0][1], b)
def scene3(t, claims):
 v=claims['funnel_and_return']['values']
 b=txt(80,248,'P2–P6 cohorts · Shares of acquired contacts',31,SOFT,400)
 names=('Contacts','Requested','First visit')
 for x,label,k,color in ((80,'Paid','paid',TEAL),(552,'Referral','referral','#A45F21')):
  q=v[k];cx=x+166
  b+=r(x,299,448,606,TILE,20)+txt(cx,366,label,39,INK,600,'middle')
  for j,field in enumerate(('contacts','requested','visited')):
   c=q[field]; y=398+112*j
   b+=txt(cx,y+22,names[j],25,SOFT,600,'middle')
   e=ease(t,.28+j*.87,1.22+j*.87)
   width=274*c/q['contacts']*e
   b+=r(cx-width/2,y+36,width,52,color,9)
   b+=group(txt(cx,y+72,f'{c:,}',31,'#FFFFFF',700,'middle')+txt(x+324,y+71,f'{c/q["contacts"]:.1%}',27,INK,600),ease(e,.41,.92),0)
  rr=q['returned']/q['eligible']
  z=line(x+25,752,x+423,752)+txt(x+33,805,f'{rr:.1%}',46,color,700)+txt(x+222,800,'repeat visit',29,INK,600)+txt(x+224,843,f'{q["returned"]} / {q["eligible"]} eligible',27,SOFT,400,'middle')
  b+=appear(z,t,3.40,4.35)
 b+=appear(txt(540,950,f'Return window: {v["return_window_working_days"]} working days',29,SOFT,400,'middle'),t,3.5,4.4)
 return wrap_frame(3, COPY[2][0], COPY[2][1], b)
def scene4(t, claims, series):
 hist, styles, curves=series
 vals=hist+[n for (seq,_) in curves for n in seq]
 lo=min(-80000, int(min(vals)//20000)*20000); hi=max(100000,(int(max(vals)//50000)+1)*50000)
 X=lambda i:130+(i-1)/23*835
 Y=lambda v:730-(v-lo)/(hi-lo)*370
 b=txt(80,233,'Accumulated result after investment (EUR)',31,SOFT,400)
 b+=r(X(12),345,X(24)-X(12),385,'#ECE8E2')
 b+=txt(139,318,'ACTUAL',24,SOFT,700)+txt(X(12)+14,318,'FORECAST',24,SOFT,700)
 for v in [k for k in (-100000,-75000,0,50000,100000,150000,200000) if lo<=k<=hi]:
  l=f'{v//1000}k' if v else '0'
  y=Y(v); b+=line(130,y,965,y,GREY if v==0 else LINE,2,'8 8' if v==0 else '')+txt(115,y+8,l,23,SOFT,400,'end')
 b+=line(X(12),345,X(12),730,GREY,2,'6 7')
 def path(seq,start,color,w,dash,progress):
  a=min(len(seq)-1,progress*(len(seq)-1)); i=int(a)
  pts=[(X(start+j),Y(v)) for j,v in enumerate(seq[:i+1])]
  if i<len(seq)-1:
   e=a-i
   pts.append((X(start+i+e),Y(seq[i]+(seq[i+1]-seq[i])*e)))
  pol=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
  return f'<polyline points="{pol}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{dash or "none"}"/>'
 b+=path(hist,1,INK,5,'',ease(t,0,.68))
 for i,((_,col,_,w,dash),(seq,first)) in enumerate(zip(styles,curves)):
  pr=ease(t,.79+.2*i,4.05+.2*i)
  b+=path(seq,12,col,w,dash,pr)
  b+=''.join(circle(X(12+j),Y(v),3,col) for j,v in enumerate(seq) if j and j<=int(pr*12))
  if i>=2:
   b+=appear(circle(X(first),Y(seq[first-12]),7,col),t,3,4)
 for j in [1,6,12,17,20,24]:
  b+=txt(X(j),778,f'P{j}',26,SOFT,600,'middle')
 for i,((label,col,_,_,dash),(_,first)) in enumerate(zip(styles,curves)):
  x=80+(i%2)*477;y=846+(i//2)*65
  card=line(x,y-8,x+36,y-8,col,5,dash)+txt(x+47,y,label,25,INK,600)+txt(x+438,y,f'P{first}',31,col,700,'end')
  b+=appear(card,t,1.05+i*.38,1.65+i*.42)
 b+=txt(80,959,'Cost = materials per visit',23,SOFT,400)
 return wrap_frame(4, COPY[3][0], COPY[3][1], b)


def dash_card(x,y,width,value,label,color=INK):
    return r(x,y,width,167,TILE,18)+txt(x+24,y+80,value,62,color,700)+txt(x+24,y+134,label,29,SOFT,700)

def scene2(t,d):
    h=d['hiring']['values']; cap=d['p15_baseline']['values']['regular_slots']; total=cap+h['incremental_slots']
    req=round(d['p15_baseline']['values']['requests']); plot=900; gain=ease(t,.7,2.4)
    body=txt(80,391,'Regular appointment slots · P15',34,INK,700)
    body+=r(80,432,plot,72,LINE)+r(80,432,plot*cap/total,72,TEAL)
    body+=r(80+plot*cap/total,432,plot*(total-cap)/total*gain,72,'#51A299')
    body+=line(80+plot*req/total,423,80+plot*req/total,515,AMBER,5)
    body+=txt(80,580,f'{cap} slots with four clinicians',33,SOFT,700)+appear(txt(1000,630,f'{total} slots with five',33,SOFT,700,'end'),t,1.3,2.4)
    body+=appear(dash_card(80,687,440,f'P{h["payback_period_four"]}','Base payback')+dash_card(560,687,440,f'P{h["payback_period_five"]}','Hiring payback'),t,2.6,3.4)
    body+=appear(txt(80,924,'More capacity. No earlier payback in this model.',32,INK,700),t,3.6,4.4)
    return wrap(1,body)

def scene5(t,d):
    v=d['clinicians_p12']['values']; b=txt(80,370,'Two clinician examples · observed P12',34,SOFT,700)
    for x,head,k,color in ((80,'Higher AOV','higher_aov',TEAL),(560,'Lower materials','lower_materials','#A45F21')):
        q=v[k];cx=x+220
        b+=r(x,419,440,408,TILE,18)+txt(cx,490,head,37,INK,700,'middle')
        b+=txt(cx,573,f'€{round(q["aov_eur"])} AOV',48,INK,700,'middle')
        b+=appear(txt(cx,652,f'− €{round(q["materials_eur"])} materials',36,SOFT,700,'middle'),t,.65,1.55)
        b+=line(x+37,685,x+403,685)
        b+=appear(txt(cx,766,f'€{round(q["after_materials_eur"])}',58,color,700,'middle'),t,1.45,2.35)
    b+=appear(txt(540,914,'Per visit, after materials only',36,SOFT,700,'middle'),t,1.85,2.6)
    return wrap(4,b)

def scene6(t,d):
    b=r(80,381,920,20,LINE,7)+r(80,381,920*.80,20,TEAL,7)
    for i,(tag,body) in enumerate((('01','Improve unit economics first.'),('02','Hire when demand covers the full cost.'),('03','Test ads with spare slots and viable margins.'))):
        yy=495+i*115
        x=txt(80,yy,tag,33,TEAL,700)+txt(151,yy,body,32,INK,700)
        b+=appear(x,t,.38+i*.50,.92+i*.50)
    b+=appear(r(80,827,920,93,'#DCEAE4',12)+txt(540,886,'Workbook + source data on GitHub',34,INK,700,'middle'),t,2.2,3.1)
    return wrap(5,b)

BOUND,COPY=read_config(DIR/"motion.json")

def render_svg(frame,claims,series):
    i=next(i for i in range(6) if BOUND[i]<=frame<BOUND[i+1])
    t=(frame-BOUND[i])/FPS
    if i==3: return scene4(t,claims,series)
    return [scene1,scene2,scene3,None,scene5,scene6][i](t,claims)

def tool(*command,capture=False):
    return subprocess.run(command,check=True,text=True,capture_output=capture,timeout=240)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--config',type=Path,default=DIR/'motion.json')
    parser.add_argument('--qa-scenario-data',type=Path,help='isolated draft input for the +3/-3 series in scene 4')
    opt=parser.parse_args()
    global BOUND,COPY
    BOUND,COPY=read_config(opt.config)
    target=opt.out.resolve()
    repo=DIR.parent.parent
    if target.is_relative_to(repo) or target.is_relative_to(repo.parent/'second-brain'):
        raise SystemExit('Write to a fresh directory outside both repositories.')
    if target.exists():
        raise SystemExit('Output directory already exists; choose a fresh path.')
    claims,series,inputs=load()
    if opt.qa_scenario_data:
        series=qa_scenario(opt.qa_scenario_data,series)
        inputs["qa_scenario"]=sha(opt.qa_scenario_data)
    target.mkdir(parents=True)
    inputs['config']=sha(opt.config)
    mp4=target/'Clinic-Payback-Motion.mp4'
    dig=hashlib.sha256(); each=[set() for _ in range(6)]; cuts=[hashlib.sha256() for _ in range(6)]
    with tempfile.TemporaryDirectory(prefix='clinic-frames-',dir=target) as td:
        tmp=Path(td)
        for i in range(BOUND[-1]):
            b=render_svg(i+0,claims,series).encode('utf-8')
            svg=ET.fromstring(b)
            assert svg.get('width')=='1080' and svg.get('height')=='1080'
            assert not re.search(b'<script|<image|href=',b)
            dig.update(b);dig.update(b'\0')
            idx=next(j for j in range(6) if BOUND[j]<=i<BOUND[j+1])
            each[idx].add(hashlib.sha256(b).hexdigest()); cuts[idx].update(b+b'\0')
            (tmp/f'{i:04d}.svg').write_bytes(b)
        assert all(len(s)>8 for s in each)
        tool('ffmpeg','-hide_banner','-loglevel','error','-nostdin','-framerate',str(FPS),'-f','image2','-c:v','librsvg','-i',str(tmp/'%04d.svg'),'-frames:v',str(BOUND[-1]),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart',str(mp4))
    probe=json.loads(tool('ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,duration','-of','json',str(mp4),capture=True).stdout)
    assert len(probe['streams'])==1
    v=probe['streams'][0]
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),float(v['duration']))==('h264',1080,1080,'30/1',BOUND[-1],BOUND[-1]/FPS)
    ends='+'.join(f'eq(n,{b-5})' for b in BOUND[1:])
    tool('ffmpeg','-hide_banner','-loglevel','error','-nostdin','-i',str(mp4),'-vf',f"select='{ends}',scale=360:360,tile=3x2",'-frames:v','1','-threads','1',str(target/'Clinic-Payback-Mobile-QA.png'))
    (target/'render-manifest.json').write_text(json.dumps({'status':'draft','inputs':inputs,'frames':BOUND[-1],'scene_frames':list(BOUND),'svg_sha256_by_scene':[h.hexdigest() for h in cuts],'svg_sequence_sha256':dig.hexdigest(),'unique_svg_by_scene':[len(s) for s in each],'mp4_sha256':sha(mp4),'video':v},indent=2)+'\n')
    print((target/'render-manifest.json').read_text())

if __name__=='__main__':main()
