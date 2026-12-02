import datetime
import re
import types
import unittest

import test_lib as test  # must be before import sickgear

from sickgear import tvcache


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


if '__main__' == __name__:
    unittest.main()
