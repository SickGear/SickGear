import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

from sickgear.providers.thepiratebay import ThePirateBayProvider


class ApibayAfterFailedHomeTest(test.SickbeardTestDBCase):
    """ a failed check of the home page empties self.urls, the search still goes to apibay """

    def test_search_url_survives_urls_reset(self):
        provider = ThePirateBayProvider()
        provider.urls = {}
        fetched = []
        with mock.patch.object(ThePirateBayProvider, 'url', new_callable=mock.PropertyMock,
                               return_value='https://thepiratebay.org/'), \
                mock.patch.object(provider, 'get_url', side_effect=lambda url, **kw: fetched.append(url) or []):
            provider._search_provider({'Episode': ['Show S01E01']})
            provider._search_provider({'Cache': ['']})
        self.assertEqual(['https://apibay.org/q.php?q=Show S01E01',
                          'https://apibay.org/precompiled/data_top100_recent.json',
                          'https://apibay.org/precompiled/data_top100_recent_1.json'], fetched)

    def test_recent_search_keeps_the_tv_of_recent_torrents(self):
        # the recent torrents of all categories, the tv and hd tv ones are kept
        provider = ThePirateBayProvider()
        provider.minseed = provider.minleech = 0
        item = dict(name='Show.S01E01.1080p.WEB.H264-GRP', info_hash='A' * 40, seeders='50', leechers='5',
                    size='1500000000', status='vip', added='1797195081', category='208')
        other = dict(item, name='Album.2026.FLAC', category='101')
        with mock.patch.object(ThePirateBayProvider, 'url', new_callable=mock.PropertyMock,
                               return_value='https://thepiratebay.org/'), \
                mock.patch.object(provider, 'get_url', side_effect=lambda url, **kw: [item, other]):
            results = provider._search_provider({'Cache': ['']})
        self.assertEqual(['Show.S01E01.1080p.WEB.H264-GRP'] * 2, [_r[0] for _r in results])


if '__main__' == __name__:
    unittest.main()
