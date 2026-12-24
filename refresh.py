"""Index public RSS entries. Never publish drafts or generate article content."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, quote
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

START, END = '<!-- posts:start -->', '<!-- posts:end -->'


def update(feed, root=Path('.')):
    channel = ET.fromstring(feed).find('channel')
    if channel is None:
        raise ValueError('Invalid RSS channel')
    entries = {}
    for item in channel.findall('item'):
        url = urlsplit(item.findtext('link', '').strip())
        title = ' '.join(item.findtext('title', '').split())
        if url.scheme != 'https' or url.netloc not in ('rajeevbera.com', 'www.rajeevbera.com') or not title or not url.path.strip('/'):
            continue
        date = parsedate_to_datetime(item.findtext('pubDate', ''))
        if not date.tzinfo or date > datetime.now(timezone.utc):
            continue
        link = 'https://rajeevbera.com' + quote(url.path.rstrip('/'), safe='/%-._~')
        if link not in entries or date > entries[link][0]:
            entries[link] = date, title
    if not entries:
        print('No published posts. Leaving the library unchanged.')
        return
    rows = []
    for url, (date, title) in sorted(entries.items(), key=lambda x: x[1][0], reverse=True):
        rows.append(f'- {date:%d %b %Y} · <a href="{url}">{escape(title)}</a>')
    readme = root / 'README.md'
    original = readme.read_text(encoding='utf-8')
    if original.count(START) != 1 or original.count(END) != 1 or original.index(START) >= original.index(END):
        raise ValueError('Check README markers')
    latest = rows[:10] + ['', '[All articles](articles/README.md)']
    new = original.partition(START)[0] + START + '\n' + '\n'.join(latest) + '\n' + END + original.partition(END)[2]
    index = '# All articles\n\n' + '\n'.join(rows) + '\n\n[Back to the library](../README.md)\n'
    for dest, content in [(readme, new), (root / 'articles/README.md', index)]:
        if dest.read_text(encoding='utf-8') != content:
            dest.write_text(content, encoding='utf-8')
            print('Updated', dest)


if __name__ == '__main__':
    request = Request('https://rajeevbera.com/rss.xml', headers={
        'User-Agent': 'RajeevBeraLibrary/1.0 (+https://github.com/rajeevbera/think-like-an-architect)',
        'Accept': 'application/rss+xml, application/xml',
    })
    with urlopen(request, timeout=30) as response:
        update(response.read(10000000))
