from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from refresh import START, END, update


class LibraryTest(TestCase):
    def test_published_articles(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'articles').mkdir()
            home = root / 'README.md'
            index = root / 'articles/README.md'
            home.write_text('Before' + START + END + 'After')
            index.write_text('')
            items = [f'<item><title>Title {n}</title><link>https://rajeevbera.com/a{n}</link><pubDate>{n:02} Jan 2020 00:00:00 GMT</pubDate></item>' for n in range(1, 13)]
            feed = '<rss><channel>' + ''.join(items + items) + items[0].replace('2020','2099').replace('a1','future') + '</channel></rss>'
            update(feed, root)
            snapshot = home.read_text(encoding='utf-8')
            self.assertEqual(snapshot.count('<a href'), 10)
            self.assertEqual(index.read_text(encoding='utf-8').count('<a href'), 12)
            self.assertLess(snapshot.index('Title 12'), snapshot.index('Title 3'))
            self.assertNotIn('future', snapshot)
            self.assertTrue(snapshot.startswith('Before') and snapshot.endswith('After'))
            for data in [feed, '<rss><channel/></rss>']:
                update(data, root)
                self.assertEqual(home.read_text(encoding='utf-8'), snapshot)

    def test_archive_survives_short_feeds_and_edits(self):
        import json
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'articles').mkdir()
            home = root / 'README.md'
            home.write_text(START + END)
            def publish(slug, topic, guid):
                update(f"""<rss xmlns:media="http://search.yahoo.com/mrss/"><channel><item><title>{slug}</title>
                    <media:thumbnail url="https://rajeevbera.com/image.webp"/>
                    <guid>{guid}</guid><link>https://rajeevbera.com/{slug}</link>
                    <category>{topic}</category><category domain="tags">Design</category>
                    <pubDate>01 Jan 2020 00:00:00 GMT</pubDate></item></channel></rss>""", root)
            publish('one', 'AI', '1')
            publish('two', 'AI', '2')
            self.assertIn('AI (2)', home.read_text(encoding='utf-8'))
            publish('renamed', 'Architecture', '1')
            data = json.loads((root / 'articles/archive.json').read_text())
            self.assertEqual(len(data), 2)
            self.assertNotIn('https://rajeevbera.com/one', data)
            self.assertEqual(data['https://rajeevbera.com/renamed']['tags'], ['Design'])
            self.assertIn('AI (1)', home.read_text(encoding='utf-8'))
            self.assertIn('Architecture (1)', home.read_text(encoding='utf-8'))
            self.assertEqual(data['https://rajeevbera.com/renamed']['cover'], 'https://rajeevbera.com/image.webp')
