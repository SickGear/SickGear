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
import hashlib
import itertools
import os
import re
import sqlite3
import sys
import time

import sickgear
from exceptions_helper import AuthException, ex, MultipleShowObjectsException
from . import db, helpers, logger, show_name_helpers
from .classes import SearchResult
from .common import Quality
from .name_parser.parser import InvalidNameException, InvalidShowException, NameParser, ParseResult
from .rssfeeds import RSSFeeds
from .sgdatetime import SGDatetime
from .tv import TVEpisode

# noinspection PyUnreachableCode
if False:
    from typing import Any, AnyStr, Dict, List, Optional, Tuple, Union
    from providers.generic import GenericProvider, NZBProvider, TorrentProvider


def release_id(url):
    # type: (AnyStr) -> int
    """
    :return: the row id of a release, a 64 bit hash of its full link, as a signed int for sqlite
    """
    return int.from_bytes(hashlib.blake2b((url or '').encode('utf-8'), digest_size=8).digest(), 'big', signed=True)


def link_values(provider):
    # type: (AnyStr) -> Tuple[AnyStr, List[Tuple[AnyStr, AnyStr]]]
    """
    :param provider: a provider id
    :return: the url that the links of the provider begin with, and the secrets a link can carry (LINK_ATTRS, each
    kept as {name}), longest first, as the provider has them now; nothing for a provider that is gone
    """
    prov_obj = sickgear.providers.get_by_id(provider)
    if not prov_obj:
        return '', []
    provider_cls = sickgear.GenericProvider
    base = provider_cls.held_url(prov_obj)
    base = base if base.startswith('http') else ''
    secrets = []
    for cur_name in provider_cls.LINK_ATTRS:
        value = getattr(prov_obj, cur_name, None)
        value = isinstance(value, str) and value.strip()
        if provider_cls.is_auth(value) and 4 <= len(value):
            secrets.append((cur_name, value))
    return base, sorted(secrets, key=lambda _s: -len(_s[1]))


def link_form(provider, url, values=None):
    # type: (AnyStr, AnyStr, Optional[Tuple[AnyStr, List[Tuple[AnyStr, AnyStr]]]]) -> AnyStr
    """
    :param provider: a provider id
    :param url: a link the provider gave
    :param values: link_values of the provider, read here when not given
    :return: the link as the snatch cache keeps it, the address of the provider as {url}, each setting as {name}
    """
    base, secrets = values or link_values(provider)
    url = url or ''
    if base and url.startswith(base):
        url = '{url}' + url[len(base):]
    for cur_name, cur_value in secrets:
        # a short value only where it stands alone, as the log filter does
        url = re.sub((r'(?<![a-zA-Z0-9])%s(?![a-zA-Z0-9])', '%s')[7 < len(cur_value)] % re.escape(cur_value),
                     '{%s}' % cur_name, url)
    return url


def link_fill(provider, form, values=None):
    # type: (AnyStr, AnyStr, Optional[Tuple[AnyStr, List[Tuple[AnyStr, AnyStr]]]]) -> AnyStr
    """
    :param provider: a provider id
    :param form: a link as the snatch cache keeps it, see link_form
    :param values: link_values of the provider, read here when not given
    :return: the link with the address and settings the provider has now
    """
    form = form or ''
    if '{' not in form:
        return form
    base, secrets = values or link_values(provider)
    if base and form.startswith('{url}'):
        form = base + form[len('{url}'):]
    for cur_name, cur_value in secrets:
        form = form.replace('{%s}' % cur_name, cur_value)
    return form


def proper_level(title, show_obj, log=True):
    """
    :param title: a release name
    :param show_obj: the show of the release
    :param log: log the parse, the cache page reads many names and logs none
    :return: whether the release is a repack, and its proper level, as a search result of the cache gets them
    """
    np = NameParser(False, show_obj=show_obj)
    try:
        parsed_result = np.parse(title, log_result=log)
        extra_info_no_name = parsed_result.extra_info_no_name()
        version = parsed_result.version
        is_anime = parsed_result.is_anime
    except (BaseException, Exception):
        extra_info_no_name = None
        version = -1
        is_anime = False
    return Quality.get_proper_level(extra_info_no_name, version, is_anime, check_is_repack=True)


def fill_ranking(batch=500):
    """
    once, after a start, keep the repack and proper level with each release of the snatch cache that has none, those
    added before they were kept; in batches, so a search or the cache page is not held up for long; an error ends it,
    the page parses the rest as it shows them and the next start goes on
    """
    last = done = 0
    try:
        with db.DBConnection('snatch.db') as sg_db:
            if not sg_db.has_column('release_cache', 'properlevel'):
                return
        while True:
            with db.DBConnection('snatch.db') as sg_db:
                rows = sg_db.select('SELECT seq, name, indexer, indexerid FROM release_cache'
                                    ' WHERE properlevel IS NULL AND seq > ? ORDER BY seq LIMIT ?', [last, batch])
            if not rows:
                break
            kept = []
            for cur_row in rows:
                show_obj = helpers.find_show_by_id({cur_row['indexer']: cur_row['indexerid']}, no_exceptions=True)
                is_repack, properlevel = proper_level(cur_row['name'], show_obj, log=False)
                kept.append([int(is_repack), properlevel, cur_row['seq']])
            with db.DBConnection('snatch.db') as sg_db:
                sg_db.mass_action([['UPDATE release_cache SET is_repack = ?, properlevel = ? WHERE seq = ?', _v]
                                   for _v in kept])
            last, done = rows[-1]['seq'], done + len(kept)
            time.sleep(0.1)
    except (BaseException, Exception) as e:
        logger.warning(f'Ranking the releases of the snatch cache stopped after {done}: {ex(e)}')
        return
    done and logger.log(f'Ranked {done} release{("s", "")[1 == done]} of the snatch cache')


