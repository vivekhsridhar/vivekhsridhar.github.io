#!/usr/bin/env python3
"""Check generated page coverage, local links, media, and GitHub file limits."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
errors=[]
class Check(HTMLParser):
    def __init__(self,path):
        super().__init__();self.path=path;self.links=[];self.h1=0
    def handle_starttag(self,tag,attrs):
        attr=dict(attrs)
        if tag=='h1':self.h1+=1
        missing_alt = tag=='img' and 'alt' not in attr
        missing_label = tag in {'iframe','video','audio'} and not (attr.get('aria-label') or attr.get('title'))
        if missing_alt or missing_label:
            errors.append(f'{self.path.relative_to(OUT)}: {tag} lacks an accessible label')
        for key in ['href','src','poster']:
            if key in attr:self.links.append(attr[key])

pages=sorted(OUT.rglob('*.html'))
if len(pages)!=11:errors.append(f'Expected 11 HTML files, found {len(pages)}')
for page in pages:
    text=page.read_text();parser=Check(page);parser.feed(text)
    if parser.h1!=1:errors.append(f'{page.relative_to(OUT)}: expected one h1, found {parser.h1}')
    for link in parser.links:
        u=urlsplit(link)
        if u.scheme or u.netloc or not u.path:continue
        if u.path.startswith('/'):errors.append(f'{page.relative_to(OUT)}: root-relative URL breaks project hosting: {link}');continue
        path=(page.parent/unquote(u.path)).resolve()
        if path.is_dir():path=path/'index.html'
        if not path.exists():errors.append(f'{page.relative_to(OUT)}: missing local target {link}')
    if 'sqs-block' in text or 'squarespace-cdn.com' in text:errors.append(f'{page}: contains a Squarespace runtime dependency')

publications=(OUT/'publications/index.html').read_text()
if publications.count('class="publication"')!=15:errors.append('Expected all 15 publications')
for path in (ROOT/'assets').rglob('*'):
    if path.is_file() and path.stat().st_size>=100*1024*1024:errors.append(f'File exceeds GitHub limit: {path.name}')
if errors:
    print('\n'.join(errors));sys.exit(1)
print(f'Passed: {len(pages)} HTML pages; all local links and media resolve; 15 publications; one h1 per page; accessible media labels; GitHub file limits.')
