import sys
import unittest
from os.path import abspath, dirname, join

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear import webapi
from sickgear.common import Quality


class QualityMapTests(unittest.TestCase):

    def test_every_quality_has_an_api_name(self):
        # a show with a quality missing from the map failed every api call that lists its qualities
        self.assertEqual(set(Quality.qualityStrings) - {Quality.NONE}, set(webapi.quality_map.values()))

    def test_uhd_bluray(self):
        quality = Quality.combine_qualities([Quality.UHD4KBLURAY], [Quality.UHD4KBLURAY])
        self.assertEqual((['uhd4kbluray'], ['uhd4kbluray']), webapi._mapQuality(quality))


if '__main__' == __name__:
    unittest.main()