class ReleaseProviders(object):
    """
    a provider kept as a small number in the tables of snatch.db, its pid in release_provider
    """
    ids = {}  # type: Dict[AnyStr, int]

    @classmethod
    def reset(cls, provider=None):
        if None is provider:
            cls.ids = {}
        else:
            cls.ids.pop(provider, None)

    @classmethod
    def get_id(cls, sg_db, provider):
        # type: (Any, AnyStr) -> int
        """
        :return: the pid of a provider, added when new
        """
        if provider not in cls.ids:
            sg_db.action('INSERT OR IGNORE INTO release_provider (provider) VALUES (?)', [provider])
            cls.ids[provider] = sg_db.select('SELECT pid FROM release_provider WHERE provider = ?',
                                             [provider])[0]['pid']
        return cls.ids[provider]


class ReleaseLinks(object):
    """
    the links of a provider share a start and an end, e.g. the site address and an api key, each kept once in
    release_link; a row of release_cache holds only the part between, or the whole link when no pattern fits it
    """
    cap = 8  # patterns per provider, a link past them is stored whole
    min_shared = 12  # a pattern keeps at least this many characters out of each row
    patterns = {}  # type: Dict[AnyStr, List[Tuple[int, AnyStr, AnyStr]]]
    last_whole = {}  # type: Dict[AnyStr, AnyStr]

    @classmethod
    def reset(cls, provider=None):
        if None is provider:
            cls.patterns, cls.last_whole = {}, {}
        else:
            cls.patterns.pop(provider, None)
            cls.last_whole.pop(provider, None)

    @classmethod
    def load(cls, sg_db, provider):
        if provider not in cls.patterns:
            cls.patterns[provider] = [(r['link_id'], r['prefix'], r['suffix']) for r in sg_db.select(
                'SELECT link_id, prefix, suffix FROM release_link WHERE provider = ?',
                [ReleaseProviders.get_id(sg_db, provider)]) or []]
        return cls.patterns[provider]

    @staticmethod
    def shared(url, other):
        # type: (AnyStr, AnyStr) -> Tuple[AnyStr, AnyStr]
        """
        :return: the start and end two links share, the start cut back to its last / or = and the end cut forward to
        its first character that is not a letter or digit, so ids that share their first or last digits stay in the row
        """
        n = 0
        while n < min(len(url), len(other)) and url[n] == other[n]:
            n += 1
        prefix = url[:n]
        cut = max(prefix.rfind('/'), prefix.rfind('='))
        prefix = prefix[:cut + 1]
        rest, other_rest = url[len(prefix):], other[len(prefix):]
        n = 0
        while n < min(len(rest), len(other_rest)) and rest[-1 - n] == other_rest[-1 - n]:
            n += 1
        suffix = rest[len(rest) - n:]
        cut = next((i for i, c in enumerate(suffix) if not c.isalnum()), len(suffix))
        suffix = suffix[cut:]
        if len(prefix) + len(suffix) >= len(url) or len(prefix) + len(suffix) >= len(other):
            return '', ''
        return prefix, suffix

    @classmethod
    def split(cls, sg_db, provider, url):
        # type: (Any, AnyStr, AnyStr) -> Tuple[int, AnyStr]
        """
        :return: the link_id of the pattern and the part of the link between its start and end, or 0 and the whole link
        """
        url = url or ''
        patterns = cls.load(sg_db, provider)
        for cur_id, cur_prefix, cur_suffix in sorted(patterns, key=lambda p: -len(p[1]) - len(p[2])):
            if len(url) > len(cur_prefix) + len(cur_suffix) and url.startswith(cur_prefix) \
                    and url.endswith(cur_suffix):
                return cur_id, url[len(cur_prefix):len(url) - len(cur_suffix)]
        other, cls.last_whole[provider] = cls.last_whole.get(provider), url
        if other and other != url and len(patterns) < cls.cap:
            prefix, suffix = cls.shared(url, other)
            if cls.min_shared <= len(prefix) + len(suffix):
                pid = ReleaseProviders.get_id(sg_db, provider)
                sg_db.action('INSERT OR IGNORE INTO release_link (provider, prefix, suffix) VALUES (?,?,?)',
                             [pid, prefix, suffix])
                link_id = sg_db.select('SELECT link_id FROM release_link WHERE provider = ? AND prefix = ?'
                                       ' AND suffix = ?', [pid, prefix, suffix])[0]['link_id']
                patterns.append((link_id, prefix, suffix))
                return link_id, url[len(prefix):len(url) - len(suffix)]
        return 0, url


class ReleaseSources(object):
    """
    the indexer behind an aggregating provider, e.g. NZBHydra 2, kept once in release_source, a row of release_cache
    holds its source_id
    """
    ids = {}  # type: Dict[AnyStr, Dict[AnyStr, int]]

    @classmethod
    def reset(cls, provider=None):
        if None is provider:
            cls.ids = {}
        else:
            cls.ids.pop(provider, None)

    @classmethod
    def get_id(cls, sg_db, provider, name):
        # type: (Any, AnyStr, AnyStr) -> Optional[int]
        """
        :return: the source_id of the indexer of a provider, added when new, or None for no indexer
        """
        if not name:
            return None
        pid = ReleaseProviders.get_id(sg_db, provider)
        if provider not in cls.ids:
            cls.ids[provider] = {r['name']: r['source_id'] for r in sg_db.select(
                'SELECT source_id, name FROM release_source WHERE provider = ?', [pid]) or []}
        if name not in cls.ids[provider]:
            sg_db.action('INSERT OR IGNORE INTO release_source (provider, name) VALUES (?,?)', [pid, name])
            cls.ids[provider][name] = sg_db.select('SELECT source_id FROM release_source WHERE provider = ?'
                                                   ' AND name = ?', [pid, name])[0]['source_id']
        return cls.ids[provider][name]


