#!/usr/bin/env python3
"""Build the site with Python's standard library. No packages or server needed."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import json
import os
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
DATA = json.loads((ROOT / 'content/site.json').read_text())
CONFIG = json.loads((ROOT / 'site.config.json').read_text())
SITE_URL = os.environ.get('SITE_URL', CONFIG.get('site_url', '')).rstrip('/')

def plain(markup):
    class Text(HTMLParser):
        def __init__(self): super().__init__(); self.parts=[]
        def handle_data(self, text): self.parts.append(text)
    parser=Text(); parser.feed(markup)
    return ' '.join(''.join(parser.parts).split())

def headings(markup):
    return re.sub(r'(<\/?h)([34])(\b)', lambda m: m[1]+str(int(m[2])-1)+m[3], markup)

def relative(markup, prefix):
    markup=re.sub(r'(?P<attr>href|src|poster)="assets/',lambda m:m['attr']+'="'+prefix+'assets/',markup)
    # All internal links work on either username.github.io or a project subpath.
    markup=re.sub(r'href="(?:https://www\.vivekhsridhar\.com)?/(?!/)([^"#?]*)([^\"]*)"',
        lambda m:'href="'+prefix+(m[1].strip('/')+'/' if m[1].strip('/') else '')+m[2]+'"',markup)
    return markup

GITHUB_ICON='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 .8a11.3 11.3 0 0 0-3.6 22c.6.1.8-.2.8-.5v-2.1c-3.3.7-4-1.4-4-1.4-.5-1.3-1.3-1.6-1.3-1.6-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1 1.8 2.8 1.3 3.4 1 .1-.7.4-1.3.7-1.6-2.7-.3-5.5-1.3-5.5-6a4.6 4.6 0 0 1 1.2-3.1c-.1-.3-.5-1.6.1-3.2 0 0 1-.3 3.3 1.2a11.3 11.3 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.6 1.6.2 2.9.1 3.2a4.6 4.6 0 0 1 1.2 3.1c0 4.7-2.8 5.7-5.5 6 .4.4.8 1.1.8 2.2v3.2c0 .3.2.6.8.5A11.3 11.3 0 0 0 12 .8Z"/></svg>'
MAIL_ICON='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18v14H3z M3 5l9 8 9-8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>'

def shell(title, content, section, depth=0, description='', page_path=''):
    prefix='../'*depth or './'
    nav=''.join(f'<a href="{prefix}{slug}/"'+(' aria-current="page"' if section==slug else '')+f'>{label}</a>' for slug,label in [('team','Team'),('research','Research'),('publications','Publications'),('scicomm','SciComm')])
    description=description or 'Spatiotemporal computation in biology. Decision-making, movement ecology, navigation, collective behavior, and complex systems at the University of Washington.'
    canonical=(SITE_URL+'/'+page_path.lstrip('/')) if SITE_URL else ''
    meta=f'<link rel="canonical" href="{escape(canonical)}">\n<meta property="og:url" content="{escape(canonical)}">' if canonical else ''
    image=(SITE_URL+'/' if SITE_URL else prefix)+DATA['home_image']
    body_class='theme-dark' if section in {'team','publications'} else 'theme-bright'
    if section=='home': body_class+=' page-home'
    page_title=DATA['name'] if section=='home' else title+' — '+DATA['name']
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(page_title)}</title>
<meta name="description" content="{escape(description)}">
<meta name="color-scheme" content="{'dark' if section in {'team','publications'} else 'light'}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(page_title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:image" content="{escape(image)}">
<meta name="twitter:card" content="summary_large_image">
{meta}
<link rel="icon" type="image/webp" href="{prefix}{DATA['logo']}">
<link rel="stylesheet" href="{prefix}assets/fonts/fonts.css">
<link rel="stylesheet" href="{prefix}assets/site.css">
<script src="{prefix}assets/site.js" defer></script>
</head>
<body class="{body_class}">
<a class="skip-link" href="#page">Skip to content</a>
<header class="site-header">
  <a class="lab-logo" href="{prefix}" aria-label="Sridhar Lab — home"><img src="{prefix}{DATA['logo']}" alt="Sridhar Lab" width="72" height="72"></a>
  <button class="menu-toggle" aria-controls="site-navigation" aria-expanded="false" aria-label="Open menu" hidden><span></span><span></span></button>
  <nav class="site-navigation" id="site-navigation" aria-label="Main navigation">
    {nav}
    <div class="social-links"><a href="{DATA['github']}" aria-label="GitHub" title="GitHub">{GITHUB_ICON}</a><a href="mailto:{DATA['email']}" aria-label="Email {DATA['email']}" title="Email">{MAIL_ICON}</a></div>
  </nav>
</header>
<main id="page" tabindex="-1">{relative(content,prefix)}</main>
<footer class="site-footer"><p>{DATA['copyright']}</p></footer>
</body>
</html>
'''

def render_media(block, title='Research video', loop=False):
    title=escape(title,quote=True)
    kind=block['type']
    if kind=='video':
        poster=f' poster="{block["poster"]}"' if block.get('poster') else ''
        return f'<video controls playsinline preload="none"{poster}'+(' muted loop data-preview-video' if loop else '')+f' aria-label="{title}"><source src="{block["src"]}" type="video/mp4"><a href="{block["src"]}">Watch video</a></video>'
    if kind=='youtube':
        src='https://www.youtube-nocookie.com/embed/'+block['id']+('?start='+str(block['start']) if block.get('start') else '')
        poster=f'<img src="{block["poster"]}" alt="" loading="lazy">' if block.get('poster') else '<span class="video-placeholder">'+title+'</span>'
        return f'<div class="video-embed" data-video-url="{src}" data-video-title="{title}"><button class="video-play" type="button" aria-label="Play: {title}">{poster}<span class="play-icon" aria-hidden="true">▶</span></button></div><p class="media-fallback"><a href="https://www.youtube.com/watch?v={block["id"]}">Watch on YouTube ↗</a></p>'
    if kind=='audio':
        return f'<figure class="audio-feature"><figcaption><h2>{escape(block["title"])}</h2><p>{escape(block["author"])}</p></figcaption><audio controls preload="none" aria-label="{title}"><source src="{block["src"]}" type="audio/mp4"><a href="{block["src"]}">Listen to the recording</a></audio></figure>'
    return ''

def render_home():
    heading=DATA['home'][0]['html'].replace('<h3>','<h1>').replace('</h3>','</h1>')
    quote=DATA['home'][2]['html'].replace('<h3>','<p class="quote-text">').replace('</h3>','</p>').replace('<h4>','<p class="quote-author">').replace('</h4>','</p>')
    return f'<section class="home-hero"><img class="hero-image" src="{DATA["home_image"]}" alt="Blackbuck gathering on a lek in the Indian grasslands" width="2000" height="1333" fetchpriority="high"><div class="hero-title">{heading}</div><div class="hero-disciplines">{DATA["home"][1]["html"]}</div></section><section class="quote-section"><blockquote>{quote}</blockquote></section>'

def render_team():
    b=DATA['team'];result=['<section class="page-heading"><h1>Team</h1></section><div class="page-content team-content">']
    result+=['<section class="joining">',headings(b[1]['html']),headings(b[2]['html']),'</section>',headings(b[3]['html'])]
    i=4
    while i<len(b) and 'Past members' not in b[i].get('html',''):
        heading,img,bio=b[i:i+3]
        name=plain(heading['html'])
        result.append(f'<section class="member">{headings(heading["html"])}<div class="member-grid"><img src="{img["src"]}" alt="{escape(name)}" width="600" height="600" loading="lazy"><div class="member-bio">{bio["html"]}</div></div></section>')
        i+=3
    result.append(headings(b[i]['html']));i+=1
    result.append('<div class="alumni-grid">')
    while i+1<len(b):
        img,caption=b[i:i+2];name=plain(caption['html'])
        photo=f'<img src="{img["src"]}" alt="{escape(name)}" loading="lazy" width="420" height="420">'
        if img.get('href'):photo=f'<a href="{escape(img["href"],quote=True)}" aria-label="{escape(name)}">{photo}</a>'
        result.append(f'<figure>{photo}<figcaption>{caption["html"]}</figcaption></figure>');i+=2
    result.append('</div></div>')
    return ''.join(result)

def render_research():
    b=DATA['research'];overview,first_title=re.split(r'(?=<h4>)',b[1]['html'],maxsplit=1)
    result=['<section class="page-heading research-heading">'+b[0]['html']+'</section>','<div class="page-content research-content"><div class="research-overview">'+overview+'</div>']
    title=first_title
    i=2
    count=0
    while i<len(b):
        if b[i]['type']=='text' and '<h4>' in b[i]['html']:
            title=b[i]['html'];i+=1
        if i+1>=len(b):break
        video,copy=b[i:i+2];i+=2;count+=1
        para=re.match(r'(<p\b[^>]*>.*?</p>)(.*)',copy['html'],re.S)
        caption,body=(para[1],para[2]) if para else ('',copy['html'])
        topic_title=title.replace('<h4>','<h2>').replace('</h4>','</h2>')
        result.append(f'<section class="research-topic">{topic_title}<div class="research-grid"><figure>{render_media(video,plain(title),True)}<figcaption>{caption}</figcaption></figure><div class="research-copy">{body}</div></div></section>')
    return ''.join(result)+ '</div>'

def render_publications():
    b=DATA['publications'];result=['<section class="page-heading publications-heading">'+b[0]['html']+'</section><div class="page-content publication-list">']
    group=[]
    def render_group(group):
        if not group:return ''
        title=re.search(r'<h4>(.*?)</h4>',group[0]['html'],re.S)[1]
        body=group[0]['html'].split('</h4>',1)[1]
        journal='';media=''
        for item in group[1:]:
            if item['type']=='text':
                if 'float-right' in item.get('original_class',''):journal+=item['html']
                else:body+=item['html']
            else:media+=render_media(item,plain(title))
        return f'<article class="publication"><h2>{title}</h2><div class="publication-details"><div class="publication-authors">{body}</div><div class="publication-journal">{journal}</div></div>'+('<div class="publication-media">'+media+'</div>' if media else '')+'</article>'
    for item in b[1:]:
        if item['type']=='text' and '<h4>' in item['html']:
            result.append(render_group(group));group=[]
        group.append(item)
    result.append(render_group(group));result.append('</div>')
    return ''.join(result)

def render_scicomm():
    result=['<section class="page-heading scicomm-heading"><h1>Science<br>Communication</h1></section><div class="page-content stories">']
    for a in DATA['articles']:
        href='/scicomm/'+a['slug']+'/'
        result.append(f'<article class="story"><a class="story-image" href="{href}" aria-label="{escape(a["title"])}"><img src="{a["image"]}" alt="{escape(a["title"])}" width="1000" height="665" loading="lazy"></a><p class="story-date">{a["date"]}</p><h2><a href="{href}">{escape(a["title"])}</a></h2><div class="story-excerpt">{a["excerpt"]}</div><a class="read-more" href="{href}" aria-label="Read more: {escape(a["title"])}">Read More</a></article>')
    return ''.join(result)+'</div>'

def render_article(article):
    result=[f'<article class="article-page"><header class="article-heading"><p class="article-meta">{article["date"]} · {escape(article["author"])}</p><h1>{escape(article["title"])}</h1></header><div class="article-body">']
    gallery=[]
    def flush_gallery():
        if not gallery:return
        result.append('<div class="article-gallery">'+''.join(gallery)+'</div>');gallery.clear()
    for b in article['blocks']:
        if b['type']=='image':
            caption=f'<figcaption>{b["caption"]}</figcaption>' if b.get('caption') else ''
            gallery.append(f'<figure><img src="{b["src"]}" alt="{escape(plain(b.get("caption", "")) or article["title"])}" loading="lazy">{caption}</figure>')
        elif b['type']=='text':
            flush_gallery();result.append(headings(b['html']))
        else:
            flush_gallery();result.append(render_media(b,article['title']))
    flush_gallery()
    result.append('</div><nav class="article-navigation" aria-label="Article navigation"><a href="/scicomm/">← All science communication</a></nav></article>')
    return ''.join(result)

def write_page(path, markup):
    target=OUT/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(markup)

def main():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT/'assets',OUT/'assets',dirs_exist_ok=True)
    pages=[('', 'Home','home',render_home()),('team/','Team','team',render_team()),('research/','Research','research',render_research()),('publications/','Publications','publications',render_publications()),('scicomm/','SciComm','scicomm',render_scicomm())]
    for path,title,section,content in pages:
        write_page(path+'index.html',shell(title,content,section,path.count('/'),page_path=path))
    for article in DATA['articles']:
        path='scicomm/'+article['slug']+'/'
        write_page(path+'index.html',shell(article['title'],render_article(article),'scicomm',2,plain(article['excerpt'])[:180],path))
    missing=shell('Page not found','<section class="page-heading"><h1>Page not found</h1><p>This page may have moved. <a href="./">Return to the homepage</a>.</p></section>','home')
    if SITE_URL:missing=missing.replace('<head>','<head>\n<base href="'+escape(SITE_URL+'/')+'">',1)
    write_page('404.html',missing)
    (OUT/'.nojekyll').write_text('')
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: '+SITE_URL+'/sitemap.xml\n' if SITE_URL else ''))
    if SITE_URL:
        paths=[p[0] for p in pages]+['scicomm/'+a['slug']+'/' for a in DATA['articles']]
        (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+escape(SITE_URL+'/'+p)+'</loc></url>' for p in paths)+'</urlset>\n')
    print('Built 10 pages, a 404 page, and local assets in dist/.')

if __name__=='__main__': main()
