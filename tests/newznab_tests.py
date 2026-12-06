# coding=utf-8
import warnings
warnings.filterwarnings('ignore', module=r'.*fuz.*', message='.*Sequence.*')
warnings.filterwarnings('ignore', module=r'.*dateutil.*', message='.*Unicode.*')
warnings.filterwarnings('ignore', module=r'.*', message=r'.*Python 2\.6.*')

import datetime
import random
import re
import sys
import test_lib as test
import unittest
from os.path import abspath, dirname, isfile, join
from types import SimpleNamespace
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from lxml_etree import etree
from dateutil import parser

import sickgear
from sickgear.indexers.indexer_config import *
from sickgear.network_timezones import SG_TIMEZONE
from sickgear.providers import newznab

sickgear.SYS_ENCODING = 'UTF-8'

DEBUG = VERBOSE = False

item_parse_test_cases = [
    (('Show.Name.S02E01.720p.HDTV.x264-GROUP', 'https://test.h/test/hhhh'),
     ('Show.Name.S02E01.720p.HDTV.x264-GROUP', 'https://test.h/test/hhhh')),
    (('Show.Name.S02E02.720p.HDTV.x264-GROUP-JUNK', 'https://test.h/test/hhhh'),
     ('Show.Name.S02E02.720p.HDTV.x264-GROUP', 'https://test.h/test/hhhh')),
    (('Show.Name.S02E03.720p.HDTV.x264-GROUP[JUNK]', 'https://test.h'),
     ('Show.Name.S02E03.720p.HDTV.x264-GROUP', 'https://test.h')),
    (('Show.Name.S02E04.720p.HDTV.x264-GROUP-JUNK-JUNK', 'https://test.h'),
     ('Show.Name.S02E04.720p.HDTV.x264-GROUP', 'https://test.h')),
    (('Show.Name.S02E05.720p.HDTV.x264-GROUP-JUNK[JUNK]', 'https://test.h'),
     ('Show.Name.S02E05.720p.HDTV.x264-GROUP', 'https://test.h')),
    (('Show.Name.S02E06.720p.HDTV.x264-GROUP-JUNK[JUNK帝]', 'https://test.h'),
     ('Show.Name.S02E06.720p.HDTV.x264-GROUP', 'https://test.h')),
    (('Show.Name.S02E07-EpName帝.720p.HDTV.x264-GROUP帝-JUNK[JUNK帝]', 'https://test.h'),
     ('Show.Name.S02E07-EpName帝.720p.HDTV.x264-GROUP帝', 'https://test.h')),
    (('[grp 帝] Show Name - 11 [1024x576 h264 AAC ger-sub][123456].mp4', 'https://test.h'),
     ('[grp.帝].Show.Name.-.11.[1024x576.h264.AAC.ger-sub][123456]', 'https://test.h')),
]

size_test_cases = [
    ((1000, 'ad87987dadf7987987'), (1000, 'ad87987dadf7987987')),
    ((1254105454, 'ffdds7766dgdzhghdzghdgg'), (1254105454, 'ffdds7766dgdzhghdzghdgg')),
    ((-1, ''), (-1, None))
]

pubdate_test_cases = [
    'Sat, 28 Jul 2018 07:33:06 +0000',
    'Sun, 10 Sep 2017 23:11:09 +0200'
]