class ReleaseTrackers(object):
    """
    the trackers at the end of a magnet link, each kept once for its provider in release_tracker under a code of two
    characters; a row holds the codes of its trackers in their order, so the same link comes back whatever their order
    """
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
    codes = {}  # type: Dict[AnyStr, Dict[AnyStr, AnyStr]]

    @classmethod
    def reset(cls, provider=None):
        if None is provider:
            cls.codes = {}
        else:
            cls.codes.pop(provider, None)

    @classmethod
    def load(cls, sg_db, provider):
        if provider not in cls.codes:
            cls.codes[provider] = {r['url']: r['code'] for r in sg_db.select(
                'SELECT code, url FROM release_tracker WHERE provider = ?',
                [ReleaseProviders.get_id(sg_db, provider)]) or []}
        return cls.codes[provider]

    @classmethod
    def split(cls, sg_db, provider, url):
        # type: (Any, AnyStr, AnyStr) -> Tuple[AnyStr, Optional[AnyStr]]
        """
        :return: the link before its trackers and the codes of the trackers, or the whole link and None when it is not
        a magnet link that ends with its trackers
        """
        if not url.startswith('magnet:?'):
            return url, None
        params = url[len('magnet:?'):].split('&')
        n = next((i for i, p in enumerate(params) if p.startswith('tr=')), len(params))
        # a tracker between other parts, or no part before the trackers, is not kept apart, the link stays whole
        if not n or len(params) == n or not all(p.startswith('tr=') for p in params[n:]):
            return url, None
        known = cls.load(sg_db, provider)
        codes = []
        for cur_tracker in (p[len('tr='):] for p in params[n:]):
            code = known.get(cur_tracker)
            if None is code:
                if len(cls.digits) ** 2 <= len(known):
                    return url, None
                code = cls.digits[len(known) // len(cls.digits)] + cls.digits[len(known) % len(cls.digits)]
                pid = ReleaseProviders.get_id(sg_db, provider)
                sg_db.action('INSERT OR IGNORE INTO release_tracker (provider, code, url) VALUES (?,?,?)',
                             [pid, code, cur_tracker])
                code = known[cur_tracker] = sg_db.select(
                    'SELECT code FROM release_tracker WHERE provider = ? AND url = ?',
                    [pid, cur_tracker])[0]['code']
            codes.append(code)
        return 'magnet:?' + '&'.join(params[:n]), ''.join(codes)


def split_link(sg_db, provider, url):
    # type: (Any, AnyStr, AnyStr) -> Tuple[int, AnyStr, Optional[AnyStr]]
    """
    :return: the link_id of the pattern, the part of the link a row keeps, and the codes of its trackers or None
    """
    head, trackers = ReleaseTrackers.split(sg_db, provider, url or '')
    link_id, link = ReleaseLinks.split(sg_db, provider, head)
    return link_id, link, trackers


def form_links():
    """
    at each start, a link snatch.db keeps with the address or dupe details of its provider gets the placeholders of
    link_form, e.g. the links of a build before link_form or of one run since without it, and a release its id from its
    link as kept now; of a release kept twice, the row with that id already stays; the first run keeps a copy of
    snatch.db
    """
    with db.DBConnection('snatch.db') as sg_db:
        providers = {_r['pid']: _r['provider'] for _r in sg_db.select('SELECT pid, provider FROM release_provider')}
        values = {_pid: link_values(_p) for _pid, _p in providers.items()}
        sql_l = []
        for cur_row in sg_db.select('SELECT link_id, provider, prefix, suffix FROM release_link'):
            cur_values = values.get(cur_row['provider'])
            if cur_values:
                prefix, suffix = (link_form('', cur_row[_c], cur_values) for _c in ('prefix', 'suffix'))
                if (prefix, suffix) != (cur_row['prefix'], cur_row['suffix']):
                    sql_l.append(['UPDATE OR IGNORE release_link SET prefix = ?, suffix = ? WHERE link_id = ?',
                                  [prefix, suffix, cur_row['link_id']]])
        for cur_row in sg_db.select('SELECT provider, code, url FROM release_tracker'):
            cur_values = values.get(cur_row['provider'])
            if cur_values:
                url = link_form('', cur_row['url'], cur_values)
                if url != cur_row['url']:
                    sql_l.append(['UPDATE OR IGNORE release_tracker SET url = ? WHERE provider = ? AND code = ?',
                                  [url, cur_row['provider'], cur_row['code']]])
        for cur_row in sg_db.select('SELECT seq, provider, link FROM release_cache'):
            cur_values = values.get(cur_row['provider'])
            if cur_values:
                link = link_form('', cur_row['link'], cur_values)
                if link != cur_row['link']:
                    sql_l.append(['UPDATE release_cache SET link = ? WHERE seq = ?', [link, cur_row['seq']]])
        if not sql_l:
            return
        with db.DBConnection() as main_db:
            first = not main_db.has_flag('snatch_link_form')
        if first:
            # a copy as kept before the first change, for a return to a build without link_form
            copy_file = sg_db.connection.execute('PRAGMA database_list').fetchone()[2] + '.v1-link-form'
            if not os.path.isfile(copy_file):
                with sqlite3.connect(copy_file) as copy_db:
                    sg_db.connection.backup(copy_db)
                copy_db.close()
        sg_db.mass_action(sql_l)
        # the id of a release is the hash of its link as kept now; a row whose new id another row has is a release kept
        # twice, and goes
        rows = sg_db.select('SELECT seq, id, url FROM release_cache_url')
        new_ids = {_r['seq']: release_id(_r['url']) for _r in rows if release_id(_r['url']) != _r['id']}
        new_ids and sg_db.mass_action([['UPDATE OR IGNORE release_cache SET id = ? WHERE seq = ?', [_id, _seq]]
                                       for _seq, _id in new_ids.items()])
        twice = [_r['seq'] for _r in sg_db.select('SELECT seq, id FROM release_cache')
                 if _r['seq'] in new_ids and new_ids[_r['seq']] != _r['id']]
        twice and sg_db.mass_action([['DELETE FROM release_cache WHERE seq = ?', [_seq]] for _seq in twice])
        if first:
            with db.DBConnection() as main_db:
                main_db.add_flag('snatch_link_form')
        removed = twice and f', removed {len(twice)} release{("s", "")[1 == len(twice)]} kept twice' or ''
        logger.log(f'Changed {len(sql_l)} snatch cache link{("s", "")[1 == len(sql_l)]} to keep a provider address and'
                   f' dupe details as placeholders{removed}')
    ReleaseLinks.reset()
    ReleaseTrackers.reset()


def import_provider_cache():
    """
    move the releases of provider_cache in cache.db, as kept by an older version, into snatch.db; a link already there
    is ignored, so a second run, or a run after a stop part way, adds nothing twice; provider_cache is left empty
    """
    with db.DBConnection('cache.db') as cache_db:
        if not cache_db.has_table('provider_cache'):
            return
        rows = cache_db.select('SELECT * FROM provider_cache ORDER BY time') or []
        if not rows:
            return
        logger.log(f'Moving {len(rows)} release{("s", "")[1 == len(rows)]} of provider_cache into snatch.db')
        ReleaseProviders.reset()
        ReleaseLinks.reset()
        ReleaseTrackers.reset()
        with db.DBConnection('snatch.db') as snatch_db:
            sql_l = []
            values = {}
            for cur_row in rows:
                provider = cur_row['provider']
                values.setdefault(provider, link_values(provider))
                url = link_form(provider, cur_row['url'], values[provider])
                link_id, link, trackers = split_link(snatch_db, provider, url)
                sql_l.append([
                    'INSERT OR IGNORE INTO release_cache (id, provider, name, season, episodes, indexer, indexerid,'
                    ' link_id, link, trackers, time, quality, release_group, version, size, uid)'
                    ' VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    [release_id(url), ReleaseProviders.get_id(snatch_db, provider),
                     cur_row['name'], cur_row['season'],
                     cur_row['episodes'], cur_row['indexer'], cur_row['indexerid'], link_id, link, trackers,
                     cur_row['time'], cur_row['quality'], cur_row['release_group'], cur_row['version'],
                     cur_row['size'], cur_row['uid']]])
            snatch_db.mass_action(sql_l)
        ReleaseLinks.reset()
        ReleaseTrackers.reset()
        # only once the rows are in snatch.db, a stop before this moves them again at the next start
        cache_db.action('DELETE FROM provider_cache')
        cache_db.action('VACUUM')


