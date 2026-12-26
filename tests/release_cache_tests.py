import json
import os
import re
import unittest
from types import SimpleNamespace

import test_lib as test  # must be before import sickgear

from sickgear import db
from sickgear.databases import snatch_db
from sickgear.tvcache import ReleaseLinks, ReleaseProviders, ReleaseSources, ReleaseTrackers, TVCache, \
    export_provider_cache, fill_ranking, import_provider_cache, link_for_display, release_id, split_link

# the link forms of providers, two releases each; the key or token is the same in both links of a provider
LINKS = {
    'nzbgeek': ['https://api.nzbgeek.info/api?t=get&id=1b073c368341e3e2a4e88da69ab063f1&apikey=K1',
                'https://api.nzbgeek.info/api?t=get&id=2c184d479452f4f3b5f99eb7a174f702&apikey=K1'],
    'domaincom': ['https://v2.domain.com/api?t=get&apikey=K2&id=da6b493b-be19-4d1d-b80f-63ecc61149c1',
                  'https://v2.domain.com/api?t=get&apikey=K2&id=ea7c5a4c-cf2a-5e2e-c91a-74fdd72250d2'],
    'althub': ['https://api.althub.co.za/getnzb/af248f80087bce59539f56a128092999.nzb&i=399&r=K3',
               'https://api.althub.co.za/getnzb/c8cddac414f267a587462d77f869d227.nzb&i=399&r=K3'],
    'btn': ['https://broadcasthe.net/torrents.php?action=download&id=2300105&authkey=A1&torrent_pass=P1',
            'https://broadcasthe.net/torrents.php?action=download&id=2299919&authkey=A1&torrent_pass=P1'],
    'site': ['https://site.example/torrents/download/252427', 'https://site.example/torrents/download/248497'],
    'magnet': ['magnet:?xt=urn:btih:0123456789abcdef0123456789abcdef01234567&dn=Show.S01E01'
               '&tr=udp://tracker.one:80&tr=udp://tracker.two:6969',
               'magnet:?xt=urn:btih:89abcdef0123456789abcdef0123456789abcdef&dn=Show.S01E02'
               '&tr=udp://tracker.one:80&tr=udp://tracker.two:6969'],
}


class ReleaseLinksTest(test.SickbeardTestDBCase):
    """ a link is split into the part of its release and a shared pattern, and is rebuilt exactly """

    def setUp(self):
        super(ReleaseLinksTest, self).setUp()
        ReleaseLinks.reset()

    def store(self, sg_db, provider, url):
        link_id, link = ReleaseLinks.split(sg_db, provider, url)
        row = dict(provider=ReleaseProviders.get_id(sg_db, provider), name=url[-20:], season=1, episodes='|1|',
                   indexerid=1, time=1)
        sg_db.action('INSERT INTO release_cache (id, link_id, link, %s) VALUES (?,?,?,%s)' % (
            ', '.join(row), ','.join(['?'] * len(row))), [release_id(url), link_id, link] + list(row.values()))
        return link_id, link

    def test_each_form_rebuilds_and_the_second_link_is_short(self):
        with db.DBConnection('snatch.db') as sg_db:
            for cur_provider, cur_links in LINKS.items():
                first = self.store(sg_db, cur_provider, cur_links[0])
                second = self.store(sg_db, cur_provider, cur_links[1])
                self.assertEqual((0, cur_links[0]), first, cur_provider)  # one link has no pattern yet, kept whole
                self.assertTrue(second[0] and len(second[1]) < len(cur_links[1]) // 2 + 20, (cur_provider, second))
                self.assertNotIn('K1', second[1] + second[1])
            rebuilt = {r['url'] for r in sg_db.select('SELECT url FROM release_cache_url')}
        self.assertEqual({u for cur_links in LINKS.values() for u in cur_links}, rebuilt)

    def test_key_stays_out_of_rows(self):
        with db.DBConnection('snatch.db') as sg_db:
            for cur_url in LINKS['nzbgeek']:
                self.store(sg_db, 'nzbgeek', cur_url)
            third = 'https://api.nzbgeek.info/api?t=get&id=3d295e58a563a5a4c6a00fb8b285a813&apikey=K1'
            link_id, link = self.store(sg_db, 'nzbgeek', third)
        self.assertEqual('3d295e58a563a5a4c6a00fb8b285a813', link)

    def test_unrelated_links_stay_whole_and_pattern_cap(self):
        with db.DBConnection('snatch.db') as sg_db:
            self.assertEqual((0, 'http://a/1'), self.store(sg_db, 'x', 'http://a/1'))
            self.assertEqual((0, 'ftp://b'), self.store(sg_db, 'x', 'ftp://b'))  # nothing worth sharing
            for n in range(20):
                ReleaseLinks.split(sg_db, 'y', f'https://host{n}.example/path/to/file/{n}?key=SECRET{n}')
            self.assertGreaterEqual(ReleaseLinks.cap, len(ReleaseLinks.load(sg_db, 'y')))


class ReleaseSourcesTest(test.SickbeardTestDBCase):
    """ the indexer behind an aggregating provider is kept once, a row holds its source_id """

    def setUp(self):
        super(ReleaseSourcesTest, self).setUp()
        ReleaseSources.reset()
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.mass_action([['DELETE FROM release_cache'], ['DELETE FROM release_source']])

    def test_once_per_name_and_view(self):
        with db.DBConnection('snatch.db') as sg_db:
            self.assertIsNone(ReleaseSources.get_id(sg_db, 'hydra', ''))
            first = ReleaseSources.get_id(sg_db, 'hydra', 'abNZB')
            ReleaseSources.reset()
            self.assertEqual(first, ReleaseSources.get_id(sg_db, 'hydra', 'abNZB'))
            self.assertNotEqual(first, ReleaseSources.get_id(sg_db, 'hydra', 'altHUB'))
            self.assertEqual(2, sg_db.select('SELECT COUNT(*) AS n FROM release_source')[0]['n'])
            for cur_id, cur_source in ((1, first), (2, None)):
                sg_db.action('INSERT INTO release_cache (id, provider, name, link_id, link, source_id)'
                             ' VALUES (?,?,?,0,?,?)', [cur_id, ReleaseProviders.get_id(sg_db, 'hydra'),
                                                      'Show.S01E0%d' % cur_id, 'u%d' % cur_id, cur_source])
            self.assertEqual(['abNZB', ''], [r['source'] for r in sg_db.select(
                'SELECT source FROM release_cache_url ORDER BY id')])

    def test_kept_row_gets_its_indexer(self):
        # a release still in the feed fills in the indexer of a row stored before the indexer was kept
        cache = TVCache(SimpleNamespace(get_id=lambda: 'hydra'))
        url = 'https://hydra.fake/getnzb/1'
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.action('INSERT INTO release_cache (id, provider, name, link_id, link) VALUES (?,?,?,0,?)',
                         [release_id(url), ReleaseProviders.get_id(sg_db, 'hydra'), 'Show.S01E01', url])
            cache.names_kept = {'Show.S01E01': {release_id(url)}}
            sg_db.mass_action([cache.add_cache_entry('Show.S01E01', url, source='abNZB')])
            self.assertEqual('abNZB', sg_db.select('SELECT source FROM release_cache_url')[0]['source'])
            # a row that has its indexer keeps it
            sg_db.mass_action([cache.add_cache_entry('Show.S01E01', url, source='altHUB')])
            self.assertEqual('abNZB', sg_db.select('SELECT source FROM release_cache_url')[0]['source'])



def magnet(n, trackers, name='Show.S01E%02d.720p.WEB-GRP%%5Bsite%%5D'):
    return 'magnet:?xt=urn:btih:%040x&dn=%s' % (n, name % n) + ''.join('&tr=udp://tracker.%s:80/announce' % t
                                                                       for t in trackers)


class ReleaseTrackersTest(test.SickbeardTestDBCase):
    """ the trackers of a magnet link are kept once for a provider, a row keeps their codes in their order """

    def setUp(self):
        super(ReleaseTrackersTest, self).setUp()
        ReleaseLinks.reset()
        ReleaseTrackers.reset()
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.mass_action([['DELETE FROM release_cache'], ['DELETE FROM release_link'],
                               ['DELETE FROM release_tracker']])

    @staticmethod
    def store(sg_db, provider, url, split=split_link):
        link_id, link, trackers = split(sg_db, provider, url)
        row = dict(provider=ReleaseProviders.get_id(sg_db, provider), name=url[-20:], season=1, episodes='|1|',
                   indexerid=1, time=1)
        sg_db.action('INSERT INTO release_cache (id, link_id, link, trackers, %s) VALUES (?,?,?,?,%s)' % (
            ', '.join(row), ','.join(['?'] * len(row))),
            [release_id(url), link_id, link, trackers] + list(row.values()))
        return link_id, link, trackers

    def test_any_order_or_number_rebuilds_with_no_pattern_spent(self):
        orders = [list('abcdefgh'), list('hgfedcba'), list('cab'), list('dhbgafce'), list('e'), list('fbhd')]
        urls = [magnet(n, cur_order) for n, cur_order in enumerate(orders * 4)]
        with db.DBConnection('snatch.db') as sg_db:
            for cur_url in urls:
                link_id, link, trackers = self.store(sg_db, 'p', cur_url)
                self.assertNotIn('tr=', link)
            self.assertEqual(8, len(ReleaseTrackers.load(sg_db, 'p')))
            self.assertEqual(1, len(ReleaseLinks.load(sg_db, 'p')))  # one pattern for the hash and name part
            rebuilt = [r['url'] for r in sg_db.select('SELECT url FROM release_cache_url ORDER BY id')]
            # one link has no pattern yet and keeps its hash and name whole, each later one only its part
            parts = sg_db.select('SELECT link_id, link FROM release_cache')
            longest = max(len(r['link']) for r in parts if r['link_id'])
        self.assertEqual(sorted(urls, key=release_id), sorted(rebuilt, key=release_id))
        self.assertEqual(1, sum(not r['link_id'] for r in parts))
        self.assertGreater(70, longest)  # the hash and the episode, about 66 characters

    def test_links_that_are_not_split_stay_whole(self):
        with db.DBConnection('snatch.db') as sg_db:
            for cur_url in ['magnet:?xt=urn:btih:1&tr=udp://a:1&dn=Name',  # a tracker before another part
                            'magnet:?tr=udp://a:1&tr=udp://b:2',  # no part before the trackers
                            'magnet:?xt=urn:btih:2&dn=Name',  # no trackers
                            'https://site.example/download/1']:
                self.assertIsNone(self.store(sg_db, 'w', cur_url)[2], cur_url)
            rebuilt = {r['url'] for r in sg_db.select('SELECT url FROM release_cache_url')}
        self.assertIn('magnet:?xt=urn:btih:1&tr=udp://a:1&dn=Name', rebuilt)
        self.assertEqual(4, len(rebuilt))

    def test_codes_run_out_and_the_link_stays_whole(self):
        with db.DBConnection('snatch.db') as sg_db:
            ReleaseTrackers.codes['q'] = {str(n): str(n) for n in range(36 * 36)}
            self.assertEqual((0, magnet(1, 'x'), None), split_link(sg_db, 'q', magnet(1, 'x')))


class ImportProviderCacheTest(test.SickbeardTestDBCase):
    """ the releases an older version kept in provider_cache of cache.db move into snatch.db at start """

    def setUp(self):
        super(ImportProviderCacheTest, self).setUp()
        ReleaseLinks.reset()
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.mass_action([['DELETE FROM release_cache'], ['DELETE FROM release_link']])

    @staticmethod
    def old_rows(links, start=0):
        with db.DBConnection('cache.db') as sg_db:
            for n, cur_url in enumerate(links, start):
                sg_db.action('INSERT OR IGNORE INTO provider_cache (provider, name, season, episodes, indexerid, url,'
                             ' time, quality, indexer, size, uid) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                             ['p%d' % (n // 2), 'Show.S01E%02d' % n, 1, '|%d|' % n, 7, cur_url, 100 + n, 8, 1,
                              1000 + n, 'u%d' % n])

    @staticmethod
    def state():
        with db.DBConnection('cache.db') as sg_db:
            left = sg_db.select('SELECT COUNT(*) AS n FROM provider_cache')[0]['n']
        with db.DBConnection('snatch.db') as sg_db:
            rows = sorted((r['provider'], r['name'], r['url'], r['size'], r['uid'])
                          for r in sg_db.select('SELECT * FROM release_cache_url'))
        return left, rows

    @staticmethod
    def expected(links, start=0):
        return sorted(('p%d' % (n // 2), 'Show.S01E%02d' % n, u, 1000 + n, 'u%d' % n)
                      for n, u in enumerate(links, start))

    def test_snatch_db_made_at_start(self):
        with db.DBConnection('snatch.db') as sg_db:
            self.assertEqual(snatch_db.MAX_DB_VERSION, sg_db.check_db_version())
            self.assertTrue(sg_db.has_table('release_cache') and sg_db.has_table('release_link')
                            and sg_db.has_table('release_tracker'))

    def test_rows_move_and_old_table_ends_empty(self):
        self.old_rows(LINKS['nzbgeek'] + LINKS['site'])
        import_provider_cache()
        self.assertEqual((0, self.expected(LINKS['nzbgeek'] + LINKS['site'])), self.state())

    def test_second_run_adds_nothing(self):
        self.old_rows(LINKS['nzbgeek'])
        import_provider_cache()
        import_provider_cache()
        self.assertEqual((0, self.expected(LINKS['nzbgeek'])), self.state())

    def test_rows_of_an_older_version_merge_after_a_downgrade(self):
        self.old_rows(LINKS['nzbgeek'])
        import_provider_cache()
        # the older version wrote the same link again and a new one, then the new code starts again
        self.old_rows(LINKS['nzbgeek'][:1] + LINKS['site'][:1])
        import_provider_cache()
        left, rows = self.state()
        self.assertEqual(0, left)
        self.assertEqual(sorted(LINKS['nzbgeek'] + LINKS['site'][:1]), sorted(r[2] for r in rows))

    def test_stop_before_the_delete_moves_no_row_twice(self):
        self.old_rows(LINKS['btn'])
        import_provider_cache()
        self.old_rows(LINKS['btn'])  # as if provider_cache was not emptied
        import_provider_cache()
        self.assertEqual((0, self.expected(LINKS['btn'])), self.state())

    def test_last_update_stays_in_cache_db(self):
        with db.DBConnection('cache.db') as sg_db:
            self.assertTrue(sg_db.has_table('lastUpdate'))
        with db.DBConnection('snatch.db') as sg_db:
            self.assertFalse(sg_db.has_table('lastUpdate'))


class HandOverToOlderCodeTest(ImportProviderCacheTest):
    """ before older code that has no snatch.db takes over, provider_cache gets the kept releases with whole links """

    def old_table_urls(self):
        with db.DBConnection('cache.db') as sg_db:
            return sorted(r['url'] for r in sg_db.select('SELECT url FROM provider_cache'))

    def test_export_then_return(self):
        links = LINKS['nzbgeek'] + LINKS['althub'] + LINKS['site']
        self.old_rows(links)
        import_provider_cache()  # the new code starts
        export_provider_cache()  # it hands over to older code
        self.assertEqual(sorted(links), self.old_table_urls())
        self.assertEqual(len(links), len(self.state()[1]))  # snatch.db keeps them
        self.old_rows(LINKS['btn'][:1], start=len(links))  # older code adds a release
        import_provider_cache()  # the new code starts again
        left, rows = self.state()
        self.assertEqual(0, left)
        self.assertEqual(sorted(links + LINKS['btn'][:1]), sorted(r[2] for r in rows))

    def test_hand_over_only_to_code_without_snatch_db(self):
        import os
        import tempfile
        import sickgear
        from sickgear.version_checker import UpdateManager
        self.old_rows(LINKS['nzbgeek'])
        import_provider_cache()
        old_dir = sickgear.PROG_DIR
        try:
            sickgear.PROG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(sickgear.__file__)))
            UpdateManager.hand_over_snatch_cache()  # the next version has snatch.db, nothing to do
            self.assertEqual([], self.old_table_urls())
            sickgear.PROG_DIR = tempfile.gettempdir()  # a version with no snatch_db.py
            UpdateManager.hand_over_snatch_cache()
            self.assertEqual(sorted(LINKS['nzbgeek']), self.old_table_urls())
        finally:
            sickgear.PROG_DIR = old_dir


