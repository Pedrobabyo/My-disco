"""Deux platines, morceaux en ligne simulés (Audius), calage mesuré sur de vrais sons."""
import os,sys,struct,math,random,threading,http.server,functools,json,re,urllib.parse as U
from playwright.sync_api import sync_playwright
import array
OK=[];KO=[]
def t(n,c,x=''): (OK if c else KO).append(n);print('ok ' if c else 'KO ',n,'' if c else x,flush=True)
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def son(bpm,off,sec=70,f=55,seed=1):
    sr=22050;n=sr*sec;a=array.array('h',[0]*n);r=random.Random(seed);b=60/bpm
    for i in range(n): a[i]=int(500*(r.random()-.5))
    k=0
    while off+k*b<sec-.3:
        s=int((off+k*b)*sr);g=.95 if k%4==0 else .55
        for i in range(int(.16*sr)): 
            if s+i<n: a[s+i]=max(-32767,min(32767,a[s+i]+int(24000*g*math.sin(2*math.pi*(f+60*math.exp(-i/sr*30))*i/sr)*math.exp(-i/sr*16))))
        h=int((off+(k+.5)*b)*sr)
        for i in range(int(.03*sr)):
            if h+i<n: a[h+i]=max(-32767,min(32767,a[h+i]+int(5000*(r.random()-.5))))
        k+=1
    d=a.tobytes();return b'RIFF'+struct.pack('<I',36+len(d))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,sr,sr*2,2,16)+b'data'+struct.pack('<I',len(d))+d
W={'AAA':(126,.37),'BBB':(122.5,.81),'CCC':(126,.1),'DDD':(174,.2)};S={k:son(*v,seed=i) for i,(k,v) in enumerate(W.items())}
def tr(i,n,bpm,key,lic=None,**k): return {"id":i,"title":n,"duration":70,"bpm":bpm,"musical_key":key,"license":lic,"is_streamable":True,"is_stream_gated":False,"access":{"stream":True},"user":{"name":"Artiste "+i},"permalink":"/art/"+i,"artwork":{"150x150":"https://img.test/%s.svg"%i},"stream":{"url":"https://node.test/tracks/cidstream/"+i+"?signature=x","mirrors":["https://node2.test"]},**k}
CAT=[tr('AAA','Nuit <b>claire</b>',125.8,'A minor'),tr('BBB','Terrasse',122.6,'E minor','Attribution CC BY'),tr('CCC','Libre',126,'C major','Attribution CC BY'),tr('DDD','Rapide',174,'F sharp major'),tr('EEE','Verrouillé',120,'A minor',is_stream_gated=True),tr('FFF','Set entier',120,'A minor',duration=3500),tr('GGG','En panne',126,'A minor'),{"id":"../x","title":"pirate"}]
MODE={'api':'ok'};log=[]
def net(rt):
    u=rt.request.url;H={'access-control-allow-origin':'*'}
    if u.startswith(B): return rt.continue_()
    log.append(u);p=U.urlparse(u)
    if p.netloc=='api.audius.co':
        if MODE['api']=='coupe': return rt.abort()
        if MODE['api']!='ok': return rt.fulfill(status=int(MODE['api']),headers=H)
        if p.path.endswith('/stream'):
            i=p.path.split('/')[-2];return rt.fulfill(status=200,headers={**H,'content-type':'audio/wav'},body=S[i]) if i in S and i!='CCC' else rt.fulfill(status=500,headers=H)
        q=dict(U.parse_qsl(p.query)).get('query','');return rt.fulfill(headers=H,content_type='application/json',body=json.dumps({"data":[c for c in CAT if q.lower() in c['title'].lower()] if 'search' in p.path else CAT}))
    if p.netloc.startswith('node'):
        i=p.path.split('/')[-1];return rt.fulfill(status=200,headers=H,body=S[i]) if i in S else rt.fulfill(status=404,headers=H)
    if p.netloc=='img.test': return rt.fulfill(content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="150" height="150"><rect width="150" height="150" fill="hsl(%d,60%%,45%%)"/></svg>'%(sum(map(ord,p.path))*37%360))
    rt.abort()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('localhost',0),functools.partial(Q,directory=R));threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://localhost:%d/'%srv.server_port