# git runs these hooks after a checkout or a merge done outside SickGear, e.g. a git checkout of an older branch; they
# copy the kept releases into provider_cache when the files are then of a version with no snatch.db
HANDOVER_MARK = '# SickGear snatch cache hand over, SickGear writes this file at each start'
HANDOVER_SCRIPT = HANDOVER_MARK + '''
import os
import sqlite3
import sys

prog_dir, data_dir = (os.path.normcase(os.path.realpath(_p)) for _p in sys.argv[1:3])
here = os.path.normcase(os.path.realpath(os.getcwd()))
# only for the install of SickGear, and only when its files are now of a version with no snatch.db
if here != prog_dir or os.path.isfile(os.path.join(here, 'sickgear', 'databases', 'snatch_db.py')):
    sys.exit(0)
snatch_file, cache_file = (os.path.join(data_dir, _f) for _f in ('snatch.db', 'cache.db'))
if not os.path.isfile(snatch_file) or not os.path.isfile(cache_file):
    sys.exit(0)
snatch = sqlite3.connect(snatch_file)
snatch.row_factory = sqlite3.Row
try:
    rows = snatch.execute('SELECT * FROM release_cache_url').fetchall()
except sqlite3.Error:
    rows = []
snatch.close()
# a link kept with a placeholder for the address or a dupe detail of its provider needs the settings, which this
# script cannot read, so that release is left out; that code fills its cache again from the feeds
rows = [_r for _r in rows if not any('{%s}' % _n in (_r['url'] or '') for _n in LINK_NAMES)]
cache = sqlite3.connect(cache_file, timeout=20)
names = [_c[1] for _c in cache.execute('pragma table_info([provider_cache])')]
if rows and names:
    cols = [_c for _c in names if _c in rows[0].keys()]
    with cache:
        cache.execute('DELETE FROM provider_cache')
        cache.executemany('INSERT OR IGNORE INTO provider_cache ([%s]) VALUES (%s)' % (
            '], ['.join(cols), ','.join(['?'] * len(cols))), [[_r[_c] for _c in cols] for _r in rows])
cache.close()
'''


def handover_script():
    # type: (...) -> AnyStr
    """
    :return: the hand over script with LINK_NAMES filled from LINK_ATTRS, so the script and link_form use one list
    """
    return HANDOVER_SCRIPT.replace('LINK_NAMES', repr(('url',) + sickgear.GenericProvider.LINK_ATTRS))