# a layout a version 1 snatch.db before release_provider and seq may have
OLD_LAYOUT = [
    'CREATE TABLE release_cache(id INTEGER PRIMARY KEY, provider TEXT, name TEXT, season NUMERIC, episodes TEXT,'
    ' indexer NUMERIC, indexerid NUMERIC, link_id INTEGER, link TEXT, trackers TEXT, time NUMERIC, quality TEXT,'
    ' release_group TEXT, version NUMERIC, size INTEGER, uid TEXT, source_id INTEGER)',
    'CREATE INDEX idx_release_cache_show ON release_cache (provider, indexer, indexerid, season)',
    'CREATE TABLE release_link(link_id INTEGER PRIMARY KEY, provider TEXT, prefix TEXT, suffix TEXT,'
    ' UNIQUE (provider, prefix, suffix))',
    'CREATE TABLE release_tracker(provider TEXT, code TEXT, url TEXT, PRIMARY KEY (provider, code),'
    ' UNIQUE (provider, url))',
    'CREATE TABLE release_source(source_id INTEGER PRIMARY KEY, provider TEXT, name TEXT, UNIQUE (provider, name))',
    'CREATE VIEW release_cache_url AS SELECT c.*,'
    " COALESCE(l.prefix, '') || c.link || COALESCE(l.suffix, '')"
    " || COALESCE((WITH RECURSIVE k(i, u) AS (SELECT 0, '' UNION ALL SELECT i + 2, u || '&tr=' ||"
    ' (SELECT t.url FROM release_tracker t WHERE t.provider = c.provider'
    ' AND t.code = substr(c.trackers, i + 1, 2))'
    " FROM k WHERE i < length(c.trackers)) SELECT u FROM k ORDER BY i DESC LIMIT 1), '') AS url,"
    " COALESCE(s.name, '') AS source"
    ' FROM release_cache c LEFT JOIN release_link l ON l.link_id = c.link_id'
    ' LEFT JOIN release_source s ON s.source_id = c.source_id']


class SnatchLayoutTest(test.SickbeardTestDBCase):
    """ a provider is kept as its pid, rows in time order by seq; a version 1 db of the older layout is rebuilt once """

    def setUp(self):
        super(SnatchLayoutTest, self).setUp()
        ReleaseProviders.reset()
        ReleaseLinks.reset()
        ReleaseTrackers.reset()
        ReleaseSources.reset()

    @staticmethod
    def old_db():
        # rows added out of time order, a link pattern, trackers and a source each of a provider
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.mass_action([['DROP VIEW release_cache_url']] + [
                ['DROP TABLE %s' % _t] for _t in ('release_cache', 'release_link', 'release_tracker',
                                                  'release_source', 'release_provider')] + [[_s] for _s in OLD_LAYOUT])
            sg_db.mass_action([
                ["INSERT INTO release_link VALUES (7, 'nzb', 'https://nzb.example/get/', '.nzb')"],
                ["INSERT INTO release_tracker VALUES ('tor', '00', 'udp://one:80'), ('tor', '01', 'udp://two:80')"],
                ["INSERT INTO release_source VALUES (3, 'nzb', 'abNZB')"]] + [
                ['INSERT INTO release_cache (id, provider, name, season, episodes, indexer, indexerid, link_id, link,'
                 ' trackers, time, source_id) VALUES (?,?,?,1,?,1,1,?,?,?,?,?)',
                 [cur_id, cur_p, 'Show.S01E%02d' % cur_id, '|%d|' % cur_id, *cur_link, cur_time, cur_source]]
                for cur_id, cur_p, cur_link, cur_time, cur_source in (
                    (50, 'nzb', (7, 'a', None), 300, 3), (-9, 'tor', (0, 'magnet:?xt=urn:btih:b', '0100'), 100, None),
                    (20, 'nzb', (0, 'https://other/c', None), 200, None),
                    (10, 'tor', (0, 'magnet:?xt=urn:btih:d', '00'), 300, None))])

    @staticmethod
    def state():
        with db.DBConnection('snatch.db') as sg_db:
            return ([tuple(_r) for _r in sg_db.select(
                'SELECT id, provider, url, source, time FROM release_cache_url ORDER BY id')],
                sorted(_r['name'] for _r in sg_db.select('SELECT name FROM sqlite_master')))

    def test_fresh_db(self):
        with db.DBConnection('snatch.db') as sg_db:
            self.assertTrue(sg_db.has_column('release_cache', 'seq') and sg_db.has_table('release_provider'))
            self.assertEqual(['indexer', 'indexerid', 'season', 'provider'], [
                _r['name'] for _r in sg_db.select("PRAGMA index_info('idx_release_cache_show')")])
            self.assertEqual(['provider'], [
                _r['name'] for _r in sg_db.select("PRAGMA index_info('idx_release_cache_provider')")])
            test.add_cache_row(sg_db, provider='p', name='Show.S01E01', url='http://x/1', time=1)
            self.assertEqual('integer', sg_db.select('SELECT typeof(provider) AS t FROM release_cache')[0]['t'])
            self.assertEqual(['p'], [_r['provider'] for _r in sg_db.select('SELECT provider FROM release_cache_url')])
            # nothing to rebuild, a second start changes nothing
            before = self.state()
            snatch_db.update_layout(sg_db)
        self.assertEqual(before, self.state())

    def test_ranking_columns_added(self):
        # a db made before the ranking was kept gets its columns at the start, its rows have none
        with db.DBConnection('snatch.db') as sg_db:
            test.add_cache_row(sg_db, provider='p', name='Show.S01E01', url='http://x/1', time=1)
            sg_db.mass_action([['DROP VIEW release_cache_url'],
                               ['ALTER TABLE release_cache DROP COLUMN is_repack'],
                               ['ALTER TABLE release_cache DROP COLUMN properlevel'],
                               [snatch_db.VIEW.replace(' c.is_repack, c.properlevel,', '')]])
            snatch_db.update_layout(sg_db)
            self.assertEqual([(None, None)], [tuple(_r) for _r in sg_db.select(
                'SELECT is_repack, properlevel FROM release_cache_url')])

    def test_source_column_added(self):
        # a db made before the indexer of a release was kept gets its column and table at the start, its rows have none
        with db.DBConnection('snatch.db') as sg_db:
            test.add_cache_row(sg_db, provider='p', name='Show.S01E01', url='http://x/1', time=1)
            sg_db.mass_action([['DROP VIEW release_cache_url'], ['DROP TABLE release_source'],
                               ['ALTER TABLE release_cache DROP COLUMN source_id'],
                               [snatch_db.VIEW.replace(' c.source_id,', '').replace(
                                   ", COALESCE(s.name, '') AS source", '').replace(
                                   ' LEFT JOIN release_source s ON s.source_id = c.source_id', '')]])
            self.assertFalse(sg_db.has_column('release_cache', 'source_id'))
            snatch_db.update_layout(sg_db)
            self.assertTrue(sg_db.has_table('release_source'))
            self.assertEqual([(None, '')], [tuple(_r) for _r in sg_db.select(
                'SELECT source_id, source FROM release_cache_url')])

    def test_ranking_filled_once(self):
        # releases kept with no ranking get one in the background, a release that has one keeps it
        from unittest import mock
        with db.DBConnection('snatch.db') as sg_db:
            for cur_n, cur_name in enumerate(('Show.S01E01', 'Show.S01E02.PROPER', 'Show.S01E03')):
                test.add_cache_row(sg_db, provider='p', name=cur_name, url='http://x/%d' % cur_n, time=1)
            sg_db.action("UPDATE release_cache SET is_repack = 1, properlevel = 2 WHERE name = 'Show.S01E03'")
        with mock.patch('sickgear.tvcache.proper_level', side_effect=lambda name, show_obj, log=True: (
                False, int('PROPER' in name))) as parse:
            fill_ranking(batch=1)
        self.assertEqual(2, parse.call_count)
        with db.DBConnection('snatch.db') as sg_db:
            self.assertEqual([(0, 0), (0, 1), (1, 2)], [tuple(_r) for _r in sg_db.select(
                'SELECT is_repack, properlevel FROM release_cache ORDER BY seq')])

    def test_rebuild_of_old_layout(self):
        self.old_db()
        rows, _ = self.state()
        with db.DBConnection('snatch.db') as sg_db:
            backup = db.db_filename(sg_db.filename, 'v1')
            # a copy left by an earlier test goes first
            os.path.isfile(backup) and os.remove(backup)
            snatch_db.update_layout(sg_db)
            self.assertTrue(sg_db.has_column('release_cache', 'seq'))
            # the db as it was is copied before the rebuild
            self.assertTrue(os.path.isfile(backup))
            with db.DBConnection(backup) as old_db:
                self.assertFalse(old_db.has_column('release_cache', 'seq'))
                self.assertEqual(4, old_db.select('SELECT COUNT(*) AS n FROM release_cache')[0]['n'])
            # seq follows time, then id
            self.assertEqual([-9, 20, 10, 50], [_r['id'] for _r in sg_db.select(
                'SELECT id FROM release_cache ORDER BY seq')])
            self.assertEqual({'nzb', 'tor'}, {_r['provider'] for _r in sg_db.select(
                'SELECT provider FROM release_provider')})
            for cur_table in ('release_cache', 'release_link', 'release_tracker', 'release_source'):
                self.assertEqual({'integer'}, {_r['t'] for _r in sg_db.select(
                    f'SELECT typeof(provider) AS t FROM {cur_table}')}, cur_table)
            self.assertFalse(sg_db.select("SELECT name FROM sqlite_master WHERE name LIKE '%old%'"))
        # the view gives the same links, providers and sources back
        self.assertEqual(rows, self.state()[0])
        self.assertEqual(['https://nzb.example/get/a.nzb', 'magnet:?xt=urn:btih:b&tr=udp://two:80&tr=udp://one:80'],
                         [rows[3][2], rows[0][2]])

    def test_failed_rebuild_leaves_db_as_it_was(self):
        import sqlite3
        from unittest import mock
        self.old_db()
        before = self.state()
        # the last step fails, after the old tables are copied and dropped
        with mock.patch.object(snatch_db, 'VIEW', 'CREATE VIEW broken AS'), db.DBConnection('snatch.db') as sg_db:
            self.assertRaises(sqlite3.OperationalError, snatch_db.update_layout, sg_db)
            self.assertFalse(sg_db.has_column('release_cache', 'seq'))
        self.assertEqual(before, self.state())

    def test_unused_side_rows_go_at_start(self):
        with db.DBConnection('snatch.db') as sg_db:
            has, has_not = (ReleaseProviders.get_id(sg_db, _p) for _p in ('has', 'has_not'))
            sg_db.mass_action([
                ['INSERT INTO release_link VALUES (1, ?, ?, ?), (2, ?, ?, ?), (3, ?, ?, ?)',
                 [has, 'used', '', has, 'unused', '', has_not, 'other', '']],
                ['INSERT INTO release_tracker VALUES (?, ?, ?), (?, ?, ?), (?, ?, ?)',
                 [has, '00', 'udp://used', has, '01', 'udp://unused', has_not, '00', 'udp://other']],
                ['INSERT INTO release_source VALUES (1, ?, ?), (2, ?, ?)', [has, 'unused', has_not, 'other']],
                ['INSERT INTO release_cache (id, provider, name, link_id, link, trackers)'
                 " VALUES (1, ?, 'n', 1, 'x', '00')", [has]]])
            snatch_db.update_layout(sg_db)
            self.assertEqual([1], [_r[0] for _r in sg_db.select('SELECT link_id FROM release_link')])
            # a tracker no release uses stays while its provider has releases, a new code is given by the count
            self.assertEqual(['00', '01'], [_r[0] for _r in sg_db.select(
                'SELECT code FROM release_tracker ORDER BY code')])
            self.assertEqual({has}, {_r[0] for _r in sg_db.select('SELECT provider FROM release_tracker')})
            self.assertEqual(['unused'], [_r[0] for _r in sg_db.select('SELECT name FROM release_source')])


