"""A certificate drawn on a canvas, so it can be saved as a PNG and shown to a loved one."""

import json
from pathlib import Path

_PEN = Path(__file__).with_name("pen.html").read_text(encoding="utf-8")
# Same guinea pigs as the enclosure: borrow the drawing code instead of copying it.
_PIGS = _PEN.split("/* ---------- guinea pigs: start ---------- */")[1].split(
    "/* ---------- guinea pigs: end ---------- */")[0]

_PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Figtree:wght@400;600;800&display=swap">
<style>body{margin:0;font:600 16px Figtree,system-ui,sans-serif}canvas{display:block;width:100%;height:auto}
button{margin-top:12px;font:800 16px Figtree,system-ui,sans-serif;color:#2b1420;background:#ff7a1a;border:2px solid #2b1420;border-radius:10px;min-height:44px;padding:8px 20px;cursor:pointer}
button:hover{background:#ff934a}button:focus-visible{outline:3px solid #2a78d6;outline-offset:2px}</style></head><body>
<canvas id="k" width="1400" height="1000" role="img"></canvas><button id="save">Save as a picture</button>
<script>{
const TAU=Math.PI*2,X=/*DATA*/,k=document.getElementById('k'),c=k.getContext('2d'),INK='#2b1420';
/*PIGS*/
k.setAttribute('aria-label',`Certificate for ${X.name}: ${X.title}. ${X.small} Visits: ${X.visits}. Already pregnant for: ${X.after}.`);
const text=(s,x,y,px,o={})=>{c.fillStyle=o.col||INK;c.textAlign=o.al||'left';const f=n=>c.font=(o.big?`400 ${n}px "Dela Gothic One",Impact,sans-serif`:`${o.w||600} ${n}px Figtree,sans-serif`);f(px);while(o.max&&px>18&&c.measureText(s).width>o.max)f(--px);c.fillText(s,x,y);return c.measureText(s).width};
const wrap=(s,x,y,px,max,lh)=>{c.font=`600 ${px}px Figtree,sans-serif`;let l='';for(const w of s.split(' ')){if(c.measureText(l+w).width>max&&l){text(l,x,y,px);y+=lh;l=''}l+=w+' '}text(l,x,y,px)};
function draw(){
 c.setTransform(1,0,0,1,0,0);c.fillStyle='#ffd34d';c.fillRect(0,0,1400,1000);
 c.strokeStyle=INK;c.lineWidth=8;c.strokeRect(34,34,1332,932);c.lineWidth=3;c.strokeRect(50,50,1300,900);
 text('This certifies that',100,140,34);text(X.name,100,232,84,{big:1,max:1190});
 text('survived an evening with Randy, and is hereby declared',100,292,34);text(X.title,100,392,74,{big:1,max:1190,col:'#a3123f'});
 wrap(X.small,100,452,34,720,44);
 [[X.visits,'visits from Randy'],[X.after,'of them while already pregnant'],[X.place,X.placeNote]].forEach(([a,b],i)=>{const y=640+i*88,w=text(a,100,y,62,{big:1});text(b,100+Math.max(w,120)+24,y-8,32)});
 c.fillStyle='#6fb84f';c.beginPath();c.ellipse(1085,802,240,54,0,0,TAU);c.fill();
 c.save();c.translate(1085,700);const s=X.pregnant?3.5:3.9;c.scale(-s,s);flip=-1;pig(c,{coat:X.coat,fat:X.pregnant,acc:X.acc,mood:X.pregnant?'flat':'wide'});flip=1;c.restore();
 text('Signed, Randy',1085,900,30,{al:'center'});text('(he spelled it wrong twice)',1085,930,22,{w:400,al:'center'});
}
draw();document.fonts.load('60px "Dela Gothic One"').then(()=>document.fonts.load('600 30px Figtree')).then(draw,()=>{});
document.getElementById('save').onclick=()=>k.toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='randy-certificate.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)});
}</script></body></html>"""


def page(name, title, small, record, target, coat, accessory):
    data = {
        "name": name, "title": title, "small": small,
        "visits": f"{record['visits']:,}", "after": f"{record['after']:,}",
        "place": f"No. {record['place']}" if record["pregnant"] else "No",
        "placeNote": f"of {target} to become pregnant" if record["pregnant"] else "pregnancy to report",
        "pregnant": record["pregnant"], "coat": coat, "acc": accessory,
    }
    # The name is typed by a visitor: keep it from closing the <script> tag.
    safe = json.dumps(data).replace("<", "\\u003c")
    return _PAGE.replace("/*PIGS*/", _PIGS).replace("/*DATA*/", safe)
