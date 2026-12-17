import os,json,subprocess,urllib.request as u,urllib.parse as p,urllib.error as e
d={}
def call(url,body=None,headers={}):
 try:
  with u.urlopen(u.Request(url,body,headers),timeout=40) as r:
   return r.headers['Location'] if r.headers.get('Location') else json.load(r)
 except e.HTTPError as x:
  d['err']=[x.code,x.read().decode()[:500]]
  raise
def get(k,**kw):
 return call('https://www.googleapis.com/youtube/v3/'+k+'?'+p.urlencode(kw),headers=h)['items']
try:
 token=call('https://oauth2.googleapis.com/token',p.urlencode(dict(client_id=os.environ['ID'],client_secret=os.environ['SECRET'],refresh_token=os.environ['REFRESH'],grant_type='refresh_token')).encode())['access_token']
 h={'Authorization':'Bearer '+token}
 ch=get('channels',mine='true',part='contentDetails')[0]
 assert ch['id']=='UC5S0vggGM1k1Ddb0_MnjSPg'
 d['channel']=ch['id']
 ids=[x['contentDetails']['videoId'] for x in get('playlistItems',playlistId=ch['contentDetails']['relatedPlaylists']['uploads'],part='contentDetails',maxResults=50)]
 d['items']=[[v['id'],v['snippet']['title'],v['status'].get('publishAt'),v['status']['uploadStatus'],v['status']['privacyStatus'],v['contentDetails'].get('duration')] for v in get('videos',part='snippet,status,contentDetails',id=','.join(ids),maxResults=50)]
 plan=json.load(open('plan.json'))
 d['cleared']=[]
 for r in d['items']:
  if r[0] not in ['-zEoU2z_3tg','iNLJ7mN5NHE','9k-Nyoxxk6I','oL-LUZ43Gss','ogGw-m23Rzk','GIVKmELFMMk']:continue
  assert r[4]=='private' and r[5]=='P0D' and r[3] in ('uploaded','failed','rejected')
  if r[2]:
   assert any(m['title']==r[1] and m['when']==r[2] for m in plan)
   b=dict(id=r[0],status=dict(privacyStatus='private',selfDeclaredMadeForKids=False,containsSyntheticMedia=True))
   req=u.Request('https://www.googleapis.com/youtube/v3/videos?part=status',json.dumps(b).encode(),{**h,'Content-Type':'application/json'},method='PUT')
   try:
    with u.urlopen(req,timeout=35) as response:status=json.load(response)['status']
   except e.HTTPError as x:
    d['err']=[x.code,x.read().decode()[:320]]
    raise
   assert status.get('publishAt') is None and status['privacyStatus']=='private'
   d['cleared'].append(r[0])
 assert not any(r[2] and r[2][:10]>='2026-12-30' and r[0] not in d['cleared'] for r in d['items'])

 d['sessions']=[]
 for m in plan:
  b=dict(snippet=dict(title=m['title'],description=m['desc'],categoryId='27',defaultLanguage='tr',defaultAudioLanguage='tr'),status=dict(privacyStatus='private',publishAt=m['when'],selfDeclaredMadeForKids=False,containsSyntheticMedia=True))
  loc=call('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',json.dumps(b).encode(),{**h,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(m['n'])})
  assert loc.startswith('https://') and p.urlsplit(loc).hostname in ['www.googleapis.com','youtube.googleapis.com','upload.youtube.com']
  d['sessions'].append(loc)

except Exception as ex:
 d['failure']=type(ex).__name__
finally:
 subprocess.run(['openssl','cms','-encrypt','-binary','-aes256','-outform','DER','-out','result.cms','public.crt'],input=json.dumps(d).encode(),check=True)