class CachePageBase(test.SickbeardTestDBCase):
    """ shows, episodes and releases of the cache page tests """

    def setUp(self):
        super(CachePageBase, self).setUp()
        import time
        import sickgear
        from sickgear import common
        from sickgear.common import Quality
        sickgear.WANTEDLIST_CACHE = common.WantedQualities()
        from sickgear.webserve import Cache
        Cache.in_view_memo = (0, set(), set(), set())
        Cache.ignored_memo = {}
        Cache.proper_memo = {}
        q = Quality.combine_qualities([Quality.SDTV, Quality.HDTV], [Quality.HDWEBDL])
        ss = Quality.composite_status
        with db.DBConnection() as sg_db:
            # show 1 wants s1, s2 is at its target, s3 is downloaded below it; show 2 is paused, show 3 skips
            for cur_id, cur_paused in ((1, 0), (2, 1), (3, 0)):
                sg_db.action('INSERT INTO tv_shows (show_id, indexer_id, indexer, quality, archive_firstmatch, paused)'
                             ' VALUES (?, ?, 1, ?, 0, ?)', [cur_id, cur_id, q, cur_paused])
            for cur_show, cur_season, cur_status in (
                    (1, 1, common.WANTED), (1, 2, ss(common.DOWNLOADED, Quality.HDWEBDL)),
                    (1, 3, ss(common.DOWNLOADED, Quality.HDTV)), (2, 1, common.WANTED), (3, 1, common.SKIPPED)):
                sg_db.action('INSERT INTO tv_episodes (indexer, showid, season, episode, airdate, status)'
                             ' VALUES (1, ?, ?, 1, 700000, ?)', [cur_show, cur_season, cur_status])
        self.now = int(time.time())
        with db.DBConnection('snatch.db') as sg_db:
            # 250 old releases of show 3 s1, then one each of show 1 s1 to s3, and one of the last hour of show 3
            n = 0
            for cur_show, cur_season, cur_quality, cur_count, cur_age in (
                    (3, 1, Quality.SDTV, 250, 9 * 86400), (1, 1, Quality.HDTV, 1, 5 * 86400),
                    (1, 2, Quality.HDWEBDL, 1, 5 * 86400), (1, 3, Quality.HDWEBDL, 1, 5 * 86400),
                    (3, 1, Quality.FULLHDTV, 1, 3600)):
                for _ in range(cur_count):
                    n += 1
                    test.add_cache_row(sg_db, provider=('a', 'b')[n % 2], name='Show%d.S%02dE01.%d-GRP_%d' % (
                        cur_show, cur_season, n, n % 3), season=cur_season, episodes='|1|', indexer=1,
                        indexerid=cur_show, url='http://x/%d' % n, time=self.now - cur_age, quality=cur_quality,
                        release_group='GRP_%d' % (n % 3))

    @staticmethod
    def handler(method='POST'):
        from sickgear.webserve import Cache
        handler = SimpleNamespace(request=SimpleNamespace(method=method), status=200, set_header=lambda *a: None, **{
            _k: getattr(Cache, _k) for _k in ('page_size', 'recent_size', 'in_view_keys', 'in_view_seqs', 'in_view',
                                              'in_view_sql', 'page_rows', 'prov_info', 'row_html', 'show_name',
                                              'age_text',
                                              'filter_words', 'words_match', 'words_sql', 'ignored', 'ignored_reason',
                                              'show_obj', 'reason_columns', 'faq', 'not_rejected', 'picks',
                                              'history_link',
                                              'proper_memo')})
        handler.set_status = lambda code: setattr(handler, 'status', code)
        return handler

    def fetch(self, method='POST', **kwargs):
        from sickgear.webserve import Cache
        handler = self.handler(method)
        data = json.loads(Cache.rows(handler, **kwargs))
        return handler.status, data


