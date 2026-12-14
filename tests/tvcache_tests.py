import time
import types
import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

import sickgear
from sickgear import tvcache


class CacheLogTest(test.SickbeardTestDBCase):
    """a release still in the feed when the cache is updated is not logged as added again"""

    def setUp(self):
        super(CacheLogTest, self).setUp()
        self.cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'testprovider'))
        self.parsed = types.SimpleNamespace(
            season_number=1, episode_numbers=[1], quality=1, release_group='GRP', version=-1, is_anime=False,
            extra_info_no_name=lambda: 'REPACK', show_obj=types.SimpleNamespace(prodid=1, tvid=1))
        with self.cache.get_snatch_db() as sg_db:
            test.add_cache_row(sg_db, provider='testprovider', name='Show.S01E01.720p-GRP', season=1, episodes='|1|',
                               indexerid=1, url='http://x/1', time=0, quality=1)

    def add(self, name):
        with mock.patch.object(tvcache.logger, 'debug') as debug:
            sql = self.cache.add_cache_entry(name, 'http://x/%s' % name, parse_result=self.parsed)
        return sql, [c.args[0] for c in debug.call_args_list]

    def test_known_name_not_logged(self):
        self.cache.clear_cache(note_names=True)
        sql, logged = self.add('Show.S01E01.720p-GRP')
        self.assertTrue(sql)
        self.assertEqual([], logged)

    def test_new_name_logged(self):
        self.cache.clear_cache(note_names=True)
        sql, logged = self.add('Show.S01E02.720p-GRP')
        self.assertTrue(sql)
        self.assertEqual(['Add to cache: [Show.S01E02.720p-GRP]'], logged)

    def test_names_forgotten_after_update(self):
        self.cache.clear_cache(note_names=True)
        self.cache.names_before = set()  # as at the end of an update of the cache
        _, logged = self.add('Show.S01E01.720p-GRP')
        self.assertEqual(['Add to cache: [Show.S01E01.720p-GRP]'], logged)

    def update(self, data):
        with mock.patch.object(self.cache, 'check_auth'), mock.patch.object(self.cache, 'set_last_update'), \
                mock.patch.object(self.cache, 'should_update', return_value=True), \
                mock.patch.object(self.cache, '_cache_data', return_value=data), \
                mock.patch.object(self.cache, '_title_and_url', side_effect=lambda name: (name, 'http://x/%s' % name)), \
                mock.patch.object(self.cache, 'parse_item', side_effect=lambda name, url, **kw: self.add(name)[0]), \
                mock.patch.object(tvcache.logger, 'log') as log, mock.patch.object(tvcache.logger, 'warning') as warn:
            self.cache.update_cache()
        return [c.args[0] for c in log.call_args_list + warn.call_args_list if 'Recent search' in c.args[0]]

    def test_update_logs_new_names(self):
        # one line each update, the names it reads and the names new to the cache
        self.assertEqual(['Recent search found 1 new for shows in the list, of 2 releases read'],
                         self.update(['Show.S01E01.720p-GRP', 'Show.S01E02.720p-GRP']))
        self.assertEqual(0, self.cache.names_new)

    def test_update_logs_rejects(self):
        # the rejects of the pages are on the one line, and gone for the next update
        self.cache.provider.cache_rejects = '2 <min seeders'
        self.assertEqual(['Recent search found 1 new for shows in the list, of 1 release read'
                          ' (rejects: 2 <min seeders)'], self.update(['Show.S01E02.720p-GRP']))
        self.assertEqual('', self.cache.provider.cache_rejects)

    def test_update_logs_nothing_read(self):
        # a provider that gives nothing is a warning
        self.assertEqual(['Recent search read no releases'], self.update(None))

    def test_ranking_kept(self):
        # the repack and proper level of the name, as a search of the cache ranks it, kept with the release
        self.cache.clear_cache()
        sql, _ = self.add('Show.S01E03.REPACK.720p-GRP')
        self.assertEqual((1, 1), tuple(sql[1][-2:]))

    def test_search_clear_does_not_note_names(self):
        self.cache.clear_cache()
        _, logged = self.add('Show.S01E01.720p-GRP')
        self.assertEqual(['Add to cache: [Show.S01E01.720p-GRP]'], logged)


class SnatchCacheTest(test.SickbeardTestDBCase):
    """with the snatch cache on, a release stays its days through updates and is not parsed again, an older one goes"""

    def setUp(self):
        super(SnatchCacheTest, self).setUp()
        self.days = sickgear.SNATCH_CACHE_DAYS
        self.cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'p'))
        now = int(time.time())
        with self.cache.get_snatch_db() as sg_db:
            for cur_name, cur_time in (('Show.S01E01.720p-GRP', now - 3600), ('Show.S01E02.720p-GRP', now - 9 * 86400)):
                test.add_cache_row(sg_db, provider='p', name=cur_name, season=1, episodes='|1|', indexerid=1,
                                   url=cur_name, time=cur_time)

    def tearDown(self):
        sickgear.SNATCH_CACHE_DAYS = self.days
        super(SnatchCacheTest, self).tearDown()

    def names(self):
        with self.cache.get_snatch_db() as sg_db:
            return sorted(r['name'] for r in sg_db.select('SELECT name FROM release_cache_url WHERE provider = ?',
                                                            ['p']))

    def test_keeps_its_days(self):
        sickgear.SNATCH_CACHE_DAYS = 7
        self.cache.clear_cache(note_names=True)
        self.assertEqual(['Show.S01E01.720p-GRP'], self.names())
        self.assertEqual({'Show.S01E01.720p-GRP': {tvcache.release_id('Show.S01E01.720p-GRP')}},
                         self.cache.names_kept)
        # a kept release still in the feed is not parsed and added again
        with mock.patch.object(tvcache, 'NameParser') as parser:
            self.assertIsNone(self.cache.add_cache_entry('Show.S01E01.720p-GRP', 'Show.S01E01.720p-GRP'))
        parser.assert_not_called()

    def test_search_clear_keeps_its_days(self):
        sickgear.SNATCH_CACHE_DAYS = 7
        self.cache.clear_cache()
        self.assertEqual(['Show.S01E01.720p-GRP'], self.names())

    def test_off_clears_all_once_used(self):
        sickgear.SNATCH_CACHE_DAYS = 0
        self.cache._set_last_search()
        self.cache.clear_cache(note_names=True)
        self.assertEqual([], self.names())
        self.assertEqual({}, self.cache.names_kept)


