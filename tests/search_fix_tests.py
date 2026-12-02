import datetime
import re
import types
import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

import sickgear
from sickgear import failed_history, notifiers, tvcache
from sickgear.notifiers import emby, plex


class ProperListTest(test.SickbeardTestDBCase):
    """the propers of a provider are of that provider and that date on, for each of PROPER, REPACK and REAL"""

    def test_provider_and_date_of_all(self):
        cache = tvcache.TVCache(types.SimpleNamespace(get_id=lambda: 'a'))
        with cache.get_db() as sg_db:
            for cur_provider, cur_name, cur_time in (('a', 'Show.S01E01.PROPER.720p', 2000000000),
                                                     ('a', 'Show.S01E02.REPACK.720p', 0),
                                                     ('b', 'Show.S01E03.REPACK.720p', 2000000000),
                                                     ('b', 'Show.S01E04.PROPER.720p', 2000000000)):
                sg_db.action('INSERT INTO provider_cache (provider, name, season, episodes, indexerid, url, time)'
                             ' VALUES (?,?,?,?,?,?,?)', [cur_provider, cur_name, 1, '|1|', 1, cur_name, cur_time])
        found = [r['name'] for r in cache.list_propers(datetime.datetime.fromtimestamp(1900000000))]
        self.assertEqual(['Show.S01E01.PROPER.720p'], found)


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


class LibraryFlushTest(unittest.TestCase):
    """a show name with regex characters does not break the Plex flush, and a failed flush empties the queue"""

    def setUp(self):
        sickgear.QUEUE_UPDATE_LIBRARY = []
        self.plex = mock.MagicMock(spec=plex.PLEXNotifier)
        patcher = mock.patch.object(notifiers.NotifierFactory, 'get_enabled', side_effect=lambda *a: [self.plex])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_regex_characters_in_name(self):
        sickgear.QUEUE_UPDATE_LIBRARY = [('*batteries [x', 'V:/tv/*batteries [x/S01/e.mkv'),
                                         ('The Office (US)', 'V:/tv/The Office (US)/S01/e.mkv')]
        notifiers.notify_update_library(None, flush_q=True)
        self.assertEqual(1, self.plex.update_library.call_count)
        self.assertEqual([], sickgear.QUEUE_UPDATE_LIBRARY)

    def test_failed_flush_empties_queue(self):
        self.plex.update_library.side_effect = ValueError('down')
        sickgear.QUEUE_UPDATE_LIBRARY = [('Show', 'V:/tv/Show/S01/e.mkv')]
        with self.assertRaises(ValueError):
            notifiers.notify_update_library(None, flush_q=True)
        self.assertEqual([], sickgear.QUEUE_UPDATE_LIBRARY)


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