class CachePageFocusTest(CachePageBase):
    """
    the page opens on the releases a search wants and those of the last day, the rest is fetched a page at a time
    """

    def test_in_view_keys(self):
        from sickgear.webserve import Cache
        # wanted, and downloaded below the target, of a paused show too; not at the target, not skipped
        self.assertEqual({(1, 1, 1): {1}, (1, 1, 3): {1}, (1, 2, 1): {1}}, Cache.in_view_keys())

    def test_in_view_episode_and_recent_cap(self):
        from sickgear import db
        from sickgear.webserve import Cache
        with db.DBConnection('snatch.db') as sg_db:
            # another episode of the wanted season is not wanted, a season pack of it is
            for cur_n, cur_episodes in ((901, '|2|'), (902, ''), (903, '|1|2|')):
                test.add_cache_row(sg_db, provider='c', name='Show1.S01.%d-GRP' % cur_n, season=1,
                                   episodes=cur_episodes, indexer=1, indexerid=1, url='http://x/%d' % cur_n,
                                   time=self.now - 5 * 86400, quality=1, release_group='GRP')
            # of 30 releases of the last day of one provider, the newest 20 are in view
            for cur_n in range(30):
                test.add_cache_row(sg_db, provider='d', name='Show3.S01E01.r%d-GRP' % cur_n, season=1,
                                   episodes='|1|', indexer=1, indexerid=3, url='http://y/%d' % cur_n,
                                   time=self.now - 600 + cur_n, quality=1, release_group='GRP')
            wanted, recent = Cache.in_view_seqs(sg_db, Cache.in_view_keys(), self.now - 86400)

            def names(seqs):
                return {_r['name'] for _r in sg_db.select(
                    'SELECT name FROM release_cache WHERE %s' % Cache.in_view_sql(seqs))}
            names_w, names_r = names(wanted), names(recent)
        self.assertTrue({'Show1.S01.902-GRP', 'Show1.S01.903-GRP'} <= names_w)
        self.assertNotIn('Show1.S01.901-GRP', names_w)
        # the newest of the last day are apart from the wanted, a tab of their own
        self.assertEqual({'Show3.S01E01.r%d-GRP' % _n for _n in range(10, 30)} | {'Show3.S01E01.254-GRP_2'}, names_r)
        self.assertFalse(names_w & names_r)
        self.assertEqual('0', Cache.in_view_sql(set()))
        # a season pack is a group of its own, apart from the episodes of its season
        self.assertEqual(['1:1:1:', '1:1:1:1,2'], [self.fetch(name='Show1.S01.%d' % _n)[1]['rows'][0]['group_key']
                                                  for _n in (902, 903)])

    def test_first_load(self):
        from unittest import mock
        from sickgear import tvcache, webserve
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False):
            webserve.Cache.index(self.handler())
        t = page.return_value
        self.assertEqual(['Show3.S01E01.254-GRP_2', 'Show1.S03E01.253-GRP_1', 'Show1.S01E01.251-GRP_2'],
                         [_r['name'] for _r in t.cacheResults])
        self.assertEqual([(1, 1, 3, 1, 3), (1, 3, 251, 1, 1)], [
            (_g['indexer'], _g['indexerid'], _g['n'], _g['lo'], _g['hi']) for _g in t.cache_groups])
        self.assertEqual(254, t.cache_total)
        # a tab for each part, by its releases, wanted first
        self.assertEqual([('w', 'Wanted', 2), ('r', 'New today', 1), ('show', 'By show', 254),
                          ('prov', 'By provider', 254)], t.cache_tabs)
        self.assertEqual(['r', 'w', 'w'], [_r['cat'] for _r in t.cacheResults])
        # the list asks for a pick first, then each show counted
        self.assertTrue(t.cache_group_options.startswith(
            '<option value="">pick a show\u2026</option><option value="1:1"'))
        self.assertEqual({'a': self.now - 3600, 'b': self.now - 5 * 86400},
                         {_p['provider']: _p['newest'] for _p in t.cache_providers})
        self.assertEqual('1 h', t.cacheResults[0]['age_text'])
        # the rows as one string, each release once, its name broken at its dots
        self.assertEqual(3, t.cache_rows_html.count('<tr '))
        # each row names its group, the line of its show, season and episodes on the page
        self.assertEqual(['1:3:1:1', '1:1:3:1', '1:1:1:1'], [_r['group_key'] for _r in t.cacheResults])
        # with the candidates of its episode, those of show 3, removed, have no reason
        self.assertIn('<tr data-key="1:3:1:1" data-q="%s" data-cat="r" data-cands="251" data-cands-if="0"'
                      ' data-first="">'
                      % t.cacheResults[0]['quality'], t.cache_rows_html)
        self.assertIn('Show1.<wbr>S03E01.<wbr>253-GRP_1', t.cache_rows_html)
        # the cells in the order of the headings, the show and episode before the release, as rowHtml of cachePage.js
        self.assertEqual(['col-cache', 'col-show col-wide', 'col-cache col-sn col-wide', 'col-name-cache',
                          'col-cache col-tvinfo col-xwide', 'col-cache col-age', 'col-cache',
                          'col-cache col-group col-wide', 'col-cache col-xwide', 'col-cache col-size col-wide'],
                         re.findall(r'<td class="([^"]+)"', t.cache_rows_html.split('</tr>')[0]))

    def test_first_load_nothing_wanted_or_new(self):
        # with nothing wanted and nothing of the last day, the first view is the newest releases, not an empty table
        from unittest import mock
        from sickgear import common, db, tvcache, webserve
        with db.DBConnection() as my_db:
            my_db.action('UPDATE tv_episodes SET status = %d' % common.SKIPPED)
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.action('UPDATE release_cache SET time = time - 86400')
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False):
            webserve.Cache.index(self.handler())
        t = page.return_value
        # the newest stand in for the wanted and new today tabs
        self.assertEqual(['n', 'show', 'prov'], [_t[0] for _t in t.cache_tabs])
        self.assertEqual(list(range(254, 154, -1)), [_r['seq'] for _r in t.cacheResults])
        self.assertEqual({'n'}, {_r['cat'] for _r in t.cacheResults})
        # more fetches the rest, those of the first view left out
        status, data = self.fetch(rest='1')
        self.assertEqual((200, 154, 154), (status, data['total'], data['rows'][0]['seq']))

    def test_first_load_nothing_wanted(self):
        # with nothing wanted, the page opens on new today
        from unittest import mock
        from sickgear import common, db, tvcache, webserve
        with db.DBConnection() as my_db:
            my_db.action('UPDATE tv_episodes SET status = %d' % common.SKIPPED)
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False):
            webserve.Cache.index(self.handler())
        self.assertEqual(['r', 'show', 'prov'], [_t[0] for _t in page.return_value.cache_tabs])

    def test_new_today_more(self):
        # the new today tab counts the releases of the last day, more fetches those of them not on the page
        from unittest import mock
        from sickgear import db, tvcache, webserve
        with db.DBConnection('snatch.db') as sg_db:
            for cur_n in range(25):
                test.add_cache_row(sg_db, provider='a', name='Show3.S01E01.t%d-GRP' % cur_n, season=1, episodes='|1|',
                                   indexer=1, indexerid=3, url='http://t/%d' % cur_n, time=self.now - 1800 + cur_n,
                                   quality=1, release_group='GRP')
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False):
            webserve.Cache.index(self.handler())
        t = page.return_value
        self.assertEqual(('r', 'New today', 26), t.cache_tabs[1])
        self.assertEqual(20, sum('r' in _r['cat'] for _r in t.cacheResults))
        status, data = self.fetch(rest='r', age='86400')
        self.assertEqual((200, 6), (status, data['total']))
        self.assertEqual(['Show3.S01E01.t%d-GRP' % _n for _n in range(4, -1, -1)] + ['Show3.S01E01.254-GRP_2'],
                         [_r['name'] for _r in data['rows']])

    def test_rows_keyset_paging(self):
        seen, before = [], ''
        while True:
            status, data = self.fetch(sid='1:3', rest='1', before=before)
            self.assertEqual(200, status)
            self.assertTrue(len(data['rows']) <= 100)
            seen += [_r['seq'] for _r in data['rows']]
            if not data['more']:
                break
            self.assertIsNone(data['total'] if before else None)
            before = str(data['rows'][-1]['seq'])
        # the release of the last hour is on the page already, the rest come newest first, each once
        self.assertEqual(list(range(250, 0, -1)), seen)
        self.assertEqual(251, self.fetch(sid='1:3')[1]['total'])

    def test_rows_filters(self):
        import sickgear
        from sickgear.common import Quality

        def names(**kwargs):
            status, data = self.fetch(**kwargs)
            self.assertEqual(200, status)
            return data['total'], [_r['name'] for _r in data['rows']][:2]

        self.assertEqual(127, names(prov='a')[0])
        self.assertEqual((1, ['Show1.S02E01.252-GRP_0']), names(name='S02E'))
        self.assertEqual(85, names(group='grp_1')[0])
        self.assertEqual(0, names(group='GRP%')[0])  # a LIKE wildcard is matched as text
        self.assertEqual(2, names(quality=Quality.get_quality_ui(Quality.HDWEBDL).lower())[0])
        self.assertEqual((1, 4), (names(age='86400')[0], names(age='600000')[0]))
        sickgear.showList = [SimpleNamespace(tvid=1, prodid=1, unique_name='Show One')]
        self.assertEqual(3, names(show='one')[0])
        self.assertEqual(0, names(show='none')[0])
        # a quoted name is the whole name, as the table filter takes it
        sickgear.showList += [SimpleNamespace(tvid=1, prodid=3, unique_name='Show One More')]
        self.assertEqual((3, 254), (names(show='"show one"')[0], names(show='show one')[0]))

    def test_filter_words(self):
        from sickgear.webserve import Cache
        # words of a filter, each to match, one with ! not to, a ! alone is no word
        self.assertEqual((['1080p'], ['french', 'dubbed']), Cache.filter_words(' 1080P  !French ! !dubbed '))
        self.assertEqual(([], []), Cache.filter_words('!'))
        self.assertTrue(Cache.words_match('Show One', ['one', 'sho'], ['more']))
        self.assertFalse(Cache.words_match('Show One More', ['one'], ['more']))
        # each word its own LIKE, joined by the caller with AND, a wildcard matched as text
        self.assertEqual(([r"name LIKE ? ESCAPE '\'", r"COALESCE(name, '') NOT LIKE ? ESCAPE '\'"],
                          ['%s02e%', r'%fr\_ench%']), Cache.words_sql('name', 'S02E !fr_ench'))
        self.assertEqual(([], []), Cache.words_sql('name', ''))

    def test_rows_filter_words(self):
        import sickgear
        from sickgear.common import Quality

        def total(**kwargs):
            status, data = self.fetch(**kwargs)
            self.assertEqual(200, status)
            return data['total']

        self.assertEqual(3, total(name='show1 S0'))
        self.assertEqual(2, total(name='show1 !S02E'))
        self.assertEqual(251, total(name='!show1'))
        self.assertEqual(254, total(name='!'))
        self.assertEqual(254 - 85, total(group='!grp_1'))
        self.assertEqual(0, total(group='grp_1 grp_2'))
        hd_web = Quality.get_quality_ui(Quality.HDWEBDL)
        self.assertEqual((2, 252), (total(quality=hd_web), total(quality='!' + hd_web.split()[-1])))
        sickgear.showList = [SimpleNamespace(tvid=1, prodid=1, unique_name='Show One'),
                             SimpleNamespace(tvid=1, prodid=3, unique_name='Show One More')]
        self.assertEqual((3, 251, 254), (total(show='one !more'), total(show='show more'), total(show='show !')))
        self.assertEqual(3, total(show='"show one"'))

    def test_provider_names_without_rows(self):
        # a provider with no row on the page gets the name and image its fetched rows show, so its button filter matches
        from unittest import mock
        from sickgear import tvcache, webserve
        known = SimpleNamespace(name='Known Name', image_name=lambda: 'known.png', is_active=lambda: True)
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False), \
                mock.patch('sickgear.providers.get_by_id', side_effect=lambda pid: 'c' == pid and known or None):
            from sickgear import db
            with db.DBConnection('snatch.db') as sg_db:
                test.add_cache_row(sg_db, provider='c', name='Show3.S01E01.old-GRP', season=1, episodes='|1|',
                                   indexer=1, indexerid=3, url='http://z/1', time=self.now - 6 * 86400, quality=1,
                                   release_group='GRP')
            webserve.Cache.index(self.handler())
        self.assertEqual(('Known Name', 'known.png', False), page.return_value.cache_prov['c'])
        # each row's provider cell holds the provider id, the button filters by it
        self.assertIn('"><td class="col-cache" data-text="a">', page.return_value.cache_rows_html)

    def test_removed_show_and_off_provider_last(self):
        # a removed show is named by its id after the shows of the list, its id fetches its rows; an off provider
        # follows those in use
        from unittest import mock
        import sickgear
        from sickgear import tvcache, webserve
        sickgear.showList = [SimpleNamespace(tvid=1, prodid=3, unique_name='Show Three')]
        on = SimpleNamespace(name='On', image_name=lambda: 'on.png', is_active=lambda: True)
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False), \
                mock.patch.object(webserve.Cache, 'show_name', side_effect=lambda tvid, prodid: (
                    3 == prodid and 'Show Three' or '')), \
                mock.patch('sickgear.providers.get_by_id', side_effect=lambda pid: 'b' == pid and on or None):
            webserve.Cache.index(self.handler())
        t = page.return_value
        self.assertEqual(['b', 'a'], [_p['provider'] for _p in t.cache_providers])
        self.assertEqual(['Show Three', 'removed show 1:1'], [_g['name_attr'] for _g in t.cache_groups])
        self.assertIn('<span class="grey-text">removed show 1:1</span>', t.cache_rows_html)
        self.assertIn('<span class="cache-show-under grey-text">Show Three</span>', t.cache_rows_html)
        self.assertEqual(3, self.fetch(show='"removed show 1:1"')[1]['total'])

    def test_rows_refused(self):
        for cur_kw in ({'method': 'GET'}, {'x': '1'}, {'before': '1 OR 1=1'}, {'sid': '1'}, {'age': '-1'},
                       {'rest': '2'}, {'rest': 'w'}, {'name': ['a', 'b']}, {'name': 'x' * 300}):
            self.assertEqual(400, self.fetch(**cur_kw)[0], cur_kw)


