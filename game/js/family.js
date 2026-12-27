// ---------- семья: как обращаются, кто с кем не дерётся, довезти детей домой ----------
const FML={PAR:{daud:['alla','mahti'],umar:['alla','mahti'],amal:['marina','ruslan']},KN:{daud:'Даудик',umar:'Умарчик',amal:'Амалия'},FN:{daud:'Дауда',umar:'Умара',amal:'Амалию'},
 G:[['mahti','alla','daud','umar'],['marina','ruslan','amal']],
 me:()=>PLAY[save.who],key:n=>n&&(n.sk||n.k),par:(c,p)=>!!FML.PAR[c]?.includes(p),same:(a,b)=>a!=b&&FML.G.some(g=>g.includes(a)&&g.includes(b)),
 ma:p=>STAFF[p].m?'Папа':'Мама',
 low:s=>s[0].toLowerCase()+s.slice(1),
 // родитель говорит ребёнку: ласковое имя
 toKid(t,c){const N=FML.KN[c],s=STAFF[c].n;if(!N||!t)return t;t=t.replace(new RegExp(s+'(?=[\\s,.!?]|$)','g'),N);return t.includes(N)?t:t.replace(/^(Молодец|Умница|Правильно|Привет)([!.,])/,(_,a,b)=>`${a}, ${N}${b==','?'!':b}`)},
 // ребёнок говорит родителю: папа и мама
 KL:{'Можно вам помочь?':'можно помочь?','Помогите с задачей':'помоги с задачей','Поболтаем ещё':'поболтаем ещё?','Поболтаем?':'поболтаем?','А заказы сегодня есть?':'а заказы сегодня есть?','Ещё нет':'ещё нет','Нет ещё':'ещё нет','Я гулять!':'я гулять!','Да, всё готово!':'всё готово!','Всё отлично!':'всё отлично!','Всегда!':'всегда!','Получил пятёрку!':'я получил пятёрку!','Играли на перемене':'мы играли на перемене','Декоратором!':'декоратором, как ты!','Отлично, играли в футбол':'отлично, играли в футбол','Иногда забываю':'иногда забываю'},
 KE:{'Пока!':'Пока','Спасибо!':'Спасибо','Да, спасибо!':'Да, спасибо','До встречи':'Пока','Хорошего дня!':'Пока','Пока':'Пока'},
 toPar(l,p){if(FML.me()=='amal'&&FML.KL[l])return`${FML.ma(p)}, ${FML.KL[l].replace('получил ','получила ')}`;const m=FML.ma(p),a=FML.KL[l],b=FML.KE[l];return a?`${m}, ${a}`:b?`${b}, ${m.toLowerCase()}!`:l},
 // взрослый родитель выбирает ответ ребёнку
 PL:{'Молодец!':n=>`Молодец, ${n}!`,'Ничего не трогай!':n=>`${n}, ничего не трогай!`,'Чиним вместе':n=>`${n}, чиним вместе`,'Держи ленточку':n=>`${n}, держи ленточку`,'Поехали в школу':n=>`${n}, поехали в школу`,'Чуть позже':n=>`Чуть позже, ${n}`,'До встречи':n=>`Пока, ${n}!`,'Хорошего дня!':n=>`Пока, ${n}!`,'Пока':n=>`Пока, ${n}!`},
 // просьба ребёнка: отвезти домой
 R:null,done:{},
 can:n=>{const k=FML.key(n);return!!FML.PAR[k]&&!kidH()&&nal()&&room&&!room.home&&room.id!='school'&&!coop.guest&&!FML.R&&FML.done[k]!=dayN()},
 door:k=>doors.find(d=>d.room==(k=='amal'?'flat':'home')),
 take(L){FML.R={L};for(const m of npcs)if(L.includes(FML.key(m))&&m.g){m.g.visible=false;m.x=m.z=99;m.run=null}closeP();say(`${L.map(k=>FML.KN[k]).join(' и ')}: едем домой! Метка на карте`,2600)},
 end(){const L=FML.R.L;FML.R=null;for(const k of L)FML.done[k]=dayN();save.xp+=20*L.length;coin();put();const a=FML.me(),p=L.find(k=>FML.par(k,a)),t=p?`Спасибо, ${FML.ma(a).toLowerCase()}!`:'Спасибо, что подвезли!';say(`Дома! ${t} +${20*L.length} опыта`,3200);voice(t,0,1,L[0])},
 hide(){if(room&&!room.home&&room.id!='school')for(const m of npcs){const k=FML.key(m);if(FML.PAR[k]&&m.g?.visible&&!m.self&&(FML.R?.L.includes(k)||FML.done[k]==dayN())){m.g.visible=false;m.x=m.z=99;m.run=null}}},
 // едем сразу к двери
 go(d){const f=()=>veil('Едем домой…',()=>{if(room)leaveNow();if(drive)out();Object.assign(me,{x:d.x,z:d.z+2.4,h:PI,v:0});cy=PI}).then(closeP);if(hand)return say2('Сначала положи декор.');if(!kidH())save.cash-=300;put();return f()}};