class SnatchCacheMoreTest(SnatchCacheTest):

    def test_provider_search_does_not_read_kept(self):
        sickgear.SNATCH_CACHE_DAYS = 7
        self.assertEqual([], self.cache.search_cache(mock.MagicMock()))

    def test_new_link_of_kept_name_updates_row(self):
        sickgear.SNATCH_CACHE_DAYS = 7
        self.cache.clear_cache(note_names=True)
        sql = self.cache.add_cache_entry('Show.S01E01.720p-GRP', 'http://new')
        self.assertTrue(sql[0].startswith('UPDATE OR IGNORE release_cache SET id'))
        with self.cache.get_snatch_db() as sg_db:
            sg_db.mass_action([sql])
            rows = sg_db.select('SELECT url FROM release_cache_url WHERE name = ?', ['Show.S01E01.720p-GRP'])
        self.assertEqual(['http://new'], [r['url'] for r in rows])

    def test_new_link_taken_by_another_row_is_ignored(self):
        sickgear.SNATCH_CACHE_DAYS = 7
        self.cache.clear_cache(note_names=True)
        with self.cache.get_snatch_db() as sg_db:
            test.add_cache_row(sg_db, provider='q', name='Other', season=1, episodes='|1|', indexerid=1,
                               url='http://taken', time=int(time.time()))
            sg_db.mass_action([self.cache.add_cache_entry('Show.S01E01.720p-GRP', 'http://taken')])
            urls = [r['url'] for r in sg_db.select('SELECT url FROM release_cache_url WHERE provider = ?', ['p'])]
        self.assertEqual(['Show.S01E01.720p-GRP'], urls)

    def test_name_kept_at_several_links_is_left(self):
        sickgear.SNATCH_CACHE_DAYS = 7
        with self.cache.get_snatch_db() as sg_db:
            test.add_cache_row(sg_db, provider='p', name='Show.S01E01.720p-GRP', season=1, episodes='|1|',
                               indexerid=1, url='http://second', time=int(time.time()))
        self.cache.clear_cache(note_names=True)
        self.assertIsNone(self.cache.add_cache_entry('Show.S01E01.720p-GRP', 'http://third'))

    def test_kept_names_reset_at_each_update(self):
        sickgear.SNATCH_CACHE_DAYS = 0
        self.cache.names_kept = {'Show.S01E09.720p-GRP': {1}}  # left by an update that stopped with an error
        self.cache._set_last_search()
        self.cache.clear_cache(note_names=True)
        self.assertEqual({}, self.cache.names_kept)

    def test_off_not_used_keeps_all(self):
        sickgear.SNATCH_CACHE_DAYS = 0
        self.cache.set_last_update()  # no search since the update, the rows are not used yet
        self.cache.clear_cache(note_names=True)
        self.assertEqual(['Show.S01E01.720p-GRP', 'Show.S01E02.720p-GRP'], self.names())
        self.assertEqual(2, len(self.cache.names_kept))


class TorrentSizeTest(unittest.TestCase):
    """a torrent result gives its size, the fourth of its tuple, or -1 when it has none"""

    def test_size(self):
        from sickgear.providers.generic import TorrentProvider
        get = TorrentProvider.get_size_uid
        self.assertEqual((1234, None), get(None, ('t', 'u', 5, 1234)))
        self.assertEqual((-1, None), get(None, ('t', 'u', 5, None)))
        self.assertEqual((-1, None), get(None, ('t', 'u')))
        self.assertEqual((99, None), get(None, {'title': 't', 'size': 99}))


class FeedTopTest(test.SickbeardTestDBCase):
    """ the time a provider feed last had a new release at its top, kept over a restart """

    def test_new_top_only(self):
        cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'tp'))
        with mock.patch.object(tvcache.SGDatetime, 'timestamp_near', return_value=1700001000):
            cache.note_feed_top('Show.S01E01.720p-GRP')
        self.assertEqual(1700001000, int(tvcache.TVCache.feed_times()['tp'].timestamp()))
        # the same release at the top, a feed down or stuck, keeps the time and so grows its age
        with mock.patch.object(tvcache.SGDatetime, 'timestamp_near', return_value=1700002000):
            cache.note_feed_top('Show.S01E01.720p-GRP')
        self.assertEqual(1700001000, int(tvcache.TVCache.feed_times()['tp'].timestamp()))
        # a new release at the top, read back by a new cache object as after a restart
        with mock.patch.object(tvcache.SGDatetime, 'timestamp_near', return_value=1700003000):
            tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'tp')).note_feed_top('Show.S01E02.720p-GRP')
        self.assertEqual(1700003000, int(tvcache.TVCache.feed_times()['tp'].timestamp()))
        # the fingerprint row is not a provider
        self.assertEqual(['tp'], list(tvcache.TVCache.feed_times()))


if '__main__' == __name__:
    unittest.main()
