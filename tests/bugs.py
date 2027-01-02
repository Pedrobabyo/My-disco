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
        t('bouton Hordep : ouvre djay, plus aucune trace de My Clubbing',g.inner_text('#dj').split()==['Hordep','Sound','System'] and 'id450527929' in g.get_attribute('#dj','href') and 'clubbing.html' not in g.content())
        g.click('#ava');g.fill('#kdj','<b>Pedro</b>');t('nom de DJ modifiable et inoffensif',g.evaluate("document.querySelector('#djn').textContent")=='<b>Pedro</b>' and g.evaluate("!document.querySelector('#djn b')"));g.fill('#kdj','');g.click('#kclose');g.set_viewport_size({'width':375,'height':667});w(200);t('en-tête sur une ligne, même petit iPhone',g.evaluate("document.querySelector('#hi').scrollWidth<=document.querySelector('#hi').clientWidth+1&&document.querySelector('#hi').offsetHeight<26"));g.set_viewport_size({'width':390,'height':844})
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
    if part in('tout','avis'):
        x,g=ouvre(accept_downloads=True);w=g.wait_for_timeout;ST['on']=1;g.evaluate(VIS);w(700)
        s=lambda e:g.evaluate("JSON.parse(localStorage['mydisco-v1'])."+e)
        g.click('#bopen');w(700);t('lecteur : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.click('#fmore');w(300);t('plus comme ça',len(s('up'))==1 and g.get_attribute('#fmore','aria-pressed')=='true');n=len(log);g.click('#fless');w(700)
        t('pas pour moi : écarté et titre suivant',len(s('no'))==1 and len(s('up'))==0 and any('/player/next' in y[1] for y in log[n:]));g.screenshot(path='/tmp/x1.png');g.click('#fless');w(300);t('un second appui retire l\'avis',len(s('no'))==0);g.click('#fclose')
        g.click('[data-tab=mom]');w(12000);g.locator('#fy button').first.click();w(900);nm=g.locator('#tracks li button span:nth-child(2)').first.inner_text().split('\n')[0]
        g.locator('#tracks [data-r]').first.click();w(500);t('menu du titre : posé en bas, à sa taille',g.evaluate("(()=>{const r=document.querySelector('#tm').getBoundingClientRect();return Math.abs(r.bottom-innerHeight)<2&&r.height<560})()"));t('menu du titre complet',g.is_visible('#tm') and g.locator('.tml button:visible').count()==7 and g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/x2.png')
        g.click('#tmd');w(400);t('écarté : disparaît des mix gardés',nm not in json.dumps(s('fy.mix.map(m=>m.L.map(t=>t.name))')).replace(nm+'0',''),nm);g.click('#tmn');w(300);t('artiste écarté',len(s('noA'))==1);g.click('#tmx');g.click('#close')
        g.click('#fynew');w(13000);art=list(s('noA').values())[0]['n'];t("un nouveau calcul ne le repropose pas",art not in s('fy.mix.flatMap(m=>m.L.map(t=>t.artists[0].name))'),art)
        # sauvegarde, effacement, restauration
        g.click('#ava');w(400);t('réglages : liste des écartés',g.locator('#knl li').count()==2);t('écartés : texte et bouton séparés',g.evaluate("[...document.querySelectorAll('#knl li')].every(l=>l.children[0].getBoundingClientRect().right<=l.children[1].getBoundingClientRect().left&&l.children[1].getBoundingClientRect().width<140)"));t('réglages : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP))
        g.evaluate("navigator.canShare=undefined")
        with g.expect_download() as d: g.click('#ksave')
        f='/tmp/sauve.json';d.value.save_as(f);o=json.load(open(f));t('sauvegarde sans accès au compte',o['app']=='my-disco' and 'refresh' not in open(f).read() and '"tok"' not in open(f).read() and len(o['gout']['no'])==1)
        g.locator('#knl button').first.click();g.locator('#knl button').first.click();w(300);t('rétablir vide la liste',g.locator('#knl li').count()==0 and len(s('no'))==0)
        g.set_input_files('#kjson',f);w(600);t('restauration',len(s('no'))==1 and len(s('noA'))==1)
        open('/tmp/faux.json','w').write('{"app":"my-disco","gout":{"no":{"a|b":{"t":"x","n":"<img src=x onerror=window.PWN=1>","a":[1]},"__proto__":{"n":"p"}},"fb":{"a":"zz"},"st":{"y":{"2026":{"h":"x","ar":5}}}},"notes":[1]}');g.set_input_files('#kjson','/tmp/faux.json');w(500);t('fichier piégé : inoffensif',g.evaluate("window.PWN===undefined&&!document.querySelector('#knl img')") and s('fb').get('a') is None)
        open('/tmp/faux2.json','w').write('bonjour');g.set_input_files('#kjson','/tmp/faux2.json');w(300);t('mauvais fichier refusé',"n'est pas" in g.inner_text('#toast'));g.screenshot(path='/tmp/x3.png')
        g.click('#kclose');g.click('#out');w(1200);t('déconnexion : avis conservés',len(json.loads(g.evaluate("localStorage['md-vital']"))['no'])>=1);t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','annee'):
        x,g=ouvre(accept_downloads=True);w=g.wait_for_timeout;ST['on']=1;g.evaluate(VIS);w(600);g.click('[data-tab=mom]');w(9000);g.click('#yrc');w(3500)
        t('votre année : complète',all(z in g.inner_text('#yb') for z in("Votre artiste de l'année",'Vos artistes','Vos titres','Vos époques','Compté par My Disco','Votre image')) and 'NaN' not in g.inner_text('#yb') and 'undefined' not in g.inner_text('#yb'),g.inner_text('#yb')[:300]);t('image prête',g.evaluate("document.querySelector('#yim').naturalWidth")==1080);t('année : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/y1.png')
        g.evaluate("document.querySelector('#yr').scrollTop=900");w(300);g.screenshot(path='/tmp/y2.png');g.evaluate("navigator.canShare=undefined")
        with g.expect_download() as d: g.click('#ysh')
        d.value.save_as('/tmp/annee.png');n=len(plays());g.click('#ypl');w(1200);t('écouter mon année',len(plays())==n+1)
        a=g.evaluate("JSON.stringify(JSON.parse(localStorage['mydisco-v1']).st)");g.click('#yclose');g.reload();w(6000);t('un titre n\'est compté qu\'une fois',a==g.evaluate("JSON.stringify(JSON.parse(localStorage['mydisco-v1']).st)"),a[:150])
        for W,H,f in((390,844,'p1'),(375,667,'p2'),(844,390,'p3'),(667,375,'p4')):
            g.set_viewport_size({'width':W,'height':H});w(300);g.click('[data-tab=mom]');w(300);g.click('#bopen');w(300);g.click('#fplt');w(900);r=g.evaluate(CLIP)
            t('platine %dx%d : entière, pochette immobile'%(W,H),r==[False,[]] and g.evaluate("(()=>{const d=document.querySelector('#plt').getBoundingClientRect();if(d.top||d.height!==innerHeight)return false;const q=i=>document.querySelector(i).getBoundingClientRect(),c=q('#pim'),p=q('.pi');return c.top>=0&&c.left>=0&&c.width>90&&Math.abs(c.width-c.height)<1&&p.bottom<=innerHeight+1&&getComputedStyle(document.querySelector('#pim')).animationName==='none'})()"),r);g.screenshot(path='/tmp/%s.png'%f);g.click('#pclose');g.click('#fclose')
        t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','likes'):
        corps=lambda:json.loads([y[2] for y in log if '/player/play?' in y[1] and y[0]=='PUT'][-1]);x,g=ouvre();w=g.wait_for_timeout;ST['on']=1;ST['likes']=437;g.evaluate(VIS);w(500);g.click('[data-tab=pl]');w(900)
        f=g.locator('#grid button').first;t('Titres likés en tête des playlists','Titres likés' in f.inner_text(),f.inner_text());g.screenshot(path='/tmp/l1.png')
        f.click();w(2500);t('tous les titres sont lus',g.locator('#tracks [data-t]').count()==150 and '437' in g.inner_text('#da'),(g.locator('#tracks [data-t]').count(),g.inner_text('#da')));t('fiche : rien de rogné',g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/l2.png')
        g.click('[data-mo]');w(300);t('la suite arrive à la demande',g.locator('#tracks [data-t]').count()==437);nm=g.locator('#tracks [data-t]').nth(400).inner_text().split('\n')[1]
        g.fill('#tq',nm);w(300);k=g.locator('#tracks [data-t]').count();t('recherche dans les likes',1<=k<20,(nm,k));g.locator('#tracks [data-t]').first.click();w(1300);u=corps()['uris'];t('lance le bon titre, puis les suivants',u[0].endswith('1400') and len(u)==37,u[:2])
        g.fill('#tq','zzzz');w(200);t('recherche vide : message','Aucun titre ne correspond' in g.inner_text('#tracks'));g.click('#dmix');w(1300);v=corps()['uris'];t('aléatoire sur toute la liste',len(set(v))==100 and v!=sorted(v));g.click('#close')
        ST['likes']=438;g.click('#sync');w(2500);t('bac : vraies pochettes des likes, pas le dessin',g.locator('#flats .cv4 img').count()>=4 and g.is_visible('#flats') and g.evaluate("[...document.querySelectorAll('#flats .cv4 img')].every(i=>i.naturalWidth>0&&i.offsetWidth>40)"));t('nouveau like repéré à l\'actualisation','438' in g.locator('#grid button').first.inner_text(),g.locator('#grid button').first.inner_text());g.screenshot(path='/tmp/l1.png')
        ST['likes']=0;g.reload();w(600);g.click('#sync');w(1200);g.locator('#grid button').first.click();w(1200);t('aucun like : message utile','Touchez le cœur' in g.inner_text('#tracks'),g.inner_text('#tracks'));g.click('#close')
        g.click('[data-b=pfol]');w(400);t('absent des playlists suivies','Titres likés' not in g.inner_text('#grid'));g.click('[data-tab=alb]');w(500);t('filtre des albums au nom juste','Albums de vos likes' in g.inner_text('#chips') and 'Titres likés' not in g.inner_text('#chips'));t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','file'):
        x,g=ouvre(has_touch=True);w=g.wait_for_timeout;K=lambda *n:['spotify:track:k%d'%i for i in n];cdp=x.new_cdp_session(g);s=lambda e:g.evaluate("JSON.parse(localStorage['mydisco-v1'])."+e);E=lambda c:g.evaluate('c=>T_(c)',c)
        ST['likes']=60;ST['file']=K(1);g.evaluate(VIS);w(500)
        def glisse(loc,dx,dy=0,fin=True):
            loc.scroll_into_view_if_needed();w(150);r=loc.bounding_box();X=r['x']+(60 if dx>0 else r['width']-90);Y=r['y']+r['height']/2;T=lambda k,pts:cdp.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':pts})
            T('touchStart',[{'x':X,'y':Y}])
            for i in range(1,9): T('touchMove',[{'x':X+dx*i/8,'y':Y+dy*i/8}]);w(16)
            if fin: T('touchEnd',[]);w(700)
        adds=lambda:[y[1] for y in log if y[0]=='POST' and '/player/queue' in y[1]]
        g.click('[data-tab=pl]');w(900);g.locator('#grid button').first.click();w(1500);L=g.locator('#tracks li[data-n]')
        glisse(L.nth(3),130,fin=False);g.screenshot(path='/tmp/f1.png');cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});w(700)
        t('glisser à droite : ajouté à la file, une fois, sans lancer',len(adds())==1 and not plays(),(adds(),plays()));t('la ligne revient en place',g.evaluate("!document.querySelector('li.sw')"))
        glisse(L.nth(4),40);t('petit glissement : rien',len(adds())==1);glisse(L.nth(4),30,-160);t('défilement vertical : rien',len(adds())==1 and not plays());L.nth(5).locator('[data-t]').tap();w(1300);t('un appui lance toujours le titre',len(plays())==1,plays());g.click('#close')
        g.click('[data-tab=alb]');w(900);c=g.evaluate("(()=>{const r=document.querySelector('#crate').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height*.45]})()");g.mouse.click(*c);w(1400);n=len(adds());glisse(g.locator('#bkl li[data-n]').nth(1),130);t('glisser marche aussi au dos des pochettes',len(adds())==n+1);g.click('#bkx');w(900)
        # file lancée par My Disco : la suite est relancée sans le titre
        U0=K(1,2,3,4,5,6);ST['file']=list(U0);E('S.pu=%s;S.qx={};keep();0'%json.dumps(U0));g.evaluate(VIS);w(600);g.click('#bq');w(900);t('file : une croix par titre, rien de rogné',g.locator('#qlist [data-del]').count()==5 and g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/f2.png')
        jeu=lambda:len([1 for y in log if '/player/play' in y[1] and y[0]=='PUT']);n=jeu();g.locator('#qlist [data-del]').nth(1).click();g.locator('#qlist [data-del]').nth(2).click();w(3200);b_=json.loads([y[2] for y in log if '/player/play' in y[1]][-1]);t('deux titres retirés, une seule relance, même endroit du morceau',jeu()==n+1 and b_['uris']==K(1,2,4,6) and 60000<=b_['position_ms']<61500,b_);t('file affichée à jour',g.locator('#qlist li').count()==3 and s('qx')=={} ,(g.locator('#qlist li').count(),s('qx')))
        glisse(g.locator('#qlist li').nth(0),-130);w(2600);t('glisser à gauche dans la file retire',ST['file']==K(1,4,6),ST['file']);g.click('#qclose')
        # titres ajoutés à la main : impossibles à retirer chez Spotify, donc passés à leur arrivée
        ST['file']=K(1,50,2,3);E('S.pu=%s;keep();0'%json.dumps(K(1,2,3)));n=jeu();g.click('#bq');w(900);g.locator('#qlist [data-del]').first.click();w(2800);t('titre ajouté à la main : masqué, sans couper la musique',g.locator('#qlist li').count()==2 and jeu()==n);ST['file'].pop(0);ST['pos']=100;g.evaluate(VIS);w(1800);t("il est passé dès qu'il arrive",ST['file']==K(2,3) and s('qx')=={},(ST['file'],s('qx')));g.click('#qclose')
        # passer à un titre malgré un retiré avant lui
        ST['file']=K(1,50,2,3);g.evaluate(VIS);w(500);g.click('#bq');w(900);g.locator('#qlist [data-del]').first.click();w(200);g.locator('#qlist [data-k]').nth(1).click();w(3500);t('passer à un titre précis reste juste après un retrait',ST['file']==K(3),ST['file']);t('aucune erreur de page',not g.er,g.er);x.close()
    if part in('tout','gouts'):
        x,g=ouvre();w=g.wait_for_timeout;ST['on']=1;ST['rec']=230;s=lambda e:g.evaluate("JSON.parse(localStorage['mydisco-v1'])."+e);E=lambda c:g.evaluate('c=>T_(c)',c);g.evaluate(VIS);w(500);g.click('[data-tab=mom]');w(13000)
        t('les écoutes récentes sont lues',s('rl.length')==40 and s('rn')==40);t('la date du calcul est affichée',"Calculé aujourd'hui à" in g.inner_text('#fyup') and '40 dernières écoutes' in g.inner_text('#fyup'),g.inner_text('#fyup'));g.screenshot(path='/tmp/f3.png')
        r1=E('Object.entries(Z.A).sort((a,b)=>b[1].s-a[1].s).slice(0,15).map(a=>a[1].n)');t('les artistes du moment passent devant',sum('Artiste %d'%i in r1 for i in range(230,235))>=4,r1)
        a0=s('fy.at');ST['rec']=260;E('ctB=0;count_()');w(3000);t('nouvelles écoutes : pas de recalcul trop rapproché',s('fy.at')==a0 and '40 nouvelles depuis' in (E('upd()') or g.inner_text('#fyup')),g.inner_text('#fyup'))
        E('S.fy.at-=4*36e5;Z.at-=4*36e5;ctB=0;foryou_();0');w(13000);r2=E('[260,261,262,263,264].map(i=>Z.A["artiste "+i]?.s||0)');t('trois heures et quinze titres après : mix refaits tout seuls',s('fy.at')>a0 and min(r2)>.7,r2)
        g.click('#bopen');w(500);g.click('#fdots');w(400);t("menu du lecteur : « Retirer de l'algorithme »","Retirer de l'algorithme" in g.inner_text('#tmg') and g.evaluate(CLIP)==[False,[]],g.evaluate(CLIP));g.screenshot(path='/tmp/f4.png');fb=s('fb');g.click('#tmg');w(300);k=list(s('ign'));t("retiré, sans pénaliser l'artiste",len(k)==1 and s('fb')==fb and E('bad_(%s)&&!Z.T[%s]'%(json.dumps(k[0]),json.dumps(k[0]))));g.click('#tmx');g.click('#fclose')
        E('S.fy.at-=4*36e5;S.rn+=20;foryou_();0');w(13000);t('un nouveau calcul ne le compte ni ne le propose',E('!Z.T[%s]&&!S.fy.mix.some(m=>m.L.some(t=>keyOf(t)===%s))'%(json.dumps(k[0]),json.dumps(k[0]))));g.click('#ava');w(300);t('visible et rétablissable dans les réglages',"retiré de l'algorithme" in g.inner_text('#knl'));g.locator('#knl button').first.click();w(200);t('rétabli',s('ign')=={});t('aucune erreur de page',not g.er,g.er);x.close()
print(len(OK),'réussis,',len(KO),'échecs',KO);sys.exit(bool(KO))
