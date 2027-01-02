# Spotify simulé, pour tester My Disco sans compte
from playwright.sync_api import sync_playwright
import datetime
DEB=datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=1)
HIER=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=1)).strftime('%Y-%m-%dT12:00:00Z')
import os,re,json,sys,urllib.parse as U
IMG="https://i.scdn.co/image/x%d"
def alb(i): return {"uri":f"spotify:album:a{i*7919}","name":f"Album {i}","artists":[{"name":f"Artiste {i%5}"}],"images":[{"url":IMG%i,"width":640}],"external_urls":{"spotify":"https://open.spotify.com/album/a"}}
trk=lambda i,y:{"type":"track","id":"k%d"%i,"uri":"spotify:track:k%d"%i,"name":"Morceau %d"%i,"duration_ms":200000,"artists":[{"id":"ar%d"%i,"name":"Artiste %d"%i}],"album":{"release_date":"%d-01-01"%y,"images":[{"url":IMG%i,"width":64}]},"external_urls":{"spotify":"https://open.spotify.com/track/k"}}
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148'
log=[];ST={'new':0,'snap':'s1','items':7}
def h(rt):
    q=rt.request;u=q.url;log.append((q.method,u,q.post_data))
    c={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
    def j(o,s=200): rt.fulfill(status=s,headers=c,content_type='application/json',body=json.dumps(o))
    if q.method=='OPTIONS': return rt.fulfill(status=204,headers=c)
    if 'authorize' in u:
        p=dict(U.parse_qsl(U.urlparse(u).query)); return rt.fulfill(content_type='text/html',body='<script>location.replace('+json.dumps(p['redirect_uri']+'?code=zz&state='+p['state'])+')</script>')
    if 'api/token' in u: return j({"access_token":"t","refresh_token":"r","expires_in":3600})
    if 'scdn' in u:
        n=int(u.split('x')[-1]);return rt.fulfill(headers=c,content_type='image/svg+xml',body=f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640"><rect width="640" height="640" fill="hsl({n*47},60%,45%)"/><circle cx="320" cy="320" r="200" fill="#fff"/></svg>')
    if '/me/albums' in u:
        o=int(dict(U.parse_qsl(U.urlparse(u).query)).get('offset',0)); return j({"items":([{"album":alb(5000)}] if ST['new'] and o==0 else [])+[{"album":alb(o+i)} for i in range(50)],"next":None if o>=100 else f"https://api.spotify.com/v1/me/albums?limit=50&offset={o+50}"})
    if '/me/playlists' in u: return j({"items":[{"uri":"spotify:playlist:z","name":"Apéro","snapshot_id":ST["snap"],"owner":{"id":"me"}},{"uri":"spotify:playlist:y","name":"Autre","owner":{"id":"x"}}],"next":None})
    if '/playlists/z/items' in u: return j({"items":[{"item":{"album":alb(900+i)}} for i in range(ST['items'])]+[{"item":None}],"next":None})
    if 'recently' in u or '/me/tracks' in u: return j({"items":[{"track":{"album":alb(i)}} for i in range(5)],"next":None})
    if u.endswith('/me/player') and q.method=='PUT': return rt.fulfill(status=204,headers=c)
    if '/player/queue' in u: 
        return rt.fulfill(status=204,headers=c) if q.method=='POST' else j({"currently_playing":trk(1,1998),"queue":[trk(i,2000) for i in range(2,8)]})
    if '/player/next' in u or '/player/shuffle' in u or '/player/seek' in u or '/player/pause' in u or '/player/previous' in u: return rt.fulfill(status=204,headers=c)
    if u.endswith('/me/player'): return j({"device":ST.get("cd",{"name":"iPhone","type":"Smartphone"}),"is_playing":not ST.get("paused"),"progress_ms":60000,"item":trk(1,1998)}) if ST.get('on') else rt.fulfill(status=204,headers=c)
    if '/v1/tracks/' in u: return j(trk(1,1998))
    if '/v1/artists/' in u: return j({"id":"ar1","genres":ST.get('g',["french house","electro"])})
    if '/v1/search' in u:
        q=dict(U.parse_qsl(U.urlparse(u).query));o=int(q['offset']);return j({"tracks":{"items":[trk(100+o+i+(50 if 'electro' in q['q'] else 0),1994+i) for i in range(10)]}})
    if 'devices' in u: return j({"devices":ST.get("dev",[{"id":"tv","name":"La télé","type":"TV"},{"id":"ph","name":"iPhone","type":"Smartphone"}])})
    if 'player/play' in u: return rt.fulfill(status=204,headers=c)
    if '/tracks' in u: return j({"items":[{"uri":"spotify:track:%s-t%d"%(u.split('/')[-2],i),"name":"Titre %d"%i,"duration_ms":200000} for i in range(9)],"next":None})
    if u.endswith('/me'): return j({"id":"me","display_name":"Pierre","images":[{"url":IMG%77,"width":300}]})
    if 'mydisco.test' in u and ST.get('v') and '?t=' in u: return rt.fulfill(body='const VER="2099"',content_type='text/html')
    if 'mydisco.test' in u: return rt.fulfill(body=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','index.html'),encoding='utf8').read().replace('/* démarrage */','window.T_=c=>eval(c);',1),content_type='text/html; charset=utf-8')
    rt.abort()
old=h;G={'n':0}
def al(i,ty='album'):
    a=alb(i);a.update(album_type=ty,release_date='%d-01-01'%(1975+i%45),id='a%d'%i,name=['Ultra moderne solitude, édition du trentenaire','Discovery','Felt Mountain','Zanaka'][i%4]+' %d'%i);return a
def pl(i,o='me'): return {"id":"p%d"%i,"uri":"spotify:playlist:p%d"%i,"name":"Playlist %d"%i,"owner":{"id":o,"display_name":"Pierre" if o=='me' else 'Léonie'},"images":[{"url":IMG%(500+i),"width":None}],"items":{"total":60},"snapshot_id":"s"}
LIB=set();SCO=['user-library-read']
SDK='''window.SDK=[];window.Spotify={Player:class{constructor(o){this.o=o;this.l={};window.P1=this}addListener(n,f){this.l[n]=f}connect(){this.o.getOAuthToken(t=>SDK.push("tok "+t));setTimeout(()=>window.SDKFAIL?this.l.initialization_error({}):this.l.ready({device_id:"web1"}),300)}activateElement(){SDK.push("unlock")}resume(){SDK.push("resume")}pause(){SDK.push("pause")}nextTrack(){SDK.push("next")}previousTrack(){SDK.push("prev")}disconnect(){}}};onSpotifyWebPlaybackSDKReady()'''
FAIL={}
def h2(rt):
    if 'sdk.scdn.co' in rt.request.url: return rt.fulfill(content_type='text/javascript',body=SDK)
    for k,v in list(FAIL.items()):
        if k in rt.request.url and rt.request.method!='OPTIONS':
            if v=='mort': return None
            if v=='coupe': return rt.abort()
            if v=='une': FAIL.pop(k); return rt.abort()
    q=rt.request;u=q.url;p=U.urlparse(u);Q=dict(U.parse_qsl(p.query));c={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
    def j(o,s=200): log.append((q.method,u,q.post_data));rt.fulfill(status=s,headers=c,content_type='application/json',body=json.dumps(o))
    if p.path=='/v1/me/library' and q.method!='OPTIONS':
        (LIB.add if q.method=='PUT' else LIB.discard)(Q['uris']);log.append((q.method,u,None));return rt.fulfill(status=200,headers=c)
    if p.path=='/v1/me/library/contains': return j([Q['uris'] in LIB])
    if q.method=='POST' and p.path=='/v1/me/playlists': return j({'id':'pnew','uri':'spotify:playlist:pnew'},201)
    if q.method=='POST' and p.path.endswith('/items'): return j({'snapshot_id':'z'},201)
    if 'api/token' in u: return j({'access_token':'t','refresh_token':'r','expires_in':3600,'scope':SCO[0]})
    if p.path.startswith('/v1/me/top/'): return j({"error":{}},403) if 'top-read' not in SCO[0] else j({"items":[{"id":"ar%d"%(200+i),"name":"Artiste %d"%(200+i)} if 'artists' in p.path else trk(200+i,1998) for i in range(40)]})
    if p.path=='/v1/me/tracks' and ST.get('likes') is not None:
        o=int(Q.get('offset',0));N=ST['likes'];return j({"total":N,"items":[{"added_at":"2026-11-01T10:00:00Z","track":dict(trk(1000+i,1990),album=al(200+i%50))} for i in range(o,min(N,o+50))],"next":None})
    if p.path=='/v1/me/tracks': return j({"items":[{"added_at":"2026-11-%02dT10:00:00Z"%(1+i%28),"track":dict(trk(200+i*2,1990+i%20),album=dict(al(200+i*2),id='z'))} for i in range(45)],"next":None})
    if ST.get('file') is not None and p.path.startswith('/v1/me/player'):
        F=ST['file'];tk=lambda u:dict(trk(int(u.split(':k')[1]),1990),album=al(200+int(u.split(':k')[1])%50))
        if p.path.endswith('/queue') and q.method=='GET': return j({"currently_playing":tk(F[0]),"queue":[tk(x) for x in F[1:21]]})
        if p.path.endswith('/queue') and q.method=='POST': log.append((q.method,u,None));F.insert(1,Q['uri']);return rt.fulfill(status=204,headers=c)
        if p.path.endswith('/next'): log.append((q.method,u,None));F.pop(0);return rt.fulfill(status=204,headers=c)
        if p.path.endswith('/play') and q.method=='PUT':
            b=json.loads(q.post_data or '{}');log.append((q.method,u,q.post_data))
            if b.get('uris'): ST['file']=list(b['uris'])
            return rt.fulfill(status=204,headers=c)
        if p.path=='/v1/me/player' and q.method=='GET': return j({"device":{"id":"ph","name":"iPhone","type":"Smartphone"},"is_playing":True,"progress_ms":ST.get('pos',60000),"repeat_state":"off","shuffle_state":False,"context":None,"item":tk(F[0])})
    if p.path=='/v1/me/player/recently-played': return j({"items":[{"played_at":(DEB+datetime.timedelta(seconds=ST['rec']*10-240*i)).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),"track":dict(trk(ST['rec']+i%5,1998),album=al(ST['rec']%90+i%5))} for i in range(40)]}) if ST.get('rec') else j({"items":[{"played_at":HIER,"track":dict(trk(210+i,1998),album=al(210+i))} for i in range(9)]})
    if q.method=='GET' and 'api.spotify.com' in u:
        if p.path=='/v1/me/albums': return j({"items":[{"album":al(i,'single' if i%5==0 else 'album')} for i in range(40)],"next":None})
        if p.path=='/v1/me/playlists': return j({"items":[pl(1),pl(2),pl(3,'leo'),None],"next":None})
        m=re.match(r'/v1/playlists/p(\d+)/items',p.path)
        if m:
            n=int(m[1]);return j({"error":{}},404) if n==9 else j({"items":[{"item":trk(1,1998)}]+[{"item":trk(200+(k*(1+n%3))%90,1990+k%16)} for k in range(40)]+[{"item":None}],"next":None})
        if p.path.startswith('/v1/artists/') and p.path.endswith('/albums'): return j({"total":20,"items":[al(300+int(Q.get('offset',0))+i) for i in range(10)],"next":"x" if Q.get('offset','0')=='0' else None})
        m=re.match(r'/v1/albums/a(\d+)$',p.path)
        if m: a=al(int(m[1]));a.update(total_tracks=9,release_date_precision='day',label='Virgin <b>',copyrights=[{'text':'℗ 1988 Virgin','type':'P'}],artists=[{'id':'ar1','name':'Artiste 1'}]);return j(a)
        if p.path=='/v1/artists/ar1': return j({'id':'ar1','uri':'spotify:artist:ar1','name':'Artiste 1','images':[{'url':IMG%9,'width':640}]})
        if p.path=='/v1/albums': return j({'albums':[dict(al(int(k[1:])),tracks={'items':[dict(trk(3000+int(k[1:])+z,2026),album=None) for z in range(3)]}) for k in Q['ids'].split(',')]})
        if p.path=='/v1/search' and 'year:2026' in Q['q'] and Q['type']=='album': n=abs(hash(Q['q']))%800+1000;a=al(n);a.update(release_date='2026-12-18',artists=[{'id':'z','name':re.search('artist:"(.*?)"',Q['q'])[1]}]);return j({'albums':{'items':[a]}})
        if p.path=='/v1/search':
            G['n']+=1;o=int(Q.get('offset',0));t=Q['type']
            if ',' in t: return j({'tracks':{'items':[trk(700+i,2001) for i in range(10)]},'artists':{'items':[{'id':'ar1','uri':'spotify:artist:ar1','name':'Artiste 1','images':[{'url':IMG%9,'width':640}]}]},'albums':{'items':[al(100+i) for i in range(10)]},'playlists':{'items':[pl(30+i,'u') for i in range(8)]+[None]}})
            if t=='track': k=abs(hash(Q['q']))%50*20;return j({"tracks":{"items":([trk(1,1998)] if 'artist:' in Q['q'] else [])+[trk(1000+k+o+i,1996+i%5) for i in range(10)],"next":"x"}})
            if t=='album': return j({"albums":{"items":[al(100+o+i) for i in range(10)],"next":"x"}})
            if t=='playlist': return j({"playlists":{"items":[pl(10+i,'u') for i in range(10)]+[None],"next":None}})
            if t=='artist':
                g='genre' in Q['q'];return j({"artists":{"items":[{"id":"ar1" if (not g or 'house' in Q['q']) else 'zz',"uri":"spotify:artist:ar1","name":"Artiste 1","images":[{"url":IMG%9,"width":640}]}],"next":None}})
    return old(rt)
