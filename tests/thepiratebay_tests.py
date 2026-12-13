import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

from sickgear.providers.thepiratebay import ThePirateBayProvider


class RecentSearchTest(test.SickbeardTestDBCase):
    """ the recent search reads the recent torrents of the site, the tv and hd tv ones are kept """

    def test_recent_search_keeps_the_tv_of_recent_torrents(self):
        provider = ThePirateBayProvider()
        provider.minseed = provider.minleech = 0
        item = dict(name='Show.S01E01.1080p.WEB.H264-GRP', info_hash='A' * 40, seeders='50', leechers='5',
                    size='1500000000', status='vip', added='1797195081', category='208')
        other = dict(item, name='Album.2026.FLAC', category='101')
        fetched = []
        with mock.patch.object(ThePirateBayProvider, 'url', new_callable=mock.PropertyMock,
                               return_value='https://thepiratebay.org/'), \
                mock.patch.object(provider, 'get_url',
                                  side_effect=lambda url, **kw: fetched.append(url) or [item, other]):
            results = provider._search_provider({'Cache': ['']})
        self.assertEqual(['https://apibay.org/precompiled/data_top100_recent.json',
                          'https://apibay.org/precompiled/data_top100_recent_1.json'], fetched)
        self.assertEqual(['Show.S01E01.1080p.WEB.H264-GRP'] * 2, [_r[0] for _r in results])


if '__main__' == __name__:
    unittest.main()
