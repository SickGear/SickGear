import datetime
import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear import search, tv
from sickgear.common import Quality, DOWNLOADED, SEASON_RESULT
from sickgear.name_parser.parser import ParseResult
from sickgear.providers import generic
from sickgear.providers.generic import TorrentProvider


class DatedResultTests(unittest.TestCase):
    """ a release name of a show numbered by season and episode is matched to an episode by its SxxEyy, a name with an
    air date that no episode has is not a season pack """

    def setUp(self):
        self.show_obj = mock.Mock(tvid=1, prodid=72716, air_by_date=False, is_sports=False, is_anime=False)
        self.show_obj.want_episode.return_value = True
        self.ep_obj = mock.Mock(season=24, episode=1, scene_episode=1, show_obj=self.show_obj)
        self.show_obj.get_episode.return_value = self.ep_obj
        self.provider = TorrentProvider('Test')
        self.provider.cache = mock.Mock()
        self.provider.cache.add_cache_entry.return_value = None

    def _results(self, parsed, search_mode='eponly'):
        items = [(cur_title, f'https://test/{n}') for n, cur_title in enumerate(parsed)]
        with mock.patch.object(generic.NameParser, 'parse', side_effect=lambda title, **kw: parsed[title]), \
                mock.patch.object(generic.db, 'DBConnection'):
            return self.provider.finish_find_search_results(self.show_obj, [self.ep_obj], search_mode, False, {}, items)

    def _parsed(self, title, season=None, episodes=None, air_date=None):
        return ParseResult(title, series_name='QI XL', season_number=season, episode_numbers=episodes,
                           air_date=air_date, show_obj=self.show_obj, quality=Quality.FULLHDTV)

    def test_air_date_of_no_episode_is_not_a_season(self):
        # the air date of an XL edition is not the date of its episode, the name says no episode and no season
        title = 'QI.XL.2026-11-03.1080p.HDTV.HEVC-nogrp'
        for search_mode in ('eponly', 'sponly'):
            results = self._results({title: self._parsed(title, air_date=datetime.date(2026, 11, 3))}, search_mode)
            self.assertNotIn(SEASON_RESULT, results, search_mode)

    def test_season_pack_is_kept(self):
        title = 'QI.S24.1080p.HDTV.HEVC-nogrp'
        results = self._results({title: self._parsed(title, season=24)}, 'sponly')
        self.assertIn(SEASON_RESULT, results)

    def test_episode_is_kept(self):
        title = 'QI.XL.S24E01.2026-11-03.1080p.HDTV.HEVC-nogrp'
        results = self._results({title: self._parsed(title, season=24, episodes=[1])})
        self.assertEqual([1], list(results))


class SearchResultsCachedTests(unittest.TestCase):
    """ the results of an episode searched for are kept in the cache too, the results a search picks from stay """

    setUp = DatedResultTests.setUp

    def test_searched_results_cached(self):
        names = {'QI.S24E01.1080p.HDTV.HEVC-a': (1, Quality.FULLHDTV),
                 'QI.S24E01.1080p.HDTV.HEVC-b': (1, Quality.FULLHDTV),
                 'QI.S24E01.720p.HDTV.HEVC-c': (1, Quality.HDTV),
                 'QI.S24E02.1080p.HDTV.HEVC-d': (2, Quality.FULLHDTV)}
        parsed = {_t: ParseResult(_t, series_name='QI', season_number=24, episode_numbers=[_e],
                                  show_obj=self.show_obj, quality=_q) for _t, (_e, _q) in names.items()}
        # the episode wants 1080p only, the result of group c is not taken; e02 is not searched for
        self.show_obj.want_episode.side_effect = lambda season, ep_no, quality, *args: Quality.FULLHDTV == quality
        self.provider.cache.add_cache_entry.side_effect = lambda title, url, **kwargs: [title]
        items = [(_t, f'https://test/{_n}') for _n, _t in enumerate(names)]
        taken = ['QI.S24E01.1080p.HDTV.HEVC-a', 'QI.S24E01.1080p.HDTV.HEVC-b']
        # usenet and torrent, the snatch cache on and off: what is cached now, and what once the search checked it
        for cur_type, cur_days, cur_now, cur_later in (
                (generic.GenericProvider.NZB, 7, sorted(names), []),
                (generic.GenericProvider.TORRENT, 7, ['QI.S24E01.720p.HDTV.HEVC-c', 'QI.S24E02.1080p.HDTV.HEVC-d'],
                 taken),
                (generic.GenericProvider.NZB, 0, ['QI.S24E02.1080p.HDTV.HEVC-d'], []),
                (generic.GenericProvider.TORRENT, 0, ['QI.S24E02.1080p.HDTV.HEVC-d'], [])):
            self.provider.providerType = cur_type
            self.provider.cache.add_cache_entry.reset_mock()
            with mock.patch.object(generic.NameParser, 'parse', side_effect=lambda title, **kw: parsed[title]), \
                    mock.patch.object(self.provider.cache, 'get_snatch_db') as get_db, \
                    mock.patch.object(generic.sickgear, 'SNATCH_CACHE_DAYS', cur_days):
                results = self.provider.finish_find_search_results(
                    self.show_obj, [self.ep_obj], 'eponly', False, {}, items)
            # the episode searched for has the results it had, of a and b
            self.assertEqual({1: taken}, {_k: [_r.name for _r in _v] for _k, _v in results.items()}, cur_days)
            self.assertEqual([[_t] for _t in cur_now],
                             sorted(get_db.return_value.__enter__.return_value.mass_action.call_args[0][0]))
            self.assertEqual(cur_later, [_r.cache_entry[0] for _r in results[1] if _r.cache_entry])


