import json
import os
import unittest

import test_lib as test  # must be before import sickgear

from sickgear import db
from sickgear.databases import snatch_db
from sickgear.tvcache import ReleaseLinks, ReleaseProviders, ReleaseTrackers, export_provider_cache, \
    import_provider_cache, link_for_display, release_id, split_link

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


# the layout of a version 1 snatch.db before release_provider and seq
OLD_LAYOUT = [
    'CREATE TABLE release_cache(id INTEGER PRIMARY KEY, provider TEXT, name TEXT, season NUMERIC, episodes TEXT,'
    ' indexer NUMERIC, indexerid NUMERIC, link_id INTEGER, link TEXT, trackers TEXT, time NUMERIC, quality TEXT,'
    ' release_group TEXT, version NUMERIC, size INTEGER, uid TEXT)',
    'CREATE INDEX idx_release_cache_show ON release_cache (provider, indexer, indexerid, season)',
    'CREATE TABLE release_link(link_id INTEGER PRIMARY KEY, provider TEXT, prefix TEXT, suffix TEXT,'
    ' UNIQUE (provider, prefix, suffix))',
    'CREATE TABLE release_tracker(provider TEXT, code TEXT, url TEXT, PRIMARY KEY (provider, code),'
    ' UNIQUE (provider, url))',
    'CREATE VIEW release_cache_url AS SELECT c.*,'
    " COALESCE(l.prefix, '') || c.link || COALESCE(l.suffix, '')"
    " || COALESCE((WITH RECURSIVE k(i, u) AS (SELECT 0, '' UNION ALL SELECT i + 2, u || '&tr=' ||"
    ' (SELECT t.url FROM release_tracker t WHERE t.provider = c.provider'
    ' AND t.code = substr(c.trackers, i + 1, 2))'
    " FROM k WHERE i < length(c.trackers)) SELECT u FROM k ORDER BY i DESC LIMIT 1), '') AS url"
    ' FROM release_cache c LEFT JOIN release_link l ON l.link_id = c.link_id']


class SnatchLayoutTest(test.SickbeardTestDBCase):
    """ a provider is kept as its pid, rows in time order by seq; a version 1 db of the older layout is rebuilt once """

    def setUp(self):
        super(SnatchLayoutTest, self).setUp()
        ReleaseProviders.reset()
        ReleaseLinks.reset()
        ReleaseTrackers.reset()

    @staticmethod
    def old_db():
        # rows added out of time order, a link pattern and trackers each of a provider
        with db.DBConnection('snatch.db') as sg_db:
            sg_db.mass_action([['DROP VIEW release_cache_url']] + [
                ['DROP TABLE %s' % _t] for _t in ('release_cache', 'release_link', 'release_tracker',
                                                  'release_provider')] + [[_s] for _s in OLD_LAYOUT])
            sg_db.mass_action([
                ["INSERT INTO release_link VALUES (7, 'nzb', 'https://nzb.example/get/', '.nzb')"],
                ["INSERT INTO release_tracker VALUES ('tor', '00', 'udp://one:80'), ('tor', '01', 'udp://two:80')"]]
                + [['INSERT INTO release_cache (id, provider, name, season, episodes, indexer, indexerid, link_id,'
                    ' link, trackers, time) VALUES (?,?,?,1,?,1,1,?,?,?,?)',
                    [cur_id, cur_p, 'Show.S01E%02d' % cur_id, '|%d|' % cur_id, *cur_link, cur_time]]
                   for cur_id, cur_p, cur_link, cur_time in (
                       (50, 'nzb', (7, 'a', None), 300), (-9, 'tor', (0, 'magnet:?xt=urn:btih:b', '0100'), 100),
                       (20, 'nzb', (0, 'https://other/c', None), 200),
                       (10, 'tor', (0, 'magnet:?xt=urn:btih:d', '00'), 300))])

    @staticmethod
    def state():
        with db.DBConnection('snatch.db') as sg_db:
            return ([tuple(_r) for _r in sg_db.select(
                'SELECT id, provider, url, time FROM release_cache_url ORDER BY id')],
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
            for cur_table in ('release_cache', 'release_link', 'release_tracker'):
                self.assertEqual({'integer'}, {_r['t'] for _r in sg_db.select(
                    f'SELECT typeof(provider) AS t FROM {cur_table}')}, cur_table)
            self.assertFalse(sg_db.select("SELECT name FROM sqlite_master WHERE name LIKE '%old%'"))
        # the view gives the same links and providers back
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
                ['INSERT INTO release_cache (id, provider, name, link_id, link, trackers)'
                 " VALUES (1, ?, 'n', 1, 'x', '00')", [has]]])
            snatch_db.update_layout(sg_db)
            self.assertEqual([1], [_r[0] for _r in sg_db.select('SELECT link_id FROM release_link')])
            # a tracker no release uses stays while its provider has releases, a new code is given by the count
            self.assertEqual(['00', '01'], [_r[0] for _r in sg_db.select(
                'SELECT code FROM release_tracker ORDER BY code')])
            self.assertEqual({has}, {_r[0] for _r in sg_db.select('SELECT provider FROM release_tracker')})

    def test_page_rows_as_before(self):
        from types import SimpleNamespace
        from unittest import mock
        from sickgear import tvcache, webserve
        with db.DBConnection('snatch.db') as sg_db:
            for cur_n in range(12):
                test.add_cache_row(sg_db, provider=('a', 'b', 'b', 'c')[cur_n % 4], name='Show.S01E%02d' % cur_n,
                                   season=1, episodes='|%d|' % cur_n, indexer=1, indexerid=1,
                                   url='http://x/%d' % cur_n, time=1000 + cur_n)
            # the queries of the page before seq
            old_rows = [str(_r['id']) for _r in sg_db.select(
                'SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY provider ORDER BY time DESC) AS row_num'
                ' FROM release_cache_url) WHERE row_num <= ? ORDER BY time DESC', [2])]
            old_providers = [tuple(_r) for _r in sg_db.select(
                'SELECT provider, COUNT(*) AS n, MIN(time) AS oldest FROM release_cache_url'
                ' GROUP BY provider ORDER BY n DESC, provider')]
        with mock.patch.object(webserve, 'PageTemplate') as page, \
                mock.patch.object(tvcache, 'note_snatch_cache_since', return_value=False):
            webserve.Cache.index(SimpleNamespace(shown=2))
        t = page.return_value
        self.assertEqual(old_rows, [_r['id'] for _r in t.cacheResults])
        self.assertEqual(old_providers, sorted(((_p['provider'], _p['n'], _p['oldest']) for _p in t.cache_providers),
                                               key=lambda _p: (-_p[1], _p[0])))
        self.assertEqual({'a': 1008, 'b': 1010, 'c': 1011}, {_p['provider']: _p['newest'] for _p in t.cache_providers})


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
                ('https://site.example/torrents/download/18270', 'https://site.example/torrents/download/18270')):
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
