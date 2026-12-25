"""Index public RSS entries. Never publish drafts or generate article content."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, quote
from urllib.request import Request, urlopen
import json
import re
import xml.etree.ElementTree as ET

START, END = '<!-- posts:start -->', '<!-- posts:end -->'


def update(feed, root=Path('.')):
    channel = ET.fromstring(feed).find('channel')
    if channel is None:
        raise ValueError('Invalid RSS channel')
    archive = root / 'articles/archive.json'
    entries = json.loads(archive.read_text(encoding='utf-8')) if archive.exists() else {}
    incoming = {}
    for item in channel.findall('item'):
        url = urlsplit(item.findtext('link', '').strip())
        title = ' '.join(item.findtext('title', '').split())
        if url.scheme != 'https' or url.netloc not in ('rajeevbera.com', 'www.rajeevbera.com') or not title or not url.path.strip('/'):
            continue
        date = parsedate_to_datetime(item.findtext('pubDate', ''))
        if not date.tzinfo or date > datetime.now(timezone.utc):
            continue
        link = 'https://rajeevbera.com' + quote(url.path.rstrip('/'), safe='/%-._~')
        if link in incoming and date <= incoming[link][0]:
            continue
        category = next(((c.text or '').strip() for c in item.findall('category') if not c.get('domain')), '')
        tags = [tag.text.strip() for tag in item.findall("category[@domain='tags']") if tag.text and tag.text.strip()]
        old = entries.get(link, {})
        record = dict(
            title=title, date=date.isoformat(),
            category=category or old.get('category', 'General'),
            tags=tags if category else old.get('tags', []),
        )
        guid = item.findtext('guid')
        if guid:
            record['guid'] = guid
        image = item.find('{http://search.yahoo.com/mrss/}thumbnail')
        if image is not None:
            record['cover'] = image.get('url', '')
        incoming[link] = date, record
    if not incoming:
        print('No published posts. Leaving the library unchanged.')
        return

    # Keep older articles even when the feed becomes a rolling window.
    by_guid = {v['guid']: k for k, v in entries.items() if v.get('guid')}
    for link, (_, record) in incoming.items():
        previous = by_guid.get(record.get('guid'))
        if previous and previous not in incoming:
            entries.pop(previous, None)
        entries[link] = record

    rows, topics = [], {}
    def published(url):
        return datetime.fromisoformat(entries[url]['date'])

    for url in sorted(sorted(entries), key=published, reverse=True):
        post = entries[url]
        row = f'- {published(url):%d %b %Y} · <a href="{escape(url)}">{escape(post["title"])}</a>'
        rows.append(row)
        topics.setdefault(post['category'], []).append(row)
    readme = root / 'README.md'
    original = readme.read_text(encoding='utf-8')
    if original.count(START) != 1 or original.count(END) != 1 or original.index(START) >= original.index(END):
        raise ValueError('Check README markers')
    latest = rows[:10] + ['', '## Browse by topic', '']
    sections = [f'# All articles ({len(rows)})', '', '[Back to the library](../README.md)']
    anchors = set()
    for topic in sorted(topics, key=str.casefold):
        anchor = 'topic-' + re.sub(r'[^a-z0-9]+', '-', topic.lower()).strip('-')
        if anchor in anchors or anchor == 'topic-':
            anchor += '-' + topic.encode().hex()
        anchors.add(anchor)
        label = f'{escape(topic)} ({len(topics[topic])})'
        latest.append(f'- [{label}](articles/README.md#{anchor})')
        sections.extend(['', f'<a name="{anchor}"></a>', '', '## ' + label, '', *topics[topic]])
    noun = 'article' if len(rows) == 1 else 'articles'
    latest += ['', f'[Full index ({len(rows)} {noun})](articles/README.md)']
    new = original.partition(START)[0] + START + '\n' + '\n'.join(latest) + '\n' + END + original.partition(END)[2]
    index = '\n'.join(sections) + '\n'
    data = json.dumps(entries, sort_keys=True, ensure_ascii=False, indent=2) + '\n'
    for dest, content in [(readme, new), (root / 'articles/README.md', index), (archive, data)]:
        if not dest.exists() or dest.read_text(encoding='utf-8') != content:
            dest.write_text(content, encoding='utf-8')
            print('Updated', dest)


if __name__ == '__main__':
    request = Request('https://rajeevbera.com/rss.xml', headers={
        'User-Agent': 'RajeevBeraLibrary/1.0 (+https://github.com/rajeevbera/think-like-an-architect)',
        'Accept': 'application/rss+xml, application/xml',
    })
    with urlopen(request, timeout=30) as response:
        update(response.read(10000000))