class CacheSearchResultsTests(unittest.TestCase):
    """ a torrent result is cached once the search has checked the name inside it, not when it was dropped for it """

    @staticmethod
    def _result(name, provider):
        result = mock.Mock(provider=provider, url='https://test/x.torrent', cache_entry=[name])
        result.name = name
        return result

    @staticmethod
    def _download(url, path, **kwargs):
        # a torrent file with the name inside it
        with open(path, 'wb') as fh:
            fh.write(b'd4:infod4:name18:Show.S01E01.FRENCHee')
        return True

    def test_dropped_for_inner_name_not_cached(self):
        provider = mock.Mock()
        provider.download_file.side_effect = self._download
        dropped, kept, unchecked = (self._result(_n, provider) for _n in ('dropped', 'kept', 'unchecked'))
        with mock.patch.object(search, '_pick_best_result_helper', return_value=True), \
                mock.patch.object(search.show_name_helpers, 'pass_wordlist_checks', side_effect=[False, True]), \
                mock.patch.object(search.sickgear, 'CACHE_DIR', tempfile.mkdtemp()):
            self.assertIsNone(search.cache_torrent_file(dropped, show_obj=None))
            self.assertIs(kept, search.cache_torrent_file(kept, show_obj=None))
        # the name inside the torrent dropped the first, it is not to be cached
        self.assertEqual((None, ['kept']), (dropped.cache_entry, kept.cache_entry))
        with mock.patch.object(provider.cache, 'get_snatch_db') as get_db:
            search.cache_search_results({'test': {1: [dropped, kept], 2: [unchecked]}})
        # the result dropped for its inner name is not cached, one that passed is, and one never checked is
        self.assertEqual([['kept'], ['unchecked']],
                         get_db.return_value.__enter__.return_value.mass_action.call_args[0][0])
        self.assertEqual((None, None), (kept.cache_entry, unchecked.cache_entry))


class NotWantedLogTests(unittest.TestCase):
    """ the log says the episode status refused a quality of the show, it read as if the show did not want it """

    def _log(self, ep_status, wanted, quality, unwanted=False):
        ep_obj = mock.Mock(status=ep_status, wanted_quality=wanted)
        show_obj = mock.Mock(sxe_ep_obj={} if unwanted else {24: {1: ep_obj}}, unwanted_sxe={24: {1}})
        with mock.patch.object(tv, 'logger') as log:
            self.assertFalse(tv.TVShow.want_episode(show_obj, 24, 1, quality))
        return log.debug.call_args_list[-1][0][0]

    def test_downloaded_with_no_upgrade(self):
        self.assertEqual('The episode status Downloaded (SD TV) wants no quality, e.g. it has a quality of the show'
                         ' that is not upgraded, ignoring found episode',
                         self._log(Quality.composite_status(DOWNLOADED, Quality.SDTV), [], Quality.FULLHDTV))

    def test_wanted_qualities_are_named(self):
        self.assertEqual('The episode status Downloaded (SD TV) wants HD TV, ignoring found episode',
                         self._log(Quality.composite_status(DOWNLOADED, Quality.SDTV), [Quality.HDTV],
                                   Quality.FULLHDTV))

    def test_quality_already_had(self):
        self.assertEqual('The episode status Downloaded (HD TV) has this or a better quality, ignoring found episode',
                         self._log(Quality.composite_status(DOWNLOADED, Quality.HDTV), [Quality.HDTV], Quality.HDTV))

    def test_episode_not_loaded(self):
        self.assertEqual('The episode status wants no quality, ignoring found episode',
                         self._log(None, None, Quality.FULLHDTV, unwanted=True))


if '__main__' == __name__:
    unittest.main()