caps_test_cases = [
    {
        'name': 'newznab',
        'data_files': {'caps': 'newznab_caps.xml'},
        'caps': {
            TVINFO_TVDB: 'tvdbid', TVINFO_TVRAGE: 'rid', TVINFO_TVMAZE: 'tvmazeid',
            newznab.NewznabConstants.SEARCH_EPISODE: 'ep', newznab.NewznabConstants.SEARCH_SEASON: 'season',
            newznab.NewznabConstants.SEARCH_TEXT: 'q'
        },
        'cats': {
            newznab.NewznabConstants.CAT_SD: ['5030'], newznab.NewznabConstants.CAT_SPORT: ['5060'],
            newznab.NewznabConstants.CAT_ANIME: ['5070'], newznab.NewznabConstants.CAT_UHD: ['5045'],
            newznab.NewznabConstants.CAT_HD: ['5040']
        },
        'all_cats': [
            {'id': '5070', 'name': 'Anime'}, {'id': '5185', 'name': 'Docu HD'},
            {'id': '5180', 'name': 'Docu SD'}, {'id': '5020', 'name': 'Foreign'},
            {'id': '5040', 'name': 'HD'}, {'id': '5200', 'name': 'HEVC'},
            {'id': '5050', 'name': 'Other'}, {'id': '5030', 'name': 'SD'},
            {'id': '5060', 'name': 'Sport'}, {'id': '5045', 'name': 'UHD'}
        ],
        'limits': 100,
        'server_type': newznab.NewznabConstants.SERVER_DEFAULT
    }, {
        'name': 'nzedb',
        'data_files': {'caps': 'nzedb_caps.xml'},
        'caps': {
            TVINFO_TVDB: 'tvdbid', TVINFO_TVRAGE: 'rid', TVINFO_TVMAZE: 'tvmazeid', TVINFO_TRAKT: 'traktid',
            TVINFO_IMDB: 'imdbid', TVINFO_TMDB: 'tmdbid',
            newznab.NewznabConstants.SEARCH_EPISODE: 'ep', newznab.NewznabConstants.SEARCH_SEASON: 'season',
            newznab.NewznabConstants.SEARCH_TEXT: 'q'
        },
        'cats': {
            newznab.NewznabConstants.CAT_SD: ['5030'], newznab.NewznabConstants.CAT_SPORT: ['5060'],
            newznab.NewznabConstants.CAT_ANIME: ['5070'], newznab.NewznabConstants.CAT_UHD: ['5045'],
            newznab.NewznabConstants.CAT_HD: ['5040'], newznab.NewznabConstants.CAT_WEBDL: ['5010']
        },
        'all_cats': [
            {'id': '5070', 'name': 'Anime'}, {'id': '5080', 'name': 'Documentary'},
            {'id': '5020', 'name': 'Foreign'}, {'id': '5040', 'name': 'HD'},
            {'id': '5999', 'name': 'Other'}, {'id': '5030', 'name': 'SD'},
            {'id': '5060', 'name': 'Sport'}, {'id': '5045', 'name': 'UHD'},
            {'id': '5010', 'name': 'WEB-DL'}
        ],
        'limits': 100,
        'server_type': newznab.NewznabConstants.SERVER_DEFAULT
    }, {
        'name': 'nntmux',
        'data_files': {'caps': 'nntmux_caps.xml'},
        'caps': {
            TVINFO_TVDB: 'tvdbid', TVINFO_TVRAGE: 'rid', TVINFO_TVMAZE: 'tvmazeid', TVINFO_TRAKT: 'traktid',
            TVINFO_IMDB: 'imdbid', TVINFO_TMDB: 'tmdbid',
            newznab.NewznabConstants.SEARCH_EPISODE: 'ep', newznab.NewznabConstants.SEARCH_SEASON: 'season',
            newznab.NewznabConstants.SEARCH_TEXT: 'q'
        },
        'cats': {
            newznab.NewznabConstants.CAT_SD: ['5030'], newznab.NewznabConstants.CAT_SPORT: ['5060'],
            newznab.NewznabConstants.CAT_ANIME: ['5070'], newznab.NewznabConstants.CAT_UHD: ['5045'],
            newznab.NewznabConstants.CAT_HD: ['5040'], newznab.NewznabConstants.CAT_WEBDL: ['5010']
        },
        'all_cats': [
            {'id': '5070', 'name': 'Anime'}, {'id': '5080', 'name': 'Documentary'},
            {'id': '5020', 'name': 'Foreign'}, {'id': '5040', 'name': 'HD'}, {'id': '5999', 'name': 'Other'},
            {'id': '5030', 'name': 'SD'}, {'id': '5060', 'name': 'Sport'}, {'id': '5045', 'name': 'UHD'},
            {'id': '5010', 'name': 'WEB-DL'}, {'id': '5090', 'name': 'X265'}
        ],
        'limits': 100,
        'server_type': newznab.NewznabConstants.SERVER_DEFAULT
    }, {
        'name': 'spotweb',
        'data_files': {'caps': 'spotweb_caps.xml'},
        'caps': {
            TVINFO_TVRAGE: 'rid', TVINFO_TVMAZE: 'tvmazeid',
            newznab.NewznabConstants.SEARCH_EPISODE: 'ep', newznab.NewznabConstants.SEARCH_SEASON: 'season',
            newznab.NewznabConstants.SEARCH_TEXT: 'q'
        },
        'cats': {
            newznab.NewznabConstants.CAT_SD: ['5030'], newznab.NewznabConstants.CAT_SPORT: ['5060'],
            newznab.NewznabConstants.CAT_ANIME: ['5070'], newznab.NewznabConstants.CAT_HD: ['5040']
        },
        'all_cats': [
            {'id': '5020', 'name': 'Foreign'}, {'id': '5030', 'name': 'SD'}, {'id': '5040', 'name': 'HD'},
            {'id': '5050', 'name': 'Other'}, {'id': '5060', 'name': 'Sport'}, {'id': '5070', 'name': 'Anime'}
        ],
        'limits': 500,
        'server_type': newznab.NewznabConstants.SERVER_SPOTWEB
    }, {
        'name': 'NZBHydra',
        'data_files': {'caps': 'hydra1_caps.xml'},
        'caps': {
            TVINFO_TVDB: 'tvdbid', TVINFO_TVRAGE: 'rid',
            newznab.NewznabConstants.SEARCH_EPISODE: 'ep', newznab.NewznabConstants.SEARCH_SEASON: 'season',
            newznab.NewznabConstants.SEARCH_TEXT: 'q'
        },
        'cats': {
            newznab.NewznabConstants.CAT_SD: ['5030'], newznab.NewznabConstants.CAT_SPORT: ['5060'],
            newznab.NewznabConstants.CAT_ANIME: ['5070'], newznab.NewznabConstants.CAT_HD: ['5040']
        },
        'all_cats': [
            {'id': '5020', 'name': 'Foreign'}, {'id': '5030', 'name': 'SD'}, {'id': '5040', 'name': 'HD'},
            {'id': '5050', 'name': 'Other'}, {'id': '5060', 'name': 'Sport'}, {'id': '5070', 'name': 'Anime'},
            {'id': '5080', 'name': 'Documentary'}
        ],
        'limits': 100,
        'server_type': newznab.NewznabConstants.SERVER_HYDRA1
    }, {
        'name': 'NZBHydra 2',
        'data_files': {'caps': 'hydra2_caps.xml'},
        'caps': {
            TVINFO_TVDB: 'tvdbid', TVINFO_TVRAGE: 'rid', TVINFO_TVMAZE: 'tvmazeid', TVINFO_TRAKT: 'traktid',
            newznab.NewznabConstants.SEARCH_EPISODE: 'ep', newznab.NewznabConstants.SEARCH_SEASON: 'season',
            newznab.NewznabConstants.SEARCH_TEXT: 'q'
        },
        'cats': {
            newznab.NewznabConstants.CAT_SD: ['5030'], newznab.NewznabConstants.CAT_SPORT: ['5060'],
            newznab.NewznabConstants.CAT_ANIME: ['5070'], newznab.NewznabConstants.CAT_HD: ['5040']
        },
        'all_cats': [
            {'id': '5070', 'name': 'Anime'},  {'id': '5040', 'name': 'TV HD'},  {'id': '5030', 'name': 'TV SD'}
        ],
        'limits': 100,
        'server_type': newznab.NewznabConstants.SERVER_HYDRA2
    },
]


