import types
import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

from sickgear import tvcache


class CacheLogTest(test.SickbeardTestDBCase):
    """a release still in the feed when the cache is updated is not logged as added again"""

    def setUp(self):
        super(CacheLogTest, self).setUp()
        self.cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'testprovider'))
        self.parsed = types.SimpleNamespace(
            season_number=1, episode_numbers=[1], quality=1, release_group='GRP', version=-1,
            show_obj=types.SimpleNamespace(prodid=1, tvid=1))
        with self.cache.get_db() as sg_db:
            sg_db.action('INSERT INTO provider_cache (provider, name, season, episodes, indexerid, url, time, quality)'
                         ' VALUES (?,?,?,?,?,?,?,?)',
                         ['testprovider', 'Show.S01E01.720p-GRP', 1, '|1|', 1, 'http://x/1', 0, 1])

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

    def test_search_clear_does_not_note_names(self):
        self.cache.clear_cache()
        _, logged = self.add('Show.S01E01.720p-GRP')
        self.assertEqual(['Add to cache: [Show.S01E01.720p-GRP]'], logged)


class TorrentSizeTest(unittest.TestCase):
    """a torrent result gives its size, the fourth of its tuple, or -1 when it has none"""

    def test_size(self):
        from sickgear.providers.generic import TorrentProvider
        get = TorrentProvider.get_size_uid
        self.assertEqual((1234, None), get(None, ('t', 'u', 5, 1234)))
        self.assertEqual((-1, None), get(None, ('t', 'u', 5, None)))
        self.assertEqual((-1, None), get(None, ('t', 'u')))
        self.assertEqual((99, None), get(None, {'title': 't', 'size': 99}))


if '__main__' == __name__:
    unittest.main()
