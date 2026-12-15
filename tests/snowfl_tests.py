import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

from sickgear.providers.snowfl import SnowflProvider


class SearchKeyTest(test.SickbeardTestDBCase):
    """ the script also holds a longer string, the characters of its random names """

    def test_key_is_the_string_the_request_paths_start_with(self):
        provider = SnowflProvider()
        html = '<script type="text/javascript" src="b.min.js?v=brkgbcWDNWDxoABD"></script>'
        js = ('Sutil={randomString:function(){for(var r="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOP1234567890",'
              't="",e=0;e<8;e++){}}};var WEeHroNWXHMLSAr="nIwDVyhLqKAQBTLhwmUNAEvavigGietpkgOjtxWOl";'
              'x="/"+WEeHroNWXHMLSAr+("/"+a)')
        with mock.patch.object(SnowflProvider, 'url', new_callable=mock.PropertyMock,
                               return_value='https://snowfl.com/'), \
                mock.patch.object(provider, 'get_url', side_effect=lambda url, **kw: (js, html)[url.endswith('/')]):
            token, seed = next(provider._get_tokens())
        self.assertEqual('nIwDVyhLqKAQBTLhwmUNAEvavigGietpkgOjtxWOl', token)
        self.assertEqual('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOP1234567890', seed)

    def test_searches_read_the_page_once_and_ask_as_the_page_script(self):
        provider = SnowflProvider()
        fetched = []

        with mock.patch.object(SnowflProvider, 'url', new_callable=mock.PropertyMock,
                               return_value='https://snowfl.com/'), \
                mock.patch.object(provider, '_get_tokens',
                                  side_effect=lambda: iter([('key', 'abcdefghijklmnopqrstuvwxyz')])) as tokens, \
                mock.patch.object(provider, 'get_url', side_effect=lambda url, **kw: fetched.append(
                    (url, kw['headers'].get('X-Requested-With'))) or '[]'), \
                mock.patch('time.sleep'):
            provider._search_provider({'Episode': ['Show S01E01', 'Show S01E02']})
        self.assertEqual(1, tokens.call_count)
        self.assertEqual(['XMLHttpRequest'] * 2, [_x for _u, _x in fetched])
        self.assertNotEqual(*[_u.split('/')[5] for _u, _x in fetched])
        self.assertRegex(fetched[0][0], r'\?_=\d{13}$')
        self.assertNotIn('SickGear', provider.headers['User-Agent'])


if '__main__' == __name__:
    unittest.main()
