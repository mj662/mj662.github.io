"""Validate localized page links, metadata, assets and language coverage."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse,unquote
import json,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
ORIGIN='https://www.beautifulclockradio.com'
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.lang=None;self.h1=0;self.canonical=[];self.alternates={};self.links=[];self.raw=None;self.json=False;self.text='';self.json_count=0;self.imgs=[];self.metadata={};self.title='';self.in_title=False;self.schema=None;self.headings=[];self.in_h2=False
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='html':self.lang=a['lang']
  if t=='h1':self.h1+=1
  if t=='title':self.in_title=True
  if t=='h2':self.in_h2=True;self.headings.append('')
  if t=='meta':self.metadata[a.get('name') or a.get('property')]=a.get('content','')
  if t=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
  if t=='link' and a.get('rel')=='alternate':self.alternates[a['hreflang']]=a['href']
  if t in ['img','script','a','link']:
   u=a.get('src') or a.get('href')
   if u:self.links.append(u)
  if t=='img':self.imgs.append(a)
  if 'srcset' in a:self.links.extend(x.strip().split()[0] for x in a['srcset'].split(','))
  if t=='script':self.raw=t;self.json=a.get('type')=='application/ld+json'
 def handle_endtag(self,t):
  if t=='title':self.in_title=False
  if t=='h2':self.in_h2=False
  if t==self.raw:self.raw=None;self.json=False
 def handle_data(self,d):
  if self.in_title:self.title+=d
  if self.in_h2:self.headings[-1]+=d
  if self.json:self.schema=json.loads(d);self.json_count+=1
  elif not self.raw:self.text+=d
for lang,relative in [('en','index.html'),('fr','fr/index.html'),('de','de/index.html'),('es','es/index.html'),('it','it/index.html'),('pl','pl/index.html'),('ja','ja/index.html')]:
 p=ROOT/relative;s=p.read_text();c=Page();c.feed(s)
 url=ORIGIN+('/' if lang=='en' else '/'+lang+'/')
 assert c.lang==lang and c.h1==1 and c.canonical==[url] and c.json_count==1
 assert c.metadata.get('apple-itunes-app')=='app-id=442148386',(lang,'Safari app banner')
 icons=[i for i in c.imgs if i.get('width')=='64' and i.get('src','').endswith(('best-app-icon.jpg','beautiful-app-icon.jpg','analog-app-icon.png'))]
 assert len(icons)==3 and all(i.get('alt','').strip() for i in icons),(lang,'app icon alternatives')
 assert 'id="demo-video"' in s and 'id="support"' in s and 'href="#demo-video"' in s and 'href="#support"' in s,(lang,'FAQ help links')
 assert any('CarPlay' in h for h in c.headings),(lang,'CarPlay heading')
 assert any('iPhone' in h and 'iPad' in h for h in c.headings),(lang,'device app heading')
 bedside={'en':'bedside','fr':'chevet','de':'Nachttisch','es':'mesita de noche','it':'comodino','pl':'stolik nocny','ja':'ベッドサイド'}[lang]
 assert any(bedside.casefold() in h.casefold() for h in c.headings) and (bedside.casefold() in c.metadata['description'].casefold() or lang=='de' and 'am Bett' in c.metadata['description']),(lang,'bedside heading and description')
 assert 'CarPlay' in c.metadata['description'] and not c.title.startswith('Best Clock Radio'),(lang,'search metadata')
 for name in ['Best Clock Radio','Beautiful Clock Radio','Analog Clock Radio']:
  assert name in c.title,(lang,'title',name)
  for key in ['description','og:title','og:description','twitter:title','twitter:description']:
   assert name in c.metadata[key],(lang,key,name)
 apps={node['name']:node for node in c.schema['@graph'] if node.get('@type')=='MobileApplication'}
 assert set(apps)=={'Best Clock Radio','Beautiful Clock Radio','Analog Clock Radio'}
 analog=apps['Analog Clock Radio']
 assert analog['@id']==ORIGIN+'/#analog-clock-radio' and analog['url']=='https://apps.apple.com/app/id6835701911'
 assert analog['operatingSystem']=='iOS, iPadOS' and analog['offers']['price']=='0' and analog['description']
 assert (ROOT/unquote(urlparse(analog['image']).path).lstrip('/')).exists()
 assert c.alternates=={'en':ORIGIN+'/','fr':ORIGIN+'/fr/','de':ORIGIN+'/de/','es':ORIGIN+'/es/','it':ORIGIN+'/it/','pl':ORIGIN+'/pl/','ja':ORIGIN+'/ja/','x-default':ORIGIN+'/'}
 for u in c.links:
  parts=urlparse(u)
  if parts.scheme or not parts.path:continue
  resolved=(ROOT/parts.path.lstrip('/')) if parts.path.startswith('/') else (p.parent/unquote(parts.path))
  assert resolved.exists(),(p,u)
 if lang!='en':
  assert 'Pause slideshow' not in c.text and 'Skip to content' not in c.text
  if lang in ['fr','de','es']:
   assert f'../assets/{lang}/best-devices.png' in s
   assert all(f'../assets/{lang}/iphone-{n}.png' in s for n in [2,3,4])
  assert f'../assets/{lang}/app-store.svg' in s
  assert 'data-pause-label' in s and 'data-play-label' in s
 assert s.count('class="language-picker"')==1
 assert s.count('hreflang=')==15
 beautiful=[i for i in c.imgs if 'beautiful-devices.png' in i.get('src','')]
 assert len(beautiful)==2 and all(f'assets/{lang}/beautiful-devices.png' in i['src'] for i in beautiful)
 assert all(i.get('width')=='1400' and i.get('height')=='1008' and f'assets/{lang}/beautiful-devices-small.png 700w' in i.get('srcset','') for i in beautiful)
 print(relative+': language, canonical, alternates, schema, assets and links OK')
ET.parse(ROOT/'sitemap.xml')
