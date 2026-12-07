import datetime
import re
import types
import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

from sickgear import failed_history, tvcache
from sickgear.notifiers import emby


class ProperListTest(test.SickbeardTestDBCase):
    """the propers of a provider are of that provider and that date on, for each of PROPER, REPACK and REAL"""

    def test_provider_and_date_of_all(self):
        cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'a'))
        with cache.get_snatch_db() as sg_db:
            for cur_provider, cur_name, cur_time in (('a', 'Show.S01E01.PROPER.720p', 2000000000),
                                                     ('a', 'Show.S01E02.REPACK.720p', 0),
                                                     ('b', 'Show.S01E03.REPACK.720p', 2000000000),
                                                     ('b', 'Show.S01E04.PROPER.720p', 2000000000)):
                test.add_cache_row(sg_db, provider=cur_provider, name=cur_name, season=1, episodes='|1|', indexerid=1,
                                   url=cur_name, time=cur_time)
        found = [r['name'] for r in cache.list_propers(datetime.datetime.fromtimestamp(1900000000))]
        self.assertEqual(['Show.S01E01.PROPER.720p'], found)


class ProperFromCacheTest(test.SickbeardTestDBCase):
    """a proper in the snatch cache of a provider turned off or gone is not sent to the proper search"""

    def test_only_providers_of_recent_search(self):
        import sickgear
        from sickgear import common, search_queue
        cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'on'))
        with cache.get_snatch_db() as sg_db:
            for cur_provider in ('on', 'off', 'gone'):
                name = f'Show.S01E01.PROPER.720p-{cur_provider}'
                test.add_cache_row(sg_db, provider=cur_provider, name=name, season=1, episodes='|1|', indexer=1,
                                   indexerid=1, url=name, time=2000000000)
        sources = [types.SimpleNamespace(get_id=lambda p=cur_p: p, is_active=lambda a=cur_a: a,
                                         enable_recentsearch=True) for cur_p, cur_a in (('on', True), ('off', False))]
        sent = []
        with mock.patch.object(sickgear, 'DOWNLOAD_PROPERS', True), \
                mock.patch.object(sickgear.providers, 'sorted_sources', return_value=sources), \
                mock.patch.object(search_queue.helpers, 'find_show_by_id', return_value=mock.MagicMock()), \
                mock.patch.object(search_queue, 'ProperSearchQueueItem',
                                  side_effect=lambda provider_proper_obj: sent.append(provider_proper_obj)), \
                mock.patch.object(sickgear, 'search_queue_scheduler', mock.MagicMock()):
            search_queue.RecentSearchQueueItem._check_for_propers(common.NeededQualities(need_all=True))
        self.assertEqual([['on']], [list(cur) for cur in sent])


class ProperWordTest(unittest.TestCase):
    """repack, proper and real are found as whole words only"""

    def test_words(self):
        from sickgear import search_queue
        src = open(search_queue.__file__, encoding='utf-8').read()
        pattern = r'(?<![a-z0-9])(?:repack|proper|real)(?![a-z0-9])'
        self.assertIn(pattern, src)
        rx = re.compile(pattern, re.I)
        self.assertTrue(rx.search('Show.S01E01.PROPER.720p'))
        self.assertTrue(rx.search('Show_S01E01_REPACK_720p'))
        self.assertFalse(rx.search('The.Improper.Show.S01E01.720p'))


class FailedNoSizeTest(unittest.TestCase):
    """a result with no size is taken as failed by its name at the provider, a row recorded with no size matches"""

    def test_name_only(self):
        with mock.patch.object(failed_history, 'db_select', return_value=[{'release': 'x'}]) as select:
            self.assertTrue(failed_history.has_failed('Show.S01E01.720p-GRP', None, 'prov', name_only=True))
            self.assertIn('t.release=? AND t.provider LIKE ?', select.call_args.args[0])
            select.reset_mock()
            self.assertFalse(failed_history.has_failed('Show.S01E01.720p-GRP', None, 'prov'))
            select.assert_not_called()

    def test_uid_is_of_its_provider(self):
        with mock.patch.object(failed_history, 'db_select', return_value=[]) as select:
            failed_history.has_failed('Show.S01E01.720p-GRP', 1234, 'prov', puid='abc')
            self.assertIn('t.puid=? AND t.provider LIKE ?', select.call_args.args[0])
            self.assertEqual(['abc', 'prov'], select.call_args.args[1])

    def test_sized_matches_row_recorded_without_size(self):
        with mock.patch.object(failed_history, 'db_select', return_value=[]) as select:
            failed_history.has_failed('Show.S01E01.720p-GRP', 1234, 'prov')
            self.assertIn('t.size IS NULL OR t.size < 1', select.call_args.args[0])


class EmbyFolderTest(unittest.TestCase):
    """a show with no folder goes by its TVDB id, a folder that is set is sent as is"""

    def run_update(self, location):
        n = emby.EmbyNotifier()

        def request(*args, **kwargs):
            n.response = dict(status_code=200, ok=True)

        with mock.patch.object(n, '_check_config', return_value=(['h'], ['k'], '')), \
                mock.patch.object(n, 'is_min_server_version', return_value=True), \
                mock.patch.object(n, '_request', side_effect=request) as req:
            n.update_library(show_obj=types.SimpleNamespace(ids={1: {'id': 5}}, _location=location, unique_name='A'))
        return [(c.args[0], c.kwargs) for c in req.call_args_list]

    def test_new_then_old_host(self):
        n = emby.EmbyNotifier()

        def request(*args, **kwargs):
            n.response = dict(status_code=200, ok=True)

        with mock.patch.object(n, '_check_config', return_value=(['new', 'old'], ['k', 'k'], '')), \
                mock.patch.object(n, 'is_min_server_version', side_effect=lambda v, h, k: 'new' == h), \
                mock.patch.object(n, '_request', side_effect=request) as req:
            n.update_library(show_obj=types.SimpleNamespace(ids={1: {'id': 5}}, _location='V:/tv/A', unique_name='A'))
        calls = [(c.args[0], c.kwargs) for c in req.call_args_list]
        self.assertEqual('Library/Media/Updated', calls[0][0])
        self.assertEqual(('Library/Series/Updated', {'post_json': {'TvdbId': '5'}}), calls[1])

    def test_folder(self):
        self.assertEqual('Library/Media/Updated', self.run_update('V:/tv/A')[0][0])

    def test_no_folder(self):
        self.assertEqual([('Library/Series/Updated', {'post_json': {'TvdbId': '5'}})], self.run_update(''))


if '__main__' == __name__:
    unittest.main()