class CacheIgnoredTest(CachePageBase):
    """ the releases the word lists ignore are left out of the page and its counts unless shown, with the word """

    def setUp(self):
        super(CacheIgnoredTest, self).setUp()
        import sickgear
        self.words = [getattr(sickgear, _k) for _k in self.word_keys]
        sickgear.IGNORE_WORDS, sickgear.IGNORE_WORDS_REGEX = {'grp_1'}, False
        sickgear.REQUIRE_WORDS, sickgear.REQUIRE_WORDS_REGEX = set(), False

    def tearDown(self):
        import sickgear
        for cur_key, cur_value in zip(self.word_keys, self.words):
            setattr(sickgear, cur_key, cur_value)
        super(CacheIgnoredTest, self).tearDown()

    word_keys = ('IGNORE_WORDS', 'IGNORE_WORDS_REGEX', 'REQUIRE_WORDS', 'REQUIRE_WORDS_REGEX')

    @staticmethod
    def show(**kwargs):
        return SimpleNamespace(**dict(dict(
            rls_ignore_words=set(), rls_ignore_words_regex=False, rls_require_words=set(),
            rls_require_words_regex=False, rls_global_exclude_ignore=set(), rls_global_exclude_require=set()),
            **kwargs))

    def test_reason(self):
        import sickgear
        from sickgear.show_name_helpers import wordlist_block_reason as reason
        # the text of the name an ignore word matched
        sickgear.IGNORE_WORDS = {'french'}
        self.assertEqual('FRENCH', reason('Show.S01E01.FRENCH.720p-GRP'))
        self.assertEqual('', reason('Show.S01E01.Frenchy.720p-GRP'))  # a word at its bounds only
        sickgear.REQUIRE_WORDS = {'720p'}
        self.assertEqual('no required word', reason('Show.S01E01.1080p-GRP'))
        self.assertEqual('', reason('Show.S01E01.720p-GRP'))
        # the lists of a show, its own words, and global words it leaves out
        self.assertEqual('GRPX', reason('Show.S01E01.720p-GRPX', show_obj=self.show(rls_ignore_words={'grpx'})))
        self.assertEqual('', reason('Show.S01E01.FRENCH.1080p-GRP', show_obj=self.show(
            rls_global_exclude_ignore={'french'}, rls_global_exclude_require={'720p'})))
        self.assertEqual('no required word', reason('Show.S01E01.720p-GRP', show_obj=self.show(
            rls_require_words={'hevc', 'web'})))
        self.assertEqual('', reason('Show.S01E01.720p.WEB-GRP', show_obj=self.show(rls_require_words={'hevc', 'web'})))
        # regex words, global and of a show that differs from the global form
        sickgear.REQUIRE_WORDS = set()
        sickgear.IGNORE_WORDS, sickgear.IGNORE_WORDS_REGEX = {'fr.nch'}, True
        self.assertEqual('FRENCH', reason('Show.S01E01.FRENCH-GRP'))
        self.assertEqual('', reason('Show.S01E01.FRNCX-GRP'))
        # the built-in list is of regex words, it matches in regex mode
        self.assertEqual('SUBBED', reason('Show.S01E01.SUBBED.720p-GRP'))
        # a show of the global form joins the global list, one of the other form is checked on its own
        self.assertEqual('GRXX', reason('Show.S01E01-GRXX', show_obj=self.show(
            rls_ignore_words={'gr[px]x'}, rls_ignore_words_regex=True)))
        self.assertEqual('', reason('Show.S01E01-GRXX', show_obj=self.show(
            rls_ignore_words={'gr[px]x'}, rls_ignore_words_regex=False)))
        self.assertEqual('GR[PX]X', reason('Show.S01E01-GR[PX]X', show_obj=self.show(
            rls_ignore_words={'gr[px]x'}, rls_ignore_words_regex=False)))

    def test_pass_wordlist_checks_unchanged(self):
        # the results search had before the reason helper, for names and lists of each kind
        import sickgear
        from sickgear.show_name_helpers import pass_wordlist_checks
        names = ['Show.S01E01.720p.HDTV-GRP', 'Show.S01E01.FRENCH.720p-GRP', 'Show.S01E01.SUBBED.720p-GRP',
                 'Show.S01E01.720p.HEVC-GRPX', 'Show.S01E01.sample-GRP', 'Show.S01E01.1080p.WEB.DUBBED-GRP',
                 'Show.S01E01.German.1080p-GRPX', '']
        shows = [None, self.show(rls_ignore_words={'grpx'}, rls_global_exclude_ignore={'french'},
                                 rls_global_exclude_require={'720p'}),
                 self.show(rls_ignore_words={'gr[px]x'}, rls_ignore_words_regex=True,
                           rls_require_words={'hevc', 'web'})]
        for cur_words, cur_expected in (
                ((set(), False, set(), False), ['11110111', '11100101', '00000100']),
                (({'french', 'german'}, False, {'720p'}, False), ['10110001', '11100101', '00000000']),
                (({'fr.nch'}, True, {'7[0-9]0p', 'hdtv'}, True), ['10000001', '10000001', '00000000']),
                (({'french'}, False, {'hevc,720p'}, False), ['00000001', '00000001', '00000000'])):
            (sickgear.IGNORE_WORDS, sickgear.IGNORE_WORDS_REGEX, sickgear.REQUIRE_WORDS,
             sickgear.REQUIRE_WORDS_REGEX) = cur_words
            self.assertEqual(cur_expected, [''.join(
                '%d' % pass_wordlist_checks(_n, parse=False, show_obj=_so) for _n in names) for _so in shows],
                cur_words)

    def test_rows_leave_out_ignored(self):
        # 85 releases of group GRP_1 are ignored, a page is filled with those that pass, the total counts them
        seen, before = [], ''
        while True:
            status, data = self.fetch(rest='1', before=before)
            self.assertEqual(200, status)
            before or self.assertEqual(251 - 84, data['total'])
            seen += data['rows']
            if not data['more']:
                break
            self.assertEqual(100, len(data['rows']))
            before = str(data['rows'][-1]['seq'])
        self.assertEqual(251 - 84, len(seen))
        self.assertEqual({''}, {_r['ignored'] for _r in seen})
        # shown, each with the text its word matched
        status, data = self.fetch(ignored='1', group='grp_1')
        self.assertEqual((85, 85, {'ignore word GRP_1'}),
                         (data['total'], data['total_all'], {_r['ignored'] for _r in data['rows']}))
        self.assertEqual((0, 85), (lambda _d: (_d['total'], _d['total_all']))(self.fetch(group='grp_1')[1]))
        self.assertEqual(400, self.fetch(ignored='2')[0])

    def test_first_load_and_counts(self):
        from unittest import mock
        from sickgear import tvcache, webserve
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False):
            webserve.Cache.index(self.handler())
        t = page.return_value
        # the first view holds the rejected release of show 1 s3, marked; each count is of all releases
        self.assertEqual(['', 'ignore word GRP_1', ''], [_r['ignored'] for _r in t.cacheResults])
        self.assertIn('<tr class="cache-ignored" data-key="1:1:3:1"', t.cache_rows_html)
        self.assertIn('<a class="cache-ignored-note" href="https://github.com/SickGear/SickGear/wiki/FAQ-Why-Not-Found'
                      '#ignore-word" target="_blank" rel="noopener noreferrer" tabindex="-1">rejected: ignore'
                      ' word GRP_1</a>', t.cache_rows_html)
        self.assertEqual([('w', 'Wanted', 2), ('r', 'New today', 1), ('show', 'By show', 254),
                          ('prov', 'By provider', 254)], t.cache_tabs)
        self.assertEqual({'a': 127, 'b': 127}, {_p['provider']: _p['n'] for _p in t.cache_providers})
        self.assertIn('data-head="removed show 1:3, 251 releases" data-tail=", season 1">', t.cache_group_options)
        # the candidates, counted apart
        data = json.loads(webserve.Cache.counts(self.handler()))
        # each in two, those a search takes now and those it takes if wanted; of removed shows all now
        self.assertEqual({'w': [1, 0], 'r': [1, 0], 'n': [169, 0], 'show': [169, 0], 'prov': [169, 0]}, data['tabs'])
        self.assertEqual(({'a': [85, 0], 'b': [84, 0]}, {'1:1': [2, 0], '1:3': [167, 0]}),
                         (data['provs'], data['shows']))
        handler = self.handler('GET')
        webserve.Cache.counts(handler)
        self.assertEqual(400, handler.status)

    def test_snatched(self):
        # a release history has as snatched is noted with when, and never hidden
        import datetime
        from sickgear import common
        from sickgear.common import Quality
        from sickgear.webserve import Cache
        when = (datetime.datetime.now() - datetime.timedelta(hours=2)).strftime('%Y%m%d%H%M%S')
        with db.DBConnection() as my_db:
            # as log_snatch writes them: the release name, the provider name, a snatch action with its quality
            for cur_action, cur_season, cur_resource, cur_provider in (
                    (Quality.composite_status(common.SNATCHED, Quality.HDTV), 3, 'Show1.S03E01.253-GRP_1', 'b'),
                    (Quality.composite_status(common.SNATCHED_PROPER, Quality.HDTV), 1, 'Show1.S01E01.251-GRP_2',
                     'B'),
                    (Quality.composite_status(common.DOWNLOADED, Quality.HDTV), 2, 'Show1.S02E01.252-GRP_0', 'a'),
                    (Quality.composite_status(common.SNATCHED, Quality.HDTV), 2, 'Show1.S02E01.252-GRP_0', 'b')):
                my_db.action('INSERT INTO history (action, date, showid, season, episode, quality, resource, provider,'
                             ' version, indexer, hide) VALUES (?, ?, 1, ?, 1, 0, ?, ?, -1, 1, 0)',
                             [cur_action, when, cur_season, cur_resource, cur_provider])
        status, data = self.fetch(sid='1:1')
        # the ignored release of s3 was snatched, it is not hidden and shows its reject, so it is no pick; a download,
        # or a snatch at another provider, is not; the show is removed, so a release has no reason but its words
        self.assertEqual({'Show1.S03E01.253-GRP_1': ('snatched 2 h ago', 'ignore word GRP_1'), 'Show1.S01E01.251-GRP_2':
                          ('snatched 2 h ago', ''), 'Show1.S02E01.252-GRP_0': ('', '')},
                         {_r['name']: (_r['snatched'], _r['if_wanted'] or _r['ignored']) for _r in data['rows']})
        self.assertEqual((3, 3), (data['total'], data['total_all']))
        rows = {_r['name']: _r for _r in data['rows']}
        row = rows['Show1.S01E01.251-GRP_2']
        self.assertIn('<a class="cache-snatched-note" href="/history/" tabindex="-1">snatched 2 h ago</a>',
                      Cache.row_html(row, ''))
        self.assertNotIn('cache-ignored', Cache.row_html(row, ''))
        self.assertEqual('', rows['Show1.S03E01.253-GRP_1']['pick'])
        self.assertIn('rejected: ignore word GRP_1', Cache.row_html(rows['Show1.S03E01.253-GRP_1'], ''))