CLIP="""()=>{const o=[];const top=document.querySelector('dialog[open]')||document;for(const b of top.querySelectorAll('button,h1,h2')){const r=b.getBoundingClientRect();if(!r.width||b.closest('#tabs,#ag'))continue;if(b.scrollWidth>b.clientWidth+2||r.right>innerWidth+1||r.left<-1)o.push((b.id||b.textContent).trim().slice(0,30))}return[document.documentElement.scrollWidth>innerWidth,o]}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']);x=b.new_context(viewport={'width':390,'height':844},accept_downloads=True);x.route('**/*',net);g=x.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.on('dialog',lambda d:d.accept());w=g.wait_for_timeout
    pret=lambda i:g.wait_for_function("i=>D[i].t&&!D[i].busy",arg=i,timeout=40000)
    g.goto(B+'clubbing.html?deux=1&v=t');w(1500);t('la bibliothèque en ligne s\'ouvre seule',g.is_visible('#al li') and g.locator('#al li').count()==5,g.locator('#al li').count());t('titres protégés, trop longs ou suspects écartés',all(z not in g.inner_text('#al') for z in('Verrouillé','Set entier','pirate')));t('texte du catalogue inoffensif','<b>claire' in g.inner_text('#al'));t('liste : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/m1.png')
    g.click('[data-i=aAAA][data-l="0"]');pret(0);d=g.evaluate('({b:D[0].bpm,o:D[0].b0/D[0].sr,sr:D[0].sr})');t('tempo exact (126)',abs(d['b']-126)<.06,d);per=60/126;ph=((d['o']-.37)/(4*per)+.5)%1-.5;t('premier temps de la mesure trouvé',abs(ph*4*per)<.03,(d,ph))
    g.click('#tt1');w(500);t("les morceaux qui s'accordent sont signalés",'✓' in g.locator('#al li',has_text='Terrasse').inner_text() and '✓' not in g.locator('#al li',has_text='Rapide').inner_text());g.click('[data-i=aBBB][data-l="1"]');pret(1);t('tempo exact (122,5)',abs(g.evaluate('D[1].bpm')-122.5)<.06,g.evaluate('D[1].bpm'))
    g.click('#pp0');w(1500);g.click('#sy1');g.click('#pp1');w(2500)
    q=g.evaluate("(async()=>{const r=[];for(let i=0;i<8;i++){await new Promise(f=>setTimeout(f,250));const a=beat(D[0]),b=beat(D[1]);let e=(a-b)%4;if(e>2)e-=4;if(e<-2)e+=4;r.push(e)}return{r,ab:[D[0].bpm*D[0].tr,D[1].bpm*D[1].tr],p:D.map(d=>d.play)}})()")
    t('les deux platines jouent en même temps',q['p']==[True,True]);t('même tempo après SYNC',abs(q['ab'][0]-q['ab'][1])<.01,q);t('calées sur le même temps de la mesure',max(abs(v) for v in q['r'])<.06,q)
    niv="(()=>{const f=new Float32Array(an.fftSize);let m=0;an.getFloatTimeDomainData(f);for(const v of f)m=Math.max(m,Math.abs(v));return m})()"
    t('on entend vraiment du son',max((w(45),g.evaluate(niv))[1] for _ in range(30))>.05)
    g.evaluate("setX(.5,true)");w(300);v=g.evaluate("D.map(d=>d.n.xf.gain.value)");t('curseur au milieu : les deux à égalité',abs(v[0]-v[1])<.02 and v[0]>.65,v);g.evaluate("setX(1,true)");w(300);v=g.evaluate("D.map(d=>d.n.xf.gain.value)");t('curseur à droite : la platine B seule',v[0]<.02 and v[1]>.98,v)
    t('platines : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.evaluate("setX(.5,true)");w(200);g.screenshot(path='/tmp/m2.png');g.click('#rec');w(400);t("tous droits réservés : pas d'enregistrement",g.evaluate("mr===null") and 'garde tous ses droits' in g.inner_text('#toast'))
    g.click('#pp0');g.click('#tt0');w(400);g.click('[data-i=aCCC][data-l="0"]');pret(0);t('serveur principal en panne : le relais prend la suite',g.evaluate("D[0].t.au")=='CCC' and any('node.test' in u for u in log))
    g.click('#rec');w(700);t('licence libre : enregistrement possible',g.evaluate("!!mr"));g.click('#pp1');g.click('#tt1');w(300);g.click('[data-i=aAAA][data-l="1"]');w(600);t('un morceau protégé arrête l\'enregistrement',g.evaluate("mr===null"));pret(1)
    g.click('#tt0');w(300);g.click('[data-i=aGGG][data-l="0"]');w(2500);t('morceau injoignable : message, platine intacte','essayez' in g.inner_text('#toast').lower() and g.evaluate("D[0].t.au==='CCC'&&!D[0].busy"),g.inner_text('#toast'))
    g.click('#tt0');w(300);g.fill('#aq','terr');g.keyboard.press('Enter');w(800);t('recherche',g.locator('#al li').count()==1);MODE['api']='429';g.click('[data-g=Disco]');w(600);t('trop de demandes : message clair','minute' in g.inner_text('#am'));MODE['api']='coupe';g.click('[data-g=Funk]');w(600);t('sans réseau : message clair','connexion' in g.inner_text('#am'));g.click('[data-s=loc]');w(300);t('vos fichiers et morceaux restent là',g.locator('#lib li').count()>=10);g.click('#dlc');MODE['api']='ok'
    g.evaluate("find('','House')");w(700);g.evaluate("(D[0].play&&stop(0),D[1].play&&stop(1),0)");g.click('#auto');g.wait_for_function("D.some(d=>d.play)",timeout=30000);t("Automix démarre avec un morceau en ligne",g.evaluate("!!D.find(d=>d.play).t.au"));g.evaluate("(()=>{const l=lead(),d=D[l];seek(l,d.b0+(Math.floor(beat(d,d.end))-30)*60/d.bpm*d.sr,true)})()");
    a=g.evaluate("lead()");g.wait_for_function("a=>!trn&&D[1-a].play&&!D[a].play",arg=a,timeout=60000);t("Automix passe tout seul à l'autre platine",True)
    g.set_viewport_size({'width':844,'height':390});w(500);t('paysage : rien de rogné, commandes au-dessus du curseur',g.evaluate(CLIP)==[False,[]] and g.evaluate("document.querySelector('#pp0').getBoundingClientRect().bottom<=document.querySelector('#xf').getBoundingClientRect().top+1"),g.evaluate(CLIP));g.screenshot(path='/tmp/m3.png');t('aucune erreur de page',not er,er)
print(len(OK),'réussis,',len(KO),'échecs',KO);sys.exit(bool(KO))
