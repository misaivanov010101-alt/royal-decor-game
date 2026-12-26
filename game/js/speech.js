// ---------- живая речь: записи нейросетевых голосов, губы двигаются по громкости ----------
const VX=(()=>{const V={helper:0,alla:4,marina:3,lena:2,liza:0,kuka:4,roksana:3,lina:2,daud:1,umar:1,mahti:8,ruslan:7,volk:9,imran:5,installer:9,m1:6,m2:6,suit:7,groom:5,w1:2,w2:4,w3:0,bride:2,vika:0,asya:0,temir:5,kid1:1,amal:1,sham:6,uchi:7,cop:5,alan:8,pm1:5,pm2:9,pm3:6,pm4:8,pm5:7,pw1:0,pw2:4,pw3:2,pw4:3,pw5:0,pk1:1,pk2:1,pk3:1,pk4:1};
 const norm=s=>s.toLowerCase().replace(/ё/g,'е').replace(/[^а-яa-z0-9]+/g,' ').trim(),split=t=>t.replace(/<[^>]+>/g,'').replace(/[«»„“"]/g,'').split(/(?<=[.!?…])\s+/).map(s=>s.trim()).filter(Boolean);
 const sid=(k,m)=>V[k]??(m?5:2),P={},log=[];let ac=null,an=null,buf=null,cur=0,src=null,who=null;
 const pack=i=>P[i]??=fetch('vox/'+i+'.json').then(r=>r.ok?r.json():{}).catch(()=>{P[i]=null;return{}});
 const ctx=()=>{if(!ac){const A=window.AudioContext||window.webkitAudioContext;if(!A)return null;ac=new A;an=ac.createAnalyser();an.fftSize=512;buf=new Uint8Array(512);const g=ac.createGain();g.gain.value=1.15;an.connect(g);g.connect(ac.destination)}ac.state=='suspended'&&ac.resume().catch(()=>{});return ac};
 const dec=b=>new Promise((ok,no)=>{const s=atob(b),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);const r=ac.decodeAudioData(u.buffer,ok,no);r?.catch?.(no)});
 const stop=()=>{cur++;try{src?.stop()}catch{}src=null;if(who)who.tk=0;who=null};
 const say=async(t,m,p,k,g)=>{const wk=g?.kn;if(!k&&V[wk]!==undefined)k=wk;const id=sid(k,m),L=split(t);log.push([k||'',id,L]);stop();const me_=cur;who=g||null;
  if(!save.voice||!ctx()){const T0=performance.now(),D=Math.min(5e3,t.length*55);who&&(who.fk=T0+D);return}
  try{const J_=await pack(id);let J2=null;let any_=0;for(const s of L){const q_=norm(s);let b=J_[q_];if(!b){J2??=await pack('s'+id);b=J2[q_]}if(!b)continue;const a=await dec(b);if(cur!=me_)return;any_=1;await new Promise(ok=>{src=ac.createBufferSource();src.buffer=a;if(k=='umar')src.playbackRate.value=.95;if(k=='daud')src.playbackRate.value=1.03;src.connect(an);src.onended=ok;src.start();setTimeout(ok,a.duration*1100+300)});if(cur!=me_)return;await new Promise(r=>setTimeout(r,90))}
   if(!any_&&who)who.fk=performance.now()+Math.min(4e3,t.length*50)}catch{}if(cur==me_){src=null;if(who&&!who.fk)who.tk=0}};
 // открытие рта каждый кадр
 const tick=()=>{if(!who)return;if(who.fk){const n=performance.now();if(n>who.fk){who.fk=0;who.tk=0}else who.tk=Math.max(0,Math.sin(n/62)*.5+Math.sin(n/97)*.5)*.8;return}if(src&&an){an.getByteTimeDomainData(buf);let s=0;for(let i=0;i<512;i+=2)s+=(buf[i]-128)**2;who.tk=Math.min(1,Math.sqrt(s/256)/44)}else who.tk=0};
 return{say,stop,tick,log,sid,norm,split,pack}})();