class CacheReasonTest(CachePageBase):
    """ the first reason a search would not pick a release, in the order a search checks them """

    def setUp(self):
        super(CacheReasonTest, self).setUp()
        import sickgear
        self.use_failed = sickgear.USE_FAILED_DOWNLOADS

    def tearDown(self):
        import sickgear
        sickgear.USE_FAILED_DOWNLOADS = self.use_failed
        super(CacheReasonTest, self).tearDown()

    @staticmethod
    def show(**kwargs):
        from sickgear.common import Quality
        return CacheIgnoredTest.show(**dict(dict(
            is_anime=False, release_groups=None, upgrade_once=0,
            quality=Quality.combine_qualities([Quality.SDTV, Quality.HDTV], [Quality.HDWEBDL])), **kwargs))

    def reasons(self, rows, show_obj=None, prov_obj=None):
        # the reasons of releases of shows 1 and 3 of setUp, a show object given for each
        from unittest import mock
        from sickgear.webserve import Cache
        show_obj = show_obj or self.show()
        rows = [dict(dict(indexer=1, indexerid=1, provider='p', season=1, episodes='|1|', release_group='GRP',
                          size=100, name='Show.S01E01-GRP'), **_r) for _r in rows]
        with mock.patch.object(Cache, 'show_obj', side_effect=lambda tvid, prodid: show_obj), \
                mock.patch('sickgear.providers.get_by_id', side_effect=lambda pid: prov_obj):
            # the note of each release, a reject or a candidate not taken now, '' for one a search takes
            return [_r and _r[0] for _r in Cache.ignored(rows)]

    def test_episode_and_quality(self):
        from sickgear.common import Quality
        q = Quality
        self.assertEqual([
            '',  # wanted
            'quality not wanted (%s)' % q.get_quality_ui(q.FULLHDTV),
            'not wanted: downloaded',  # at the best quality wanted
            '',  # an upgrade
            'not wanted: downloaded',  # lower than the quality it has
            'not wanted: skipped',
            'episode not listed by TheTVDB',
            '',  # a season pack of the wanted season
            'episode not listed by TheTVDB',  # a pack of a season with no episode
            'episode not listed by TheTVDB',  # the second of two episodes
            'quality not wanted (%s)' % q.get_quality_ui(q.FULLHDTV),  # a reject before an episode not wanted
            'not wanted: upgrade only',  # a wanted episode takes an upgrade quality once it has a first quality
        ], self.reasons([
            dict(quality=q.HDTV), dict(quality=q.FULLHDTV), dict(season=2, quality=q.HDWEBDL),
            dict(season=3, quality=q.HDWEBDL), dict(season=3, quality=q.SDTV),
            dict(indexerid=3, quality=q.HDTV), dict(episodes='|5|', quality=q.HDTV),
            dict(episodes='', quality=q.HDTV), dict(season=9, episodes='', quality=q.HDTV),
            dict(season=2, episodes='|1|2|', quality=q.HDTV), dict(season=2, quality=q.FULLHDTV),
            dict(quality=q.HDWEBDL)]))

    def test_paused_show(self):
        # a release a search would take of a paused show says so; one of an episode not wanted, or a reject, says that
        # first
        from sickgear.common import Quality as Q
        paused = self.show(paused=True)
        self.assertEqual(['paused: unpause the show to search', 'not wanted: downloaded',
                          'quality not wanted (%s)' % Q.get_quality_ui(Q.FULLHDTV)], self.reasons([
            dict(quality=Q.HDTV), dict(season=2, quality=Q.HDWEBDL), dict(quality=Q.FULLHDTV)], show_obj=paused))
        # a candidate, linked to its part of the FAQ
        from unittest import mock
        from sickgear.webserve import Cache
        with mock.patch.object(Cache, 'show_obj', return_value=paused), \
                mock.patch('sickgear.providers.get_by_id', return_value=None):
            self.assertEqual([('paused: unpause the show to search', 'show-paused', False)],
                             Cache.ignored([dict(indexer=1, indexerid=1, provider='p', season=1, episodes='|1|',
                                                 release_group='GRP', size=100, name='Show.S01E01-GRP',
                                                 quality=Q.HDTV)]))

    def test_words_first_and_removed_show(self):
        import sickgear
        from sickgear.common import Quality
        words = (sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS)
        try:
            sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS = {'french'}, set()
            # a word is checked before the episode
            self.assertEqual(['ignore word FRENCH'], self.reasons(
                [dict(name='Show.S01E05.FRENCH-GRP', episodes='|5|', quality=Quality.HDTV)]))
            sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS = set(), {'720p'}
            self.assertEqual(['no required word'], self.reasons([dict(quality=Quality.HDTV)]))
            # a removed show has no episodes, its words alone decide
            from unittest import mock
            from sickgear.webserve import Cache
            with mock.patch.object(Cache, 'show_obj', return_value=None):
                self.assertEqual(['', 'no required word'], [_r and _r[0] for _r in Cache.ignored([
                    dict(indexer=1, indexerid=9, provider='p', season=1, episodes='|5|', release_group='', size=0,
                         quality=Quality.HDTV, name=_n) for _n in ('Show.S01E05.720p-GRP', 'Show.S01E05-GRP')])])
        finally:
            sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS = words

    def test_anime_provider_and_groups(self):
        import types
        from sickgear.anime import AniGroupList
        from sickgear.common import Quality
        anime_only = SimpleNamespace(anime_only=True, name='Prov')
        self.assertEqual(['provider is anime only'], self.reasons([dict(quality=Quality.HDTV)], prov_obj=anime_only))
        groups = SimpleNamespace(allowlist=['Good', 'Bad'], blocklist=['bad'])
        groups.allowed_blocked = types.MethodType(AniGroupList.allowed_blocked, groups)
        anime = self.show(is_anime=True, release_groups=groups)
        self.assertEqual(['', 'group on block list', 'group not on allow list', 'no release group'], self.reasons(
            [dict(quality=Quality.HDTV, release_group=_g) for _g in ('GOOD', 'Bad', 'other', '')],
            show_obj=anime, prov_obj=anime_only))
        groups.allowlist = []
        self.assertEqual([''], self.reasons([dict(quality=Quality.HDTV, release_group='other')], show_obj=anime))

    def test_failed(self):
        import sickgear
        from sickgear import db
        from sickgear.common import Quality
        with db.DBConnection('failed.db') as failed_db:
            for cur_release, cur_size, cur_provider in (
                    ('Show_S01E01_a_GRP', 100, 'Prov'), ('Show_S01E01_b_GRP', 0, 'Prov'),
                    ('Show_S01E01_c_GRP', 100, 'Other')):
                failed_db.action('INSERT INTO failed (release, size, provider) VALUES (?, ?, ?)',
                                 [cur_release, cur_size, cur_provider])
        prov = SimpleNamespace(anime_only=False, name='prov')
        rows = [dict(quality=Quality.HDTV, name=_n, size=_s) for _n, _s in (
            ('Show.S01E01.a-GRP', 100), ('Show.S01E01.a-GRP', 200), ('Show.S01E01.a-GRP', 0),
            ('Show.S01E01.b-GRP', 300), ('Show.S01E01.c-GRP', 100))]
        sickgear.USE_FAILED_DOWNLOADS = False
        self.assertEqual([''] * 5, self.reasons(rows, prov_obj=prov))
        # by name and size at the provider, a failed download of no size, or a release of no size, by name alone
        sickgear.USE_FAILED_DOWNLOADS = True
        self.assertEqual(['on failed downloads', '', 'on failed downloads', 'on failed downloads', ''],
                         self.reasons(rows, prov_obj=prov))

    def test_failed_snatch(self):
        # a release snatched before is noted as snatched, unless its download failed, then it is a reject
        import datetime
        import sickgear
        from sickgear import common, db
        from sickgear.common import Quality
        when = (datetime.datetime.now() - datetime.timedelta(hours=2)).strftime('%Y%m%d%H%M%S')
        with db.DBConnection() as my_db:
            for cur_resource in ('Show.S01E01.a-GRP', 'Show.S01E01.b-GRP'):
                my_db.action('INSERT INTO history (action, date, showid, season, episode, quality, resource, provider,'
                             ' version, indexer, hide) VALUES (?, ?, 1, 1, 1, 0, ?, ?, -1, 1, 0)',
                             [Quality.composite_status(common.SNATCHED, Quality.HDTV), when, cur_resource, 'prov'])
        with db.DBConnection('failed.db') as failed_db:
            failed_db.action('INSERT INTO failed (release, size, provider) VALUES (?, ?, ?)',
                             ['Show_S01E01_a_GRP', 100, 'Prov'])
        prov = SimpleNamespace(anime_only=False, name='prov')
        rows = [dict(quality=Quality.HDTV, name=_n, size=100) for _n in ('Show.S01E01.a-GRP', 'Show.S01E01.b-GRP')]
        sickgear.USE_FAILED_DOWNLOADS = True
        self.assertEqual(['on failed downloads', 'snatched 2 h ago'], self.reasons(rows, prov_obj=prov))

    def test_snatch_with_ignore_word(self):
        # a release snatched before that has an ignore word now is noted as snatched, never hidden, with the reject
        import datetime
        from unittest import mock
        import sickgear
        from sickgear import common, db
        from sickgear.common import Quality
        from sickgear.webserve import Cache
        when = (datetime.datetime.now() - datetime.timedelta(hours=2)).strftime('%Y%m%d%H%M%S')
        with db.DBConnection() as my_db:
            my_db.action('INSERT INTO history (action, date, showid, season, episode, quality, resource, provider,'
                         ' version, indexer, hide) VALUES (?, ?, 1, 1, 1, 0, ?, ?, -1, 1, 0)',
                         [Quality.composite_status(common.SNATCHED, Quality.HDTV), when, 'Show.In.Lockdown.S01E01-GRP',
                          'prov'])
        prov, show_obj = SimpleNamespace(anime_only=False, name='prov'), self.show()
        rows = [dict(indexer=1, indexerid=1, provider='p', season=1, episodes='|1|', release_group='GRP', size=100,
                     quality=Quality.HDTV, name='Show.In.Lockdown.S01E01-GRP')]
        words = sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS
        try:
            for cur_words, reject in ((set(), False), ({'lockdown'}, True)):
                sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS = cur_words, set()
                with mock.patch.object(Cache, 'show_obj', side_effect=lambda tvid, prodid: show_obj), \
                        mock.patch('sickgear.providers.get_by_id', side_effect=lambda pid: prov):
                    reason = Cache.ignored(rows)[0]
                self.assertEqual(('snatched 2 h ago', False), (reason[0], reason[2]))
                self.assertEqual(reject and ('ignore word Lockdown', 'ignore-word', True),
                                 4 < len(reason) and reason[4])
        finally:
            sickgear.IGNORE_WORDS, sickgear.REQUIRE_WORDS = words


