import json
import streamlit.components.v1 as components


def render_three_scene(motions, stock_diameter=52.0, stock_length=80.0,
                       rpm=0.0, height=690):
    """Render an animated browser-side CNC turning scene using Three.js.

    The Python interpreter remains the source of G-code motion data. The
    browser replays those validated motions and approximates external turning
    stock removal for educational visualization.
    """
    payload = {
        "motions": [
            {
                "x": float(m.x),
                "z": float(m.z),
                "mode": str(m.mode),
                "cutting": bool(m.cutting),
                "feed": float(m.feed),
                "description": str(m.description),
            }
            for m in motions
        ],
        "diameter": float(stock_diameter),
        "length": float(stock_length),
        "rpm": float(rpm),
    }
    data = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    html = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#0b1118;color:#e8f0f7;font-family:Inter,system-ui,Arial}
#wrap{position:relative;width:100%;height:100%;min-height:620px;background:radial-gradient(ellipse at 52% 38%,#243545 0%,#101a24 58%,#090e14 100%)}
#view{position:absolute;inset:0 0 76px 0}
#hud{position:absolute;top:14px;left:16px;right:16px;display:flex;justify-content:space-between;gap:10px;pointer-events:none}
.panel{background:rgba(7,13,19,.78);border:1px solid #314657;border-radius:9px;padding:10px 13px;box-shadow:0 8px 24px #0005;backdrop-filter:blur(8px)}
.brand{font-size:12px;letter-spacing:2px;color:#78d8d0;font-weight:800}.sub{font-size:10px;color:#8fa6b7;margin-top:3px;letter-spacing:1px}
.metrics{display:flex;gap:16px}.metric b{display:block;font-size:16px;color:#f4f8fb;font-variant-numeric:tabular-nums}.metric small{font-size:9px;color:#8fa6b7;letter-spacing:1px}
#status{position:absolute;left:16px;bottom:91px;max-width:62%;font-size:11px;color:#c3d2dc}
#controls{position:absolute;bottom:0;left:0;right:0;height:76px;display:flex;align-items:center;gap:9px;padding:10px 14px;background:rgba(5,10,15,.94);border-top:1px solid #304353}
button{border:1px solid #426176;background:#1c3445;color:#eaf4fa;padding:9px 14px;border-radius:6px;font-weight:700;font-size:11px;cursor:pointer}
button.primary{background:#087e79;border-color:#17b6a9}button:hover{filter:brightness(1.2)}
input[type=range]{accent-color:#15b9ad;min-width:80px;flex:1}
.readout{font-size:10px;color:#91a7b8;white-space:nowrap}.readout strong{color:#eaf4fa}
#empty{position:absolute;inset:40% 10% auto;text-align:center;color:#9bb0bf;font-size:13px;pointer-events:none}
#legend{position:absolute;right:16px;bottom:91px;display:flex;gap:10px;font-size:10px;color:#b6c8d4;background:#0b141dcc;padding:8px 10px;border-radius:6px}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:5px}.cyan{background:#22d3ee}.orange{background:#ffad42}.green{background:#39d6a3}
@media(max-width:650px){.metrics{gap:7px}.metric b{font-size:12px}#controls{gap:5px;padding:7px}button{padding:8px;font-size:10px}.readout{font-size:9px}#status{max-width:90%}}
</style>
</head>
<body>
<div id="wrap">
 <div id="view"></div>
 <div id="hud">
  <div class="panel"><div class="brand">VIRTUAL CNC · BATLIBOI</div><div class="sub">FANUC 0i MATE-TD · TURNING SIMULATION</div></div>
  <div class="panel metrics">
   <div class="metric"><small>ANIMATION RPM</small><b id="rpm">0</b></div>
   <div class="metric"><small>ACTIVE BLOCK</small><b id="block">0 / 0</b></div>
   <div class="metric"><small>TOOL X</small><b id="posx">—</b></div>
  </div>
 </div>
 <div id="status">Preparing machine scene…</div>
 <div id="legend"><span><i class="dot cyan"></i>Toolpath</span><span><i class="dot orange"></i>Cutting tool</span><span><i class="dot green"></i>Cutting zone</span></div>
 <div id="empty" style="display:none">No motion data yet. Load and execute a program to animate the tool.</div>
 <div id="controls">
  <button class="primary" id="play">▶ PLAY</button><button id="reset">↺ RESET</button>
  <button id="step">STEP ▸</button>
  <span class="readout">SPEED <strong id="speedlabel">1.0×</strong></span><input id="speed" type="range" min=".25" max="4" step=".25" value="1">
  <span class="readout" id="progress">0%</span>
 </div>
</div>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js"}}
</script>
<script type="module">
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
import { OrbitControls } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js';

const DATA = __PAYLOAD__;
const root=document.getElementById('view');
const scene=new THREE.Scene(); scene.fog=new THREE.Fog(0x101a24,230,520);
const camera=new THREE.PerspectiveCamera(42,root.clientWidth/root.clientHeight,.1,1200);
camera.position.set(145,115,175);
const renderer=new THREE.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(root.clientWidth,root.clientHeight);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;
root.appendChild(renderer.domElement);
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.target.set(0,-DATA.length/2,0);controls.maxPolarAngle=Math.PI*.88;controls.minDistance=75;controls.maxDistance=430;
scene.add(new THREE.HemisphereLight(0xc8e5ff,0x26313b,2.0));
const key=new THREE.DirectionalLight(0xffffff,3.1);key.position.set(100,150,120);key.castShadow=true;scene.add(key);
const rim=new THREE.DirectionalLight(0x38a9d5,2);rim.position.set(-120,35,-100);scene.add(rim);
const mat=(color,metalness=.4,roughness=.35)=>new THREE.MeshStandardMaterial({color,metalness,roughness});
const steel=mat(0x657b8b,.78,.28),dark=mat(0x17232d,.55,.4),yellow=mat(0xf5a623,.65,.25),insertMat=mat(0xdce5eb,.85,.2),cyanMat=mat(0x16c9e0,.4,.28);
function box(w,h,d,m,x,y,z){const o=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;scene.add(o);return o;}
function cyl(r1,r2,len,m,x,y,z,axis='y'){const o=new THREE.Mesh(new THREE.CylinderGeometry(r1,r2,len,64),m);if(axis==='z')o.rotation.x=Math.PI/2;o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;scene.add(o);return o;}
const L=DATA.length,R=DATA.diameter/2;
box(190,8,112,dark,0,-L-22,0);box(180,5,7,steel,0,-L-15,42);box(180,5,7,steel,0,-L-15,-42);
box(22,18,92,steel,-62,-L/2,0);box(22,18,92,steel,62,-L/2,0);
const chuckGroup=new THREE.Group();scene.add(chuckGroup);
const chuck=cyl(R+13,R+13,19,steel,0,9,0);chuckGroup.add(chuck);scene.remove(chuck);
for(let i=0;i<3;i++){const a=i*Math.PI*2/3;const jaw=box(9,17,10,mat(0x9aa8b2,.8,.3),Math.cos(a)*(R+5),9,Math.sin(a)*(R+5));chuckGroup.add(jaw);}
const profileN=96;let radii=new Array(profileN+1).fill(R);
const stockGroup=new THREE.Group();scene.add(stockGroup);
function makeStock(){
 if(stockGroup.children.length){stockGroup.children.forEach(o=>{o.geometry?.dispose();stockGroup.remove(o);});}
 const pts=[];for(let i=0;i<=profileN;i++){const y=-L+(L*i/profileN);pts.push(new THREE.Vector2(Math.max(1,radii[i]),y));}
 const geo=new THREE.LatheGeometry(pts,96);geo.computeVertexNormals();
 const mesh=new THREE.Mesh(geo,mat(0x9aa7b0,.88,.22));mesh.castShadow=true;mesh.receiveShadow=true;stockGroup.add(mesh);
 const ringGeo=new THREE.TorusGeometry(R,.65,8,80);const ring=new THREE.Mesh(ringGeo,mat(0xc7d1d7,.9,.2));ring.rotation.x=Math.PI/2;ring.position.y=0;stockGroup.add(ring);
 // A narrow axial witness stripe makes spindle rotation visibly readable.
 const stripePts=[];for(let i=0;i<=profileN;i++){const y=-L+(L*i/profileN);const a=.28;stripePts.push(new THREE.Vector3((radii[i]+.18)*Math.cos(a),y,(radii[i]+.18)*Math.sin(a)));}
 const stripeGeo=new THREE.BufferGeometry().setFromPoints(stripePts);
 stockGroup.add(new THREE.Line(stripeGeo,new THREE.LineBasicMaterial({color:0x26343d,transparent:true,opacity:.95})));
}
makeStock();
const toolGroup=new THREE.Group();scene.add(toolGroup);
const holder=new THREE.Mesh(new THREE.BoxGeometry(25,12,15),yellow);holder.position.set(R+15,0,0);holder.castShadow=true;toolGroup.add(holder);
const insert=new THREE.Mesh(new THREE.ConeGeometry(5,10,4),insertMat);insert.rotation.z=-Math.PI/2;insert.position.set(R+2,0,0);toolGroup.add(insert);
const turret=new THREE.Mesh(new THREE.BoxGeometry(43,18,38),steel);turret.position.set(R+37,-13,0);turret.castShadow=true;toolGroup.add(turret);
const tipLight=new THREE.PointLight(0x28ffb0,0,35);tipLight.position.set(R,0,0);toolGroup.add(tipLight);
const pathPts=[];let prev={x:R*2,z:0};for(const m of DATA.motions){pathPts.push(new THREE.Vector3(m.x/2,m.z+L/2,0));prev={x:m.x,z:m.z};}
if(pathPts.length>1){const geo=new THREE.BufferGeometry().setFromPoints(pathPts);const line=new THREE.Line(geo,new THREE.LineBasicMaterial({color:0x21c9e4,transparent:true,opacity:.85}));line.position.z=-R-3;scene.add(line);}
const grid=new THREE.GridHelper(230,23,0x355063,0x233846);grid.rotation.x=Math.PI/2;grid.position.set(0,-L-17,0);scene.add(grid);
const motions=DATA.motions;let seg=0,t=0,playing=false,last=0,elapsed=0,speed=1,spindleAngle=0;
const total=Math.max(1,motions.length);
function posAt(i){return i===0?{x:R*2,z:0}:motions[i-1];}
function applyRemoval(motion,start){
 if(!motion.cutting||motion.mode==='G00')return;
 const z0=Number(start.z),z1=Number(motion.z),x0=Number(start.x),x1=Number(motion.x);
 const steps=Math.max(4,Math.ceil(Math.abs(z1-z0)/(L/profileN)));
 for(let s=0;s<=steps;s++){const f=s/steps,z=z0+(z1-z0)*f,x=x0+(x1-x0)*f;const idx=Math.round(Math.max(0,Math.min(profileN,((z+L)/L)*profileN)));const rr=Math.max(1,x/2);radii[idx]=Math.min(radii[idx],rr);}
}
function rebuildForProgress(index){radii.fill(R);let p={x:R*2,z:0};for(let i=0;i<=index&&i<motions.length;i++){applyRemoval(motions[i],p);p=motions[i];}makeStock();}
function setTool(x,z){toolGroup.position.set(x/2-R-2,z+L/2,0);tipLight.position.set(R+2,0,0);document.getElementById('posx').textContent=Number(x).toFixed(1);}
function renderStep(){if(!motions.length){document.getElementById('empty').style.display='block';document.getElementById('status').textContent='No parsed tool motions yet — load a program and press RUN PROGRAM or NEXT BLOCK.';setTool(R*2,0);return;}
 document.getElementById('empty').style.display='none';
 const m=motions[Math.min(seg,motions.length-1)],p=posAt(seg);
 const x=p.x+(m.x-p.x)*t,z=p.z+(m.z-p.z)*t;setTool(x,z);
 const cut=!!m.cutting&&m.mode!=='G00';tipLight.intensity=cut?2.8:0;
 document.getElementById('block').textContent=(seg+1)+' / '+motions.length;
 document.getElementById('progress').textContent=Math.round(((seg+t)/motions.length)*100)+'%';
 document.getElementById('status').textContent=(cut?'● CUTTING  ':'○ RAPID  ')+(m.description||m.mode||'Motion')+'  ·  Z '+z.toFixed(2)+' mm';
}
function advance(dt){if(!playing||!motions.length)return;const m=motions[seg],p=posAt(seg);const dist=Math.hypot((m.x-p.x)/2,m.z-p.z);const feed=Math.max(1,Number(m.feed)||500);const duration=Math.max(.12,Math.min(2.2,dist/(feed*1.8)))/speed;t+=dt/duration;if(t>=1){applyRemoval(m,p);makeStock();seg++;t=0;if(seg>=motions.length){seg=motions.length-1;t=1;playing=false;document.getElementById('play').textContent='↻ REPLAY';}}renderStep();}
function reset(){seg=0;t=0;playing=false;radii.fill(R);makeStock();document.getElementById('play').textContent='▶ PLAY';renderStep();}
document.getElementById('play').onclick=()=>{if(!motions.length)return;if(seg===motions.length-1&&t>=1)reset();playing=!playing;document.getElementById('play').textContent=playing?'Ⅱ PAUSE':'▶ PLAY';};
document.getElementById('reset').onclick=reset;
document.getElementById('step').onclick=()=>{playing=false;document.getElementById('play').textContent='▶ PLAY';if(seg<motions.length){const p=posAt(seg),m=motions[seg];applyRemoval(m,p);seg++;t=0;if(seg>=motions.length){seg=motions.length-1;t=1;}rebuildForProgress(seg);renderStep();}};
document.getElementById('speed').oninput=e=>{speed=Number(e.target.value);document.getElementById('speedlabel').textContent=speed.toFixed(2)+'×';};
function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-last)/1000||0);last=now;advance(dt);if(playing){const visualRpm=DATA.rpm>0?DATA.rpm:180;spindleAngle+=dt*visualRpm*Math.PI*2/60;stockGroup.rotation.y=spindleAngle;chuckGroup.rotation.y=spindleAngle;}controls.update();renderer.render(scene,camera);}
document.getElementById('rpm').textContent=Math.round(DATA.rpm||180);
window.addEventListener('resize',()=>{camera.aspect=root.clientWidth/root.clientHeight;camera.updateProjectionMatrix();renderer.setSize(root.clientWidth,root.clientHeight);});
renderStep();requestAnimationFrame(loop);
</script>
</div>
</body>
</html>
""".replace("__PAYLOAD__", data)
    components.html(html, height=height, scrolling=False)
