# собирает веб-часть: всё лежит рядом, интернет не нужен
import os,shutil,re,sys
S=os.environ.get('SRC','/home/claude/game2/pub');D=sys.argv[1];K=sys.argv[2] if len(sys.argv)>2 else 'app'
H=os.path.dirname(os.path.abspath(__file__));shutil.rmtree(D,ignore_errors=True);shutil.copytree(S,D);os.makedirs(D+'/fonts',exist_ok=True)
T=os.environ.get('THREE','/home/claude/game2/srv/node_modules/three/build/three.min.js');shutil.copy(T,D+'/js/three.min.js')
css=''
for pk,fam,ws in(('golos-text','Golos Text',(500,700)),('pacifico','Pacifico',(400,)),('playfair-display','Playfair Display',(700,)),('unbounded','Unbounded',(700,900))):
    for w in ws:
        for sub,rg in(('cyrillic','U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'),('latin','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122')):
            f=f'{pk}-{sub}-{w}-normal.woff2';shutil.copy(f'{H}/fonts/node_modules/@fontsource/{pk}/files/{f}',D+'/fonts/'+f);css+=f"@font-face{{font-family:'{fam}';font-weight:{w};font-display:swap;src:url(fonts/{f}) format('woff2');unicode-range:{rg}}}\n"
open(D+'/fonts.css','w').write(css)
p=D+'/index.html';s=open(p).read();s=re.sub(r'<link rel="stylesheet" href="https://fonts[^>]*>','<link rel="stylesheet" href="fonts.css">',s,count=1);a='https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';assert a in s;s=s.replace(a,'js/three.min.js')
extra="<script>window.APP=1;window.appSave=()=>{try{put()}catch{}};window.appBack=()=>{try{mode=='play'?menu(1):document.querySelector('#ov .op:last-child')?.click()}catch{}}</script>"
if K=='pwa':
    for n in('icon512.png','icon180.png'):shutil.copy(H+'/'+n,D+'/'+n)
    open(D+'/app.webmanifest','w').write('{"name":"Royal Decor: игра","short_name":"Royal Decor","lang":"ru","start_url":"./","scope":"./","display":"fullscreen","background_color":"#2a0b17","theme_color":"#5c1231","icons":[{"src":"icon512.png","sizes":"512x512","type":"image/png","purpose":"any"},{"src":"icon512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]}')
    fl=sorted(os.path.relpath(os.path.join(d,f),D) for d,_,F in os.walk(D) for f in F);import hashlib;v=hashlib.md5(b''.join(open(D+'/'+f,'rb').read() for f in fl)).hexdigest()[:10]
    open(D+'/sw.js','w').write("const V='rd-%s',F=%s;\nself.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(['./',...F])).then(()=>self.skipWaiting())));\nself.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!=V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));\nself.addEventListener('fetch',e=>{if(e.request.method=='GET'&&new URL(e.request.url).origin==location.origin)e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});\n"%(v,__import__('json').dumps(fl)))
    s=s.replace('<style>','<link rel="manifest" href="app.webmanifest"><link rel="apple-touch-icon" href="icon180.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Royal Decor"><meta name="theme-color" content="#5c1231">\n<style>',1);extra+="<script>navigator.serviceWorker?.register('sw.js').catch(()=>{});navigator.storage?.persist?.()</script>"
s=s.replace('</body>',extra+'</body>') if '</body>' in s else s+extra
open(p,'w').write(s);print('файлов',sum(len(F) for _,_,F in os.walk(D)))