class CachePickTest(CachePageBase):
    """ the place a search takes a release in among the releases of its episode, by the ranking of search """

    def picks(self, rows, providers=('a', 'b')):
        from unittest import mock
        from sickgear.webserve import Cache
        provs = [SimpleNamespace(get_id=lambda _p=_p: _p, is_active=lambda: True, enable_recentsearch=_p in providers)
                 for _p in ('a', 'b', 'c')]
        with db.DBConnection('snatch.db') as sg_db:
            # the episode, show 1 s1e1, holds only these releases
            sg_db.action('DELETE FROM release_cache WHERE indexerid = 1 AND season = 1')
            for cur_n, (cur_provider, cur_name, cur_quality, cur_episodes) in enumerate(rows):
                test.add_cache_row(sg_db, provider=cur_provider, name=cur_name, season=1, episodes=cur_episodes,
                                   indexer=1, indexerid=1, url='http://p/%d' % cur_n, time=self.now - 60,
                                   quality=cur_quality, release_group='GRP')
            sent = sg_db.select("SELECT * FROM release_cache_url WHERE name LIKE 'Pick.%' ORDER BY seq")
        names = {_r['seq']: _r['name'] for _r in sent}

        def places(some, lines=False):
            # the places of the releases sent, all or some, or the line of each episode
            with mock.patch.object(Cache, 'show_obj', return_value=CacheReasonTest.show()), \
                    mock.patch('sickgear.providers.sorted_sources', return_value=provs), \
                    mock.patch('sickgear.providers.get_by_id', return_value=None), \
                    mock.patch('sickgear.tvcache.proper_level', side_effect=lambda name, show_obj, log=True: (
                        False, int('PROPER' in name))):
                found = Cache.picks([_r for _r in sent if _r['name'] in some] if some else sent)
            return found[1] if lines else {names[_s]: _n for _s, _n in found[0].items()}
        return places

    def test_order(self):
        from sickgear.common import Quality as Q
        picks = self.picks([('a', 'Pick.A1', Q.SDTV, '|1|'), ('a', 'Pick.A2', Q.HDTV, '|1|'),
                            ('b', 'Pick.B1.PROPER', Q.HDTV, '|1|'), ('b', 'Pick.B2', Q.HDWEBDL, '|1|'),
                            ('c', 'Pick.C1', Q.HDWEBDL, '|1|'),  # a provider recent search does not use
                            ('a', 'Pick.A3', Q.FULLHDTV, '|1|'),  # a reject, of a quality the show does not want
                            ('a', 'Pick.Pack', Q.HDTV, '')])  # a season pack
        # the best of each provider, a later provider for a better quality only; then as if the one before failed
        expected = {'Pick.B2': 1, 'Pick.A2': 2, 'Pick.B1.PROPER': 3, 'Pick.A1': 4}
        self.assertEqual(expected, picks(None))
        # a page with one release of the episode gets the places of all of them, the same on any page
        self.assertEqual(expected, picks({'Pick.A1'}))
        # the line of the episode: its candidates, of any provider, and its 1st pick; a pack has none
        # those a search takes now and those it takes if wanted, the HD WEB-DL of an upgrade only
        self.assertEqual({(1, 1, 1, '|1|'): (3, 2, ('Pick.B2', 'b', 'GRP'))},
                         picks({'Pick.A1', 'Pick.Pack'}, lines=True))

    def test_proper_and_provider_order(self):
        from sickgear.common import Quality as Q
        # of one provider a proper first, of two at one quality the provider searched first
        picks = self.picks([('b', 'Pick.B1', Q.HDTV, '|1|'), ('b', 'Pick.B2.PROPER', Q.HDTV, '|1|'),
                            ('a', 'Pick.A1', Q.HDTV, '|1|')])
        self.assertEqual({'Pick.A1': 1, 'Pick.B2.PROPER': 2, 'Pick.B1': 3}, picks(None))

    def test_kept_ranking_needs_no_parse(self):
        from sickgear.common import Quality as Q
        picks = self.picks([('b', 'Pick.B1', Q.HDTV, '|1|'), ('b', 'Pick.B2', Q.HDTV, '|1|')])
        # the parse of the stub says neither is a proper, B1 first; the ranking kept with B2 makes it the proper
        self.assertEqual({'Pick.B1': 1, 'Pick.B2': 2}, picks(None))
        with db.DBConnection('snatch.db') as sg_db:
            # a name parsed is kept with its release, not parsed again
            self.assertEqual([(0, 0), (0, 0)], [tuple(_r) for _r in sg_db.select(
                "SELECT is_repack, properlevel FROM release_cache WHERE name LIKE 'Pick.%' ORDER BY seq")])
            sg_db.action("UPDATE release_cache SET is_repack = 0, properlevel = 1 WHERE name = 'Pick.B2'")
        self.assertEqual({'Pick.B2': 1, 'Pick.B1': 2}, picks(None))

    def test_page_rows_place(self):
        from sickgear.common import Quality as Q
        from unittest import mock
        from sickgear.webserve import Cache
        self.picks([('a', 'Pick.A%d' % _n, Q.SDTV, '|1|') for _n in range(13)])
        with db.DBConnection('snatch.db') as sg_db:
            sent = sg_db.select("SELECT * FROM release_cache_url WHERE name LIKE 'Pick.%' ORDER BY seq")
        places = {_r['seq']: _n for _n, _r in enumerate(sent, 1)}
        lines = {(1, 1, 1, '|1|'): (13, 0, ('Pick.A0', 'a', 'GRP'))}
        with mock.patch.object(Cache, 'picks', return_value=(places, lines, {})):
            rows = Cache.page_rows(sent)[0]
        self.assertEqual(['1st', '2nd', '3rd', '4th', '11th', '12th', '13th'],
                         [rows[_n]['pick'] for _n in (0, 1, 2, 3, 10, 11, 12)])
        self.assertIn('<span class="cache-pick" data-hint="the order a search takes', Cache.row_html(rows[0], ''))
        self.assertIn('>1st pick</span>', Cache.row_html(rows[0], ''))
        # of an episode not wanted now, the place it would have once wanted
        self.assertIn('once the episode is wanted">would be 1st pick</span>',
                      Cache.row_html(dict(rows[0], if_wanted='not wanted: downloaded'), ''))
        # of a paused show, the place it would have once unpaused
        self.assertIn('once the show is unpaused">would be 1st pick</span>',
                      Cache.row_html(dict(rows[0], if_wanted='paused: unpause the show to search'), ''))
        self.assertIn('<a class="cache-wanted-note" href="x" target="_blank" rel="noopener noreferrer" tabindex="-1">'
                      'not wanted: downloaded</a>',
                      Cache.row_html(dict(rows[0], if_wanted='not wanted: downloaded', ignored_link='x'), ''))
        # the release cell holds the place as a number, the column sorts by it, and the name it filters by
        self.assertEqual([1, 11], [rows[_n]['place'] for _n in (0, 10)])
        self.assertIn('<td class="col-name-cache" data-text="Pick.A10" data-pick="11">', Cache.row_html(rows[10], ''))
        self.assertEqual((13, 'Pick.A0 (a)'), (rows[5]['cands'], rows[5]['first']))
        self.assertIn(' data-cands="13" data-cands-if="0" data-first="Pick.A0 (a)" data-first-short="GRP (a)">',
                      Cache.row_html(rows[5], ''))


class CacheSnatchedPlaceTest(CachePageBase):
    """ a snatched release says its place at the time of the snatch, and how many better came after it """

    def test_place_then(self):
        import datetime
        from unittest import mock
        from sickgear import common
        from sickgear.common import Quality as Q
        from sickgear.webserve import Cache
        provs = [SimpleNamespace(get_id=lambda _p=_p: _p, is_active=lambda: True, enable_recentsearch=True)
                 for _p in ('a', 'b')]
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.action('DELETE FROM release_cache WHERE indexerid = 1 AND season = 1')
            # two of SD and HD TV before the snatches, two of a better quality after them
            for cur_n, (cur_provider, cur_name, cur_quality, cur_hours) in enumerate((
                    ('a', 'Pick.A0', Q.SDTV, 30), ('a', 'Pick.A1', Q.HDTV, 20), ('b', 'Pick.B2', Q.HDWEBDL, 10),
                    ('a', 'Pick.A4', Q.HDWEBDL, 9))):
                test.add_cache_row(sg_db, provider=cur_provider, name=cur_name, season=1, episodes='|1|', indexer=1,
                                   indexerid=1, url='http://s/%d' % cur_n, time=self.now - cur_hours * 3600,
                                   quality=cur_quality, release_group='GRP')
            sent = sg_db.select("SELECT * FROM release_cache_url WHERE name LIKE 'Pick.%' ORDER BY seq")
        # history keeps the local time of a snatch
        when = (datetime.datetime.fromtimestamp(self.now) - datetime.timedelta(hours=16)).strftime('%Y%m%d%H%M%S')
        with db.DBConnection() as my_db:
            for cur_name in ('Pick.A1', 'Pick.A0'):
                my_db.action('INSERT INTO history (action, date, showid, season, episode, quality, resource, provider,'
                             ' version, indexer, hide) VALUES (?, ?, 1, 1, 1, 0, ?, ?, -1, 1, 0)',
                             [Q.composite_status(common.SNATCHED, Q.HDTV), when, cur_name, 'a'])
        with mock.patch.object(Cache, 'show_obj', return_value=CacheReasonTest.show(unique_name='Show One')), \
                mock.patch('sickgear.providers.sorted_sources', return_value=provs), \
                mock.patch('sickgear.providers.get_by_id', return_value=None), \
                mock.patch('sickgear.tvcache.proper_level', return_value=(False, 0)):
            out = Cache.page_rows(sent)[0]
        rows = {_r['name']: (_r['pick'], _r['snatched']) for _r in out}
        # now A4 then B2 rank first; at the time of the snatches only A1 and A0 were in the cache
        self.assertEqual({'Pick.A4': ('1st', ''), 'Pick.B2': ('2nd', ''),
                          'Pick.A1': ('3rd', 'snatched 16 h ago, 1st pick then, 2 better came after'),
                          'Pick.A0': ('4th', 'snatched 16 h ago, 2nd pick then, 2 better came after')}, rows)
        # the snatched note says the place now too, there is no pick span of its own
        html = Cache.row_html([_r for _r in out if 'Pick.A1' == _r['name']][0], '')
        self.assertIn('>snatched 16 h ago, 1st pick then, 2 better came after, now 3rd pick</a>', html)
        self.assertNotIn('class="cache-pick"', html)
        # with nothing better after, the place then alone
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.action("DELETE FROM release_cache WHERE name IN ('Pick.B2', 'Pick.A4')")
        with mock.patch.object(Cache, 'show_obj', return_value=CacheReasonTest.show(unique_name='Show One')), \
                mock.patch('sickgear.providers.sorted_sources', return_value=provs), \
                mock.patch('sickgear.providers.get_by_id', return_value=None), \
                mock.patch('sickgear.tvcache.proper_level', return_value=(False, 0)):
            rows = {_r['name']: _r['snatched'] for _r in Cache.page_rows(sent[:2])[0]}
        self.assertEqual({'Pick.A0': 'snatched 16 h ago, 2nd pick then', 'Pick.A1': 'snatched 16 h ago, 1st pick then'},
                         rows)


class SearchRankingSharedTest(unittest.TestCase):
    """ the ranking the cache page uses is that of search, which is unchanged """

    def test_best_candidate_and_log(self):
        from unittest import mock
        from sickgear import search
        from sickgear.common import Quality as Q

        def result(name, quality, properlevel=0, is_repack=False, group='GRP'):
            return SimpleNamespace(name=name, quality=quality, properlevel=properlevel, is_repack=is_repack,
                                   release_group=group)
        cases = [
            (result('a', Q.SDTV), result('b', Q.HDTV), 'b'), (result('a', Q.HDTV), result('b', Q.SDTV), 'a'),
            (result('a', Q.HDTV), result('b', Q.UNKNOWN), 'a'), (None, result('b', Q.UNKNOWN), 'b'),
            (result('a', Q.HDTV), result('b', Q.HDTV, 1), 'b'),
            (result('a', Q.HDTV), result('b', Q.HDTV, 1, True, 'OTHER'), 'a'),
            (result('a.xvid', Q.HDTV), result('b.x264', Q.HDTV), 'b.x264'),
            (result('a.x264', Q.HDTV), result('b.hevc', Q.HDTV), 'b.hevc'),
            (result('a.INTERNAL', Q.HDTV), result('b', Q.HDTV), 'b'), (result('a', Q.HDTV), result('b', Q.HDTV), 'a')]
        for cur_best, cur_result, cur_name in cases:
            # the quality of each release and a preference are at debug
            with mock.patch.object(search.logger, 'log') as log, mock.patch.object(search.logger, 'debug') as debug:
                self.assertEqual(cur_name, search.best_candidate(cur_best, cur_result).name)
                lines = log.call_count + debug.call_count
            with mock.patch.object(search.logger, 'log') as log, mock.patch.object(search.logger, 'debug') as debug:
                self.assertEqual(cur_name, search.best_candidate(cur_best, cur_result, log=False).name)
                self.assertEqual(0, log.call_count + debug.call_count)
            self.assertTrue(lines)

    def test_better_than_found(self):
        from sickgear.search import better_than_found
        from sickgear.common import Quality as Q
        # as the check of search_for_needed_episodes was: found and best.quality <= found.quality skips
        for cur_best, cur_found in ((Q.HDTV, None), (Q.HDTV, Q.SDTV), (Q.HDTV, Q.HDTV), (Q.SDTV, Q.HDTV)):
            best, found = SimpleNamespace(quality=cur_best), cur_found and SimpleNamespace(quality=cur_found)
            self.assertEqual(not (found and best.quality <= found.quality), better_than_found(best, found))


class GoneProviderImageTest(unittest.TestCase):
    """ a provider that is gone has no object, the Cache page finds its image by its id or by its kind """

    def test_image_of_id_or_kind(self):
        from sickgear.providers.generic import GenericProvider
        self.assertEqual('nzbs_in.png', GenericProvider.image_name_of('nzbs_in'))
        self.assertEqual('nzbs_in.png', GenericProvider.image_name_of('nzbs_in', 'torrent'))
        self.assertEqual('torrent.png', GenericProvider.image_name_of('gone_tracker', 'torrent'))
        self.assertEqual('newznab.png', GenericProvider.image_name_of('gone_indexer'))
        self.assertEqual('newznab.png', GenericProvider.image_name_of('gone_indexer', 'newznab'))


