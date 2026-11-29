"""The bilingual theme tree prioritizes real work and preserves the full index."""
import json
import unittest
from urllib.parse import urlsplit

from rendered_site import ROOT, page, text


class PortfolioThemesTests(unittest.TestCase):
    def test_search_precedes_reading_lists_and_both_link_to_full_records(self):
        themes = json.loads((ROOT / 'data/portfolio-themes.json').read_text())
        for lang in ('ko', 'en'):
            doc = page(lang, 'portfolio')
            trees = doc.findall('.//ol[@class="theme-branches"]')
            self.assertEqual(len(trees), 1)
            cards = trees[0].findall('li')
            self.assertEqual(len(cards), len(themes))
            self.assertGreater(list(doc.iter()).index(trees[0]),
                            list(doc.iter()).index(doc.find('.//ul[@class="work-entries"]')))
            index_urls = {node.get('href') for node in doc.find('.//ul[@class="work-entries"]').iter('a')}
            for card, theme in zip(cards, themes):
                self.assertEqual(text(card.find('h3')), theme['title'][lang])
                lead = card.find('.//a[@class="theme-lead"]')
                related = card.findall('.//ul[@class="theme-children"]/li/a')
                self.assertEqual(len(related), len(theme['related']))
                for link, key in zip([lead, *related], [theme['representative'], *theme['related']]):
                    url = link.get('href')
                    self.assertIn(url, index_urls)
                    path = urlsplit(url)
                    self.assertTrue(path.fragment.endswith('-' + key))
                    target = page(lang, path.path.removeprefix('/en/').strip('/'))
                    self.assertIsNotNone(target.find(f'.//*[@id="{path.fragment}"]'), url)

    def test_all_public_work_is_reachable_with_and_without_scripting(self):
        records = json.loads((ROOT/'data/portfolio.json').read_text(encoding='utf-8'))
        expected = {
            'paper-' + p['id'] for p in records['papers']
        } | {
            'project-' + p['id'] for p in records['otherExperience'] if p.get('portfolioProject')
        } | {
            'course-' + c['id'] for c in records['teaching'] if c.get('careerCategory') != 'employment'
        }
        for lang in ('ko', 'en'):
            home = page(lang)
            covers = home.find('.//section[@class="volumes"]').findall('a')
            prefix = '/en' if lang == 'en' else ''
            self.assertEqual([a.get('href') for a in covers],
                             [prefix+'/portfolio/research/#paper-2026',
                              prefix+'/portfolio/teaching/#course-goyang-educore-2026-08'])
            self.assertFalse(any('/portfolio/projects/' in a.get('href', '') for a in home.iter('a')))
            rows = page(lang,'portfolio').find('.//ul[@class="work-entries"]').findall('li')
            self.assertEqual({r.get('id') for r in rows}, expected)
            self.assertEqual(len(rows), len(expected))
            for row in rows:
                self.assertNotIn('hidden', row.attrib)
                link = row.find('a').get('href')
                self.assertEqual(link, row.get('data-destination'))
                url = urlsplit(link)
                target = page(lang, url.path.removeprefix('/en/').strip('/'))
                self.assertIsNotNone(target.find(f'.//*[@id="{url.fragment}"]'))
