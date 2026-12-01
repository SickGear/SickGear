import sys
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sickgear
from sickgear import webapi
from sickgear.common import Quality
from sickgear.webserve import get_class_methods, AddShows, RouteHandler
from tvinfo_base import TVInfoShow


class QualityMapTests(unittest.TestCase):

    def test_every_quality_has_an_api_name(self):
        # a show with a quality missing from the map failed every api call that lists its qualities
        self.assertEqual(set(Quality.qualityStrings) - {Quality.NONE}, set(webapi.quality_map.values()))

    def test_uhd_bluray(self):
        quality = Quality.combine_qualities([Quality.UHD4KBLURAY], [Quality.UHD4KBLURAY])
        self.assertEqual((['uhd4kbluray'], ['uhd4kbluray']), webapi._mapQuality(quality))


class BrowseTraktTests(unittest.TestCase):

    def test_api_gets_trakt_data_from_the_class(self):
        # the api browse trakt command calls get_trakt_data on the class, not on a page object
        show = TVInfoShow()
        show.id, show.seriesname, show.language, show.network = 123, 'Fake Show', 'en', 'BBC One'
        show.overview, show.firstaired, show.slug, show.genre_list = 'A fake show.', '2026-01-02', 'fake-show', ['Drama']
        tvinfo = mock.Mock()
        tvinfo.return_value.api_params = {}
        tvinfo.return_value.setup.return_value.get_trending.return_value = [show]
        with mock.patch.object(sickgear, 'TVInfoAPI', tvinfo), mock.patch.object(sickgear, 'DATE_PRESET', '%Y-%m-%d'):
            filtered, oldest, newest = AddShows.get_trakt_data('get_trending')
        self.assertEqual(['Fake Show'], [cur_item['title'] for cur_item in filtered])
        self.assertIn('tag-genre-Drama', filtered[0]['tag_classes'].split())

    def test_get_trakt_data_is_not_a_route(self):
        self.assertNotIn('get_trakt_data', get_class_methods(AddShows, RouteHandler))


if '__main__' == __name__:
    unittest.main()
