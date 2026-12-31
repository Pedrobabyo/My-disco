"""Chaque bug déjà rencontré a ici son test. À lancer avant toute publication : python3 tests/bugs.py"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mock import *
import time
OK=[];KO=[]
def t(n,c,x=''): (OK if c else KO).append(n);print('ok ' if c else 'KO ',n,'' if c else x,flush=True)
TV={"id":"tv","name":"La télé","type":"TV","is_active":False};PH={"id":"ph","name":"iPhone","type":"Smartphone","is_active":False}
plays=lambda:[y[1].split('device_id=')[-1] for y in log if '/player/play?' in y[1] and y[0]=='PUT']
VIS="document.dispatchEvent(new Event('visibilitychange'))"
CLIP="""()=>{const o=[];const top=[...document.querySelectorAll('dialog[open]')].at(-1)||document;for(const b of top.querySelectorAll('button,h1,h2,h3,.acts>*')){const r=b.getBoundingClientRect(),c=getComputedStyle(b);if(!r.width||c.visibility==='hidden'||b.closest('.row,.chips,#crate,#floor,#flats'))continue;if(b.scrollWidth>b.clientWidth+2&&c.textOverflow!=='ellipsis'||r.right>innerWidth+1||r.left<-1)o.push((b.id||b.textContent).trim().slice(0,30)+' '+Math.round(r.left)+'-'+Math.round(r.right))}return[document.documentElement.scrollWidth>innerWidth,o]}"""
with sync_playwright() as p:
    b=p.chromium.launch();part=sys.argv[1] if len(sys.argv)>1 else 'tout'
    def ouvre(scope='user-library-read user-library-modify playlist-modify-private streaming user-top-read',out=None,dev=None,**kw):
        SCO[0]=scope;ST.clear();ST.update(new=0,snap='s1',items=7,dev=[TV,PH] if dev is None else dev);FAIL.clear();log.clear()
        x=b.new_context(viewport={'width':390,'height':844},user_agent=UA,timezone_id='Europe/Paris',**kw);g=x.new_page();g.er=[];g.on('pageerror',lambda e:g.er.append(str(e)));x.route('**/*',h2)
        g.add_init_script("navigator.requestMediaKeySystemAccess??=()=>{}")
        if out: g.add_init_script("localStorage.setItem('md-out','%s')"%out)
        g.goto('https://mydisco.test/app/');g.fill('#cid','a'*32);g.click('#setup .main');g.wait_for_selector('#cplay:visible');g.wait_for_timeout(900);return x,g
    if part in('tout','lecture'):
        x,g=ouvre();w=g.wait_for_timeout
        t('mode par défaut : Spotify, sans lecteur intégré chargé',not g.evaluate("!!window.Spotify"))
        ST['on']=1;g.click('#cplay');w(1800);t("la musique part sur l'iPhone, jamais sur la télé",plays()==['ph'],plays());w(3500);t('pas de double lancement quand ça joue',len(plays())==1,plays())
        g.evaluate(VIS);w(500);n=len(log);g.click('#bpp');w(700);t('pause',any('/player/pause' in y[1] for y in log[n:]))
        # deux iPhone dans la liste (ancienne entrée fantôme)
        ST['dev']=[TV,{**PH,'id':'vieux'},{**PH,'is_active':True}];g.click('#cplay');w(1200);t("deux entrées iPhone : pas de question, la bonne",plays()[-1]=='ph' and not g.is_visible('#dev'),plays())
        # Spotify endormi, réveil, retour
        ST['on']=0;ST['dev']=[TV];n=len(plays());g.click('#cplay');w(2300);t('endormi : un seul écran, rien sur la télé',g.is_visible('#vopen') and len(plays())==n)
        h=g.get_attribute('#vopen','href');t('lien direct spotify: avec identifiant',bool(re.match(r'spotify:(album|track|playlist):\w+$',h or '')),h)
        t('écran de réveil sans texte rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/w1.png')
        ST['on']=1;g.evaluate(VIS);w(1500);ST['dev']=[TV,PH];w(2500);t('au retour la musique part toute seule',plays()[-1]=='ph' and len(plays())==n+1 and not g.is_visible('#dev'),plays())
        # rechargement pendant le passage par Spotify
        ST['on']=0;ST['dev']=[TV];g.click('#cplay');w(2300);n=len(plays());ST['dev']=[TV,PH];ST['on']=1;g.reload();w(2500);t("appli rechargée par l'iPhone : l'ordre est repris",len(plays())==n+1 and plays()[-1]=='ph',plays());n=len(plays());g.reload();w(2500);t('repris une seule fois',len(plays())==n)
        ST['dev']=[TV];g.click('#cplay');w(2300);g.click('#vclose');n=len(plays());ST['dev']=[TV,PH];g.reload();w(2500);t("annuler annule vraiment",len(plays())==n)
        # accepté mais muet
        ST['on']=1;ST['paused']=1;n=len(plays());g.click('#cplay');w(6800);t('ordre accepté mais muet : une relance puis un message',len(plays())==n+2 and "n'a pas démarré" in g.inner_text('#msg'),(plays()[n:],g.inner_text('#msg')));ST['paused']=0
        # onglets et boutons suivant quand Spotify répond 404 : couvert par ctl
        t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','reseau'):
        x,g=ouvre();w=g.wait_for_timeout
        FAIL['/me/player/devices']='une';ST['on']=1;g.click('#cplay');w(2600);t('coupure brève au réveil : reprise automatique',plays()==['ph'],plays())
        w(3000);FAIL['/me/player']='coupe';g.click('#cplay');w(2500);m=g.inner_text('#msg');t('hors ligne : message clair, pas de blocage','connexion' in m.lower(),m);FAIL.clear();g.evaluate(VIS);w(10800);n=len(plays());g.click('#cplay');w(1500);t('le réseau revient : ça rejoue',len(plays())==n+1)
        w(3000);FAIL['/player/play']='mort';g.click('#cplay');w(17000);m=g.inner_text('#msg');t("Spotify ne répond jamais : l'attente s'arrête",'Lancement' not in m,m);FAIL.clear()
        g.click('#ava');w(300);g.click('#kdiag');w(400);d=g.input_value('#kdt') or '';
        if not d: d=g.evaluate("localStorage['md-log']")
        t('le diagnostic note la panne sans jeton','reseau' in d and 'Bearer' not in d,d[:200]);t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','integre'):
        x,g=ouvre(out='ici',dev=[TV]);w=g.wait_for_timeout;w(500);g.click('#cplay');w(1500);t('sans Spotify : joue ici, sans question',plays()==['web1'] and not g.is_visible('#dev'),plays());t('son débloqué par le doigt',"unlock" in g.evaluate('SDK'));x.close()
        x,g=ouvre(dev=[TV]);w=g.wait_for_timeout;g.click('#cplay');w(2300);g.click('#vhere');w(1800);t('« Écouter sans Spotify » depuis le réveil',plays()==['web1'],plays());t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','ecrans'):
        x,g=ouvre();w=g.wait_for_timeout;ST['on']=1;g.evaluate(VIS);bad=[]
        g.click('[data-tab=mom]');w(9000);g.click('[data-tab=cat]');w(5000)
        for k in('rouge','noir','rose'):
            g.evaluate("k=>{document.querySelector('#ava').click();document.querySelector('[data-k='+k+']').click()}",k)
            for W,H in((390,844),(375,667),(844,390)):
                g.set_viewport_size({'width':W,'height':H});w(150);r=g.evaluate(CLIP)
                if r!=[False,[]]: bad.append((k,W,'reglages',r))
                if W==390 and k=='noir': g.screenshot(path='/tmp/w2.png')
            g.click('#kclose')
            for W,H in((390,844),(375,667),(844,390)):
                g.set_viewport_size({'width':W,'height':H})
                for T in('alb','pl','mom','cat'):
                    g.click('[data-tab=%s]'%T);w(450);r=g.evaluate(CLIP)
                    if r!=[False,[]]: bad.append((k,W,T,r))
                    if not g.is_visible('#tabs'): bad.append((k,W,T,'menu disparu'))
                    if T=='mom' and g.locator('#mtiles button').count()!=7: bad.append((k,W,'moments'))
        g.set_viewport_size({'width':390,'height':844});g.click('[data-tab=alb]');w(500)
        t('menu en bas, lecteur juste au-dessus',g.evaluate("(()=>{const a=document.querySelector('#tabs').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return Math.abs(a.bottom-innerHeight)<2&&b.bottom<=a.top&&b.bottom>a.top-30})()"))
        g.evaluate('scrollTo(0,1e6)');w(400);t('le bas de page reste lisible au-dessus du lecteur',g.evaluate("document.querySelector('#ver').getBoundingClientRect().bottom<=document.querySelector('#bar').getBoundingClientRect().top"));g.evaluate('scrollTo(0,0)');w(300)
        t('chaque bouton à icône a un nom lu à voix haute',g.evaluate("[...document.querySelectorAll('button')].every(b=>b.textContent.trim()||b.getAttribute('aria-label')||b.hidden||b.id==='fpp'||b.id==='bpp')"),g.evaluate("[...document.querySelectorAll('button')].filter(b=>!b.textContent.trim()&&!b.getAttribute('aria-label')).map(b=>b.id||b.outerHTML.slice(0,60))"))
        t('rien de rogné, menu et moments toujours là (36 écrans)',not bad,bad[:6])
        g.set_viewport_size({'width':390,'height':844});g.click('[data-tab=alb]');w(300);miss=0
        for _ in range(6):
            g.click('#next');w(900);miss+=g.evaluate("[...document.querySelectorAll('#flats img')].some(i=>!i.naturalWidth)||document.querySelector('#flats').hidden")
        t('vraies pochettes à chaque arrêt',miss==0,miss)
        ST['v']=1;g.evaluate("Date.now=(d=>()=>d()+4e5)(Date.now)");g.evaluate(VIS);w(1200)
        t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','retourne'):
        x,g=ouvre();w=g.wait_for_timeout;ST['on']=1;g.evaluate(VIS);w(600)
        c=lambda:g.evaluate("(()=>{const r=document.querySelector('#crate').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height*.45]})()")
        n=len(plays());g.mouse.click(*c());w(400);g.screenshot(path='/tmp/v1.png');w(120);g.screenshot(path='/tmp/v2.png');w(900);T=g.locator('#bkl [data-t]').count()
        t('un appui retourne la pochette, sans lancer',g.is_visible('#back') and not g.is_visible('#dlg') and len(plays())==n)
        t('tous les titres au dos',T>0 and T==g.evaluate("TRN=document.querySelectorAll('#bkl li[data-n]').length"),T);t('dos : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/v3.png')
        t('dos posé sans 3D résiduelle',g.evaluate("getComputedStyle(document.querySelector('#bkc')).transform")=='none')
        g.locator('#bkl [data-t]').last.dblclick();w(1500);t('toucher un titre le lance une seule fois',len(plays())==n+1,plays());q=[y for y in log if '/player/queue?uri' in y[1]];g.locator('#bkl [data-q]').first.click();w(500);t('+ ajoute à la file',len([y for y in log if '/player/queue?uri' in y[1]])==len(q)+1)
        g.click('#bkh');w(900);t('un appui sur le haut referme',not g.is_visible('#back') and not g.is_visible('#bkf') and g.evaluate("[...document.querySelectorAll('#flats *,#grid *')].every(e=>e.style.visibility!=='hidden')"))
        n=len(plays());g.mouse.dblclick(*c());w(1600);t('double appui : lance sans retourner',len(plays())==n+1 and not g.is_visible('#back'),plays())
        g.mouse.click(*c());w(1300);g.click('#bkd');w(700);t('Détails ouvre la fiche',g.is_visible('#dlg') and not g.is_visible('#back'));g.click('#close')
        g.locator('#grid button').first.click();w(1300);t('la grille aussi se retourne',g.is_visible('#back'));g.keyboard.press('Escape');w(900);t('Échap referme',not g.is_visible('#back'))
        g.set_viewport_size({'width':844,'height':390});w(900);g.mouse.click(320,150);w(1300);t('paysage : dos lisible',g.is_visible('#back') and g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/v4.png');g.click('#bkx');w(900);g.set_viewport_size({'width':390,'height':844});w(400)
        g.click('#turn');w(1100);t('le bouton retourner marche aussi',g.is_visible('#back'));g.click('#bkx');w(900)
        g.click('[data-tab=pl]');w(900);g.mouse.click(*c());w(1200);t('une playlist garde sa fiche',g.is_visible('#dlg'));g.click('#close')
        g.click('#bq');w(900);t("file d'attente avec pochettes",g.locator('#qlist img').count()==g.locator('#qlist li').count()>0 and g.locator('#qnow img').count()==1);t("file : rien de rogné",g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/v5.png');t('aucune erreur de page',not g.er,g.er);x.close()
print(len(OK),'réussis,',len(KO),'échecs',KO);sys.exit(bool(KO))
