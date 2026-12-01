import datetime
import sys
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear import tv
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
