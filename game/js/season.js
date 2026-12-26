// ---------- времена года: снег, листва, ели; по календарю или по выбору ----------
const SNW={x:0,y:0},SEA={k:'su',list:{win:'зима',spr:'весна',sum:'лето',aut:'осень'},auto:()=>{const m=(new Date).getMonth();return m==11||m<2?'win':m<5?'spr':m<8?'sum':'aut'}};
{const S=T.ShaderLib.physical;S.uniforms.uSn={value:SNW};
S.vertexShader=S.vertexShader.replace('#include <common>','#include <common>\n#ifdef SNOW\nvarying vec3 vSn;varying vec3 vSp;\n#endif').replace('#include <worldpos_vertex>',`#include <worldpos_vertex>
#ifdef SNOW
vec4 sP=vec4(transformed,1.);vec3 sN=objectNormal;
#ifdef USE_INSTANCING
sP=instanceMatrix*sP;sN=mat3(instanceMatrix)*sN;
#endif
vSp=(modelMatrix*sP).xyz;vSn=normalize(mat3(modelMatrix)*sN);
#endif`);
S.fragmentShader=S.fragmentShader.replace('#include <common>',`#include <common>
#ifdef SNOW
uniform vec2 uSn;varying vec3 vSn;varying vec3 vSp;
float sH(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float sNz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sH(i),sH(i+vec2(1,0)),f.x),mix(sH(i+vec2(0,1)),sH(i+1.),f.x),f.y);}
#endif`).replace('#include <color_fragment>',`#include <color_fragment>
#ifdef SNOW
if(uSn.x>.01){float n1=sNz(vSp.xz*.55),n2=sNz(vSp.xz*2.7+7.),n=n1*.6+n2*.4,up=smoothstep(.35,.75,gl_FrontFacing?vSn.y:-vSn.y),k=0.;
#if SNOW==2
k=smoothstep(.02,.3,n+.12)*up;
#elif SNOW==3
{vec2 c=abs(mod(vSp.xz+29.,58.)-29.);float e=min(c.x,c.y);float cr=max(c.x,c.y);float rut=smoothstep(.35,.9,abs(abs(e-3.1)-.0)*.8)*.5;k=smoothstep(5.0,7.3,e+n*1.6)*.95+smoothstep(.5,.86,n)*.34*rut+.05;if(e>7.6)k=.55+.45*smoothstep(.3,.6,n);}
#elif SNOW==4
k=(.10+.62*smoothstep(.56,.80,n))*up;
#else
k=vSp.y<.1?smoothstep(.55,.8,n)*.5*up:up*smoothstep(.0,.35,n+.18);
#endif
k*=uSn.x;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.66,.72,.82)*(.88+.14*n2),clamp(k,0.,1.));}
#endif`)}
const snowOn=(m,v)=>{if(!m||!m.isMeshStandardMaterial||m.onBeforeCompile!=T.Material.prototype.onBeforeCompile&&!m.userData.sok||m.defines?.SNOW)return;m.defines={...(m.defines||{STANDARD:''}),SNOW:v};m.needsUpdate=true};
// листва по сезону
const LEAFW=tex(256,256,(x,w,h)=>{x.clearRect(0,0,w,h);x.lineCap='round';const br=(X,Y,a,l,W)=>{if(l<9)return;const X2=X+Math.cos(a)*l,Y2=Y+Math.sin(a)*l;x.strokeStyle='#5b4a3e';x.lineWidth=W;x.beginPath();x.moveTo(X,Y);x.lineTo(X2,Y2);x.stroke();x.strokeStyle='rgba(240,246,255,.95)';x.lineWidth=W*.62;x.beginPath();x.moveTo(X,Y-W*.42);x.lineTo(X2,Y2-W*.42);x.stroke();for(let i=0;i<3;i++)br(X+(X2-X)*(.45+rnd()*.55),Y+(Y2-Y)*(.45+rnd()*.55),a+(rnd()-.5)*1.7,l*(.55+rnd()*.2),W*.66)};for(let i=0;i<5;i++)br(128,128,i*1.257+rnd()*.6,58,7)});
const NEED=tex(256,256,(x,w,h)=>{x.clearRect(0,0,w,h);x.lineCap='round';for(let i=0;i<=26;i++){const Y=250-i*9.4,L=(26-i)/26*112+10;for(const e of[-1,1])for(let k=0;k<9;k++){const u=k/9;x.strokeStyle=`hsl(${158+rnd()*22},${16+rnd()*12}%,${20+rnd()*22}%)`;x.lineWidth=2.6;x.beginPath();const X=128+e*L*u,Y2=Y+u*L*.34;x.moveTo(X,Y2);x.lineTo(X+e*(8+rnd()*7),Y2+10+rnd()*7);x.moveTo(X,Y2);x.lineTo(X+e*(11+rnd()*5),Y2-4-rnd()*5);x.stroke()}}x.strokeStyle='#4a3b2e';x.lineWidth=4;x.beginPath();x.moveTo(128,252);x.lineTo(128,14);x.stroke()});
// голубая ель: ярусы колючих веток
const FIRG=(()=>{const p=[],n=[],u=[];const N=touch?7:9;for(let k=0;k<N;k++){const f=k/(N-1),y=.55+f*4.3,r=1.62*(1-f*.86),m=touch?7:9;for(let i=0;i<m;i++){const a=i/m*6.283+k*.7,w=r*.62+.12,c=Math.cos(a),s=Math.sin(a),dr=.34+.2*(1-f),P=[[-s*w*.5,y+.34+(1-f)*.12,c*w*.5],[s*w*.5,y+.34+(1-f)*.12,-c*w*.5],[c*r+s*w*.5,y-dr*r*.55,s*r-c*w*.5],[c*r-s*w*.5,y-dr*r*.55,s*r+c*w*.5]],U=[[0,0],[1,0],[1,1],[0,1]];for(const j of[0,2,1,0,3,2]){p.push(...P[j]);const L=[c*.75,.62,s*.75];n.push(...L);u.push(U[j][0],U[j][1])}}}for(let i=0;i<4;i++){const a=i*.785,c=Math.cos(a)*.42,s=Math.sin(a)*.42;for(const j of[[-c,4.3,-s,0,0],[c,4.3,s,1,0],[c,5.7,s,1,1],[-c,4.3,-s,0,0],[c,5.7,s,1,1],[-c,5.7,-s,0,1]]){p.push(j[0],j[1],j[2]);n.push(0,.7,.7);u.push(j[3],j[4])}}const g=new T.BufferGeometry;g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.keep=1;return g})();
const FIRM=new T.MeshStandardMaterial({map:NEED,alphaTest:.35,side:T.DoubleSide,roughness:.9});FIRM.envMapIntensity=.5;const FIRD=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:NEED,alphaTest:.35});
// снегопад вокруг камеры
const SNF=(()=>{const N=touch?700:1500,g=new T.BufferGeometry,p=new Float32Array(N*3),s=new Float32Array(N);for(let i=0;i<N;i++){p.set([R()*36,R()*16,R()*36],i*3);s[i]=.6+R()}g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('s',new T.BufferAttribute(s,1));const m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:0},c:{value:new T.Vector3},k:{value:1},l:{value:1}},vertexShader:'attribute float s;uniform float t;uniform vec3 c;varying float a;void main(){vec3 p=position;p.y-=t*(.85+s*.5);p.x+=sin(t*.7+s*20.)*.6+t*.35;p.z+=cos(t*.5+s*31.)*.5;vec3 b=c-vec3(18.,6.,18.);p=b+mod(p-b,vec3(36.,16.,36.));vec4 q=viewMatrix*vec4(p,1.);float d=-q.z;a=smoothstep(.5,2.,d)*smoothstep(20.,12.,d);gl_PointSize=clamp(46.*s/d,1.5,9.);gl_Position=projectionMatrix*q;}',fragmentShader:'uniform float k,l;varying float a;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(.96,.98,1.)*l,smoothstep(.5,.15,d)*a*k*.85);}'});const o=new T.Points(g,m);o.frustumCulled=false;o.renderOrder=7;o.visible=false;return o})();sc.add(SNF);
SEA.now=()=>{const v=window.localStorage?(()=>{try{return localStorage.getItem('rd-season')}catch{}})():0;return SEA.list[v]?v:SEA.auto()};
SEA.set=k=>{SEA.k=k;const w=k=='win';SNW.x=w?1:0;leafM.map=w?LEAFW:LEAF;leafM.alphaTest=w?.4:.45;leafD.map=leafM.map;leafD.needsUpdate=leafM.needsUpdate=true;leafM.color.copy(lin({win:'#ffffff',spr:'#d9f0b8',sum:'#ffffff',aut:'#ffb070'}[k]));SEA.leaf();MTW.value=w?1:0};
const MTW={value:0};SEA.leaf=()=>{const w=SEA.k=='win';wd?.traverse(o=>{if(!o.isInstancedMesh||o.material!=leafM)return;const c=o.instanceColor;if(!c)return;o.userData.c0??=c.array.slice();if(w)c.array.fill(.92);else c.array.set(o.userData.c0);c.needsUpdate=true})};
// после постройки города: на что ложится снег
SEA.dress=()=>{const F2=[GRS],F3=[ASP],F4=[PAV,TILE];wd.traverse(o=>{if(!o.isMesh)return;for(const m of[].concat(o.material)){const v=F2.includes(m.map)?2:F3.includes(m.map)?3:F4.includes(m.map)?4:1;if(m==leafM||m.userData.nsn)continue;snowOn(m,v)}});for(const m of[MAT,PAINT,...Object.values(SUB)])snowOn(m,1);snowOn(FIRM,1)};
SEA.tick=t=>{const w=SEA.k=='win',o=!room;SNW.x=w&&o?1:0;const q=w&&o&&ql<4?Math.max(0,Math.sin(save.tm*1.3+dayN()*2)*.5+.62):0;SNF.visible=q>.05;if(SNF.visible){const u=SNF.material.uniforms;u.t.value=t;u.c.value.copy(cam.position);u.k.value=Math.min(1,q);u.l.value=.35+.65*(DAY?.n??1)}};
SEA.menu=()=>sheet('Время года','Можно по настоящему календарю или выбрать своё.','',[[`По календарю: ${SEA.list[SEA.auto()]}`,()=>SEA.pick('')],...Object.entries(SEA.list).map(([k,n])=>[n[0].toUpperCase()+n.slice(1),()=>SEA.pick(k)]),['Назад',()=>menu(1)]]);
SEA.pick=k=>{try{localStorage.setItem('rd-season',k)}catch{}SEA.set(SEA.now());closeP();say(SEA.list[SEA.k][0].toUpperCase()+SEA.list[SEA.k].slice(1),1500)};
