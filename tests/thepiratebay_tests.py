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
        # an empty recent page is not followed by the next
        self.assertEqual(['https://apibay.org/q.php?q=Show S01E01',
                          'https://apibay.org/precompiled/data_top100_recent.json'], fetched)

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


    def test_recent_pages_read_back_to_the_last_recent_search(self):
        # a page more only while the page is newer than the newest upload of the last recent search
        provider = ThePirateBayProvider()
        provider.minseed = provider.minleech = 0

        def page(newest):
            return [dict(name=f'Show.S01E{n:02d}.1080p.WEB.H264-GRP', info_hash='%040d' % (newest - n), seeders='9',
                         leechers='1', size='1', status='vip', added=str(newest - n), category='208')
                    for n in range(0, 50)]

        pages = {'': page(5000), '_1': page(4950), '_2': page(4900), '_3': page(4850), '_4': page(4800)}
        fetched = []

        def get_url(url, **kw):
            fetched.append(url)
            return pages[url.split('recent')[1].split('.json')[0]]

        with mock.patch.object(ThePirateBayProvider, 'url', new_callable=mock.PropertyMock,
                               return_value='https://thepiratebay.org/'), \
                mock.patch.object(provider, 'get_url', side_effect=get_url), \
                mock.patch.object(ThePirateBayProvider, 'last_recent_search', new_callable=mock.PropertyMock) as last:
            for cur_last, cur_pages in ((None, 2), (4990, 1), (4930, 2), (100, 5)):
                fetched[:] = []
                last.return_value = cur_last and f'id-{cur_last}'
                provider._search_provider({'Cache': ['']})
                self.assertEqual(cur_pages, len(fetched), cur_last)
            # the newest upload read is kept for the next recent search
            last.assert_called_with(5000)


if '__main__' == __name__:
    unittest.main()