class LinkForDisplayTest(unittest.TestCase):
    """ a page shows the form of a link, each key or login of the settings as a placeholder """

    def setUp(self):
        import sickgear
        self.org = sickgear.GenericProvider.dedupe_auths
        sickgear.GenericProvider.dedupe_auths = staticmethod(lambda keys=False: ['K3secretToken', '827'])

    def tearDown(self):
        import sickgear
        sickgear.GenericProvider.dedupe_auths = self.org

    def test_logins_read_once(self):
        import sickgear
        from sickgear.tvcache import links_for_display
        calls = []
        sickgear.GenericProvider.dedupe_auths = staticmethod(lambda keys=False: calls.append(1) or ['K3secretToken'])
        urls = ['https://x.example/a?r=K3secretToken', 'https://x.example/b/K3secretToken.nzb'] * 50
        self.assertEqual(['https://x.example/a?r={r}', 'https://x.example/b/{secret}.nzb'] * 50,
                         links_for_display(urls))
        self.assertEqual(1, len(calls))

    def test_placeholders(self):
        for cur_url, cur_want in (
                (LINKS['nzbgeek'][0],
                 'https://api.nzbgeek.info/api?t=get&id=1b073c368341e3e2a4e88da69ab063f1&apikey={apikey}'),
                ('https://api.althub.co.za/getnzb/af24.nzb&i=827&r=K3secretToken',
                 'https://api.althub.co.za/getnzb/af24.nzb&i={i}&r={r}'),
                ('https://api.nzb.life/getnzb/0f1e.nzb&i=382469&r=abc',
                 'https://api.nzb.life/getnzb/0f1e.nzb&i={i}&r={r}'),
                ('https://x.example/rss?uid=7&user=bob&id=5', 'https://x.example/rss?uid={uid}&user={user}&id=5'),
                ('https://x.example/f/827/s827.torrent', 'https://x.example/f/{secret}/s827.torrent'),
                ('https://broadcasthe.net/torrents.php?action=download&id=2300105&authkey=A1A1A1&torrent_pass=P1P1P1',
                 'https://broadcasthe.net/torrents.php?action=download&id=2300105&authkey={authkey}'
                 '&torrent_pass={torrent_pass}'),
                ('https://site.example/torrents/download/18270', 'https://site.example/torrents/download/18270'),
                # the trackers of a magnet link are one placeholder
                ('magnet:?xt=urn:btih:ABC&dn=Show.S01E01&tr=udp%3A%2F%2Fa%3A80&tr=udp%3A%2F%2Fb%3A80',
                 'magnet:?xt=urn:btih:ABC&dn=Show.S01E01&tr={trackers}')):
            self.assertEqual(cur_want, link_for_display(cur_url))


class GitHandOverTest(unittest.TestCase):
    """ a git checkout outside SickGear to a version with no snatch.db fills provider_cache by the hook it wrote """

    def test_checkout(self):
        import os
        import shutil
        import sqlite3
        import subprocess
        import tempfile
        import sickgear
        from sickgear import tvcache
        if not shutil.which('git'):
            self.skipTest('no git')
        base = tempfile.mkdtemp()
        prog, data = os.path.join(base, 'prog'), os.path.join(base, 'data')
        old_dirs = sickgear.PROG_DIR, sickgear.DATA_DIR

        def git(*args, cwd=prog):
            return subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *args], cwd=cwd,
                                  capture_output=True, text=True)

        def old_urls():
            with sqlite3.connect(os.path.join(data, 'cache.db')) as c:
                return sorted(r[0] for r in c.execute('SELECT url FROM provider_cache'))
        try:
            os.makedirs(os.path.join(prog, 'sickgear', 'databases'))
            os.makedirs(data)
            git('init', '-q')
            with open(os.path.join(prog, 'sickgear', 'databases', 'snatch_db.py'), 'w') as fh:
                fh.write('# new')
            git('add', '-A')
            git('commit', '-q', '-m', 'new')
            git('branch', 'new')
            git('checkout', '-q', '-b', 'old')
            git('rm', '-q', 'sickgear/databases/snatch_db.py')
            git('commit', '-q', '-m', 'old')
            git('checkout', '-q', 'new')
            with sqlite3.connect(os.path.join(data, 'snatch.db')) as c:
                c.executescript(
                    'CREATE TABLE release_cache(id INTEGER PRIMARY KEY, provider TEXT, name TEXT, link_id INTEGER,'
                    ' link TEXT, time NUMERIC);'
                    'CREATE TABLE release_link(link_id INTEGER PRIMARY KEY, provider TEXT, prefix TEXT, suffix TEXT);'
                    "CREATE VIEW release_cache_url AS SELECT c.*, COALESCE(l.prefix, '') || c.link"
                    " || COALESCE(l.suffix, '') AS url FROM release_cache c LEFT JOIN release_link l"
                    ' ON l.link_id = c.link_id;'
                    "INSERT INTO release_link VALUES (1, 'p', 'https://x/api?id=', '&apikey=K');"
                    "INSERT INTO release_cache VALUES (1, 'p', 'S01E01', 1, 'abc', 5),"
                    " (2, 'p', 'S01E02', 0, 'http://y', 6);")
            with sqlite3.connect(os.path.join(data, 'cache.db')) as c:
                c.execute('CREATE TABLE provider_cache (provider TEXT, name TEXT, url TEXT UNIQUE, time NUMERIC)')
            sickgear.PROG_DIR, sickgear.DATA_DIR = prog, data
            tvcache.install_git_handover()
            git('checkout', '-q', 'new')
            self.assertEqual([], old_urls())
            git('checkout', '-q', 'old')
            self.assertEqual(['http://y', 'https://x/api?id=abc&apikey=K'], old_urls())
        finally:
            sickgear.PROG_DIR, sickgear.DATA_DIR = old_dirs
            shutil.rmtree(base, ignore_errors=True)


class CacheLinkEndpointTest(ImportProviderCacheTest):
    """ the copy button endpoint gives a whole link only for a post with a 64 bit id, anything else is refused """

    def call(self, method='POST', **kwargs):
        import types
        from sickgear.webserve import Cache
        handler = types.SimpleNamespace(request=types.SimpleNamespace(method=method), status=200,
                                        set_header=lambda *a: None)
        handler.set_status = lambda code: setattr(handler, 'status', code)
        url = json.loads(Cache.link(handler, **kwargs))['url']
        return handler.status, url, handler

    def test_link(self):
        self.old_rows(LINKS['nzbgeek'][:1])
        import_provider_cache()
        rid = str(release_id(LINKS['nzbgeek'][0]))
        self.assertEqual(LINKS['nzbgeek'][0], self.call(rid=rid)[1])
        self.assertEqual((200, ''), self.call(rid='1')[:2])  # no such release
        for cur_kw in ({'rid': rid, 'method': 'GET'}, {'rid': rid, 'x': '1'}, {}, {'rid': '1 OR 1=1'},
                       {'rid': '1e5'}, {'rid': ' 1'}, {'rid': '9223372036854775808'}, {'rid': '-' + '9' * 20},
                       {'rid': ['1', '2']}, {'rid': '0x10'}):
            self.assertEqual((400, ''), self.call(**cur_kw)[:2], cur_kw)


class SnatchCacheSinceTest(ImportProviderCacheTest):
    """ the time the snatch cache began is its oldest release when first noted, it stays after, and goes when off """

    def setUp(self):
        super(SnatchCacheSinceTest, self).setUp()
        import sickgear
        self.org = sickgear.SNATCH_CACHE_DAYS, sickgear.SNATCH_CACHE_SINCE
        sickgear.SNATCH_CACHE_DAYS, sickgear.SNATCH_CACHE_SINCE = 7, 0

    def tearDown(self):
        import sickgear
        sickgear.SNATCH_CACHE_DAYS, sickgear.SNATCH_CACHE_SINCE = self.org
        super(SnatchCacheSinceTest, self).tearDown()

    def test_since(self):
        import sickgear
        from sickgear.tvcache import note_snatch_cache_since
        self.assertFalse(note_snatch_cache_since())  # nothing kept yet
        self.assertEqual(0, sickgear.SNATCH_CACHE_SINCE)
        self.old_rows(LINKS['nzbgeek'])
        import_provider_cache()
        with db.DBConnection('snatch.db') as sg_db:
            oldest = sg_db.select('SELECT MIN(time) AS t FROM release_cache')[0]['t']
        self.assertTrue(oldest)
        self.assertTrue(note_snatch_cache_since())
        self.assertEqual(oldest, sickgear.SNATCH_CACHE_SINCE)
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.action('UPDATE release_cache SET time = time + 1000')  # the oldest falls off
        self.assertFalse(note_snatch_cache_since())
        self.assertEqual(oldest, sickgear.SNATCH_CACHE_SINCE)
        sickgear.SNATCH_CACHE_DAYS = 0
        self.assertTrue(note_snatch_cache_since())
        self.assertEqual(0, sickgear.SNATCH_CACHE_SINCE)


class ClearUnusedProvidersTest(ImportProviderCacheTest):
    """ a provider turned off keeps its releases for the days of the snatch cache, a removed one loses them """

    def test_turned_off_keeps_releases(self):
        import time
        from types import SimpleNamespace
        from unittest import mock

        import sickgear
        from sickgear import helpers

        now = int(time.time())
        with db.DBConnection('snatch.db') as sg_db:
            for cur_id, (cur_provider, cur_age) in enumerate((('on', 1), ('off', 1), ('off', 9), ('gone', 1)), 1):
                sg_db.action('INSERT INTO release_cache (id, provider, name, link_id, link, time) VALUES (?,?,?,0,?,?)',
                             [cur_id, ReleaseProviders.get_id(sg_db, cur_provider), 'Show.S01E0%d' % cur_id,
                              'u%d' % cur_id, now - cur_age * 86400])

        def source(provider_id, active):
            return SimpleNamespace(cache=SimpleNamespace(providerID=provider_id), is_active=lambda: active)

        def left():
            with db.DBConnection('snatch.db') as sg_db:
                return sorted((r['provider'], r['id'])
                              for r in sg_db.select('SELECT provider, id FROM release_cache_url'))

        days = sickgear.SNATCH_CACHE_DAYS
        try:
            with mock.patch.object(sickgear.providers, 'sorted_sources',
                                   return_value=[source('on', True), source('off', False)]):
                sickgear.SNATCH_CACHE_DAYS = 7
                helpers.clear_unused_providers()
                # the removed provider and the old release of the one turned off go
                self.assertEqual([('off', 2), ('on', 1)], left())
                # with the snatch cache off, a provider turned off loses its releases
                sickgear.SNATCH_CACHE_DAYS = 0
                helpers.clear_unused_providers()
                self.assertEqual([('on', 1)], left())
        finally:
            sickgear.SNATCH_CACHE_DAYS = days


class BackupSnatchDbTest(test.SickbeardTestDBCase):
    """ snatch.db is in the nightly db backup unless backup_db_snatch is off """

    def run_backup(self, on):
        import os
        import shutil
        import tempfile
        import sickgear
        target = tempfile.mkdtemp()
        old = sickgear.BACKUP_DB_SNATCH
        sickgear.BACKUP_DB_SNATCH = on
        try:
            with db.DBConnection('cache.db') as sg_db:
                sg_db.action("DELETE FROM lastUpdate WHERE provider = 'sickgear_db_backup'")
            self.assertTrue(db.backup_all_dbs(target, compress=False)[0])
            return sorted(f.split('_')[0] for f in os.listdir(target))
        finally:
            sickgear.BACKUP_DB_SNATCH = old
            shutil.rmtree(target, ignore_errors=True)

    def test_on_and_off(self):
        self.assertEqual(['cache', 'failed', 'sickbeard', 'snatch'], self.run_backup(True))
        self.assertEqual(['cache', 'failed', 'sickbeard'], self.run_backup(False))


if '__main__' == __name__:
    unittest.main()