class FakeNewznabProvider(newznab.NewznabProvider):

    def __init__(self, *args, **kwargs):
        self.FILEDIR = join(test.TESTDIR, 'newznab_data')
        self._data_files_dict = ({}, kwargs['data_files_dict'])[isinstance(kwargs.get('data_files_dict'), dict)]
        if 'data_files_dict' in kwargs:
            del kwargs['data_files_dict']
        super(FakeNewznabProvider, self).__init__(*args, **kwargs)

    def _read_data(self, filename):
        try:
            f = join(self.FILEDIR, filename)
            if isfile(f):
                with open(f, 'rb') as d:
                    return d.read()
        except (BaseException, Exception):
            return

    # simulate Data from provider
    def get_url(self, url, skip_auth=False, use_tmr_limit=True, *args, **kwargs):
        data = None
        if '/api?' in url:
            api_parameter = url[url.find('/api?') + 5:]
            if 't=caps' in api_parameter and 'caps' in self._data_files_dict:
                data = self._read_data(self._data_files_dict['caps'])
        return data


class BasicTests(test.SickbeardTestDBCase):

    ns = {'newznab': 'http://www.newznab.com/DTD/2010/feeds/attributes/', 'atom': 'http://www.w3.org/2005/Atom'}
    ns_parsed = dict((k, '{%s}' % v) for (k, v) in ns.items())

    @staticmethod
    def _create_item(title, link, size=-1, uuid='', ids=None, pubdate=None):
        item = etree.Element('item', nsmap=BasicTests.ns)
        title_item = etree.Element('title')
        title_item.text = title
        link_item = etree.Element('link')
        link_item.text = link
        item.append(title_item)
        item.append(link_item)
        if -1 != size:
            size_item = etree.Element('{%s}attr' % BasicTests.ns['newznab'], nsmap=BasicTests.ns)
            size_item.set('name', 'size')
            size_item.set('value', f'{size}')
            item.append(size_item)
        if uuid:
            uuid_item = etree.Element('{%s}attr' % BasicTests.ns['newznab'], nsmap=BasicTests.ns)
            uuid_item.set('name', 'guid')
            uuid_item.set('value', f'{uuid}')
            item.append(uuid_item)
        if ids:
            for a, b in ids.items():
                ids_item = etree.Element('{%s}attr' % BasicTests.ns['newznab'], nsmap=BasicTests.ns)
                ids_item.set('name', a)
                ids_item.set('value', f'{b}')
                item.append(ids_item)
        if pubdate:
            pubdate_item = etree.Element('pubDate')
            pubdate_item.text = pubdate
            item.append(pubdate_item)
        return item

    def test_title_and_url(self):

        if VERBOSE:
            print('Running tests')

        newznab_provider = newznab.NewznabProvider('test', '')

        for cur_test, cur_expected in item_parse_test_cases:
            item = self._create_item(cur_test[0], cur_test[1])
            result = newznab_provider._title_and_url(item)
            self.assertEqual(cur_expected, result)

    def test_get_size_uid(self):

        newznab_provider = newznab.NewznabProvider('test', '')

        for cur_test, cur_expected in size_test_cases:
            item = self._create_item('Show.Name.S01E01.x264-Group', 'http://test.h', cur_test[0], cur_test[1])
            result = newznab_provider.get_size_uid(item, name_space=BasicTests.ns_parsed)
            self.assertEqual(cur_expected, result)

    def test_parse_ids(self):
        ids_test_cases = []
        for k in newznab.NewznabConstants.providerToIndexerMapping.keys():
            rand_id = random.randrange(1, 99999999)
            ids_test_cases.append(({k: rand_id}, {newznab.NewznabConstants.providerToIndexerMapping[k]: rand_id}))

        all_case = {}
        all_case_ex = {}
        for k in newznab.NewznabConstants.providerToIndexerMapping.keys():
            rand_id = random.randrange(1, 99999999)
            all_case.update({k: rand_id})
            all_case_ex.update({newznab.NewznabConstants.providerToIndexerMapping[k]: rand_id})

        ids_test_cases.append((all_case, all_case_ex))

        newznab_provider = newznab.NewznabProvider('test', '')

        for cur_test, cur_expected in ids_test_cases:
            item = self._create_item('Show.Name.S01E01.x264-Group', 'https://test.h', ids=cur_test)
            result = newznab_provider.cache.parse_ids(item, BasicTests.ns_parsed)
            self.assertEqual(cur_expected, result)

    @staticmethod
    def _parse_pub_date(date_str):
        parsed_date = None
        try:
            if date_str:
                p = parser.parse(date_str, fuzzy=True)
                try:
                    p = p.astimezone(SG_TIMEZONE)
                except (BaseException, Exception):
                    pass
                if isinstance(p, datetime.datetime):
                    parsed_date = p.replace(tzinfo=None)
        except (BaseException, Exception):
            pass

        return parsed_date

    def test_parse_pub_date(self):
        newznab_provider = newznab.NewznabProvider('test', '')

        for cur_test in pubdate_test_cases:
            item = self._create_item('Show.Name.S01E01.x264-Group', 'https://test.h', pubdate=cur_test)
            result = newznab_provider._parse_pub_date(item)
            cur_expected = self._parse_pub_date(cur_test)
            self.assertEqual(cur_expected, result)


