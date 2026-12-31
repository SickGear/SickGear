#
# This file is part of SickGear.
#
# SickGear is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# SickGear is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with SickGear.  If not, see <http://www.gnu.org/licenses/>.

import datetime
import re
import threading
import time
# from collections import OrderedDict
from io import BytesIO
from math import ceil

from dateutil import parser
from lxml_etree import etree
from six import string_types

import sickgear
from . import generic
from .. import classes, db, helpers, logger, tvcache
from ..classes import SearchResult
from ..common import NeededQualities, Quality
from ..helpers import remove_non_release_groups
from ..indexers.indexer_config import *
from ..network_timezones import SG_TIMEZONE
from ..sgdatetime import SGDatetime
from ..search import get_aired_in_season, get_wanted_qualities
from ..show_name_helpers import get_show_names
from ..scene_exceptions import ReleaseMap
from ..tv import TVEpisode, TVShow
from sg_helpers import md5_for_text, try_int
from exceptions_helper import AuthException, ex, MultipleShowObjectsException
from _23 import unquote_plus, urlencode, urlparse

# noinspection PyUnreachableCode
if False:
    from typing import Any, AnyStr, Dict, List, Optional, Tuple, Union


class NewznabConstants(object):
    SEARCH_TEXT = -100
    SEARCH_SEASON = -101
    SEARCH_EPISODE = -102

    CAT_SD = -200
    CAT_HD = -201
    CAT_UHD = -202
    CAT_HEVC = -203
    CAT_ANIME = -204
    CAT_SPORT = -205
    CAT_WEBDL = -206

    catSearchStrings = {r'^(TV[\/ ])?Anime$': CAT_ANIME,
                        r'^(TV[\/ ])?Sport$': CAT_SPORT,
                        r'^(TV[\/ ])?SD$': CAT_SD,
                        r'^BoxSD$': CAT_SD,
                        r'^(TV[\/ ])?HD$': CAT_HD,
                        r'^BoxHD$': CAT_HD,
                        r'^(TV[\/ ])?UHD$': CAT_UHD,
                        r'^4K$': CAT_UHD,
                        # r'^(TV[\/ ])?(HEVC|X265)$': CAT_HEVC,
                        r'^(TV[\/ ])?WEB.?DL$': CAT_WEBDL}

    providerToIndexerMapping = {'tvdbid': TVINFO_TVDB,
                                'rageid': TVINFO_TVRAGE,
                                'tvmazeid': TVINFO_TVMAZE,
                                'imdbid': TVINFO_IMDB,
                                'tmdbid': TVINFO_TMDB,
                                'traktid': TVINFO_TRAKT,
                                'tvdb': TVINFO_TVDB,
                                'rage': TVINFO_TVRAGE,
                                'tvmaze': TVINFO_TVMAZE,
                                'imdb': TVINFO_IMDB,
                                'tmdb': TVINFO_TMDB,
                                'trakt': TVINFO_TRAKT}

    indexer_priority_list = [TVINFO_TVDB, TVINFO_TVMAZE, TVINFO_TVRAGE, TVINFO_TRAKT, TVINFO_TMDB, TVINFO_TMDB]

    searchTypes = {'rid': TVINFO_TVRAGE,
                   'tvdbid': TVINFO_TVDB,
                   'tvmazeid': TVINFO_TVMAZE,
                   'imdbid': TVINFO_IMDB,
                   'tmdbid': TVINFO_TMDB,
                   'traktid': TVINFO_TRAKT,
                   'q': SEARCH_TEXT,
                   'season': SEARCH_SEASON,
                   'ep': SEARCH_EPISODE}

    SERVER_DEFAULT = 0
    SERVER_SPOTWEB = 1
    SERVER_HYDRA1 = 2
    SERVER_HYDRA2 = 3

    server_types = {SERVER_DEFAULT: 'newznab',
                    SERVER_SPOTWEB: 'spotweb',
                    SERVER_HYDRA1: 'NZBHydra',
                    SERVER_HYDRA2: 'NZBHydra 2'}

    # md5_for_text values
    custom_server_types = {SERVER_SPOTWEB: ('720db6d19d02339e9c320dd788291136',)}

    def __init__(self):
        pass


