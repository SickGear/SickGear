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
import threading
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
    def test_hydra_indexer_at_one_place_only(self):
        hydra = FakeNewznabProvider('hydra', 'https://hydra.fake/hydra/', data_files_dict={})
        hydra.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        hydra.hydra_indexer_hosts = 'Geek=api.nzbgeek.info|Slug=api.drunkenslug.com|Life=api.nzb.life|New='
        geek = FakeNewznabProvider('geek', 'https://api.nzbgeek.info/', data_files_dict={})
        slug = FakeNewznabProvider('slug', 'https://www.drunkenslug.com/', data_files_dict={})
        geek.enabled, slug.enabled = True, False
        self.assertEqual('nzbgeek.info', newznab.NewznabProvider._domain('https://api.nzbgeek.info/api'))
        self.assertEqual('nzbgeek.info', newznab.NewznabProvider._domain('nzbgeek.info'))
        for cur_url, cur_domain in (('https://v2.domain.com/', 'domain.com'),
                                    ('https://legendapi.oznzb.com/', 'oznzb.com'),
                                    ('https://api.althub.co.za/', 'althub.co.za'),
                                    ('www.usenet-crawler.com', 'usenet-crawler.com'),
                                    ('https://nnplus.chronovore.org:5076/', 'chronovore.org')):
            self.assertEqual(cur_domain, newznab.NewznabProvider._domain(cur_url))
        with mock.patch.object(sickgear, 'newznab_providers', [hydra, geek, slug]):
            # an indexer of an enabled provider here is left out, a disabled one is not, and while a provider is
            # enabled here, an indexer with no known host waits
            self.assertEqual({'Geek': geek}, hydra.hydra_local_matches())
            # the page also knows the indexer of a disabled one, so turning it on unticks its indexer
            self.assertEqual({'Geek': geek, 'Slug': slug}, hydra.hydra_local_matches(enabled_only=False))
            self.assertEqual(['New'], hydra.hydra_unknown())
            hydra.hydra_skip_indexers = ''
            self.assertEqual('Life,Slug', hydra.hydra_indexers_param())
            hydra.hydra_skip_indexers = 'Slug'
            self.assertEqual('Life', hydra.hydra_indexers_param())
            hydra.hydra_skip_indexers = 'Life,Slug'
            self.assertIsNone(hydra.hydra_indexers_param())
            # with no provider enabled here, a blank field searches all, also an indexer Hydra adds later
            geek.enabled, hydra.hydra_skip_indexers = False, ''
            self.assertEqual('', hydra.hydra_indexers_param())
            self.assertEqual([], hydra.hydra_unknown())
            # an unticked one is left out, a new one with no known host is searched while no provider is enabled here
            hydra.hydra_skip_indexers = 'Slug'
            self.assertEqual('Geek,Life,New', hydra.hydra_indexers_param())
            # while no host of any indexer, or no indexer, is known, e.g. a Hydra new here, a provider enabled here
            # does not stop the search, its results name the hosts
            geek.enabled, hydra.hydra_skip_indexers = True, ''
            hydra.hydra_indexer_hosts = 'Geek=|Life='
            self.assertEqual('Geek,Life', hydra.hydra_indexers_param())
            self.assertEqual([], hydra.hydra_unknown())
            hydra.hydra_indexer_hosts = ''
            self.assertEqual('', hydra.hydra_indexers_param())

    def test_hydra_hosts_update_keeps_other_changes(self):
        hydra = FakeNewznabProvider('hydra', 'https://hydra.fake/hydra/', data_files_dict={})
        hydra.hydra_indexer_hosts = 'Geek=api.nzbgeek.info|New='
        with mock.patch.object(sickgear, 'save_config') as save_config:
            # an empty host does not replace a known one, a new name and a found host are added
            hydra._hydra_hosts_update({'Geek': '', 'New': 'api.new.example', 'Other': ''})
            self.assertEqual({'Geek': 'api.nzbgeek.info', 'New': 'api.new.example', 'Other': ''}, hydra.hydra_hosts)
            self.assertEqual(1, save_config.call_count)
            # no change, no save
            hydra._hydra_hosts_update({'Geek': ''})
            self.assertEqual(1, save_config.call_count)
        # one daily refresh at a time
        hydra.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        hydra.enabled = True
        with mock.patch.object(hydra, 'get_caps'), mock.patch.object(newznab.threading, 'Thread') as thread:
            hydra._caps = {}
            hydra.check_cap_update()
            hydra.check_cap_update()
            self.assertEqual(1, thread.call_count)

    def test_hydra_search_pages_limited(self):
        hydra = FakeNewznabProvider('hydra', 'https://hydra.fake/hydra/', key='k', data_files_dict={})
        plain = FakeNewznabProvider('plain', 'https://plain.fake/', key='k', data_files_dict={})
        hydra.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        for prov, expect in ((hydra, 400), (plain, 1500)):
            with mock.patch.object(prov, '_search_core', return_value=([], {})) as core, \
                    mock.patch.object(prov, 'hydra_indexers_param', return_value=''):
                prov._search_provider({'Season': ['Show.S01']}, max_items=1500)
                self.assertEqual(expect, core.call_args.kwargs['max_items'])
        # a recent search at Hydra reads up to 7 pages, other providers keep their 5
        for prov, expect in ((hydra, 600), (plain, 400)):
            with mock.patch.object(prov, '_search_core', return_value=([], {})) as core, \
                    mock.patch.object(prov, 'hydra_indexers_param', return_value=''):
                prov.cache_data()
                self.assertEqual(expect, core.call_args.kwargs['max_items'])

    def test_hydra_new_indexer_found(self):
        urls = []

        class Hydra(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                urls.append(url)
                if 'externalapi/v1/stats' in url:
                    return {'indexerApiAccessStats': [{'indexerName': 'Geek'}, {'indexerName': 'New'},
                                                      {'indexerName': 'Mute'}]}
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        '<newznab:response offset="0" total="1"/><item><title>Some.Thing-GRP</title>'
                        '<link>https://fake.fake/getnzb/1</link>'
                        '<newznab:attr name="hydraIndexerName" value="New"/>'
                        '<newznab:attr name="hydraIndexerHost" value="api.new.example"/></item></channel></rss>')

        hydra = Hydra('hydra', 'https://hydra.fake/hydra/', key='k', data_files_dict={})
        hydra.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        # Mute found no host before, the daily refresh does not ask again
        hydra.hydra_indexer_hosts = 'Geek=api.nzbgeek.info|Mute='
        with mock.patch.object(sickgear, 'save_config'), mock.patch.object(newznab.logger, 'log') as log:
            hydra.hydra_refresh()
            # one request for the new indexer only, with no search terms, names its host
            discovery = [cur_url for cur_url in urls if '/api?' in cur_url]
            self.assertEqual(1, len(discovery))
            self.assertIn('t=search', discovery[0])
            self.assertIn('indexers=New', discovery[0])
            self.assertNotIn('q=', discovery[0])
            self.assertEqual({'Geek': 'api.nzbgeek.info', 'New': 'api.new.example', 'Mute': ''}, hydra.hydra_hosts)
            self.assertEqual(['hydra has a new indexer New, searched there'], [c.args[0] for c in log.call_args_list])
            self.assertFalse(hydra._hydra_refreshing)
            # the Fetch button asks again for each indexer with no host
            urls[:] = []
            hydra.get_hydra_indexers(force=True)
            self.assertEqual(['Mute'], [re.findall(r'indexers=(\w+)', cur_url)[0] for cur_url in urls
                                        if '/api?' in cur_url])

    def test_hydra_hosts_learned_from_results(self):
        class Hydra(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        '<newznab:response offset="0" total="1"/><item><title>Show.S01E01.720p.HDTV.x264-GRP</title>'
                        '<link>https://fake.fake/getnzb/1</link>'
                        '<newznab:attr name="hydraIndexerName" value="Geek"/>'
                        '<newznab:attr name="hydraIndexerHost" value="api.nzbgeek.info"/></item></channel></rss>')

        provider = Hydra('test', 'https://fake.fake/', data_files_dict={})
        provider.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        provider.hydra_indexer_hosts = 'Geek=|Slug='
        provider._caps = {newznab.NewznabConstants.SEARCH_TEXT: 'q',
                          newznab.NewznabConstants.SEARCH_EPISODE: 'ep',
                          newznab.NewznabConstants.SEARCH_SEASON: 'season'}
        with mock.patch.object(sickgear, 'save_config') as save_config:
            provider._search_core({'Episode': [{'q': 'Show', 'season': '1', 'ep': '1'}]},
                                  needed=sickgear.common.NeededQualities(need_all=True), base_params_rss={},
                                  base_params={'t': 'tvsearch', 'limit': 100, 'offset': 0})
        self.assertEqual({'Geek': 'api.nzbgeek.info', 'Slug': ''}, provider.hydra_hosts)
        self.assertEqual(1, save_config.call_count)

    def test_hydra_search_without_maxage(self):
        urls = []

        class Empty(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                urls.append(url)
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        '<newznab:response offset="0" total="0"/></channel></rss>')

        needed = sickgear.common.NeededQualities(need_all=True)
        for server_type, mode, params, maxage in (
                (newznab.NewznabConstants.SERVER_HYDRA2, 'Episode', {'q': 'Show', 'season': '1', 'ep': '1'}, False),
                (newznab.NewznabConstants.SERVER_HYDRA2, 'Propers', {'q': 'Show', 'maxage': 4}, True),
                (newznab.NewznabConstants.SERVER_DEFAULT, 'Episode', {'q': 'Show', 'season': '1', 'ep': '1'}, True)):
            urls[:] = []
            provider = Empty('test', 'https://fake.fake/', data_files_dict={})
            provider.server_type = server_type
            provider._caps = {newznab.NewznabConstants.SEARCH_TEXT: 'q',
                              newznab.NewznabConstants.SEARCH_EPISODE: 'ep',
                              newznab.NewznabConstants.SEARCH_SEASON: 'season'}
            provider._search_core({mode: [params]}, needed=needed, base_params_rss={},
                                  base_params={'t': 'tvsearch', 'maxage': 5000, 'limit': 100, 'offset': 0})
            self.assertEqual(maxage, 'maxage=' in urls[0], msg=f'{server_type} {mode}')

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
                                            ('', caps, ['api?t=caps']),
                                            # a key for API and RSS sends only its r value as the api key
                                            ('i=18777&r=k', caps, ['api?t=caps&apikey=k']),
                                            ('&r=k', caps, ['api?t=caps&apikey=k'])):
            urls[:] = []
            provider = Server('test', 'https://fake.fake/', key=key, data_files_dict={})
            provider.enabled, provider.answer_keyed = True, answer_keyed
            self.assertEqual('caps', getattr(provider._get_caps_data(), 'tag', None))
            self.assertEqual(expected, [cur_url.replace('https://fake.fake/', '') for cur_url in urls], msg=key)

    def test_hydra_item_order_and_source(self):
        xml = ('<rss xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>%s</channel></rss>'
               % ''.join('<item><title>%s</title><pubDate>%s</pubDate>'
                         '<newznab:attr name="hydraIndexerName" value="%s"/>'
                         '<newznab:attr name="hydraIndexerScore" value="%s"/></item>' % cur
                         for cur in (('old35', 'Mon, 01 Jan 2024 10:00:00 +0000', 'Geek', '35'),
                                     ('new20', 'Wed, 03 Dec 2026 10:00:00 +0000', 'Hub', '20'),
                                     ('new35', 'Wed, 03 Dec 2026 10:00:00 +0000', 'Geek', '35'),
                                     ('none', 'Tue, 02 Jan 2024 10:00:00 +0000', 'Slug', ''))))
        items = etree.fromstring(xml).findall('.//item')
        provider = FakeNewznabProvider('test', 'https://fake.fake/', data_files_dict={})
        provider.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        self.assertEqual(['new35', 'old35', 'new20', 'none'],
                         [cur.findtext('title') for cur in provider.order_items(items)])
        self.assertEqual('Hub', provider.item_source(items[1]))
        # other newznab servers keep the order and give no source
        provider.server_type = newznab.NewznabConstants.SERVER_DEFAULT
        self.assertEqual(items, provider.order_items(items))
        self.assertEqual('', provider.item_source(items[1]))
        # a proper keeps its indexer for the log of its snatch
        self.assertEqual('Hub', sickgear.classes.Proper('n', 'u', None, None, source='Hub').source)
        self.assertEqual('', sickgear.classes.Proper('n', 'u', None, None).source)

    def test_hydra_one_pass_search(self):
        show_obj = SimpleNamespace(air_by_date=False, is_sports=False, is_anime=False, is_scene=False,
                                   tvid=TVINFO_TVDB, prodid=408436, name='Bad Monkey',
                                   ids={TVINFO_TVDB: {'id': 408436}})
        ep_obj = SimpleNamespace(show_obj=show_obj, season=1, episode=4, scene_season=1, scene_episode=4)
        provider = FakeNewznabProvider('test', 'https://fake.fake/', data_files_dict={})
        provider._caps = {newznab.NewznabConstants.SEARCH_TEXT: 'q', TVINFO_TVDB: 'tvdbid',
                          newznab.NewznabConstants.SEARCH_EPISODE: 'ep',
                          newznab.NewznabConstants.SEARCH_SEASON: 'season'}
        with mock.patch.object(newznab, 'get_show_names', return_value=['Bad.Monkey']), \
                mock.patch.object(newznab.ReleaseMap, 'has_season_exceptions', return_value=False), \
                mock.patch.object(sickgear.scene_exceptions, 'has_abs_episodes', return_value=False):
            for server_type, episode, season in (
                    (newznab.NewznabConstants.SERVER_DEFAULT,
                     [{'season': 1, 'ep': 4, 'tvdbid': 408436}, {'season': 1, 'ep': 4, 'q': 'Bad.Monkey'},
                      {'q': 'Bad.Monkey.S01E04'}],
                     [{'season': '1', 'tvdbid': 408436}, {'q': 'Bad.Monkey.S01'}]),
                    (newznab.NewznabConstants.SERVER_HYDRA2,
                     [{'season': 1, 'ep': 4, 'q': 'Bad.Monkey'}],
                     [{'season': '1', 'q': 'Bad.Monkey'}])):
                provider.server_type = server_type
                self.assertEqual([{'Episode': episode}], provider._episode_strings(ep_obj), msg=server_type)
                self.assertEqual([{'Season': season}], provider._season_strings(ep_obj), msg=server_type)

    def test_hydra_indexers(self):
        urls = []

        class Hydra(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                urls.append(url)
                return {'indexerApiAccessStats': [{'indexerName': 'b'}, {'indexerName': 'A'}, {'indexerName': 'b'},
                                                  {'indexerName': None}, 'junk']}

        provider = Hydra('test', 'https://fake.fake/hydra/', key='k', data_files_dict={})
        # the stats requests only, the host discovery that follows has its own test
        with mock.patch.object(sickgear, 'save_config'), mock.patch.object(provider, 'hydra_discover_hosts'):
            self.assertEqual(['A', 'b'], provider.get_hydra_indexers())
            self.assertTrue(urls[0].startswith('https://fake.fake/hydra/externalapi/v1/stats?apikey=k&'))
            # kept names, no request until a forced fetch
            self.assertEqual(['A', 'b'], provider.get_hydra_indexers())
            self.assertEqual(1, len(urls))
            self.assertEqual(['A', 'b'], provider.get_hydra_indexers(force=True))
            self.assertEqual(2, len(urls))
            provider.key = ''
            self.assertIsNone(provider.get_hydra_indexers(force=True))
            self.assertEqual(2, len(urls))
        self.assertEqual({'A': '', 'b': ''}, provider.hydra_hosts)

    def test_hydra_cache_update_names_indexer(self):
        # the log lines of each item a recent search adds to the cache name the NZBHydra 2 indexer that gave it
        def item(name):
            return etree.fromstring('<item xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/">'
                                    f'<newznab:attr name="hydraIndexerName" value="{name}"/></item>')

        provider = FakeNewznabProvider('hydra', 'https://hydra.fake/hydra/', key='k', data_files_dict={})
        provider.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        names = []
        thread = threading.current_thread()
        thread_name = thread.name
        thread.name = 'RECENT-SEARCH :: [hydra]'
        try:
            with mock.patch.object(provider, 'cache_data', return_value=([item('abNZB'), item('')], {})), \
                    mock.patch.object(provider.cache, 'check_auth', return_value=True), \
                    mock.patch.object(provider.cache, 'clear_cache'), \
                    mock.patch.object(provider.cache, 'set_last_update'), \
                    mock.patch.object(provider.cache, 'parse_item', side_effect=lambda *a: names.append(thread.name)):
                provider.cache.update_cache(needed=sickgear.common.NeededQualities(need_all=True))
            self.assertEqual(['RECENT-SEARCH :: [hydra::abNZB]', 'RECENT-SEARCH :: [hydra]'], names)
            self.assertEqual('RECENT-SEARCH :: [hydra]', thread.name)
        finally:
            thread.name = thread_name

    def test_hydra_recent_search_dates_per_indexer(self):
        # Slow gives its dates 5 hours behind, marked as UTC, and its releases come first on a page
        offsets = []

        def item(n, name, date):
            return (f'<item><title>Show.S01E{n:02d}.720p.HDTV.x264-GRP</title><link>https://fake.fake/getnzb/{n}</link>'
                    f'<pubDate>Mon, 07 Dec 2026 {date}:00 +0000</pubDate>'
                    f'<newznab:attr name="hydraIndexerName" value="{name}"/></item>')

        pages = {0: [item(1, 'Slow', '04:29'), item(2, 'Good', '09:30'), item(3, 'Good', '09:21')],
                 100: [item(4, 'Slow', '04:20'), item(5, 'Good', '09:10'), item(6, 'Good', '09:01')],
                 200: [item(7, 'Slow', '03:58'), item(8, 'Good', '08:55')],
                 300: [item(9, 'Good', '08:40')]}

        class Hydra(FakeNewznabProvider):
            def get_url(self, url, *args, **kwargs):
                offset = int(re.findall(r'offset=(\d+)', url)[0])
                offsets.append(offset)
                return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" '
                        'xmlns:newznab="http://www.newznab.com/DTD/2010/feeds/attributes/"><channel>'
                        f'<newznab:response offset="{offset}" total="1000"/>%s</channel></rss>'
                        % ''.join(pages.get(offset, [])))

        def search(provider, max_items=400):
            offsets[:] = []
            with mock.patch.object(sickgear, 'save_config'), mock.patch.object(newznab.logger, 'warning') as warning, \
                    mock.patch.object(newznab.logger, 'log') as log:
                provider._search_core({'Cache': [{}]}, needed=sickgear.common.NeededQualities(need_all=True),
                                      max_items=max_items, base_params_rss={},
                                      base_params={'t': 'tvsearch', 'limit': 100, 'offset': 0})
            notes[:] = [cur_call.args[0] for cur_call in log.call_args_list if 'one page for' in cur_call.args[0]]
            return [cur_call.args[0] for cur_call in warning.call_args_list]

        notes = []
        hydra = Hydra('hydra', 'https://hydra.fake/hydra/', key='k', data_files_dict={})
        hydra.server_type = newznab.NewznabConstants.SERVER_HYDRA2
        hydra._caps = {newznab.NewznabConstants.SEARCH_TEXT: 'q'}

        def dt(*args):
            # a UTC time as a date of a release in the time zone of SickGear
            return datetime.datetime(*args, tzinfo=datetime.timezone.utc).astimezone(SG_TIMEZONE).replace(tzinfo=None)

        # no date known yet, one page, and the log says why
        self.assertEqual([], search(hydra))
        self.assertEqual([0], offsets)
        self.assertEqual(1, len(notes))
        self.assertIn('one page for Good, Slow,', notes[0])
        self.assertEqual({'Slow': dt(2026, 12, 7, 4, 29), 'Good': dt(2026, 12, 7, 9, 30)},
                         {k: v.replace(tzinfo=None) for k, v in hydra.hydra_read_dates().items()})
        # the date of the recent search is the newest release of all indexers, as for other providers
        self.assertEqual(dt(2026, 12, 7, 9, 30), hydra.last_recent_search.replace(tzinfo=None))
        # each indexer is back to its own date on the page at offset 200, the Slow dates do not stop it sooner
        hydra.hydra_read_dates_save({'Slow': dt(2026, 12, 7, 4, 0), 'Good': dt(2026, 12, 7, 9, 0)})
        self.assertEqual([], search(hydra))
        self.assertEqual([0, 100, 200], offsets)
        self.assertEqual([], notes)
        # the dates are read back by a new provider object, e.g. after a restart
        hydra2 = Hydra('hydra', 'https://hydra.fake/hydra/', key='k', data_files_dict={})
        self.assertEqual(dt(2026, 12, 7, 9, 30), hydra2.hydra_read_dates()['Good'].replace(tzinfo=None))
        # the provider page notes an indexer with no date yet, its first recent search is to come
        hydra.enable_recentsearch = True
        with mock.patch.object(sickgear, 'save_config'):
            hydra.hydra_indexer_hosts = 'Good=|New=|Slow='
        self.assertEqual(['New'], hydra.hydra_unread())
        hydra.enable_recentsearch = False
        self.assertEqual([], hydra.hydra_unread())
        # stopped at the limit before an indexer is back to its date, the warning names it
        hydra.hydra_read_dates_save({'Slow': dt(2026, 12, 7, 3, 0), 'Good': dt(2026, 12, 7, 9, 5)})
        warnings = search(hydra, max_items=100)
        self.assertEqual([0, 100], offsets)
        self.assertEqual(1, len(warnings))
        self.assertIn(f'Slow from {dt(2026, 12, 7, 3, 0)} to {dt(2026, 12, 7, 4, 20)}', warnings[0])
        self.assertNotIn('Good', warnings[0])


if '__main__' == __name__:
    if 1 < len(sys.argv):
        suite = unittest.TestLoader().loadTestsFromName(f'newznab_tests.BasicTests.test_{sys.argv[1]}')
    else:
        suite = unittest.TestLoader().loadTestsFromTestCase(BasicTests)
    unittest.TextTestRunner(verbosity=2).run(suite)

    suite = unittest.TestLoader().loadTestsFromTestCase(FakeProviderTests)
    unittest.TextTestRunner(verbosity=2).run(suite)
