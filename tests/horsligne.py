"""Ouverture immédiate, hors connexion, et surtout : une nouvelle version finit toujours par s'installer."""
import os,sys,shutil,tempfile,threading,http.server,functools
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mock import *
OK=[];KO=[]
def t(n,c,x=''): (OK if c else KO).append(n);print('ok ' if c else 'KO ',n,'' if c else x,flush=True)
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');D=tempfile.mkdtemp();A=os.path.join(D,'My-disco');os.mkdir(A)
for f in('index.html','sw.js','icon-512.png','apple-touch-icon.png'): shutil.copy(os.path.join(R,f),A)
V=re.search(r'const VER="([^"]+)"',open(A+'/index.html').read())[1];MODE={'m':'ok'}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        if MODE['m']=='panne': s.send_error(500);return
        if MODE['m']=='portail': b=b'<html>Bienvenue sur le wifi</html>';s.send_response(200);s.send_header('content-type','text/html');s.send_header('content-length',str(len(b)));s.end_headers();s.wfile.write(b);return
        super().do_GET()
srv=http.server.ThreadingHTTPServer(('localhost',0),functools.partial(H,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start();B='http://localhost:%d/My-disco/'%srv.server_port
def route(rt): rt.continue_() if rt.request.url.startswith(B) and 'api/token' not in rt.request.url else h2(rt)
with sync_playwright() as p:
    b=p.chromium.launch();SCO[0]='user-library-read user-top-read';ST.update(on=0,dev=[]);x=b.new_context(viewport={'width':390,'height':844},user_agent=UA);x.route('**/*',route);g=x.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));w=g.wait_for_timeout
    ver=lambda:g.evaluate("document.querySelector('#ver').textContent").split()[-1]
    g.goto(B);g.fill('#cid','a'*32);g.click('#setup .main');g.wait_for_selector('#cplay:visible');t('connexion Spotify intacte',True);w(2500);g.goto(B);w(1500);t('page gardée sur le téléphone',g.evaluate("caches.open('md-page-1').then(c=>c.keys()).then(k=>k.length)")==1)
    t('aucune réponse Spotify ni code de connexion gardés',g.evaluate("(async()=>{let o=[];for(const n of await caches.keys())for(const r of await(await caches.open(n)).keys())o.push(r.url);return o.every(u=>!/api\\.spotify|accounts\\.|code=/.test(u))})()"))
    t('pochettes gardées',g.evaluate("caches.open('md-img-1').then(c=>c.keys()).then(k=>k.length)")>0)
    MODE['m']='panne';g.goto(B);w(1200);t("serveur en panne : l'appli s'ouvre avec vos disques",ver()==V and g.is_visible('#cplay'))
    MODE['m']='portail';g.goto(B);w(1500);g.goto(B);w(1000);t("portail wifi : jamais gardé à la place de l'appli",ver()==V and g.is_visible('#cplay'))
    MODE['m']='ok';s=open(A+'/index.html').read().replace('const VER="%s"'%V,'const VER="2099-01-01.1"');open(A+'/index.html','w').write(s)
    g.goto(B);w(4000);t("nouvelle version : installée dès l'ouverture",ver()=='2099-01-01.1',ver());g.goto(B);w(1000);t('et toujours là ensuite',ver()=='2099-01-01.1',ver())
    s=s.replace('"2099-01-01.1"','"2099-01-02.1"');open(A+'/index.html','w').write(s);g.goto(B+'?v=2099-01-01.1');w(3500);t('même depuis une adresse avec numéro',ver()=='2099-01-02.1',ver())
    x.set_offline(True);g.goto(B);w(1200);t('mode avion : ouverture normale',g.is_visible('#cplay'));t('aucune erreur de page',not er,er)
print(len(OK),'réussis,',len(KO),'échecs',KO);sys.exit(bool(KO))