class FakeProviderTests(test.SickbeardTestDBCase):

    def test_caps(self):
        self.longMessage = True
        for cur_test in caps_test_cases:
            newznab_provider = FakeNewznabProvider('test', 'https://fake.fake/', data_files_dict=cur_test['data_files'])
            newznab_provider.enabled = True
            newznab_provider.get_caps()
            msg = f'Test case: {cur_test["name"]}'
            self.assertEqual(cur_test['server_type'], newznab_provider.server_type, msg=msg)
            self.assertEqual(cur_test['limits'], newznab_provider.limits, msg=msg)
            self.assertEqual(cur_test['caps'], newznab_provider.caps, msg=msg)
            self.assertEqual(cur_test['cats'], newznab_provider.cats, msg=msg)
            self.assertEqual(cur_test['all_cats'], newznab_provider.all_cats, msg=msg)

    def test_show_name_in_search_encoded_once(self):
        show_obj = SimpleNamespace(air_by_date=False, is_sports=False, is_anime=False, is_scene=False,
                                   tvid=TVINFO_TVDB, prodid=1, name='', ids={})
        ep_obj = SimpleNamespace(show_obj=show_obj, season=1, episode=2, scene_season=1, scene_episode=2)
        provider = FakeNewznabProvider('test', 'https://fake.fake/', data_files_dict={})
        provider._caps = {newznab.NewznabConstants.SEARCH_TEXT: 'q'}
        for show_name, query in (('Harold Lloyd "Glasses" Comedies', 'q=Harold.Lloyd.Glasses.Comedies'),
                                 ('Pokémon', 'q=Pok%C3%A9mon')):
            with mock.patch.object(sickgear.show_name_helpers, 'all_possible_show_names', return_value=[show_name]), \
                    mock.patch.object(newznab.ReleaseMap, 'has_season_exceptions', return_value=False), \
                    mock.patch.object(sickgear.scene_exceptions, 'has_abs_episodes', return_value=False):
                params = provider._episode_strings(ep_obj)[0]['Episode'][0]
            self.assertIn(query + '&', newznab.urlencode(params) + '&', msg=show_name)

    def test_search_logs_every_page(self):
        class Paged(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                offset = int(re.findall(r'offset=(\d+)', url)[0])
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        f'<newznab:response offset="{offset}" total="250"/>'
                        + ''.join(f'<item><title>Show.S01E01.720p.HDTV.x264-GRP{n}</title>'
                                  f'<link>https://fake.fake/getnzb/{n}</link></item>'
                                  for n in range(offset, min(offset + 100, 250)))
                        + '</channel></rss>')

        logged = []
        provider = Paged('test', 'https://fake.fake/', data_files_dict={})
        provider._caps = {newznab.NewznabConstants.SEARCH_TEXT: 'q',
                          newznab.NewznabConstants.SEARCH_EPISODE: 'ep',
                          newznab.NewznabConstants.SEARCH_SEASON: 'season'}
        with mock.patch.object(provider, '_log_search',
                               side_effect=lambda mode, count, url: logged.append(
                                   (count, int(re.findall(r'offset=(\d+)', url)[0])))):
            results, _ = provider._search_core(
                {'Episode': [{'q': 'Show', 'season': '1', 'ep': '1'}]},
                needed=sickgear.common.NeededQualities(need_all=True), base_params_rss={},
                base_params={'t': 'tvsearch', 'limit': 100, 'offset': 0})
        self.assertEqual(250, len(results))
        self.assertEqual([(100, 0), (100, 100), (50, 200)], logged)

    def test_search_without_maxage_after_provider_rejects_it(self):
        urls = []

        class NoMaxage(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                urls.append(url)
                if 'maxage=' in url:
                    return ('<?xml version="1.0" encoding="UTF-8"?>'
                            '<error code="200" description="Invalid parameter: maxage"/>')
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        '<newznab:response offset="0" total="0"/></channel></rss>')

        provider = NoMaxage('test', 'https://fake.fake/', data_files_dict={})
        base_params = {'t': 'tvsearch', 'maxage': 99999, 'limit': 100, 'offset': 0}
        needed = sickgear.common.NeededQualities(need_all=True)
        provider._search_core({'Cache': [{}]}, needed=needed, base_params=base_params, base_params_rss={})
        self.assertEqual(2, len(urls))
        self.assertIn('maxage=99999', urls[0])
        self.assertNotIn('maxage', urls[1])
        # later searches go without maxage at once
        provider._search_core({'Cache': [{}]}, needed=needed, base_params=base_params, base_params_rss={})
        self.assertEqual(3, len(urls))
        self.assertNotIn('maxage', urls[2])

    def test_last_recent_search_read_back(self):
        provider = FakeNewznabProvider('test', 'https://fake.fake/', data_files_dict={})
        saved = datetime.datetime(2026, 12, 7, 0, 40, 5)
        provider.last_recent_search = saved
        provider._last_recent_search = None
        self.assertEqual(saved, provider.last_recent_search)

    def test_search_pages_stop_at_max_items(self):
        urls = []
        newest = datetime.datetime(2026, 12, 7, 1, 0, 0)

        class Busy(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                urls.append(url)
                offset = int(re.search(r'offset=(\d+)', url).group(1))
                items = ''.join(
                    f'<item><title>Show.S01E01.720p.HDTV.x264-GRP{n}</title><link>https://fake.fake/{n}</link>'
                    f'<pubDate>{(newest - datetime.timedelta(minutes=offset + n)):%a, %d %b %Y %H:%M:%S} +0000'
                    f'</pubDate></item>' for n in range(100))
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        f'<newznab:response offset="{offset}" total="2376"/>{items}</channel></rss>')

        provider = Busy('test', 'https://fake.fake/', data_files_dict={})
        base_params = {'t': 'tvsearch', 'limit': 100, 'offset': 0}
        needed = sickgear.common.NeededQualities(need_all=True)
        provider._search_core({'Propers': [{'q': '.proper.'}]}, needed=needed, base_params=dict(base_params),
                              base_params_rss={})
        self.assertEqual(5, len(urls))
        self.assertIn('offset=400', urls[-1])

        # a recent search reads back to the last one, at most 500 items, and warns of what it could not read
        urls.clear()
        provider._last_recent_search = None
        provider.last_recent_search = newest - datetime.timedelta(days=1)
        with mock.patch.object(newznab.logger, 'warning') as warning:
            provider._search_core({'Cache': [{}]}, needed=needed, base_params=dict(base_params), base_params_rss={})
        self.assertEqual(5, len(urls))
        self.assertEqual(1, warning.call_count)
        self.assertIn('stopped at 500 items', warning.call_args.args[0])

        # a recent search with the last one in reach stops there, no warning
        urls.clear()
        with mock.patch.object(newznab.logger, 'warning') as warning:
            provider._search_core({'Cache': [{}]}, needed=needed, base_params=dict(base_params), base_params_rss={})
        self.assertEqual(1, len(urls))
        self.assertEqual(0, warning.call_count)

    def test_cat_ids_numbers_only(self):
        provider = FakeNewznabProvider('test', 'https://fake.fake/', cat_ids='5030, DogNZB,nzb.su,,5040',
                                       data_files_dict={})
        self.assertEqual({'5030', '5040'}, set(provider.cat_ids.split(',')))
        provider.cat_ids = 'NZBCat'
        self.assertEqual('', provider.cat_ids)

    def test_caps_request_sends_key_first(self):
        caps = '<?xml version="1.0" encoding="UTF-8"?><caps><server title="x"/></caps>'
        refused = '<?xml version="1.0" encoding="UTF-8"?><error code="100" description="Wrong api key"/>'
        urls = []

        class Server(FakeNewznabProvider):
            answer_keyed = caps

            def get_url(self, url, *args, **kwargs):
                urls.append(url)
                return self.answer_keyed if 'apikey=' in url else caps

        for key, answer_keyed, expected in (('k', caps, ['api?t=caps&apikey=k']),
                                            ('k', refused, ['api?t=caps&apikey=k', 'api?t=caps']),
                                            ('', caps, ['api?t=caps'])):
            urls[:] = []
            provider = Server('test', 'https://fake.fake/', key=key, data_files_dict={})
            provider.enabled, provider.answer_keyed = True, answer_keyed
            self.assertEqual('caps', getattr(provider._get_caps_data(), 'tag', None))
            self.assertEqual(expected, [cur_url.replace('https://fake.fake/', '') for cur_url in urls], msg=key)


if '__main__' == __name__:
    if 1 < len(sys.argv):
        suite = unittest.TestLoader().loadTestsFromName(f'newznab_tests.BasicTests.test_{sys.argv[1]}')
    else:
        suite = unittest.TestLoader().loadTestsFromTestCase(BasicTests)
    unittest.TextTestRunner(verbosity=2).run(suite)

    suite = unittest.TestLoader().loadTestsFromTestCase(FakeProviderTests)
    unittest.TextTestRunner(verbosity=2).run(suite)