talk=(f=>(n,t,o)=>{const a=FML.me(),b=FML.key(n),first=mode!='talk';
 if(FML.par(a,b)){t=FML.toKid(t,a);o=o?.map(q=>[FML.toPar(q[0],b),...q.slice(1)])}
 else if(FML.par(b,a)){t=FML.toKid(t,b);if(first){const m=FML.ma(a);t=/^(Привет|О, привет)/.test(t)?t.replace(/^(О, )?[Пп]ривет[!.]?/,`Привет, ${m.toLowerCase()}!`):`${m}! ${t}`}o=o?.map(q=>[FML.PL[q[0]]?.(FML.KN[b])||q[0],...q.slice(1)])}
 if(first&&o&&FML.can(n)){o=[...o];o.splice(Math.max(o.length-1,0),0,['Подвезти домой',()=>f(n,`Ура, домой! ${FML.par(b,a)?'Я уже бегу к машине.':'Спасибо! Я уже бегу к машине.'}`,[['Поехали!',()=>FML.take([b]),'main'],['Чуть позже',null]])]);if(save.tm>13&&R()<.4)t=`${FML.par(b,a)?FML.ma(a)+'! ':''}Подвезёшь меня домой?`}
 return f(n,t,o)})(talk);
CHT.sub=(f=>function(n,t,v){const a=FML.me(),b=FML.key(n);if(FML.par(a,b)&&CHT.ask?.n==n)t=FML.toKid(t,a);else if(FML.par(b,a)&&CHT.ask?.n==n)t=`${FML.ma(a)}! ${t}`;return f.call(CHT,n,t,v)})(CHT.sub);
CHT.D.push(['daud','mahti','Папа, а можно я подержу шуруповёрт?','Даудик, только вместе со мной.','А когда один?','Когда вырастешь выше верстака.'],
 ['umar','alla','Мама, смотри, какой дворец я нарисовал!','Умарчик, какая красота!','А его можно построить?','Спросим у папы, он всё может.'],
 ['umar','mahti','Папа, давай сделаем фонтан из конфет!','Умарчик, а кто потом пол помоет?','Амалия!','Ох, хитрый какой.'],
 ['daud','alla','Мама, я уроки сделал! Проверишь?','Даудик, неси тетрадь. Умница!','А потом можно на байк?','Шлем наденешь, тогда можно.'],
 ['amal','marina','Мама, можно мне один цветочек?','Конечно, Амалия. Держи вот этот, розовый.','А ещё один?','Ну хорошо. И ещё один.'],
 ['amal','ruslan','Папа, возьми меня на работу!','Амалия, а кем ты будешь работать?','Начальником!','Тогда мне пора искать новое место.']);
// своих не бьют
STR.near=(f=>()=>{const o=f();return o&&FML.same(FML.me(),FML.key(o))?null:o})(STR.near);
STR.land=(f=>function(o,...a){if(o&&FML.same(FML.me(),FML.key(o)))return;return f.call(STR,o,...a)})(STR.land);
// «Домой» первой строкой, когда просишь подвезти или вызываешь такси
taxi=(f=>()=>{f();const d=nal()&&doors.find(d=>d.room==HOME()),b=ov.querySelector('.sheet .body');if(!d||!b)return;const k=document.createElement('div');k.className='ops hm';k.innerHTML=`<button class="op main">${kidH()?'Подвезти домой':'Домой'}</button>`;b.before(k);k.firstChild.onclick=()=>{snd();FML.go(d)}})(taxi);
options=(f=>()=>{const o=f();if(mode!='play'||busy||hand||kidH()||coop.guest||!nal()||room||!SPOT.sch)return o;if(!FML.R&&SCH.in==dayN()+1&&FML.done.daud!=dayN()&&save.tm>12&&save.tm<20&&dist(me.x,me.z,SPOT.sch[0],SPOT.sch[1])<20&&Math.abs(drive?van.v:0)<2)return{t:'Забрать детей домой',f:()=>FML.take(['daud','umar'])};return o})(options);
goal=(f=>()=>{FML.hide();const r=FML.R;if(!r||!nal()||coop.guest)return f();const d=FML.door(r.L[0]);if(!d)return f();if(room)return[...(room.ex||[0,room.D/2-.8]),`Отвези ${r.L.map(k=>FML.FN[k]).join(' и ')} домой`,.8];if(mode=='play'&&dist(me.x,me.z,d.x,d.z)<19&&Math.abs(drive?van.v:me.v)<4){FML.end();return f()}return[d.x,d.z+3,`Отвези ${r.L.map(k=>FML.FN[k]).join(' и ')} домой`,3]})(goal);
