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
        self.assertEqual(['https://apibay.org/q.php?q=Show S01E01', 'https://apibay.org/q.php?q=category:205',
                          'https://apibay.org/q.php?q=category:208'], fetched)


if '__main__' == __name__:
    unittest.main()