def install_git_handover():
    """
    write the hooks that hand the kept releases over to an older version after a git checkout or merge done outside
    SickGear; a hook of that name that is not of SickGear is left as it is
    """
    git_dir = os.path.join(sickgear.PROG_DIR, '.git')
    if not os.path.isdir(git_dir):
        return
    script = os.path.join(git_dir, 'sickgear_snatch_handover.py')
    paths = [_p.replace('\\', '/') for _p in (sys.executable, script, sickgear.PROG_DIR, sickgear.DATA_DIR)]
    hook = '\n'.join(['#!/bin/sh', HANDOVER_MARK, '"%s" "%s" "%s" "%s"' % tuple(paths), ''])
    try:
        with open(script, 'w', encoding='utf-8') as fh:
            fh.write(handover_script())
        for cur_name in ('post-checkout', 'post-merge'):
            cur_file = os.path.join(git_dir, 'hooks', cur_name)
            if os.path.isfile(cur_file):
                with open(cur_file, encoding='utf-8', errors='replace') as fh:
                    if HANDOVER_MARK not in fh.read():
                        logger.debug(f'Not writing git hook {cur_name}, one that is not of SickGear is there')
                        continue
            with open(cur_file, 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(hook)
            os.chmod(cur_file, 0o755)
    except (BaseException, Exception) as e:
        logger.debug(f'Could not write the git hooks of the snatch cache: {ex(e)}')


def note_snatch_cache_since():
    # type: (...) -> bool
    """
    note when the snatch cache began gathering, the time of its oldest release when first noted, e.g. a release kept by
    an older version before the move into snatch.db; once the cache holds its days of releases the oldest falls off
    daily, so the time noted stays; the cache turned off clears it

    :return: True if the time noted changed, so that a caller saves the settings
    """
    if not sickgear.SNATCH_CACHE_DAYS:
        since = 0
    elif sickgear.SNATCH_CACHE_SINCE:
        return False
    else:
        with db.DBConnection('snatch.db') as sg_db:
            rows = sg_db.has_table('release_cache') and sg_db.select('SELECT MIN(time) AS oldest FROM release_cache')
        since = rows and helpers.try_int(rows[0]['oldest'], 0) or 0
    if since == sickgear.SNATCH_CACHE_SINCE:
        return False
    sickgear.SNATCH_CACHE_SINCE = since
    return True


def link_for_display(url, rx_auths=None):
    # type: (AnyStr, Optional[Union[re.Pattern, bool]]) -> AnyStr
    """
    :param url: a link
    :param rx_auths: the pattern of the logins and keys from _rx_auths, False to leave logins and keys as they are, as
    links_for_display applies them itself, None to read them
    :return: the link with a placeholder for each secret, as apikey={apikey} for a key in it, and {secret} for any login
    or key of the provider settings, and {trackers} for the trackers of a magnet link, so that a page shows the form of
    a link and never a key; a value under 8 characters is replaced only where it stands alone, as the log filter does
    """
    # a key of any length, where the log filter masks only 6 characters or more
    text = re.sub(helpers.rxc_url_key.pattern.replace('{6,}', '+'),
                  lambda m: m.group(0)[:m.start(1) - m.start(0)] + '{%s}' % m.group(0).split('=')[0].lower(), url or '')
    # the user id and key of a newznab link, as getnzb/<id>.nzb&i=<user id>&r=<key>, and other user names
    text = re.sub(r'(?i)(?<=[?&;])(i|r|uid|user|userid|username)=[^&;#\s]+', lambda m: '%s={%s}' % (
        m.group(1), m.group(1).lower()), text)
    # the trackers of a magnet link are one placeholder, a page needs no list of them, the copy gets the whole link
    if text.startswith('magnet:'):
        text = re.sub(r'(?:&tr=[^&]*)+', '&tr={trackers}', text)
    if None is rx_auths:
        rx_auths = _rx_auths()
    return rx_auths.sub('{secret}', text) if rx_auths else text


def _auths():
    # type: (...) -> List[AnyStr]
    """
    :return: every login and key of the provider settings, longest first
    """
    try:
        return sorted({_a for _a in sickgear.GenericProvider.dedupe_auths(True) if _a}, key=len, reverse=True)
    except (BaseException, Exception):
        return []


def _rx_auths(auths=None):
    # type: (Optional[List[AnyStr]]) -> Optional[re.Pattern]
    """
    :return: one pattern of every login and key of the provider settings, longest first, or None if there are none;
    made once for a page of links, as reading the settings of each provider for each link made a page of 850 slow
    """
    auths = _auths() if None is auths else auths
    if not auths:
        return None
    return re.compile('(?i)' + '|'.join(
        (r'(?<![a-z0-9])%s(?![a-z0-9])', '%s')[7 < len(_a)] % re.escape(_a) for _a in auths))


def links_for_display(urls):
    # type: (List[AnyStr]) -> List[AnyStr]
    """
    :return: each link as link_for_display gives it, with the logins and keys of the settings read once
    """
    auths = _auths()
    rx_auths, lowered = _rx_auths(auths), [_a.lower() for _a in auths]
    result = []
    for cur_url in urls:
        text = link_for_display(cur_url, rx_auths=False)
        # the pattern of many logins and keys is slow over a long link, most links hold none, a plain find says which
        low = text.lower()
        result.append(rx_auths.sub('{secret}', text) if rx_auths and any(_a in low for _a in lowered) else text)
    return result


def export_provider_cache():
    """
    before code that has no snatch.db takes over, e.g. a change to an older branch, its provider_cache gets the releases
    of snatch.db with their whole links, so the snatch cache of that code has them; snatch.db keeps them for a return
    """
    with db.DBConnection('snatch.db') as snatch_db:
        if not snatch_db.has_table('release_cache'):
            return
        rows = snatch_db.select('SELECT * FROM release_cache_url') or []
    # each link with the address and dupe details of its provider, as that code keeps whole links
    values = {}
    rows = [dict(_r) for _r in rows]
    for cur_row in rows:
        values.setdefault(cur_row['provider'], link_values(cur_row['provider']))
        cur_row['url'] = link_fill(cur_row['provider'], cur_row['url'], values[cur_row['provider']])
    with db.DBConnection('cache.db') as cache_db:
        if not rows or not cache_db.has_table('provider_cache'):
            return
        cols = [_c['name'] for _c in cache_db.select('pragma table_info([provider_cache])')
                if 'url' == _c['name'] or _c['name'] in rows[0].keys()]
        logger.log(f'Copying {len(rows)} release{("s", "")[1 == len(rows)]} of snatch.db into provider_cache')
        sql = 'INSERT OR IGNORE INTO provider_cache ([%s]) VALUES (%s)' % (
            '], ['.join(cols), ','.join(['?'] * len(cols)))
        cache_db.mass_action([['DELETE FROM provider_cache']]
                             + [[sql, [cur_row[_c] for _c in cols]] for cur_row in rows])


class CacheDBConnection(db.DBConnection):
    # the table is checked once a run, not at each connection, a cache update opens several
    table_checked = False

    def __init__(self):
        db.DBConnection.__init__(self, 'cache.db')

        # Create the table if it's not already there
        if CacheDBConnection.table_checked:
            return
        try:
            if not self.has_table('lastUpdate'):
                self.action('CREATE TABLE lastUpdate (provider TEXT, time NUMERIC)')
        except (BaseException, Exception) as e:
            if ex(e) != 'table lastUpdate already exists':
                raise e
        CacheDBConnection.table_checked = True


class TVCache(object):
    def __init__(self, provider, interval=10):
        # type: (Union[GenericProvider, NZBProvider, TorrentProvider], int) -> None
        self.provider = provider
        self.providerID = self.provider.get_id()
        self.providerDB = None
        self.update_iv = interval
        # the names in the cache before an update of it, a release still in the feed is not logged as added again
        self.names_before = set()
        # the names kept in the cache through an update and their links, a release still in the feed is not parsed and
        # added again; at a new link, as a repost or a feed that puts a token in its links, the row takes the new link
        self.names_kept = {}
        # the count of names an update adds to the cache, for its log line
        self.names_new = 0

    @staticmethod
    def get_db():
        # type: (...) -> CacheDBConnection
        return CacheDBConnection()

    @staticmethod
    def get_snatch_db():
        # type: (...) -> db.DBConnection
        return db.DBConnection('snatch.db')

    def clear_cache(self, note_names=False):
        """
        with the snatch cache on, only releases older than its days go, so an episode set wanted later is found in the
        cache by recent search; with it off, the cache goes once the last search has used it

        :param note_names: an update of the cache notes the names in it first, a search that clears it does not, so the
        names a search adds are logged
        """
        # what is kept in memory of the snatch.db tables is read again at each update, so it never outlives its table,
        # e.g. a snatch.db restored
        ReleaseProviders.reset(self.providerID)
        ReleaseLinks.reset(self.providerID)
        ReleaseTrackers.reset(self.providerID)
        ReleaseSources.reset(self.providerID)
        with self.get_snatch_db() as sg_db:
            pid = ReleaseProviders.get_id(sg_db, self.providerID)
            if note_names:
                rows = sg_db.select('SELECT name, id, time FROM release_cache WHERE provider = ?', [pid])
                self.names_before = {r['name'] for r in rows}
                self.names_kept = {}
            keep_days = sickgear.SNATCH_CACHE_DAYS
            if keep_days:
                cutoff = int(time.time()) - keep_days * 86400
                sg_db.action('DELETE FROM release_cache WHERE provider = ? AND time < ?', [pid, cutoff])
                if note_names:
                    self.names_kept = self.ids_of_names(r for r in rows if cutoff <= (r['time'] or 0))
            elif self.should_clear_cache():
                sg_db.action('DELETE FROM release_cache WHERE provider = ?', [pid])
            elif note_names:
                self.names_kept = self.ids_of_names(rows)

    @staticmethod
    def ids_of_names(rows):
        # type: (Any) -> Dict[AnyStr, set]
        """
        :return: the release ids of each name of the rows, a hash of the link, so no link is built to compare
        """
        ids = {}
        for cur_row in rows:
            ids.setdefault(cur_row['name'], set()).add(cur_row['id'])
        return ids

    def _title_and_url(self, item):
        """

        :param item:
        :type item:
        :return:
        :rtype: Tuple[AnyStr, AnyStr] or Tuple[None, None]
        """
        # override this in the provider if recent search has a different data layout to backlog searches
        # noinspection PyProtectedMember
        return self.provider._title_and_url(item)

    def _cache_data(self, **kwargs):
        data = None
        return data

    def check_auth(self):
        # noinspection PyProtectedMember
        return self.provider._check_auth()

    def update_cache(self, **kwargs):
        try:
            self.check_auth()
        except AuthException as e:
            logger.error(f'Authentication error: {ex(e)}')
            return []

        if self.should_update():
            self.names_new = 0
            data = self._cache_data(**kwargs)

            # clear cache
            if data:
                self.clear_cache(note_names=True)
                self.note_feed_top(self._title_and_url(data[0])[0])

            # parse data
            sql_l = []
            for item in data or []:
                title, url = self._title_and_url(item)
                try:
                    size = self.provider.get_size_uid(item)[0]
                except (BaseException, Exception):
                    size = -1
                ci = self.parse_item(title, url, size=(None, size)[0 < size])
                if None is not ci:
                    sql_l.append(ci)

            if sql_l:
                with self.get_snatch_db() as sg_db:
                    try:
                        sg_db.mass_action(sql_l)
                    except (BaseException, Exception) as e:
                        logger.log(f'Warning could not save cache value [{sql_l}], caught err: {ex(e)}')

            # set updated as time the attempt to fetch data is
            self.set_last_update()
            self.log_update(len(data or []))

    def log_update(self, count):
        """
        one line each recent search, also when nothing came back, so a provider that stops giving releases is seen

        :param count: the releases read
        """
        rejects, self.provider.cache_rejects = getattr(self.provider, 'cache_rejects', ''), ''
        if not count:
            logger.warning('Recent search read no releases')
        else:
            logger.log(f'Recent search found {self.names_new} new for shows in the list, of {count}'
                       f' release{helpers.maybe_plural(count)} read{("", f" (rejects: {rejects})")[bool(rejects)]}')
        # a name of a search later, as a backlog, is logged and added however long it was in the feed
        self.names_before, self.names_kept, self.names_new = set(), {}, 0

    def note_feed_top(self, title):
        # type: (AnyStr) -> None
        """
        a feed lists its newest release first, so a new title at its top is the time the provider last had a release
        new, whatever shows are added, kept for a provider down or stuck to show its age on the history page
        """
        if not title:
            return
        top = release_id(title)
        with self.get_db() as cache_db:
            name = self.providerID + '_feed'
            if not cache_db.select('SELECT 1 FROM lastrecentsearch WHERE name = ? AND datetime = ?',
                                   [name + 'sum', top]):
                cache_db.mass_action([['INSERT OR REPLACE INTO lastrecentsearch (name, datetime) VALUES (?,?)', _v]
                                      for _v in ([name, SGDatetime.timestamp_near()], [name + 'sum', top])])

    @staticmethod
    def feed_times():
        # type: (...) -> Dict[AnyStr, datetime.datetime]
        """
        :return: the time each provider feed last had a release new at its top, see note_feed_top
        """
        with CacheDBConnection() as cache_db:
            return {_r['name'][:-len('_feed')]: SGDatetime.from_timestamp(_r['datetime']) for _r in cache_db.select(
                "SELECT name, datetime FROM lastrecentsearch WHERE name LIKE '%\\_feed' ESCAPE '\\'")}

    def get_rss(self, url, **kwargs):
        return RSSFeeds(self.provider).get_feed(url, **kwargs)

    @staticmethod
    def _translate_title(title):
        """

        :param title: title
        :type title: AnyStr
        :return:
        :rtype: AnyStr
        """
        return f'{title.replace(" ", ".")}'

    @staticmethod
    def _translate_link_url(url):
        """

        :param url: url
        :type url: AnyStr
        :return:
        :rtype: AnyStr
        """
        return url.replace('&amp;', '&')

    def parse_item(self, title, url, size=None):
        """

        :param title: title
        :type title: AnyStr
        :param url: url
        :type url: AnyStr
        :param size: size in bytes, when the provider gives one
        :return:
        :rtype: None or List[AnyStr, List[Any]]
        """
        if title and url:
            title = self._translate_title(title)
            url = self._translate_link_url(url)

            return self.add_cache_entry(title, url, size=size)

        logger.debug(f'Data returned from the {self.provider.name} feed is incomplete, this result is unusable')

    def _get_last_update(self):
        """

        :return:
        :rtype: datetime.datetime
        """
        with self.get_db() as sg_db:
            sql_result = sg_db.select('SELECT time FROM lastUpdate WHERE provider = ?', [self.providerID])

        if sql_result:
            last_time = int(sql_result[0]['time'])
            if last_time > SGDatetime.timestamp_near():
                last_time = 0
        else:
            last_time = 0

        return datetime.datetime.fromtimestamp(last_time)

    def _get_last_search(self):
        """

        :return:
        :rtype: datetime.datetime
        """
        with self.get_db() as sg_db:
            sql_result = sg_db.select('SELECT time FROM lastSearch WHERE provider = ?', [self.providerID])

        if sql_result:
            last_time = int(sql_result[0]['time'])
            if last_time > SGDatetime.timestamp_near():
                last_time = 0
        else:
            last_time = 0

        return datetime.datetime.fromtimestamp(last_time)

    def set_last_update(self, to_date=None):
        """

        :param to_date: date time
        :type to_date: datetime.datetime or None
        """
        if not to_date:
            to_date = datetime.datetime.now()

        with self.get_db() as sg_db:
            sg_db.upsert('lastUpdate',
                         {'time': int(time.mktime(to_date.timetuple()))},
                         {'provider': self.providerID})

    def _set_last_search(self, to_date=None):
        """

        :param to_date: date time
        :type to_date: datetime.datetime or None
        """
        if not to_date:
            to_date = datetime.datetime.now()

        with self.get_db() as sg_db:
            sg_db.upsert('lastSearch',
                         {'time': int(time.mktime(to_date.timetuple()))},
                         {'provider': self.providerID})

    last_update = property(_get_last_update)
    last_search = property(_get_last_search)

    def should_update(self):
        """

        :return:
        :rtype: bool
        """
        # if we've updated recently then skip the update
        return datetime.datetime.now() - self.last_update >= datetime.timedelta(minutes=self.update_iv)

    def should_clear_cache(self):
        """

        :return:
        :rtype: bool
        """
        # if recent search hasn't used our previous results yet then don't clear the cache
        return self.last_search >= self.last_update

    def add_cache_entry(self,
                        name,  # type: AnyStr
                        url,  # type: AnyStr
                        parse_result=None,  # type: ParseResult
                        tvid_prodid=None,  # type: Union[AnyStr, None]
                        size=None,  # type: Optional[int]
                        uid=None,  # type: Optional[str]
                        source=None  # type: Optional[AnyStr]
                        ):  # type: (...) -> Union[List[AnyStr, List[Any]], None]
        """

        :param name: name
        :param url: url
        :param parse_result: parse result
        :param tvid_prodid: tvid_prodid
        :param source: the indexer behind an aggregating provider that gave the release, e.g. of NZBHydra 2
        :return:
        """
        # the link as the snatch cache keeps it, so its id and pattern stay the same when a dupe detail or address
        # changes
        url = link_form(self.providerID, url)
        # a release kept in the cache through this update is in it, no parse and add again
        kept_ids = self.names_kept.get(name)
        if kept_ids:
            rid = release_id(url)
            # a name kept at one link takes a new link, a link of another row stays as it is (OR IGNORE); a name kept at
            # several links is left as it is; a kept row with no indexer gets it
            if (rid in kept_ids and not source) or (rid not in kept_ids and 1 != len(kept_ids)):
                return
            with self.get_snatch_db() as sg_db:
                pid = ReleaseProviders.get_id(sg_db, self.providerID)
                source_id = ReleaseSources.get_id(sg_db, self.providerID, source)
                if rid in kept_ids:
                    # a row kept from before its indexer was stored gets it, while the release is still in the feed
                    return ['UPDATE release_cache SET source_id = ? WHERE provider = ? AND id = ?'
                            ' AND source_id IS NULL', [source_id, pid, rid]]
                link_id, link, trackers = split_link(sg_db, self.providerID, url)
            return ['UPDATE OR IGNORE release_cache SET id = ?, link_id = ?, link = ?, trackers = ?,'
                    ' source_id = COALESCE(?, source_id) WHERE provider = ? AND id = ?',
                    [rid, link_id, link, trackers, source_id, pid, next(iter(kept_ids))]]

        # check if we passed in a parsed result or should we try and create one
        if not parse_result:

            # create show_obj from tvid_prodid if available
            show_obj = None
            if tvid_prodid:
                try:
                    show_obj = helpers.find_show_by_id(tvid_prodid, no_mapped_ids=False, check_multishow=True)
                except MultipleShowObjectsException:
                    return

            try:
                parser = NameParser(show_obj=show_obj, convert=True, indexer_lookup=False)
                parse_result = parser.parse(name)
            except InvalidNameException:
                logger.debug(f'Unable to parse the filename {name} into a valid episode')
                return
            except InvalidShowException:
                return

            if not parse_result or not parse_result.series_name:
                return

            if None is show_obj and parse_result.show_obj.is_anime:
                t_show_obj = helpers.get_show(parse_result.show_obj.name, True)
                post_parser = NameParser(False, show_obj=t_show_obj, convert=True, indexer_lookup=False)
                try:
                    parse_result = post_parser.parse(name, release_group=self.get_id())
                except(BaseException, Exception):
                    return

        # if we made it this far then lets add the parsed result to cache for usage later on
        season_number = parse_result.season_number if parse_result.season_number else 1
        episode_numbers = parse_result.episode_numbers

        if season_number and episode_numbers:
            # store episodes as a separated string
            episode_text = f'|{"|".join(map(str, episode_numbers))}|'

            # get the current timestamp
            cur_timestamp = SGDatetime.timestamp_near()

            # get quality of release
            quality = parse_result.quality

            # get release group
            release_group = parse_result.release_group

            # get version
            version = parse_result.version

            # as a search of the cache ranks it, see proper_level
            is_repack, properlevel = Quality.get_proper_level(
                parse_result.extra_info_no_name(), version, parse_result.is_anime, check_is_repack=True)

            if name not in self.names_before:
                logger.debug(f'Add to cache: [{name}]')
                self.names_new += 1

            with self.get_snatch_db() as sg_db:
                pid = ReleaseProviders.get_id(sg_db, self.providerID)
                link_id, link, trackers = split_link(sg_db, self.providerID, url)
                source_id = ReleaseSources.get_id(sg_db, self.providerID, source)
            return [
                'INSERT OR IGNORE INTO release_cache'
                ' (id, provider, name, season, episodes,'
                ' indexerid,'
                ' link_id, link, trackers, time, quality, release_group, version,'
                ' indexer, size, uid, source_id, is_repack, properlevel)'
                ' VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                [release_id(url), pid, name, season_number, episode_text,
                 parse_result.show_obj.prodid,
                 link_id, link, trackers, cur_timestamp, quality, release_group, version,
                 parse_result.show_obj.tvid, size, uid, source_id, int(is_repack), properlevel]]

    def search_cache(self,
                     episode,  # type: TVEpisode
                     manual_search=False  # type: bool
                     ):  # type: (...) -> List[SearchResult]
        """

        :param episode: episode object
        :param manual_search: manual search
        :return: found results or empty List
        """
        # with the snatch cache on, its releases are for recent search, which reads them all each run; a search of a
        # provider asks the provider, as when the cache went once used, and a release it once took is not taken again
        if sickgear.SNATCH_CACHE_DAYS:
            return []
        needed_eps = self.find_needed_episodes(episode, manual_search)
        if 0 != len(needed_eps):
            return needed_eps[episode]
        return []

    def list_propers(self, date=None):
        """

        :param date: date
        :type date: datetime.date
        :return:
        :rtype:
        """
        # the names in brackets, so the provider and the date are of all three
        sql = "SELECT * FROM release_cache_url WHERE (name LIKE '%.PROPER.%' OR name LIKE '%.REPACK.%'" \
              " OR name LIKE '%.REAL.%') AND provider = ?"

        if date:
            sql += f' AND time >= {int(time.mktime(date.timetuple()))!s}'

        with self.get_snatch_db() as sg_db:
            return list(filter(lambda x: x['indexerid'] != 0, sg_db.select(sql, [self.providerID])))

    def find_needed_episodes(self, ep_obj_list, manual_search=False):
        # type: (Union[TVEpisode, List[TVEpisode]], bool) -> Dict[TVEpisode, SearchResult]
        """

        :param ep_obj_list: episode object or list of episode objects
        :param manual_search: manual search
        """
        needed_eps = {}
        sql_l = []
        # a release older than the days of the snatch cache is not read, though a feed that is down has not removed it
        cutoff = sickgear.SNATCH_CACHE_DAYS and int(time.time()) - sickgear.SNATCH_CACHE_DAYS * 86400 or 0

        if type(ep_obj_list) != list:
            ep_obj_list = [ep_obj_list]

        for ep_obj in ep_obj_list:
            sql_l.append([
                'SELECT *'
                + ' FROM release_cache_url'
                + ' WHERE provider = ?'
                + ' AND indexer = ? AND indexerid = ?'
                + ' AND season = ? AND episodes LIKE ?'
                + f' AND quality IN ({",".join([str(x) for x in ep_obj.wanted_quality])})'
                + ' AND time >= ?',
                [self.providerID,
                 ep_obj.show_obj.tvid, ep_obj.show_obj.prodid,
                 ep_obj.season, f'%|{ep_obj.episode!s}|%', cutoff]])
        with self.get_snatch_db() as sg_db:
            sql_result = sg_db.mass_action(sql_l)
        if sql_result:
            sql_result = list(itertools.chain(*sql_result))

        if not sql_result:
            self._set_last_search()
            return needed_eps

        # for each cache entry
        for cur_result in sql_result:

            # get the show object, or if it's not one of our shows then ignore it
            show_obj = helpers.find_show_by_id({int(cur_result['indexer']): int(cur_result['indexerid'])})
            if not show_obj:
                continue

            # skip non-tv crap
            if not show_name_helpers.pass_wordlist_checks(cur_result['name'], parse=False, indexer_lookup=False,
                                                          show_obj=show_obj):
                continue

            # skip if provider is anime only and show is not anime
            if self.provider.anime_only and not show_obj.is_anime:
                logger.debug(f'{show_obj.unique_name} is not an anime, skipping')
                continue

            # get season and ep data (ignoring multi-eps for now)
            season = int(cur_result['season'])
            if -1 == season:
                continue
            ep_nbs = [int(_c) for _c in cur_result['episodes'].split('|') or [] if len(_c)]
            if not ep_nbs:
                continue

            quality = int(cur_result['quality'])
            release_group = cur_result['release_group']
            version = cur_result['version']

            # if the show says we want that episode then add it to the list
            if not all(show_obj.want_episode(season, _en, quality, manual_search) for _en in ep_nbs):
                logger.debug(f'Skipping {cur_result["name"]}'
                             f' because we don"t want an episode that\'s {Quality.qualityStrings[quality]}')
                continue

            ep_obj_list = [show_obj.get_episode(season, _en) for _en in ep_nbs]

            # build a result object, its link with the address and dupe details the provider has now
            title = cur_result['name']
            url = link_fill(self.providerID, cur_result['url'])
            size = cur_result['size']
            uid = cur_result['uid']

            logger.debug(f'Found result {title} at {url}')

            result = self.provider.get_result(ep_obj_list, url)  # type: SearchResult
            if None is result:
                continue
            result.episode_numbers = ep_nbs
            result.season = season
            result.show_obj = show_obj
            result.name = title
            result.quality = quality
            result.release_group = release_group
            result.version = version
            result.size = size
            result.puid = uid
            result.source = cur_result['source']
            result.content = None
            result.is_repack, result.properlevel = proper_level(title, show_obj)

            # add it to the list
            if (ep_obj := ep_obj_list[0]) not in needed_eps:
                needed_eps[ep_obj] = [result]
            else:
                needed_eps[ep_obj].append(result)

        # datetime stamp this search so cache gets cleared
        self._set_last_search()

        return needed_eps
