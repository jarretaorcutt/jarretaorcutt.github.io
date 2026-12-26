"""Check portfolio navigation and the official TMCC course pages."""
from pathlib import Path
import re, html, json, os
from urllib.error import HTTPError
from urllib.request import urlopen, Request
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

root='https://jarretaorcutt.github.io/'
pages={node.text for node in ET.parse('sitemap.xml').iter() if node.tag.endswith('loc')}
assert root+'ai-classes/' in pages
sections={}
for url in sorted(pages):
    path=Path(url.removeprefix(root))/'index.html'
    source=path.read_text(encoding='utf8')
    assert f'rel="canonical" href="{url}"' in source, path
    assert 'href="/ai-classes/"' in source, path
    for data in re.findall(r'<script type="application/ld\+json">(.*?)</script>',source):
        json.loads(data)
    for link in re.findall(r'(?:href|src)="([^"]+)"',source):
        if link.startswith(('http','mailto:','tel:')): continue
        dest=urlsplit(urljoin(url,link))
        file=Path(dest.path.lstrip('/'))
        if file.is_dir(): file=file/'index.html'
        assert file.is_file(), (path,link)
        if dest.fragment:
            assert f'id="{dest.fragment}"' in file.read_text(encoding='utf8'),(path,link)
    for code,target in re.findall('data-section="([0-9]+)" href="([^"]+)"',source):
        sections[code]=html.unescape(target)

for code,url in sections.items():
    assert url.startswith('https://truckee.augusoft.net/connect/ClassInfo/ClassInformation?int_class_id='+code+'&')
    try:
        with urlopen(Request(url,headers={'User-Agent':'Course link checker (jarretaorcutt.github.io)'}),timeout=30) as response:
            page=html.unescape(response.read().decode('utf8','replace'))
    except HTTPError as exc:
        if exc.code != 403 or not os.getenv('GITHUB_ACTIONS'):
            raise
        message=f'TMCC denied the GitHub runner access to {code}. Registration and tuition unverified. Run python .github/check.py locally.'
        print('::warning::'+message)
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as summary:
            print(message, file=summary)
        continue
    text=' '.join(re.sub('<[^>]+>',' ',page).split())
    for expected in ['Jarret Orcutt','Workflows, GPTs, and Intelligent Agents','$99.00']:
        assert expected in text, (code,expected)
    print('Verified section',code)
print('Checked',len(pages),'pages')
