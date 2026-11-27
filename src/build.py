# Builds the app pages from parts so the header and footer stay identical.
import os, re
SRC=os.path.dirname(__file__); OUT=os.path.join(SRC,'..','public')
NAV=[('/','Home'),('/use-cases','Use cases'),('/scope','Scope'),('/roi','ROI'),('/insights','Insights'),('/playground','Playground'),('/docs','API Docs'),('/dashboard','Dashboard'),('/status','Status')]
def head(title,desc,path):
    nav=''.join(f'<a href="{h}"'+(' aria-current="page"' if h==path or (h!='/' and path.startswith(h+'/')) else '')+f'>{n}</a>' for h,n in NAV)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#07080A">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kalvion">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://kalvion.tech/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@kalvionHQ">
<meta name="twitter:image" content="https://kalvion.tech/og.jpg">
<link rel="icon" type="image/png" href="/mark.png">
<link rel="alternate" type="application/rss+xml" title="Kalvion changelog" href="https://kalvion.tech/changelog.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/kv.css">
'''
def bar(path):
    nav=''.join(f'<a href="{h}"'+(' aria-current="page"' if h==path or (h!='/' and path.startswith(h+'/')) else '')+f'>{n}</a>' for h,n in NAV)
    return f'''<header class="top"><div class="wrap"><a class="logo" href="/" aria-label="Kalvion home"><img src="/mark.png" alt=""><b>KALVION</b></a><nav class="nav" aria-label="Main">{nav}</nav></div></header>'''
FOOT='''<footer class="foot"><div class="wrap"><a class="logo" href="/"><img src="/mark.png" alt="" style="width:26px;height:26px"><b style="font-size:12px">KALVION</b></a><nav><a href="/use-cases">Use cases</a><a href="/scope">Project Scoper</a><a href="/roi">ROI Calculator</a><a href="/insights">Insights</a><a href="/playground">Playground</a><a href="/docs">API Docs</a><a href="/dashboard">Dashboard</a><a href="/status">Status</a><a href="/changelog">Changelog</a><a href="/terms">Terms</a><a href="/privacy">Privacy</a><a href="https://x.com/kalvionHQ" rel="noopener">X · @kalvionHQ</a></nav><span class="label">© 2026 Kalvion</span></div></footer>'''
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.part.html'): continue
    raw=open(os.path.join(SRC,f)).read()
    meta=dict(re.findall(r'^@(\w+):\s*(.*)$',raw.split('---',1)[0],re.M))
    body=raw.split('---',1)[1]
    css=''
    m=re.search(r'<style>.*?</style>',body,re.S)
    if m: css=m.group(0); body=body.replace(css,'')
    html=head(meta['title'],meta['desc'],meta['path'])+css+'\n</head>\n<body>\n'+bar(meta['path'])+body+FOOT+'\n</body>\n</html>\n'
    out=meta.get('file') or f.replace('.part.html','.html')
    os.makedirs(os.path.dirname(os.path.join(OUT,out)),exist_ok=True)
    open(os.path.join(OUT,out),'w').write(html)
    print('built',out)


# ---- RSS feed from changelog ----
import re as _re, html as _html
from datetime import datetime as _dt
_c=open(os.path.join(os.path.dirname(__file__),'changelog.part.html')).read()
_items=[]
for _id,_d,_t,_ul in _re.findall(r'<div class="ent" id="([^"]+)"><span class="label">([^<]+)</span><h2>(.*?)</h2><ul>(.*?)</ul>',_c,_re.S):
    _li=[_html.unescape(_re.sub('<[^>]+>','',x)) for x in _re.findall(r'<li>(.*?)</li>',_ul,_re.S)]
    _pd=_dt.strptime(_d,'%d %b %Y').strftime('%a, %d %b %Y 09:00:00 +0000')
    _desc=_html.escape('\n'.join('- '+x for x in _li))
    _items.append(f'<item><title>{_html.escape(_html.unescape(_t))}</title><link>https://kalvion.tech/changelog#{_id}</link><guid isPermaLink="true">https://kalvion.tech/changelog#{_id}</guid><pubDate>{_pd}</pubDate><description>{_desc}</description></item>')
_last=_items and _re.search(r'<pubDate>(.*?)</pubDate>',_items[0]).group(1)
open(os.path.join(OUT,'changelog.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Kalvion changelog</title><link>https://kalvion.tech/changelog</link><description>Every Kalvion release, one dated entry per change.</description><language>en</language><lastBuildDate>'+(_last or '')+'</lastBuildDate><atom:link href="https://kalvion.tech/changelog.xml" rel="self" type="application/rss+xml"/>'+''.join(_items)+'</channel></rss>\n')
print('rss items',len(_items))
