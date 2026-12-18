import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Function Generator", layout="wide")

# Make the Streamlit page blend into the instrument and use the full width.
st.markdown(
    """
    <style>
    .stApp{background:#111619}
    header[data-testid="stHeader"],footer{display:none}
    .block-container{padding:0!important;max-width:100%!important}
    iframe{border:0}
    </style>
    """,
    unsafe_allow_html=True,
)

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Function Generator Dr Saed Soliman</title>
<style>
:root{--bg:#171c20;--face:#222a30;--face2:#1c2328;--edge:#39434a;--ink:#e4e9e8;--muted:#8c999d;--cyan:#62d8cb;--yellow:#f1c75b;--red:#e37d6c}
*{box-sizing:border-box}body{margin:0;background:#111619;color:var(--ink);font:14px Arial,Helvetica,sans-serif}
.instrument{max-width:1320px;margin:26px auto;padding:0 20px}
.top{display:flex;justify-content:space-between;align-items:center;padding:0 2px 17px;border-bottom:1px solid #303a40;margin-bottom:16px}
.brand{font-weight:700;letter-spacing:.12em;font-size:17px}.brand small{display:block;color:var(--muted);font-size:10px;font-weight:400;letter-spacing:.18em;margin-top:5px}
.topright{display:flex;gap:18px;align-items:center;color:var(--muted);font:11px monospace}.led{display:inline-block;width:7px;height:7px;border-radius:50%;background:#ef5350;margin-right:7px}
.body{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(320px,.9fr);gap:15px}
.panel{background:var(--face);border:1px solid #354047;border-radius:8px;box-shadow:0 8px 22px #0002;overflow:hidden}
.panelhead{height:43px;padding:0 15px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #39434a;color:#b6c0c1;font-size:11px;letter-spacing:.12em}
.badge{font:10px monospace;color:#a9b5b6;background:#182025;border:1px solid #3c484e;border-radius:3px;padding:5px 7px}
.scope-area{padding:14px}.scope-top{display:flex;justify-content:space-between;color:#8f9b9d;font:10px monospace;margin:0 1px 9px}
.screen{height:390px;background:#07100f;border:1px solid #43524e;border-radius:4px;overflow:hidden;position:relative}
canvas{display:block;width:100%;height:100%}.screenlabel{position:absolute;left:12px;top:10px;font:10px monospace;color:#79928a;pointer-events:none}
.scope-readout{display:flex;gap:25px;flex-wrap:wrap;padding:13px 2px 1px;color:#8e9b9e;font:10px monospace}.scope-readout b{color:#dce5df;font-weight:400;margin-left:6px}
.controlstack{display:flex;flex-direction:column;gap:15px}
.channel{padding:13px 14px 15px}.channelhead{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.channelname{display:flex;align-items:center;gap:9px;font-size:12px;font-weight:700;letter-spacing:.1em}.chdot{width:9px;height:9px;border-radius:2px;background:#ef5350}.ch2 .chdot{background:#ff9b91}
.toggle{display:flex;align-items:center;gap:7px;color:var(--muted);font:10px monospace;cursor:pointer}.toggle input{accent-color:#7bc7b6}
.wavebuttons{display:flex;gap:5px;margin-bottom:14px}.wavebuttons button{flex:1;background:#171e23;color:#aab5b6;border:1px solid #3b464c;border-radius:4px;padding:8px 3px;font-size:10px;cursor:pointer}.wavebuttons button.selected{background:#492829;border-color:#bd5b59;color:#ffe4e2}
.ch2 .wavebuttons button.selected{background:#492829;border-color:#bd5b59;color:#ffe4e2}
.knobrow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}
.knobunit{text-align:center;min-width:0}.knob{touch-action:none;user-select:none;--angle:0deg;width:66px;height:66px;margin:0 auto 7px;border-radius:50%;position:relative;cursor:grab;touch-action:none;outline:none;background:radial-gradient(circle at 35% 28%,#515c62 0,#303a40 43%,#171e23 72%);border:1px solid #68747a;box-shadow:0 3px 5px #080b0d, inset 0 1px 2px #a3afb044,inset 0 -4px 8px #0008}
.knob:before{content:"";position:absolute;width:3px;height:17px;border-radius:2px;background:#e6ece7;left:calc(50% - 1.5px);top:6px;transform-origin:50% 27px;transform:rotate(var(--angle));box-shadow:0 0 3px #fff8}
.knob:after{content:"";position:absolute;inset:8px;border-radius:50%;border:1px solid #ffffff0c}
.knob.dragging{filter:brightness(1.18);box-shadow:0 0 0 2px #d45d5a,0 4px 9px #080b0d,inset 0 1px 2px #a3afb044,inset 0 -4px 8px #0008}.knob:focus-visible{box-shadow:0 0 0 2px var(--cyan),0 3px 5px #080b0d}
.knoblabel{font-size:10px;color:#aab5b6;letter-spacing:.04em}.knobvalue{font:11px monospace;color:#f08a86;margin:4px auto 0;white-space:nowrap;min-width:44px;width:max-content;max-width:100%;padding:2px 4px;border:1px solid transparent;border-radius:3px;cursor:text;outline:none}.knobvalue:focus{border-color:#c65b58;background:#241719;color:#fff}
.knobhint{font-size:9px;color:#68777b;margin-top:2px}
.common{padding:13px 15px}.commonrow{display:flex;align-items:center;justify-content:space-around;gap:12px}.common .knob{touch-action:none;user-select:none;width:58px;height:58px}.common .knob:before{transform-origin:50% 23px;height:14px}
.commonlabel{font-size:10px;color:#aab5b6}.actions{display:flex;gap:8px;margin-top:13px}.action{border:1px solid #45535a;border-radius:4px;background:#303b41;color:#dfe7e5;padding:9px 13px;font-size:11px;cursor:pointer}.action.primary{background:#8f3434;border-color:#c45b58}.action:active{transform:translateY(1px)}
.foot{color:#657277;font:10px monospace;margin:15px 2px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
@media(max-width:900px){.body{grid-template-columns:1fr}.controlstack{display:grid;grid-template-columns:1fr 1fr}.common{grid-column:1/-1}.screen{height:330px}}
@media(max-width:580px){.instrument{padding:0 10px;margin:14px auto}.topright{gap:8px;font-size:9px}.controlstack{display:flex}.screen{height:260px}.knob{touch-action:none;user-select:none;width:60px;height:60px}.knobrow{gap:3px}.scope-readout{gap:12px}}

</style>
</head>
<body>
<div class="instrument">
 <header class="top"><div class="brand">FUNCTION GENERATOR <small>DR SAED SOLIMAN · DUAL CHANNEL</small></div><div class="topright"><span><i class="led" id="led"></i><span id="runstate">RUNNING</span></span><span>2 CH · SIM</span></div></header>
 <div class="body">
  <section class="panel">
   <div class="panelhead"><span>OSCILLOSCOPE DISPLAY</span><span class="badge">AUTO / DC</span></div>
   <div class="scope-area"><div class="scope-top"><span>CH1 / CH2 — VOLTAGE</span><span id="timeRead">TIME 5 ms/div</span></div>
    <div class="screen"><canvas id="trace"></canvas><div class="screenlabel">DSO—2 &nbsp; • &nbsp; LIVE TRACE</div></div>
    <div class="scope-readout"><span>CH1 <b id="read1">2.0 V / 50 Hz</b></span><span>CH2 <b id="read2">1.5 V / 25 Hz</b></span><span>TRIGGER <b id="triggerRead">CH1 · 0.0 V</b></span><span>MODE <b id="modeRead">CONTINUOUS</b></span></div>
   </div>
  </section>
  <aside class="controlstack">
   <section class="panel channel ch1" data-channel="1">
    <div class="channelhead"><div class="channelname"><i class="chdot"></i>CHANNEL 1 <span class="badge">YELLOW-GREEN</span></div><label class="toggle"><input type="checkbox" id="enable1" checked> ON</label></div>
    <div class="wavebuttons"><button class="selected" data-wave="sine">Sine</button><button data-wave="square">Square</button><button data-wave="triangle">Triangle</button><button data-wave="sawtooth">Saw</button></div>
    <div class="knobrow">
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-ch="1" data-param="freq" aria-label="Channel 1 frequency"></div><div class="knoblabel">FREQUENCY</div><div class="knobvalue" id="freq1" contenteditable="true" spellcheck="false">50 Hz</div><div class="knobhint">drag around the dial</div></div>
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-ch="1" data-param="amp" aria-label="Channel 1 amplitude"></div><div class="knoblabel">AMPLITUDE</div><div class="knobvalue" id="amp1" contenteditable="true" spellcheck="false">2.0 V</div><div class="knobhint">drag around the dial</div></div>
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-ch="1" data-param="offset" aria-label="Channel 1 offset"></div><div class="knoblabel">DC OFFSET</div><div class="knobvalue" id="offset1" contenteditable="true" spellcheck="false">0.0 V</div><div class="knobhint">drag around the dial</div></div>
    </div>
   </section>
   <section class="panel channel ch2" data-channel="2">
    <div class="channelhead"><div class="channelname"><i class="chdot"></i>CHANNEL 2 <span class="badge">AMBER</span></div><label class="toggle"><input type="checkbox" id="enable2" checked> ON</label></div>
    <div class="wavebuttons"><button class="selected" data-wave="sine">Sine</button><button data-wave="square">Square</button><button data-wave="triangle">Triangle</button><button data-wave="sawtooth">Saw</button></div>
    <div class="knobrow">
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-ch="2" data-param="freq" aria-label="Channel 2 frequency"></div><div class="knoblabel">FREQUENCY</div><div class="knobvalue" id="freq2" contenteditable="true" spellcheck="false">25 Hz</div><div class="knobhint">drag around the dial</div></div>
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-ch="2" data-param="amp" aria-label="Channel 2 amplitude"></div><div class="knoblabel">AMPLITUDE</div><div class="knobvalue" id="amp2" contenteditable="true" spellcheck="false">1.5 V</div><div class="knobhint">drag around the dial</div></div>
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-ch="2" data-param="offset" aria-label="Channel 2 offset"></div><div class="knoblabel">DC OFFSET</div><div class="knobvalue" id="offset2" contenteditable="true" spellcheck="false">0.0 V</div><div class="knobhint">drag around the dial</div></div>
    </div>
   </section>
   <section class="panel common"><div class="panelhead" style="padding:0 0 11px;height:auto"><span>HORIZONTAL / TRIGGER</span><span class="badge">SHARED</span></div>
    <div class="commonrow">
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-param="time" aria-label="Time per division"></div><div class="commonlabel">TIME / DIV</div><div class="knobvalue" id="timeVal" contenteditable="true" spellcheck="false">5 ms</div></div>
     <div class="knobunit"><div class="knob" role="slider" tabindex="0" data-param="trigger" aria-label="Trigger level"></div><div class="commonlabel">TRIGGER LEVEL</div><div class="knobvalue" id="triggerVal" contenteditable="true" spellcheck="false">0.0 V</div></div>
    </div>
    <div class="actions"><button class="action primary" id="run">Ⅱ &nbsp; STOP</button><button class="action" id="reset">RESET</button><button class="action" id="single">SINGLE</button></div>
   </section>
  </aside>
 </div>
 <div class="foot"><span>DUAL TRACE FUNCTION GENERATOR · BROWSER SIMULATION</span><span>ROTATE KNOBS · CLICK VALUE TO TYPE · ARROW KEYS</span></div>
</div>
<script>
(()=>{
const root=document.querySelector('.instrument');
const canvas=root.querySelector('#trace'), ctx=canvas.getContext('2d');
const $=id=>root.querySelector('#'+id);
const state={running:true,phase:0,last:0,single:false,time:5,trigger:0,channels:[
 {enabled:true,wave:'sine',freq:50,amp:2,offset:0,color:'#ef5350'},
 {enabled:true,wave:'sine',freq:25,amp:1.5,offset:0,color:'#ff9b91'}
]};
const commonDefs={time:{min:.2,max:50,step:.1},trigger:{min:-5,max:5,step:.1}};
const rangeDefs={freq:{min:1,max:3000,step:1},amp:{min:.1,max:20,step:.1},offset:{min:-10,max:10,step:.1}};
const limits=(ch,p)=>(p==='time'||p==='trigger'?commonDefs[p]:rangeDefs[p]);
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const get=(ch,p)=>p==='time'||p==='trigger'?state[p]:state.channels[ch-1][p];
function fmt(p,v){if(p==='freq')return Math.round(v)+' Hz';if(p==='time')return v.toFixed(1)+' ms';return v.toFixed(1)+' V'}
function refresh(){
 state.channels.forEach((c,i)=>{let n=i+1; $('freq'+n).textContent=fmt('freq',c.freq);$('amp'+n).textContent=fmt('amp',c.amp);$('offset'+n).textContent=fmt('offset',c.offset);$('read'+n).textContent=c.amp.toFixed(1)+' V / '+c.freq+' Hz';$('enable'+n).checked=c.enabled;});
 $('timeVal').textContent=fmt('time',state.time);$('timeRead').textContent='TIME '+state.time.toFixed(1)+' ms/div';$('triggerVal').textContent=fmt('trigger',state.trigger);$('triggerRead').textContent='CH1 · '+state.trigger.toFixed(1)+' V';
 root.querySelectorAll('.knob').forEach(k=>{const p=k.dataset.param,ch=+(k.dataset.ch||0),v=get(ch,p),d=limits(ch,p);const ratio=(v-d.min)/(d.max-d.min);k.style.setProperty('--angle',(-135+ratio*270)+'deg');});
}
function setValue(ch,p,v){const d=limits(ch,p);v=clamp(Math.round(v/d.step)*d.step,d.min,d.max);if(p==='time'||p==='trigger')state[p]=v;else state.channels[ch-1][p]=v;refresh();}
function readAngle(e,el){const r=el.getBoundingClientRect();return Math.atan2(e.clientY-r.top-r.height/2,e.clientX-r.left-r.width/2)*180/Math.PI;}
function angleDelta(a,b){let d=a-b;while(d>180)d-=360;while(d< -180)d+=360;return d;}
root.querySelectorAll('.knob').forEach(k=>{
 let dragging=false,lastAngle=0;
 const p=k.dataset.param,ch=+(k.dataset.ch||0),d=limits(ch,p);
 k.style.cursor='grab';
 k.addEventListener('pointerdown',e=>{
   dragging=true;
   lastAngle=readAngle(e,k);
   k.classList.add('dragging');
   k.style.cursor='grabbing';
   k.setPointerCapture(e.pointerId);
   e.preventDefault();
 });
 k.addEventListener('pointermove',e=>{
   if(!dragging)return;
   // Read the pointer's angle around the CENTER of the dial.
   const currentAngle=readAngle(e,k);
   const delta=angleDelta(currentAngle,lastAngle);
   lastAngle=currentAngle;
   // Each degree of circular hand movement rotates the dial and changes its value.
   setValue(ch,p,get(ch,p)+delta*(d.max-d.min)/270);
 });
 const stop=()=>{
   dragging=false;
   k.classList.remove('dragging');
   k.style.cursor='grab';
 };
 k.addEventListener('pointerup',stop);
 k.addEventListener('pointercancel',stop);
 k.addEventListener('lostpointercapture',stop);
 k.addEventListener('keydown',e=>{
   if(['ArrowUp','ArrowRight'].includes(e.key)){e.preventDefault();setValue(ch,p,get(ch,p)+d.step*(e.shiftKey?10:1));}
   if(['ArrowDown','ArrowLeft'].includes(e.key)){e.preventDefault();setValue(ch,p,get(ch,p)-d.step*(e.shiftKey?10:1));}
 });
});
function bindEditable(id,ch,p){
 const el=$(id);
 el.addEventListener('focus',()=>{el.dataset.editing='1';});
 function commit(){if(!el.dataset.editing)return;delete el.dataset.editing;const raw=el.textContent.trim().replace(/[^\d.+-]/g,'');const v=Number(raw);if(raw===''||!Number.isFinite(v)){refresh();return;}setValue(ch,p,v);}
 el.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();el.blur();}if(e.key==='Escape'){delete el.dataset.editing;refresh();el.blur();}});
 el.addEventListener('blur',commit);
}
[['freq1',1,'freq'],['amp1',1,'amp'],['offset1',1,'offset'],['freq2',2,'freq'],['amp2',2,'amp'],['offset2',2,'offset'],['timeVal',0,'time'],['triggerVal',0,'trigger']].forEach(a=>bindEditable(...a));
root.querySelectorAll('.channel').forEach(panel=>{
 const n=+panel.dataset.channel;
 panel.querySelectorAll('.wavebuttons button').forEach(b=>b.addEventListener('click',()=>{state.channels[n-1].wave=b.dataset.wave;panel.querySelectorAll('button').forEach(x=>x.classList.toggle('selected',x===b));}));
});
$('enable1').addEventListener('change',e=>{state.channels[0].enabled=e.target.checked;});
$('enable2').addEventListener('change',e=>{state.channels[1].enabled=e.target.checked;});
function updateRun(){$('runstate').textContent=state.running?'RUNNING':'STOPPED';$('led').style.opacity=state.running?'1':'.25';$('run').textContent=state.running?'Ⅱ  STOP':'▶  RUN';$('modeRead').textContent=state.single?'SINGLE':(state.running?'CONTINUOUS':'HOLD');}
$('run').addEventListener('click',()=>{state.running=!state.running;state.single=false;updateRun();});
$('single').addEventListener('click',()=>{state.phase=0;state.running=true;state.single=true;updateRun();});
$('reset').addEventListener('click',()=>{
 Object.assign(state,{phase:0,time:5,trigger:0,single:false,running:true});
 state.channels[0]={enabled:true,wave:'sine',freq:50,amp:2,offset:0,color:'#ef5350'};
 state.channels[1]={enabled:true,wave:'sine',freq:25,amp:1.5,offset:0,color:'#ff9b91'};
 root.querySelectorAll('.channel').forEach(panel=>{panel.querySelectorAll('.wavebuttons button').forEach(b=>b.classList.toggle('selected',b.dataset.wave==='sine'));});
 refresh();updateRun();
});
function wave(type,t){const x=((t%1)+1)%1;if(type==='square')return x<.5?1:-1;if(type==='triangle')return 1-4*Math.abs(x-.5);if(type==='sawtooth')return 2*x-1;return Math.sin(2*Math.PI*x);}
function drawGrid(w,h){
 ctx.fillStyle='#11191d';ctx.fillRect(0,0,w,h);
 ctx.strokeStyle='rgba(177,195,194,.15)';ctx.lineWidth=1;
 for(let i=0;i<=10;i++){let x=i*w/10;ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke();}
 for(let j=0;j<=8;j++){let y=j*h/8;ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
 ctx.strokeStyle='rgba(220,230,225,.25)';ctx.beginPath();ctx.moveTo(0,h/2);ctx.lineTo(w,h/2);ctx.stroke();
}
function draw(ts){
 const rect=canvas.getBoundingClientRect(),dpr=window.devicePixelRatio||1,w=Math.max(1,rect.width),h=Math.max(1,rect.height);
 if(canvas.width!==Math.round(w*dpr)||canvas.height!==Math.round(h*dpr)){canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);}
 ctx.setTransform(dpr,0,0,dpr,0,0);drawGrid(w,h);
 if(state.running){if(state.last)state.phase+=(ts-state.last)*.00008;state.last=ts;}else state.last=ts;
 state.channels.forEach((c)=>{
  if(!c.enabled)return;
  ctx.beginPath();ctx.lineWidth=2.2;ctx.strokeStyle=c.color;ctx.shadowColor=c.color;ctx.shadowBlur=7;
  for(let x=0;x<=w;x++){
   const t=(x/w)*(10/state.time)+state.phase*c.freq/50;
   const volts=c.offset+c.amp*wave(c.wave,t);
   const y=h/2-volts*(h/12);
   if(x===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);
  }
  ctx.stroke();ctx.shadowBlur=0;
 });
 const ty=h/2-state.trigger*(h/12);ctx.setLineDash([5,5]);ctx.strokeStyle='rgba(255,220,170,.55)';ctx.beginPath();ctx.moveTo(0,ty);ctx.lineTo(w,ty);ctx.stroke();ctx.setLineDash([]);
 if(state.single){state.running=false;state.single=false;updateRun();}
 requestAnimationFrame(draw);
}
refresh();updateRun();requestAnimationFrame(draw);
})();
</script>
</body></html>"""

if hasattr(st, "iframe"):
    st.iframe(HTML, height=1000)
else:  # older Streamlit versions
    components.html(HTML, height=1000, scrolling=True)