class NewznabProvider(generic.NZBProvider):

    def __init__(self,
                 name,  # type: AnyStr
                 url,  # type: AnyStr
                 key='',  # type: AnyStr
                 cat_ids=None,  # type: Union[List, AnyStr]
                 search_mode=None,  # type: AnyStr
                 search_fallback=False,  # type: bool
                 enable_recentsearch=False,  # type: bool
                 enable_backlog=False,  # type: bool
                 enable_scheduled_backlog=False,  # type: bool
                 server_type=None  # type: Union[int, None]
                 ):
        """

        :param name: provider name
        :param url: url
        :param key:
        :param cat_ids:
        :param search_mode:
        :param search_fallback:
        :param enable_recentsearch:
        :param enable_backlog:
        :param enable_scheduled_backlog:
        :param server_type:
        """
        generic.NZBProvider.__init__(self, name, True, False)

        self.url = f'{url.strip().rstrip("/")}/' if url else ''
        self.key = key
        self.server_type = try_int(server_type, None) or NewznabConstants.SERVER_DEFAULT
        self._exclude = set()
        self.cat_ids = cat_ids or ''
        self.hydra_skip_indexers = ''  # NZBHydra 2 only, comma separated indexer names not to search
        self.hydra_indexer_names = None  # NZBHydra 2 only, the names last fetched, kept until a restart
        self.hydra_indexer_hosts = ''  # NZBHydra 2 only, saved name=host|name=host of each indexer known so far
        self._hydra_refreshing = False  # NZBHydra 2 only, True while the daily refresh of its indexers runs
        # NZBHydra 2 only, searches, the daily refresh and the Fetch button change the hosts in several threads
        self._hydra_lock = threading.RLock()
        self.search_mode = search_mode or 'eponly'
        self.search_fallback = bool(try_int(search_fallback))
        self.enable_recentsearch = bool(try_int(enable_recentsearch))
        self.enable_backlog = bool(try_int(enable_backlog))
        self.enable_scheduled_backlog = bool(try_int(enable_scheduled_backlog, 1))
        self.needs_auth = '0' != self.key.strip()  # '0' in the key setting indicates that api_key is not needed
        self.default = False
        self._caps = {}
        self._caps_cats = {}
        self._caps_all_cats = []
        self._no_maxage = False  # True once the provider gives an error about the maxage parameter
        self._limits = 100
        self._last_recent_search = None
        self._hydra_dates = None  # type: Optional[Dict[AnyStr, datetime.datetime]]
        self._caps_last_updated = datetime.datetime.fromordinal(1)
        self.cache = NewznabCache(self)
        self._noname = f'ni.sbzn'[::-1]
        self._or_providers = [self._noname, 'drunkenslug.com', 'nzbfinder.ws',
                              'dognzb.cr', 'scenenzbs.com']
        if any(_p in (self.url or '').lower() for _p in self._or_providers):
            self.support_or = '|'
        else:
            self.support_or = None  # type: Optional[str]

    @property
    def cat_ids(self):
        return self._cat_ids

    @cat_ids.setter
    def cat_ids(self, cats):
        self._cat_ids = self.clean_newznab_categories(cats)

    @property
    def caps(self):
        self.check_cap_update()
        return self._caps

    @property
    def cats(self):
        self.check_cap_update()
        return self._caps_cats

    @property
    def excludes(self):
        self.check_cap_update()
        return self._exclude

    @property
    def all_cats(self):
        self.check_cap_update()
        return self._caps_all_cats

    @property
    def limits(self):
        self.check_cap_update()
        return self._limits

    @property
    def last_recent_search(self):
        if not self._last_recent_search:
            try:
                with db.DBConnection('cache.db') as sg_db:
                    res = sg_db.select('SELECT datetime'
                                       ' FROM lastrecentsearch'
                                       ' WHERE name=?', [self.get_id()])
                    if res:
                        self._last_recent_search = SGDatetime.from_timestamp(int(res[0]['datetime']))
            except (BaseException, Exception):
                pass
        return self._last_recent_search

    @last_recent_search.setter
    def last_recent_search(self, value):
        try:
            with db.DBConnection('cache.db') as sg_db:
                if isinstance(value, datetime.datetime):
                    save_value = SGDatetime.timestamp_near(value)
                else:
                    save_value = SGDatetime.timestamp_far(value, default=0)
                sg_db.action("INSERT OR REPLACE INTO 'lastrecentsearch'"
                             " (name, datetime) VALUES (?,?)", [self.get_id(), save_value])
        except (BaseException, Exception):
            pass
        self._last_recent_search = value

    def image_name(self):
        """
        :rtype: AnyStr
        """
        # out of use, a NZBHydra provider shows its own icon and no warning
        # if self.server_type not in (NewznabConstants.SERVER_DEFAULT, NewznabConstants.SERVER_SPOTWEB):
        #     return 'warning16.png'
        return generic.GenericProvider.image_name(
            self, {NewznabConstants.SERVER_SPOTWEB: 'spotweb',
                   NewznabConstants.SERVER_HYDRA2: 'nzbhydra'}.get(self.server_type, 'newznab'))

    def check_cap_update(self):
        if self.enabled and not self.should_skip(log_warning=False) and \
                (not self._caps or (datetime.datetime.now() - self._caps_last_updated) >= datetime.timedelta(days=1)):
            self.get_caps()
            if NewznabConstants.SERVER_HYDRA2 == self.server_type:
                # as the caps, once a day, out of the way of a search, one refresh at a time
                with self._hydra_lock:
                    start, self._hydra_refreshing = not self._hydra_refreshing, True
                if start:
                    threading.Thread(target=self.hydra_refresh, name=f'HYDRA-{self.get_id()}').start()

    def api_key_param(self):
        # type: (...) -> Optional[AnyStr, bool]
        """
        :return: the key for an apikey parameter, the r value of a key set as i=num&r=key for API and RSS, else the key
        """
        api_key = self.maybe_apikey()
        if isinstance(api_key, string_types):
            r_value = [cur_v for cur_k, cur_v in re.findall(r'.*?([ir])\s*=\s*([^\s&;]*)', api_key) if 'r' == cur_k]
            if r_value:
                return r_value[0]
        return api_key

    def _get_caps_data(self):
        xml_caps = None
        if self.enabled:
            # a set key goes with the first request, so a server that needs the key logs no wrong-key error for a
            # request without it
            api_key = self.api_key_param()
            if isinstance(api_key, string_types) and api_key not in ('0', ''):
                data = self.get_url(f'{self.url}api?t=caps&apikey={api_key}')
                if data:
                    xml_caps = helpers.parse_xml(data)
            # without a key, or when the server refused the key, caps can be open to all
            if 'caps' != getattr(xml_caps, 'tag', ''):
                data = self.get_url(f'{self.url}api?t=caps', use_failure_counter=False)
                if data:
                    xml_caps = helpers.parse_xml(data)
        return xml_caps

    def get_hydra_indexers(self, force=False, discover_all=True):
        """
        NZBHydra 2 has no list of its indexers in caps, its stats name each indexer it searched, from 2000 on

        :param force: fetch again, not the names kept from the last fetch
        :param discover_all: ask for the host of each indexer with none, else only of each new indexer
        :return: indexer names, or None with no api key or when Hydra does not answer
        :rtype: Optional[List[AnyStr]]
        """
        if not force and None is not self.hydra_indexer_names:
            return self.hydra_indexer_names
        api_key = self.api_key_param()
        if not isinstance(api_key, string_types) or api_key in ('0', ''):
            return None
        data = self.get_url(f'{self.url}externalapi/v1/stats?'
                            + urlencode(dict(apikey=api_key, section='INDEXER_API_ACCESS',
                                             after='2000-01-01T00:00:00Z', includeDisabled='true')),
                            parse_json=True, use_failure_counter=False)
        if not isinstance(data, dict):
            return None
        self.hydra_indexer_names = sorted({cur_stat.get('indexerName') for cur_stat in data.get('indexerApiAccessStats')
                                           or [] if isinstance(cur_stat, dict) and cur_stat.get('indexerName')},
                                          key=str.lower)
        hosts = self.hydra_hosts
        new_names = [cur_name for cur_name in self.hydra_indexer_names if cur_name not in hosts]
        self._hydra_hosts_update({cur_name: '' for cur_name in new_names})
        self.hydra_discover_hosts(None if discover_all else new_names)
        return self.hydra_indexer_names

    @property
    def hydra_hosts(self):
        # type: (...) -> Dict[AnyStr, AnyStr]
        """
        :return: NZBHydra 2 indexer name to its host, empty until a result of that indexer names it
        """
        hosts = {}
        for cur_pair in (self.hydra_indexer_hosts or '').split('|'):
            cur_name, _, cur_host = cur_pair.partition('=')
            if cur_name.strip():
                hosts[cur_name.strip()] = cur_host.strip()
        return hosts

    def _hydra_hosts_save(self, hosts):
        # type: (Dict[AnyStr, AnyStr]) -> None
        value = '|'.join(f'{cur_name}={cur_host}' for cur_name, cur_host in sorted(hosts.items(),
                                                                                key=lambda x: x[0].lower()))
        if value != self.hydra_indexer_hosts:
            self.hydra_indexer_hosts = value
            sickgear.save_config()

    def _hydra_hosts_update(self, changes):
        # type: (Dict[AnyStr, AnyStr]) -> None
        """
        add indexers and their hosts to the saved ones, read and saved under a lock, so a change made by another
        thread meanwhile stays; an empty host does not replace a known one

        :param changes: indexer name to its host, or empty when not known
        """
        if not changes:
            return
        with self._hydra_lock:
            hosts = self.hydra_hosts
            hosts.update({cur_name: cur_host or hosts.get(cur_name, '') for cur_name, cur_host in changes.items()})
            self._hydra_hosts_save(hosts)

    @staticmethod
    def _domain(url_or_host):
        # type: (AnyStr) -> AnyStr
        """
        :return: the registered domain of a url or host, e.g. nzbgeek.info for api.nzbgeek.info, domain.com for
        v2.domain.com, althub.co.za for api.althub.co.za
        """
        host = (urlparse(url_or_host).hostname if '//' in url_or_host
                else url_or_host.split('/')[0].split(':')[0]) or ''
        labels = host.lower().strip('.').split('.')
        # a country domain with a second level such as co.za or com.au keeps three labels
        keep = (2, 3)[2 < len(labels) and 2 == len(labels[-1])
                      and labels[-2] in ('ac', 'co', 'com', 'edu', 'gov', 'net', 'org')]
        return '.'.join(labels[-keep:])

    def _local_providers(self, enabled_only=True):
        # type: (bool) -> List[NewznabProvider]
        """
        :param enabled_only: False to take providers that are turned off too
        :return: the newznab providers here other than NZBHydra 2, the enabled ones unless enabled_only is False
        """
        return [cur_provider for cur_provider in sickgear.newznab_providers
                if cur_provider is not self and (cur_provider.is_enabled() or not enabled_only)
                and NewznabConstants.SERVER_HYDRA2 != cur_provider.server_type]

    def hydra_local_matches(self, enabled_only=True):
        # type: (bool) -> Dict[AnyStr, NewznabProvider]
        """
        an indexer is searched at one place only, so a search is never sent with two api keys of one user at once

        :param enabled_only: False to take providers that are turned off too, so turning one on takes its indexer
        :return: NZBHydra 2 indexer name to the local newznab provider of the same host
        """
        local = {}
        for cur_provider in self._local_providers(enabled_only):
            local.setdefault(self._domain(cur_provider.url), cur_provider)
        return {cur_name: local[self._domain(cur_host)] for cur_name, cur_host in self.hydra_hosts.items()
                if cur_host and self._domain(cur_host) in local}

    def hydra_indexers_param(self):
        # type: (...) -> Optional[AnyStr]
        """
        an indexer is left out when it is unticked, when it is an enabled provider here, and while any provider is
        enabled here, when its host is not known yet; a new indexer is searched once it is known; while no indexer
        name, or no host of any, is known, e.g. a Hydra new to SickGear, each is searched, so the results name them

        :return: names for the indexers param, empty to search all, None when no indexer is left to search
        """
        local_on = bool(self._local_providers())
        skip = {cur_name.strip() for cur_name in self.hydra_skip_indexers.split(',') if cur_name.strip()}
        hosts = self.hydra_hosts
        if not hosts or (not local_on and not skip):
            return ''
        local = self.hydra_local_matches()
        wait = local_on and any(hosts.values())
        return ','.join(sorted([cur_name for cur_name, cur_host in hosts.items()
                                if cur_name not in skip and cur_name not in local and (cur_host or not wait)],
                               key=str.lower)) or None

    def hydra_unknown(self):
        # type: (...) -> List[AnyStr]
        """
        :return: the NZBHydra 2 indexers left out until their host is known, while any provider is enabled here
        """
        hosts = self.hydra_hosts
        return self._local_providers() and any(hosts.values()) and [cur_name for cur_name, cur_host in hosts.items()
                                                                    if not cur_host] or []

    def hydra_unread(self):
        # type: (...) -> List[AnyStr]
        """
        :return: the NZBHydra 2 indexers with no release date kept from a recent search, its first one reads one page
        """
        if not getattr(self, 'enable_recentsearch', False):
            return []
        read = self.hydra_read_dates()
        return [cur_name for cur_name in (self.hydra_indexer_names or self.hydra_hosts) if cur_name not in read]

    def hydra_discover_hosts(self, names=None):
        # type: (Optional[List[AnyStr]]) -> None
        """
        ask NZBHydra 2 for the newest item of each indexer with no known host, one request each with no search terms,
        its result names the host

        :param names: only these indexers, else each with no known host
        """
        api_key = self.api_key_param()
        if not isinstance(api_key, string_types) or api_key in ('0', ''):
            return
        hosts = {}
        for cur_name in [cur_name for cur_name, cur_host in self.hydra_hosts.items()
                         if not cur_host and (None is names or cur_name in names)]:
            data = self.get_url(f'{self.url}api?' + urlencode(dict(t='search', limit=1, indexers=cur_name,
                                                                   apikey=api_key)), use_failure_counter=False)
            try:
                items = data and self.cache.parse_and_get_ns(data)[0].findall('channel/item') or []
            except (BaseException, Exception):
                items = []
            for cur_item in items:
                if cur_name == self._hydra_attr(cur_item, 'hydraIndexerName'):
                    hosts[cur_name] = self._hydra_attr(cur_item, 'hydraIndexerHost') or ''
        self._hydra_hosts_update(hosts)

    def hydra_refresh(self):
        """
        once a day, the NZBHydra 2 indexer names, the host of each new one, and a log line for each new one; an
        indexer that found no host is asked again only by a fetch of the config page, the Fetch button or a page load
        with no names kept
        """
        try:
            known = set(self.hydra_hosts)
            names = self.get_hydra_indexers(force=True, discover_all=False)
            if None is not names and known:
                local, hosts = self.hydra_local_matches(), self.hydra_hosts
                for cur_name in sorted(set(names) - known, key=str.lower):
                    where = (cur_name in local and f'searched at {local[cur_name].name} here'
                             or hosts.get(cur_name) and 'searched there' or 'left out until its host is known')
                    logger.log(f'{self.name} has a new indexer {cur_name}, {where}')
        finally:
            self._hydra_refreshing = False

    def _check_excludes(self,
                        cats  # type: Union[Dict, List]
                        ):
        if isinstance(cats, dict):
            c = []
            for v in cats.values():
                c.extend(v)
            self._exclude = set(c)
        else:
            self._exclude = set([v for v in cats])

    def get_caps(self):
        caps = {}
        cats = {}
        all_cats = []
        xml_caps = self._get_caps_data()
        old_api = False
        if None is not xml_caps:
            server_node = xml_caps.find('.//server')
            if None is not server_node:
                if NewznabConstants.server_types.get(NewznabConstants.SERVER_SPOTWEB) in \
                        (server_node.get('type', '') or server_node.get('title', '')).lower() \
                        or (md5_for_text(server_node.get('type', '')) in
                            NewznabConstants.custom_server_types.get(NewznabConstants.SERVER_SPOTWEB)):
                    self.server_type = NewznabConstants.SERVER_SPOTWEB
                elif 'nzbhydra 2' in server_node.get('title', '').lower() or \
                        'nzbhydra2' in server_node.get('url', '').lower():
                    self.server_type = NewznabConstants.SERVER_HYDRA2
                elif 'nzbhydra' == server_node.get('title', '').lower().strip() or \
                        server_node.get('url', '').lower().strip().endswith('nzbhydra'):
                    self.server_type = NewznabConstants.SERVER_HYDRA1
                else:
                    self.server_type = NewznabConstants.SERVER_DEFAULT

            tv_search = xml_caps.find('.//tv-search')
            if None is not tv_search:
                for c in [i for i in tv_search.get('supportedParams', '').split(',')]:
                    k = NewznabConstants.searchTypes.get(c)
                    if k:
                        caps[k] = c
                # for very old newznab, just add text search as only option
                if not tv_search.get('supportedParams'):
                    caps[NewznabConstants.searchTypes['q']] = 'q'
                    old_api = True

            limit = xml_caps.find('.//limits')
            if None is not limit:
                lim = try_int(limit.get('max'), 100)
                self._limits = (100, lim)[100 <= lim]

            try:
                for category in xml_caps.iter('category'):
                    if 'TV' == category.get('name'):
                        for subcat in category.findall('subcat'):
                            try:
                                cat_name = subcat.attrib['name']
                                cat_id = subcat.attrib['id']
                                all_cats.append({'id': cat_id, 'name': cat_name})
                                for s, v in NewznabConstants.catSearchStrings.items():
                                    if None is not re.search(s, cat_name, re.IGNORECASE):
                                        cats.setdefault(v, []).append(cat_id)
                            except (BaseException, Exception):
                                continue
                    elif category.get('name', '').upper() in ['XXX', 'OTHER', 'MISC']:
                        for subcat in category.findall('subcat'):
                            try:
                                if None is not re.search(r'^Anime$', subcat.attrib['name'], re.IGNORECASE):
                                    cats.setdefault(NewznabConstants.CAT_ANIME, []).append(subcat.attrib['id'])
                                    break
                            except (BaseException, Exception):
                                continue
            except (BaseException, Exception):
                logger.debug(f'Error parsing result for [{self.name}]')

        if not caps and self._caps and not all_cats and self._caps_all_cats and not cats and self._caps_cats:
            self._check_excludes(cats)
            return

        if self.enabled:
            self._caps_last_updated = datetime.datetime.now()

        if not old_api and (self.url and 'nzbplanet.net' not in self.url.lower()):
            if not caps:
                caps[TVINFO_TVDB] = 'tvdbid'
            if NewznabConstants.SEARCH_SEASON not in caps or not caps.get(NewznabConstants.SEARCH_SEASON):
                caps[NewznabConstants.SEARCH_SEASON] = 'season'
            if NewznabConstants.SEARCH_EPISODE not in caps or not caps.get(NewznabConstants.SEARCH_EPISODE):
                caps[NewznabConstants.SEARCH_EPISODE] = 'ep'
            if TVINFO_TVRAGE not in caps or not caps.get(TVINFO_TVRAGE):
                caps[TVINFO_TVRAGE] = 'rid'
        if NewznabConstants.SEARCH_TEXT not in caps or not caps.get(NewznabConstants.SEARCH_TEXT):
            caps[NewznabConstants.SEARCH_TEXT] = 'q'

        if NewznabConstants.CAT_HD not in cats or not cats.get(NewznabConstants.CAT_HD):
            cats[NewznabConstants.CAT_HD] = ['5040']
        if NewznabConstants.CAT_SD not in cats or not cats.get(NewznabConstants.CAT_SD):
            cats[NewznabConstants.CAT_SD] = ['5030']
        if NewznabConstants.CAT_ANIME not in cats or not cats.get(NewznabConstants.CAT_ANIME):
            cats[NewznabConstants.CAT_ANIME] = ['5070']
        if NewznabConstants.CAT_SPORT not in cats or not cats.get(NewznabConstants.CAT_SPORT):
            cats[NewznabConstants.CAT_SPORT] = ['5060']

        self._check_excludes(cats)
        self._caps = caps
        self._caps_cats = cats
        self._caps_all_cats = all_cats

    def clean_newznab_categories(self,
                                 cats  # type: Union[List, AnyStr]
                                 ):  # type: (...) -> Union[List, AnyStr]
        """
        Removes automatically mapped categories from the list, and from text any part that is not a category number,
        e.g. a name, that fails the whole search at a provider such as NZBHydra 2
        :param cats:
        :return:
        """
        if isinstance(cats, list):
            return [x for x in cats if x['id'] not in self.excludes]
        return ','.join({cur_cat.strip() for cur_cat in cats.split(',') if cur_cat.strip().isdigit()} - self.excludes)

    def _check_auth(self, is_required=None):
        if self.should_skip():
            return False
        return super(NewznabProvider, self)._check_auth(is_required)

    def _check_auth_from_data(self,
                              data,  # type: etree.Element
                              url  # type: AnyStr
                              ):  # type: (...) -> bool
        """

        :param data:
        :param url:
        :return:
        """
        if None is data or not hasattr(data, 'tag'):
            return False

        if 'error' == data.tag:
            code = try_int(data.get('code'))
            description = data.get('description') or ''
            msg = ('', f': {description}')[bool(description)]

            if 'maxage' in description.lower() and not self._no_maxage:
                # e.g. "invalid parameter: maxage", searches go without it from now on
                self._no_maxage = True
                logger.log(f'{self.name} does not take the maxage parameter, searching without it{msg}')
                return False

            if code not in (100, 101, 102, 401, 429, 500, 910):
                logger.warning(f'Unknown error given from {self.name}{msg}')
            else:
                if 100 == code:
                    raise AuthException(f'API key for {self.name} is incorrect, check your config')
                elif 101 == code:
                    raise AuthException(f'Account suspended on {self.name}, contact the admin')
                elif 401 == code:
                    logger.warning(f'Error code 401 (Unauthorized) from provider{msg}')
                    raise AuthException(f'Account disabled on {self.name} (code 401), contact the admin{msg}')
                elif code in (102, 429, 500):
                    try:
                        retry_time, unit = re.findall(r'(?i)(?:Try again|Retry) in (\d+)\W+([a-z]+)', description)[0]
                    except IndexError:
                        retry_time, unit = None, None
                    handle_fail = True
                    if 102 == code:
                        handle_fail = ('limit' in description.lower()) or (retry_time and unit)
                        if not handle_fail:
                            raise AuthException(
                                'Your account isn\'t allowed to use the %s API, contact the admin%s' %
                                (self.name, ('', '. Provider message: %s' % description)[bool(description)]))
                    if handle_fail:
                        self.tmr_limit_update(retry_time, unit, description)
                        self.log_failure_url(url)
                elif 910 == code:
                    logger.warning(f'{self.name} {("currently has their API disabled", description)[bool(description)]},'
                                   f' please check with provider')
            return False

        self.tmr_limit_count = 0
        return True

    def config_str(self):
        # type: (...) -> AnyStr
        return (f'{self.name or ""}'
                f'|{self.url or ""}'
                f'|{self.maybe_apikey() or ""}'
                f'|{self.cat_ids or ""}'
                f'|{self.enabled}'
                f'|{self.search_mode or ""}'
                f'|{self.search_fallback}'
                f'|{getattr(self, "enable_recentsearch", False)}'
                f'|{getattr(self, "enable_backlog", False)}'
                f'|{getattr(self, "enable_scheduled_backlog", False)}'
                f'|{self.server_type}')

    def _season_strings(self,
                        ep_obj  # type: TVEpisode
                        ):  # type: (...) -> List[Dict[AnyStr, List[AnyStr]]]
        """

        :param ep_obj: episode object
        :return:
        """
        search_params = []
        base_params = {}

        # season
        ep_detail = None
        if ep_obj.show_obj.air_by_date or ep_obj.show_obj.is_sports:
            airdate = str(ep_obj.airdate).split('-')[0]
            base_params['season'] = airdate
            base_params['q'] = airdate
            if ep_obj.show_obj.air_by_date:
                ep_detail = f'+"{airdate}"'
        elif ep_obj.show_obj.is_anime:
            base_params['season'] = '%d' % ep_obj.scene_absolute_number
        else:
            base_params['season'] = str((ep_obj.season, ep_obj.scene_season)[bool(ep_obj.show_obj.is_scene)])
            ep_detail = 'S%02d%s' % (try_int(base_params['season'], 1), ('*', '')[None is self.support_or])

        # NZBHydra 2 makes one pass, a name search with the season, as the id and other name searches found nothing
        # more there; each search goes to each indexer NZBHydra 2 searches
        one_pass = NewznabConstants.SERVER_HYDRA2 == self.server_type

        # id search
        params = base_params.copy()
        use_id = False
        if not ReleaseMap().has_season_exceptions(ep_obj.show_obj.tvid, ep_obj.show_obj.prodid, ep_obj.season):
            for i in sickgear.TVInfoAPI().all_sources:
                if i in ep_obj.show_obj.ids and 0 < ep_obj.show_obj.ids[i]['id'] and i in self.caps:
                    params[self.caps[i]] = ep_obj.show_obj.ids[i]['id']
                    use_id = True
            use_id and not one_pass and search_params.append(params)

        if None is not self.support_or:
            search_spacer = ' '
            spacer = '.'
        else:
            spacer = search_spacer = 'nzbgeek.info' in self.url.lower() and ' ' or '.'

        # query search and exceptions
        # get_show_names gives url encoded names, and urlencode encodes the whole request, so a name goes in plain
        name_exceptions = [unquote_plus(cur_name) for cur_name in get_show_names(ep_obj, spacer)]
        if None is not self.support_or and 1 < len(name_exceptions):
            name_exceptions = [f'{self.support_or.join(name_exceptions)}']

        for cur_exception in name_exceptions:
            params = base_params.copy()
            if 'q' in params:
                params['q'] = f'{cur_exception}{search_spacer}{params["q"]}'
                search_params.append(params)
            elif one_pass:
                params['q'] = cur_exception
                search_params.append(params)

            if ep_detail and not one_pass:
                params = base_params.copy()
                params['q'] = f'{cur_exception}{search_spacer}{ep_detail}'
                'season' in params and params.pop('season')
                'ep' in params and params.pop('ep')
                search_params.append(params)

        return [{'Season': search_params}]

    def _episode_strings(self,
                         ep_obj  # type: TVEpisode
                         ):  # type: (...) -> List[Dict[AnyStr, List[AnyStr]]]
        """

        :param ep_obj: episode object
        :return:
        """
        search_params = []
        base_params = {}

        if not ep_obj:
            return [base_params]

        ep_detail = None
        if ep_obj.show_obj.air_by_date or ep_obj.show_obj.is_sports:
            airdate = str(ep_obj.airdate).split('-')
            base_params['season'] = airdate[0]
            if ep_obj.show_obj.air_by_date:
                base_params['ep'] = '/'.join(airdate[1:])
                ep_detail = f'+"{base_params["season"]}.{".".join(airdate[1:])}"'
        elif ep_obj.show_obj.is_anime:
            base_params['ep'] = '%i' % (try_int(ep_obj.scene_absolute_number) or try_int(ep_obj.scene_episode))
            ep_detail = '%02d' % try_int(base_params['ep'])
        else:
            base_params['season'], base_params['ep'] = (
                (ep_obj.season, ep_obj.episode), (ep_obj.scene_season, ep_obj.scene_episode))[ep_obj.show_obj.is_scene]
            ep_detail = sickgear.config.naming_ep_type[2] % {
                'seasonnumber': try_int(base_params['season'], 1), 'episodenumber': try_int(base_params['ep'], 1)}

        # NZBHydra 2 makes one pass, a name search with season and episode, as the id and other name searches found
        # nothing more there; each search goes to each indexer NZBHydra 2 searches
        one_pass = NewznabConstants.SERVER_HYDRA2 == self.server_type

        # id search
        params = base_params.copy()
        use_id = False
        if not ReleaseMap().has_season_exceptions(ep_obj.show_obj.tvid, ep_obj.show_obj.prodid, ep_obj.season):
            for i in sickgear.TVInfoAPI().all_sources:
                if i in ep_obj.show_obj.ids and 0 < ep_obj.show_obj.ids[i]['id'] and i in self.caps:
                    params[self.caps[i]] = ep_obj.show_obj.ids[i]['id']
                    use_id = True
            use_id and not one_pass and search_params.append(params)

        spacer = 'nzbgeek.info' in self.url.lower() and ' ' or '.'
        # query search and exceptions
        # get_show_names gives url encoded names, and urlencode encodes the whole request, so a name goes in plain
        name_exceptions = [unquote_plus(cur_name) for cur_name in get_show_names(ep_obj, spacer)]
        if sickgear.scene_exceptions.has_abs_episodes(ep_obj):
            search_params.append({'q': f'{ep_obj.show_obj.name}{spacer}{base_params["ep"]}'})
        for cur_exception in name_exceptions:
            params = base_params.copy()
            params['q'] = cur_exception
            search_params.append(params)

            if ep_detail and not one_pass:
                params = base_params.copy()
                params['q'] = f'{cur_exception}{spacer}{ep_detail}'
                'season' in params and params.pop('season')
                'ep' in params and params.pop('ep')
                search_params.append(params)

        return [{'Episode': search_params}]

    def _title_and_url(self,
                       item  # type: etree.Element
                       ):  # type: (...) -> Union[Tuple[AnyStr, AnyStr], Tuple[None, None]]
        """

        :param item:
        :return:
        :rtype: Tuple[AnyStr, AnyStr] or Tuple[None, None]
        """
        title, url = None, None
        try:
            url = str(item.findtext('link')).replace('&amp;', '&')
            api_key = self.api_key_param()
            if ('apikey' not in url and 'releases/' in url and
                    isinstance(api_key, string_types) and api_key not in ('0', '')):
                url = f'{self.url}api?t=get&apikey={api_key}&id={re.findall(r"(?i).*/([a-z0-9-]+)$", url)[0]}'
            title = f'{item.findtext("title")}'.strip()
            title = re.sub(r'\s+', '.', title)
            # remove indexer specific release name parts
            r_found = True
            while r_found:
                r_found = False
                for pattern, repl in ((r'(?i)-Scrambled$', ''), (r'(?i)-BUYMORE$', ''), (r'(?i)-Obfuscated$', ''),
                                      (r'(?i)-postbot$', ''), (r'(?i)[-.]English$', '')):
                    if re.search(pattern, title):
                        r_found = True
                        title = re.sub(pattern, repl, title)
            parts = re.findall('(.*(?:(?:h.?|x)26[45]|vp9|av1|hevc|xvid|divx)[^-]*)(.*)', title, re.I)[0]
            title = f'{parts[0]}-{remove_non_release_groups(parts[1].split("-")[1])}'
        except (BaseException, Exception):
            pass

        return title, url

    def get_size_uid(self,
                     item,  # type: etree.Element
                     **kwargs
                     ):  # type: (...) -> Tuple[int, Union[AnyStr, None]]
        """

        :param item:
        :param kwargs:
        :return:
        """
        size = -1
        uid = None
        if 'name_space' in kwargs and 'newznab' in kwargs['name_space']:
            size, uid = self.parse_size_uid(item, kwargs['name_space'])
        return size, uid

    @staticmethod
    def _hydra_attr(item, name):
        # type: (etree.Element, AnyStr) -> Optional[AnyStr]
        """
        :return: the value of a newznab attr of a NZBHydra 2 item, whatever its name space prefix
        """
        for cur_attr in item.iter():
            if isinstance(cur_attr.tag, string_types) and cur_attr.tag.endswith('attr') \
                    and name == cur_attr.get('name'):
                return cur_attr.get('value')

    def item_source(self, item, **kwargs):
        # type: (etree.Element, Any) -> AnyStr
        """
        :return: the NZBHydra 2 indexer that gave the item, else empty
        """
        if NewznabConstants.SERVER_HYDRA2 != self.server_type:
            return ''
        return self._hydra_attr(item, 'hydraIndexerName') or ''

    def hydra_read_dates(self):
        # type: (...) -> Dict[AnyStr, datetime.datetime]
        """
        an NZBHydra 2 indexer can give its release dates hours off from the others, e.g. its local time marked as UTC,
        so a recent search keeps the newest date of each indexer, in the clock of that indexer

        :return: the newest release date of each indexer at the last recent search
        """
        if None is self._hydra_dates:
            self._hydra_dates = {}
            prefix = f'{self.get_id()}::'
            try:
                with db.DBConnection('cache.db') as sg_db:
                    for cur_row in sg_db.select('SELECT name, datetime FROM lastrecentsearch'
                                                ' WHERE substr(name, 1, ?) = ?', [len(prefix), prefix]) or []:
                        self._hydra_dates[cur_row['name'][len(prefix):]] = \
                            SGDatetime.from_timestamp(int(cur_row['datetime']))
            except (BaseException, Exception):
                pass
        return self._hydra_dates

    def hydra_read_dates_save(self, newest):
        # type: (Dict[AnyStr, datetime.datetime]) -> None
        """
        :param newest: the newest release date of each indexer in this recent search
        """
        read = self.hydra_read_dates()
        try:
            with db.DBConnection('cache.db') as sg_db:
                sg_db.mass_action([['INSERT OR REPLACE INTO lastrecentsearch (name, datetime) VALUES (?,?)',
                                    [f'{self.get_id()}::{cur_name}', SGDatetime.timestamp_near(cur_date)]]
                                   for cur_name, cur_date in newest.items()])
        except (BaseException, Exception):
            pass
        read.update(newest)

    def hydra_page_behind(self, items, read, newest):
        # type: (List[etree.Element], Dict[AnyStr, datetime.datetime], Dict[AnyStr, datetime.datetime]) -> Dict
        """
        each indexer is checked against its own date of the last recent search, an indexer new since then has none

        :param items: a page of a recent search
        :param read: the newest release date of each indexer at the last recent search
        :param newest: the newest release date of each indexer in this search, updated here
        :return: the oldest date on the page of each indexer not yet back to its date of the last recent search, the
        search stops once there is none
        """
        oldest = {}
        for cur_item in items:
            name, date = self.item_source(cur_item), self._parse_pub_date(cur_item)
            if name and date:
                newest[name] = max(date, newest.get(name, date))
                oldest[name] = min(date, oldest.get(name, date))
        return {cur_name: cur_date for cur_name, cur_date in oldest.items()
                if cur_name in read and read[cur_name] < cur_date}

    def order_items(self, item_list, **kwargs):
        # type: (List[etree.Element], Any) -> List[etree.Element]
        """
        NZBHydra 2 returns one item of each upload it finds at several indexers, picked by indexer priority, then
        newest; the same order here picks among separate uploads of a release name

        :return: NZBHydra 2 items by indexer priority, then newest first, else as given
        """
        if NewznabConstants.SERVER_HYDRA2 != self.server_type:
            return item_list
        return sorted(item_list, key=lambda cur_item: (
            try_int(self._hydra_attr(cur_item, 'hydraIndexerScore'), 0),
            self._parse_pub_date(cur_item, datetime.datetime.min)), reverse=True)

    def get_show(self,
                 item,  # type: etree.Element
                 **kwargs
                 ):  # type: (...) -> Union[TVShow, None]
        """

        :param item:
        :param kwargs:
        :return:
        """
        show_obj = None
        if 'name_space' in kwargs and 'newznab' in kwargs['name_space']:
            tvid_prodid = self.cache.parse_ids(item, kwargs['name_space'])

            if tvid_prodid:
                try:
                    show_obj = helpers.find_show_by_id(tvid_prodid, no_mapped_ids=False, check_multishow=True)
                except MultipleShowObjectsException:
                    return None
        return show_obj

    def choose_search_mode(self,
                           ep_obj_list,  # type: List[TVEpisode]
                           ep_obj,  # type: TVEpisode
                           hits_per_page=100  # type: int
                           ):  # type: (...) -> Tuple[bool, NeededQualities, int]
        """

        :param ep_obj_list: episode object list
        :param ep_obj: episode object
        :param hits_per_page:
        :return: season search, needed qualities class, max hits
        """
        searches = [eo for eo in ep_obj_list if (not ep_obj.show_obj.is_scene and eo.season == ep_obj.season) or
                    (ep_obj.show_obj.is_scene and eo.scene_season == ep_obj.scene_season)]

        needed = NeededQualities()
        needed.check_needed_types(ep_obj.show_obj)
        for s in searches:
            if needed.all_qualities_needed:
                break
            if not s.show_obj.is_anime and not s.show_obj.is_sports:
                if not getattr(s, 'wanted_quality', None):
                    # this should not happen, the creation is missing for the search in this case
                    logger.warning('wanted_quality property was missing for search, creating it')
                    ep_status, ep_quality = Quality.split_composite_status(ep_obj.status)
                    s.wanted_quality = get_wanted_qualities(ep_obj, ep_status, ep_quality, unaired=True)
                needed.check_needed_qualities(s.wanted_quality)

        if not ep_obj.show_obj.aired_in_season:
            # this should not happen, the creation is missing for the search in this case
            logger.warning('aired_in_season is not set, setting it')
            get_aired_in_season(ep_obj.show_obj)

        per_ep, limit_per_ep = 0, 0
        if needed.need_sd and not needed.need_hd:
            per_ep, limit_per_ep = 10, 25
        if needed.need_hd:
            if not needed.need_sd:
                per_ep, limit_per_ep = 30, 90
            else:
                per_ep, limit_per_ep = 40, 120
        if needed.need_uhd or (needed.need_hd and not self.cats.get(NewznabConstants.CAT_UHD)):
            per_ep += 4
            limit_per_ep += 10
        if ep_obj.show_obj.is_anime or ep_obj.show_obj.is_sports or ep_obj.show_obj.air_by_date:
            rel_per_ep, limit_per_ep = 5, 10
        else:
            rel_per_ep = per_ep
        eps_aired = ep_obj.eps_aired_in_scene_season if ep_obj.show_obj.is_scene else ep_obj.eps_aired_in_season
        rel = max(1, int(ceil(eps_aired * rel_per_ep / hits_per_page)))
        rel_limit = max(1, int(ceil(eps_aired * limit_per_ep / hits_per_page)))
        season_search = rel < (len(searches) * 100 // hits_per_page)
        if not season_search:
            needed = NeededQualities()
            needed.check_needed_types(ep_obj.show_obj)
            if not ep_obj.show_obj.is_anime and not ep_obj.show_obj.is_sports:
                if not getattr(ep_obj, 'wanted_quality', None):
                    ep_status, ep_quality = Quality.split_composite_status(ep_obj.status)
                    ep_obj.wanted_quality = get_wanted_qualities(ep_obj, ep_status, ep_quality, unaired=True)
                needed.check_needed_qualities(ep_obj.wanted_quality)
        else:
            if not ep_obj.show_obj.is_anime and not ep_obj.show_obj.is_sports:
                for cur_ep_obj in ep_obj_list:
                    if not getattr(cur_ep_obj, 'wanted_quality', None):
                        ep_status, ep_quality = Quality.split_composite_status(cur_ep_obj.status)
                        cur_ep_obj.wanted_quality = get_wanted_qualities(cur_ep_obj, ep_status, ep_quality,
                                                                         unaired=True)
                    needed.check_needed_qualities(cur_ep_obj.wanted_quality)
        return (season_search, needed,
                (hits_per_page * 100 // hits_per_page * 2, hits_per_page * int(ceil(rel_limit * 1.5)))[season_search])

    def find_search_results(self,
                            show_obj,  # type: TVShow
                            ep_obj_list,  # type: List[TVEpisode]
                            search_mode,  # type: AnyStr
                            manual_search=False,  # type: bool
                            try_other_searches=False,  # type: bool
                            **kwargs
                            ):  # type: (...) -> Union[Dict[TVEpisode, Dict[TVEpisode, SearchResult]], Dict]
        """

        :param show_obj: show object
        :param ep_obj_list: episode list
        :param search_mode: search mode
        :param manual_search: maunal search
        :param try_other_searches:
        :param kwargs:
        :return:
        """
        check = self._check_auth()
        results = {}  # type: Dict[int, List]
        if (isinstance(check, bool) and not check) or self.should_skip():
            return results

        self.show_obj = show_obj

        item_list = []
        name_space = {}

        searched_scene_season = s_mode = None
        search_list = []
        for ep_obj in ep_obj_list:
            # skip if season already searched
            if (s_mode or 'sponly' == search_mode) and 1 < len(ep_obj_list) \
                    and searched_scene_season == ep_obj.scene_season:
                continue

            # search cache for episode result
            cache_result = self.cache.search_cache(ep_obj, manual_search)
            if cache_result:
                if ep_obj.episode not in results:
                    results[ep_obj.episode] = cache_result
                else:
                    results[ep_obj.episode].extend(cache_result)

                # found result, search next episode
                continue

            s_mode, needed, max_items = self.choose_search_mode(ep_obj_list, ep_obj, hits_per_page=self.limits)
            needed.check_needed_types(self.show_obj)

            if 'sponly' == search_mode:
                searched_scene_season = ep_obj.scene_season

                # get season search params
                search_params = self._season_strings(ep_obj)
            else:
                # get single episode search params
                if s_mode and 1 < len(ep_obj_list):
                    searched_scene_season = ep_obj.scene_season
                    search_params = self._season_strings(ep_obj)
                else:
                    search_params = self._episode_strings(ep_obj)

            search_list += [(search_params, needed, max_items)]

        search_done = []
        for (search_params, needed, max_items) in search_list:
            if self.should_skip(log_warning=False):
                break
            for cur_param in search_params:
                if cur_param in search_done:
                    continue
                search_done += [cur_param]
                items, n_space = self._search_provider(cur_param, search_mode=search_mode, epcount=len(ep_obj_list),
                                                       needed=needed, max_items=max_items,
                                                       try_all_searches=try_other_searches)
                item_list += items
                name_space.update(n_space)
                if self.should_skip():
                    break

        return self.finish_find_search_results(
            show_obj, ep_obj_list, search_mode, manual_search, results, item_list, name_space=name_space)

    @staticmethod
    def _parse_pub_date(item, default=None):
        # type: (etree.Element, Union[int, None]) -> Union[datetime.datetime, None]
        """

        :param item:
        :param default:
        :return:
        """
        parsed_date = default
        try:
            p = item.findtext('pubDate')
            if p:
                p = parser.parse(p, fuzzy=True)
                try:
                    p = p.astimezone(SG_TIMEZONE)
                except (BaseException, Exception):
                    pass
                if isinstance(p, datetime.datetime):
                    parsed_date = p.replace(tzinfo=None)
        except (BaseException, Exception):
            pass

        return parsed_date

    @staticmethod
    def parse_size_uid(item,  # type: etree.Element
                        ns,  # type: Dict
                        default=-1  # type: int
                        ):  # type: (...) -> Tuple[int, Union[AnyStr, None]]
        """

        :param item:
        :param ns:
        :param default:
        :return:
        """
        parsed_size = default
        uid = None
        try:
            if ns and 'newznab' in ns:
                for attr in item.findall(f'{ns["newznab"]}attr'):
                    if 'size' == attr.get('name', ''):
                        parsed_size = try_int(attr.get('value'), -1)
                    elif 'guid' == attr.get('name', ''):
                        uid = attr.get('value')
        except (BaseException, Exception):
            pass
        return parsed_size, uid

    def _search_provider(self,
                         search_params,  # type: Dict[AnyStr, List[Dict[AnyStr, List[AnyStr]]]]
                         needed=NeededQualities(need_all=True),  # type: NeededQualities
                         max_items=400,  # type: int
                         try_all_searches=False,   # type: bool
                         **kwargs
                         ):  # type: (...) -> Tuple[List, Dict]
        """

        :param search_params:
        :param needed:
        :param max_items:
        :param try_all_searches:
        :param kwargs:
        :return:
        """
        results, n_spaces = [], {}
        if self.should_skip():
            return results, n_spaces

        api_key = self._check_auth()
        if isinstance(api_key, bool) and not api_key:
            return results, n_spaces

        base_params = {'t': 'tvsearch',
                       'maxage': sickgear.USENET_RETENTION or 0,
                       'limit': self.limits,
                       'offset': 0}

        if self._noname in self.url.lower():
            base_params['extended'] = '1'
        else:
            base_params['attrs'] = ','.join([k for k, v in NewznabConstants.providerToIndexerMapping.items()
                                             if v in self.caps] + ['guid'])

        if NewznabConstants.SERVER_HYDRA2 == self.server_type:
            indexers = self.hydra_indexers_param()
            if None is indexers:
                logger.log(f'{self.name} has no indexer left to search, each is unticked, searched at a provider here,'
                           f' or waits for its host')
                return results, n_spaces
            if indexers:
                base_params['indexers'] = indexers
            # each release is listed once per indexer, so a season search sized for one indexer pages through copies;
            # a recent search reads up to 7 pages, as the releases of 10 minutes of several indexers can need more than
            # 5, it stops sooner once each indexer is back to its date of the last search
            max_items = (min(max_items, 400), 600)['Cache' in search_params]

        base_params_rss = {'num': self.limits, 'dl': '1'}
        rss_fallback = False

        if isinstance(api_key, string_types) and api_key not in ('0', ''):
            base_params['apikey'] = api_key
            base_params_rss['r'] = api_key
            args = re.findall(r'.*?([ir])\s*=\s*([^\s&;]*)', api_key)
            if 1 <= len(args):
                for (cur_key, cur_value) in args:
                    base_params_rss[cur_key] = cur_value
                    if 'r' == cur_key:
                        rss_fallback = True
                        base_params['apikey'] = cur_value
                if not rss_fallback:
                    logger.warning('Invalid API key config for API to RSS fallback,'
                                   ' not found: i=num&r=key or i=&r=key or &r=key')
                    return results, n_spaces

        for mode in search_params:
            params = dict(needed=needed, max_items=max_items, try_all_searches=try_all_searches,
                          base_params=base_params, base_params_rss=base_params_rss)
            results, n_spaces = self._search_core(search_params, **params)
            if not self.should_skip() and not results and rss_fallback and 'Cache' == mode:
                results, n_spaces = self._search_core(search_params, use_rss=True, **params)
            break
        return results, n_spaces

    def _search_core(self, search_params, needed=None, max_items=400, try_all_searches=False,
                     use_rss=False, base_params=None, base_params_rss=None):

        results, n_spaces = [], {}
        total, cnt, search_url, exit_log = 0, len(results), '', True

        cat_sport = self.cats.get(NewznabConstants.CAT_SPORT, ['5060'])
        cat_anime = self.cats.get(NewznabConstants.CAT_ANIME, ['5070'])
        cat_hd = self.cats.get(NewznabConstants.CAT_HD, ['5040'])
        cat_sd = self.cats.get(NewznabConstants.CAT_SD, ['5030'])
        cat_uhd = self.cats.get(NewznabConstants.CAT_UHD)
        cat_webdl = self.cats.get(NewznabConstants.CAT_WEBDL)

        for mode in search_params:
            if self.should_skip(log_warning=False):
                break
            for i, params in enumerate(search_params[mode]):  # type: int, List[Dict[AnyStr, List[AnyStr]]]

                if self.should_skip(log_warning=False):
                    break

                # category ids
                cat = []
                if 'Episode' == mode or 'Season' == mode:
                    if not (any(x in params for x in
                                [v for c, v in self.caps.items()
                                 if c not in [NewznabConstants.SEARCH_EPISODE, NewznabConstants.SEARCH_SEASON]])):
                        logger.log('Show is missing either an id or search term for search')
                        continue

                if needed.need_anime:
                    cat.extend(cat_anime)
                if needed.need_sports:
                    cat.extend(cat_sport)

                if needed.need_hd:
                    cat.extend(cat_hd)
                if needed.need_sd:
                    cat.extend(cat_sd)
                if needed.need_uhd and None is not cat_uhd:
                    cat.extend(cat_uhd)
                if needed.need_webdl and None is not cat_webdl:
                    cat.extend(cat_webdl)

                if self.cat_ids or len(cat):
                    base_params['cat'] = ','.join(sorted(set((self.cat_ids.split(',') if self.cat_ids else []) + cat)))
                    base_params_rss['t'] = base_params['cat']

                request_params = base_params.copy()
                if 'Propers' == mode \
                        and 'q' in params and not (any(x in params for x in ['season', 'ep'])):
                    request_params['t'] = 'search'
                request_params.update(params)

                # workaround a strange glitch
                if sum([ord(i) for i in self.get_id()]) in [383] and 5 == 14 - request_params['maxage']:
                    request_params['maxage'] += 1
                # NZBHydra 2 has its own "Maximum results age" setting, a search sends no usenet retention, a propers
                # search still sends its few days
                if self._no_maxage or (NewznabConstants.SERVER_HYDRA2 == self.server_type and 'Propers' != mode):
                    request_params.pop('maxage', None)

                # a recent search at NZBHydra 2 stops by the dates of each indexer, not by the first and last of a page
                hydra_read = hydra_behind = None
                hydra_newest = {}
                if 'Cache' == mode and not use_rss and NewznabConstants.SERVER_HYDRA2 == self.server_type:
                    hydra_read = self.hydra_read_dates()

                offset = 0
                batch_count = not 0
                first_date = last_date = None

                # stop after the page at offset max_items, 500 items per query by default
                while (offset <= total) and (offset < max_items) and batch_count:
                    cnt = len(results)

                    if 'Cache' == mode and use_rss:
                        search_url = f'{self.url}rss?{urlencode(base_params_rss)}'
                    else:
                        search_url = f'{self.url}api?{urlencode(request_params)}'
                    i and time.sleep(2.1)

                    data = self.get_url(search_url)

                    if self.should_skip() or not data:
                        break

                    # hack this in until it's fixed server side
                    if not data.startswith('<?xml'):
                        data = f'<?xml version="1.0" encoding="ISO-8859-1" ?>{data}'

                    try:
                        parsed_xml, n_spaces = self.cache.parse_and_get_ns(data)
                        items = parsed_xml.findall('channel/item')
                    except (BaseException, Exception):
                        logger.warning(f'Error trying to load {self.name} RSS feed')
                        break

                    if not self._check_auth_from_data(parsed_xml, search_url):
                        if self._no_maxage and None is not request_params.pop('maxage', None):
                            continue  # the provider does not take maxage, search again without it
                        break

                    if 'rss' != parsed_xml.tag:
                        logger.warning(f'Resulting XML from {self.name} isn\'t RSS, not parsing it')
                        break

                    i and time.sleep(2.1)

                    hydra_hosts = {}
                    for item in items:

                        # learn the host of each NZBHydra 2 indexer from its results
                        name = self.item_source(item)
                        if name:
                            hydra_hosts[name] = self._hydra_attr(item, 'hydraIndexerHost') or hydra_hosts.get(name, '')

                        title, url = self._title_and_url(item)
                        if title and url:
                            results.append(item)
                        else:
                            logger.debug(f'The data returned from {self.name} is incomplete, this result is unusable')

                    self._hydra_hosts_update(hydra_hosts)

                    # get total and offset attributes
                    try:
                        if 0 == total:
                            total = (try_int(parsed_xml.find(
                                f'.//{n_spaces["newznab"]}response').get('total', 0)), 1000)['Cache' == mode]
                            hits = (total // self.limits + int(0 < (total % self.limits)))
                            hits += int(0 == hits)
                        offset = try_int(parsed_xml.find(f'.//{n_spaces["newznab"]}response').get('offset', 0))
                    except (AttributeError, KeyError):
                        if not use_rss:
                            break
                        total = len(items)

                    # No items found, prevent from doing another search
                    if 0 == total:
                        break

                    # log each page when it is read, the last page too
                    batch_count = self._log_result(results, mode, cnt, search_url)
                    exit_log = exit_log and not batch_count

                    # Cache mode, prevent from doing another search
                    if None is not hydra_read:
                        hydra_behind = self.hydra_page_behind(items, hydra_read, hydra_newest)
                        if not hydra_behind:
                            break
                    elif 'Cache' == mode:
                        if items and len(items):
                            if not first_date:
                                first_date = self._parse_pub_date(items[0])
                            last_date = self._parse_pub_date(items[-1])
                        if not first_date or not last_date or not self.last_recent_search or \
                                last_date <= self.last_recent_search or use_rss:
                            break

                    if offset != request_params['offset']:
                        logger.log('Ask your newznab provider to fix their newznab responses')
                        break

                    request_params['offset'] += request_params['limit']
                    if total <= request_params['offset']:
                        break

                    # there are more items available than the amount given in one call, grab some more
                    items = total - request_params['offset']
                    logger.debug(f'{items} more item{helpers.maybe_plural(items)} to fetch from a batch of up to'
                                 f' {request_params["limit"]} items.')

                if hydra_newest:
                    if hydra_behind and max_items <= request_params['offset']:
                        not_read = ', '.join(f'{cur_name} from {hydra_read[cur_name]} to {cur_date}'
                                             for cur_name, cur_date in sorted(hydra_behind.items()))
                        logger.warning(f'{self.name} recent search stopped at {request_params["offset"]} items,'
                                       f' releases posted at {not_read} were not read')
                    # an indexer with no date yet is read one page, the log says that it is not a fault
                    new_names = sorted(set(hydra_newest) - set(hydra_read), key=str.lower)
                    if new_names:
                        logger.log(f'{self.name} recent search read one page for {", ".join(new_names)}, with no'
                                   f' release date kept from an earlier search; from the next search on, each indexer'
                                   f' is read back to its newest release of the search before')
                    self.hydra_read_dates_save(hydra_newest)
                    # the newest release of all indexers is the date of this recent search, e.g. for the history page
                    first_date = max(hydra_newest.values())

                if 'Cache' == mode and first_date:
                    if self.last_recent_search and last_date and self.last_recent_search < last_date \
                            and max_items <= request_params['offset']:
                        logger.warning(f'{self.name} recent search stopped at {request_params["offset"]} items,'
                                       f' releases posted from {self.last_recent_search} to {last_date} were not read')
                    self.last_recent_search = first_date

                if exit_log:
                    self._log_search(mode, len(results), search_url)

                if not try_all_searches and any(x in request_params for x in [
                    v for c, v in self.caps.items()
                    if c not in [NewznabConstants.SEARCH_EPISODE, NewznabConstants.SEARCH_SEASON,
                                 NewznabConstants.SEARCH_TEXT]]) and len(results):
                    break

        return results, n_spaces

    def find_propers(self,
                     search_date=None,  # type: Union[datetime.date, None]
                     shows=None,  # type: Union[List[int, int], None]
                     anime=None,  # type: Union[List[int, int], None]
                     **kwargs
                     ):  # type: (...) -> List[classes.Proper]
        """

        :param search_date:
        :param shows:
        :param anime:
        :param kwargs:
        :return:
        """
        results = self._get_cached_propers(search_date)

        check = self._check_auth()
        if isinstance(check, bool) and not check:
            return results

        index = 0

        search_terms = []
        regex = []
        if shows:
            if None is not  self.support_or:
                search_terms += [self.support_or.join(['.proper.', '.repack.', '.real.'])]
            else:
                search_terms += ['.proper.', '.repack.', '.real.']
            regex += ['proper|repack', Quality.real_check]
            proper_check = re.compile(rf'(?i)(\b{"|".join(regex)}\b)')
        if anime:
            terms = 'v2|v3|v4|v5|v6|v7|v8|v9'
            search_terms += [terms]
            regex += [terms]
            proper_check = re.compile(rf'(?i)({"|".join(regex)})')

        urls = []
        while index < len(search_terms):
            if self.should_skip(log_warning=False):
                break

            search_params = {'q': search_terms[index], 'maxage': sickgear.BACKLOG_LIMITED_PERIOD + 2}
            # if alt_search:
            #
            #     if do_search_alt:
            #         search_params['t'] = 'search'
            #         index += 1
            #
            #     do_search_alt = not do_search_alt
            #
            # else:
            #     index += 1
            index += 1

            items, n_space = self._search_provider({'Propers': [search_params]})

            for item in items:

                (title, url) = self._title_and_url(item)

                # noinspection PyUnboundLocalVariable
                if not proper_check.search(title) or url in urls:
                    continue
                urls.append(url)

                result_date = self._parse_pub_date(item)
                if not result_date:
                    logger.log(f'Unable to figure out the date for entry {title}, skipping it')
                    continue

                result_size, result_uid = self.parse_size_uid(item, ns=n_space)
                if not search_date or search_date < result_date:
                    show_obj = self.get_show(item, name_space=n_space)
                    search_result = classes.Proper(title, url, result_date, self.show_obj, parsed_show_obj=show_obj,
                                                   size=result_size, puid=result_uid, source=self.item_source(item))
                    results.append(search_result)

            time.sleep(0.5)

        return results

    def _log_result(self, results, mode, cnt, url):
        count = len(results) - cnt
        if count:
            self._log_search(mode, count, url)
        return count

    def __str__(self):
        return 'NewznabProvider: %s (%s); server type: %s; enabled searches: %s' % \
               (self.name, ('disabled', 'enabled')[self.enabled in (True, 1)],
                NewznabConstants.server_types.get(self.server_type, 'unknown'),
                ','.join(en[1] for en in
                         ((getattr(self, 'enable_recentsearch', False), 'recent'),
                          (getattr(self, 'enable_backlog', False), 'backlog'),
                          (getattr(self, 'enable_scheduled_backlog', False), 'scheduled')) if en[0]) or 'None')

    def __repr__(self):
        return self.__str__()

    def ui_string(self, key):
        return (self._noname in (self.url or '').lower() and f'{self.get_id()}_tip' == key
                and 'must select "High-performance" at site in profile section -> "Search & Browsing"'
                or '')


class NewznabCache(tvcache.TVCache):

    def __init__(self, provider):
        tvcache.TVCache.__init__(self, provider, interval=5)

    # helper method to read the namespaces from xml
    @staticmethod
    def parse_and_get_ns(data):
        # type: (AnyStr) -> Tuple[etree.Element, Dict]
        """

        :param data:
        :return:
        """
        events = 'start', 'start-ns'
        root = None
        ns = {}
        for event, elem in etree.iterparse(BytesIO(data.encode('utf-8')), events):
            if 'start-ns' == event:
                ns[elem[0]] = '{%s}' % elem[1]
            elif 'start' == event:
                if None is root:
                    root = elem
        return root, ns

    def update_cache(self,
                     needed=NeededQualities(need_all=True),  # type: NeededQualities
                     **kwargs
                     ):
        """

        :param needed: needed qualites class
        :param kwargs:
        """
        if 4489 != sickgear.RECENTSEARCH_INTERVAL or self.should_update():
            self.names_new = 0
            n_spaces = {}
            try:
                check = self.check_auth()
                if isinstance(check, bool) and not check:
                    items = None
                else:
                    (items, n_spaces) = self.provider.cache_data(needed=needed)
            except (BaseException, Exception) as e:
                logger.error(f'Error updating Cache: {ex(e)}')
                items = None

            if items:
                self.clear_cache(note_names=True)

                # parse data, the log lines of an item of NZBHydra 2 name its indexer, e.g. [Hydra::abNZB]
                sql_l = []
                thread_name = threading.current_thread().name
                try:
                    for item in items:
                        threading.current_thread().name = self.provider.source_thread_name(
                            thread_name, self.provider.item_source(item))
                        ci = self.parse_item(n_spaces, item)
                        if None is not ci:
                            sql_l.append(ci)
                finally:
                    threading.current_thread().name = thread_name

                if sql_l:
                    with self.get_snatch_db() as sg_db:
                        sg_db.mass_action(sql_l)

            # set updated as time the attempt to fetch data is
            self.set_last_update()
            self.log_update(len(items or []))

    @staticmethod
    def parse_ids(item, ns):
        # type: (etree.Element, Dict) -> Dict[int, int]
        """

        :param item:
        :param ns:
        :return:
        """
        ids = {}
        if 'newznab' in ns:
            for attr in item.findall(f'{ns["newznab"]}attr'):
                if attr.get('name', '') in NewznabConstants.providerToIndexerMapping:
                    v = try_int((str(attr.get('value')) or '').replace('tt', ''))
                    if 0 < v:
                        ids[NewznabConstants.providerToIndexerMapping[attr.get('name')]] = v
        return ids

    # overwrite method with that parses the rageid from the newznab feed
    def parse_item(self,
                   ns,  # type: Dict
                   item  # type: etree.Element
                   ):  # type: (...) -> Union[List[AnyStr, List[Any]], None]
        """

        :param ns:
        :param item:
        :return:
        """
        title, url = self._title_and_url(item)

        ids = self.parse_ids(item, ns)
        parsed_size, uid = NewznabProvider.parse_size_uid(item, ns)

        if title and url:
            return self.add_cache_entry(title, url, tvid_prodid=ids, size=parsed_size, uid=uid,
                                        source=self.provider.item_source(item))

        logger.debug(f'Data returned from the {self.provider.name} feed is incomplete, this result is unusable')
