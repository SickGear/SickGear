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

"""
an index of the event flows in the log file, so the view-log page lists every event of the file and shows the lines of
any number of them without loading the whole file: a snatch, the processing of a file, a notification, or a failure of
one, each found by the message of search.py, processTV.py, postProcessor.py, a client or a notifier, and the byte
offsets of the lines of its flow end to end.

The index covers today's log file and yesterday's, the zip the logger makes of it at midnight; the lines of yesterday have
offsets below 0, its last line ends at 0, so one offset gives a line of either day. The index is kept in memory and is
made as today's file grows. Today's file is hashed in blocks, a block that changed on disk, e.g. an edit by hand, makes
the index again from the start; a file that is smaller, or has another start, is a new file; another zip of yesterday
is read again. Yesterday is left out when reading it takes too long, and the index says so.
"""

import hashlib
import io
import os
import re
import glob
import threading
import time
import zipfile
from bisect import bisect_right
from datetime import date

# noinspection PyUnreachableCode
if False:
    from typing import Any, Callable, Dict, List, Optional, Set, Tuple

BLOCK = 2 ** 18  # the bytes of a hashed block
HEAD = 4096  # the bytes at the start of the file that name it, a new file at midnight has another start
YESTERDAY_MS = 8000  # reading yesterday's log takes longer than this, the index is of today only

# a log line: date, time, level, thread and message
rxc_line = re.compile(r'(\d{4}-\d{2}-\d{2})\s+(\d{2}):(\d{2}):(\d{2})\s+([A-Z]+)\s+(\S+)\s+::\s?(.*)')
rxb_time = re.compile(br'(?m)^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})')
# a line with none of these words is no event, most lines skip the event tests
rxc_maybe = re.compile(r'Downloading |processed|Success|[Ff]ail|Did not use|Unable to|Error trying|Torrent content'
                       r'|Unknown result|Issue with|Not enough|could not connect')

# the kinds of event, the first that matches a line counts; group 1 and 2 give the text of the event in the menu
EVENT_KINDS = (
    ('snatch', False, re.compile(r'(?:\[[^\]]+\] :: )?Downloading (\S+) from (\S+)')),
    ('process', False, re.compile(r'Successfully processed (.+?) in \d.*$')),
    ('notify', False, re.compile(r'(\w[\w .-]*): (Success\b.*)$')),
    ('snatch', True, re.compile(r'(?:\w[\w .-]*: )?((?:Torrent content failed to download from'
                                r'|Error trying to save NZB to black hole|Unable to send torrent to client'
                                r'|Unknown result type, unable to download it|Failed (?:recent|active) search of)\b.*)$')),
    ('process', True, re.compile(r'(?:(?:Warning fail for|Did not use file) (.+?)(?: \.\. Post Processing Failed)?'
                                 r'|(Failed! Did not process any files\.))\s*$')),
    ('notify', True, re.compile(r'(\w[\w .-]*): ((?:Failed to authenticate|Warning, could not connect|Issue with hosts'
                                r'|Not enough Api keys|Unable to)\b.*)$')),
)
KIND_KEYS = ('snatch', 'process', 'notify', 'snatch-fail', 'process-fail', 'notify-fail')

rxc_result = re.compile(r'(?:Successfully processed .+ in \d|Warning fail for |Did not use file )')
rxc_proc_start = re.compile(r'Processing(?:\.\.\. | folder\.\.\. )')
# the file of a processing and the nzb it came from, as "Processing... Ef62hJ8r.mkv<br>.. from nzb yellowjackets.s04e02.nzb"
rxc_proc_nzb = re.compile(r'Processing\.\.\. (.+?)(?:<br>|\s)\.\. from nzb (.+?)\s*$')
rxc_proc_end = re.compile(r'(?:Successfully processed\.|Successfully processed at least|Failed! Did not process'
                          r'|Success, no media)')
rxc_search_start = re.compile(r'(?i)\bbeginning (?:backlog|recent|manual|proper) search\b')
rxc_show = re.compile(r'(?i)^(.+?)[. _-](?:S\d{1,4}(?:E\d{1,4})?|\d{1,2}x\d{1,3}|\d{4}[. _-]\d{2}[. _-]\d{2})\b')
rxc_sxe = re.compile(r'(?i)S(\d{1,4})E(\d{1,4})')
# a thread that searches one show, as a backlog of it or a retry of a failed download, names the show on every line
rxc_one_show = re.compile(r'(?i)^(?:BACKLOG|RETRY|MANUAL|SEARCH-QUEUE-MANUAL)')
rxc_eps = re.compile(r' s(\d{1,4})e(\d{1,4}) | (\d{1,4})x(\d{1,4}) ')
rxc_media_ext = re.compile(r'(?i)\.(?:mkv|mp4|avi|ts|m2ts|m4v|wmv|mpg|mpeg|mov|webm|nzb|torrent)$')

# the parts of a line record
R_OFF, R_END, R_SECS, R_THREAD, R_MSG, R_SOURCE = range(6)


def plain(text):
    # type: (str) -> str
    return ' ' + re.sub(r'[^a-z0-9]+', ' ', text.lower()) + ' '


def episodes_in(text):
    # type: (str) -> List[str]
    """
    :param text: plain text
    :return: the episodes a line names, as S29E05, s29e5 or 29x5, each as season x episode
    """
    return ['%sx%s' % (int(m.group(1) or m.group(3)), int(m.group(2) or m.group(4)))
            for m in rxc_eps.finditer(text.replace(' ', '  '))]


def base_name(path):
    # type: (str) -> str
    return rxc_media_ext.sub('', re.split(r'[\\/]', path or '')[-1])


def previous_log(log_file):
    # type: (str) -> Optional[Tuple[str, str, int, float]]
    """
    :param log_file: the path of today's log file, as sickgear.log
    :return: the zip of the log of the day before, as sickgear_2026-11-27.zip, the name of the log in it, its size,
    and the time of the zip, or None
    """
    names = sorted(glob.glob('%s_*.zip' % log_file.rpartition('.')[0]))
    for cur_name in reversed(names):
        try:
            with zipfile.ZipFile(cur_name) as zf:
                member = zf.infolist()[0]
            return cur_name, member.filename, member.file_size, os.path.getmtime(cur_name)
        except (BaseException, Exception):
            continue
    return None


class LineReader(object):
    """
    the lines of an offset of either day, yesterday's from its zip, read on in offset order, today's from the file
    """

    def __init__(self, today, previous):
        # type: (str, Optional[Tuple[str, str, int, float]]) -> None
        self.today, self.previous = today, previous
        self.fh = self.zf = self.member = None

    def read(self, offset, end):
        # type: (int, int) -> bytes
        if 0 > offset:
            if not self.previous:
                return b''
            if not self.member:
                self.zf = zipfile.ZipFile(self.previous[0])
                self.member = self.zf.open(self.previous[1])
            # a seek on in a zip goes on reading from where it was, a seek back reads from the start again
            self.member.seek(offset + self.previous[2])
            return self.member.read(end - offset)
        if not self.fh:
            self.fh = io.open(self.today, 'rb')
        self.fh.seek(offset)
        return self.fh.read(end - offset)

    def close(self):
        for cur_fh in (self.member, self.zf, self.fh):
            if cur_fh:
                try:
                    cur_fh.close()
                except (BaseException, Exception):
                    pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


class LogIndex(object):

    def __init__(self, path_func=None):
        # type: (Optional[Callable[[], str]]) -> None
        """
        :param path_func: gives the path of today's log file, the current one of the logger by default
        """
        if None is path_func:
            from . import logger
            path_func = logger.current_log_file
        self.path_func = path_func
        self.lock = threading.RLock()
        self.gen = 0
        self.build_ms = self.update_ms = self.yesterday_ms = 0
        self.previous = None  # type: Optional[Tuple[str, str, int, float]]
        self.skipped = None  # type: Optional[Tuple[str, str, int, float]]
        self.reset(None)

    # --- the state of the index
    def reset(self, path):
        # type: (Optional[str]) -> None
        self.path, self.end = path, 0
        self.head, self.head_len = None, 0
        self.blocks = []  # type: List[List]
        self.events = {}  # type: Dict[int, Dict]
        self.threads = {}  # type: Dict[str, Dict]
        self.snatches = []  # type: List[Dict]
        self.rx_releases = None
        self.last = None
        self.stat = None
        self.gen += 1

    @staticmethod
    def day_secs(day, _cache={}):
        secs = _cache.get(day)
        if None is secs:
            y, m, d = day.split('-')
            secs = _cache[day] = date(int(y), int(m), int(d)).toordinal() * 86400
        return secs

    @staticmethod
    def digest(data):
        # type: (bytes) -> bytes
        return hashlib.blake2b(data, digest_size=16).digest()

    # --- reading the file
    def update(self):
        """
        index what the log file has that the index has not, or the file again when it changed or is a new one
        """
        path = self.path_func()
        try:
            st = os.stat(path)
        except OSError:
            if self.path:
                self.reset(None)
            return
        previous = previous_log(path)
        if path != self.path or st.st_size < self.end or not self.tail_ok(path, st) \
                or previous != (self.previous or self.skipped):
            self.rebuild(path, previous, st.st_size)
        else:
            if self.end < st.st_size:
                began = time.time()
                self.read(path, st.st_size)
                self.update_ms = int((time.time() - began) * 1000)
        self.stat = (st.st_size, st.st_mtime)

    def rebuild(self, path, previous, size):
        began = time.time()
        self.reset(path)
        self.previous, self.yesterday_ms = None, 0
        if previous and previous != self.skipped:
            self.read_yesterday(previous)
            self.yesterday_ms = int((time.time() - began) * 1000)
            if YESTERDAY_MS < self.yesterday_ms:
                # too slow to read on each new index, today alone
                self.skipped = previous
                self.reset(path)
            else:
                self.previous, self.skipped = previous, None
        self.read(path, size)
        self.build_ms = int((time.time() - began) * 1000)
        self.update_ms = 0

    def read_yesterday(self, previous):
        # type: (Tuple[str, str, int, float]) -> None
        """
        index yesterday's log from its zip, its lines at offsets below 0
        """
        try:
            with zipfile.ZipFile(previous[0]) as zf, zf.open(previous[1]) as fh:
                pos = -previous[2]
                rest = b''
                while True:
                    data = fh.read(2 ** 22)
                    if not data:
                        break
                    data = rest + data
                    cut = data.rfind(b'\n') + 1
                    self.index_lines(data[:cut], pos)
                    pos += cut
                    rest = data[cut:]
        except (BaseException, Exception):
            pass
        # a traceback at the end of yesterday does not go on into the first line of today
        self.last = None

    def tail_ok(self, path, st):
        """
        :return: the file the index has, the same start and the same last block, else it changed on disk
        """
        if self.stat == (st.st_size, st.st_mtime):
            return True
        with io.open(path, 'rb') as fh:
            if self.head_len and self.digest(fh.read(self.head_len)) != self.head:
                return False
            return not self.blocks or self.block_ok(fh, self.blocks[-1])

    def block_ok(self, fh, block):
        fh.seek(block[0])
        return self.digest(fh.read(block[1] - block[0])) == block[2]

    def blocks_ok(self, offsets):
        # type: (List[int]) -> bool
        """
        :param offsets: offsets of lines, in order
        :return: the blocks under the lines of today are as they were indexed, yesterday's zip is checked by its time
        """
        starts = [b[0] for b in self.blocks]
        at = set()
        for cur_offset in offsets:
            if 0 > cur_offset:
                continue
            n = bisect_right(starts, cur_offset) - 1
            if 0 <= n:
                at.add(n)
        try:
            with io.open(self.path, 'rb') as fh:
                return all(self.block_ok(fh, self.blocks[n]) for n in sorted(at))
        except (IOError, OSError, TypeError):
            return False

    def read(self, path, size):
        # type: (str, int) -> None
        with io.open(path, 'rb') as fh:
            if not self.head_len or HEAD > self.head_len:
                fh.seek(0)
                head = fh.read(min(HEAD, size))
                self.head, self.head_len = self.digest(head), len(head)
            pos = self.end
            begin = pos
            while pos < size:
                fh.seek(pos)
                data = fh.read(min(size - pos, 2 ** 22))
                cut = data.rfind(b'\n') + 1
                if not cut:
                    # a line that is still being written is read when it is whole
                    break
                self.index_lines(data[:cut], pos)
                pos += cut
            self.end = pos
            if pos != begin:
                self.hash_blocks(fh)

    def hash_blocks(self, fh):
        frm = self.blocks.pop()[0] if self.blocks else 0
        while frm < self.end:
            to = min(frm + BLOCK, self.end)
            fh.seek(frm)
            data = fh.read(to - frm)
            match = rxb_time.search(data)
            self.blocks.append([frm, to, self.digest(data), match and match.group(1).decode()])
            frm = to

    # --- the lines and their events
    def index_lines(self, data, base):
        # type: (bytes, int) -> None
        pos = base
        for cur_line in data.split(b'\n')[:-1]:
            end = pos + len(cur_line) + 1
            text = cur_line.decode('utf-8', 'replace').rstrip('\r')
            match = rxc_line.match(text)
            if not match:
                # a traceback or command output belongs to the line before it
                if self.last and text.strip():
                    self.last[R_END] = end
            else:
                day, hh, mm, ss, _, thread, msg = match.groups()
                secs = self.day_secs(day) + int(hh) * 3600 + int(mm) * 60 + int(ss)
                source = msg.startswith('[') and '] :: ' in msg[:120]
                self.last = [pos, end, secs, thread, msg, source]
                self.add_line(self.last, '%s %s:%s:%s' % (day, hh, mm, ss))
            pos = end

    def event_of(self, rec, when):
        # type: (List, str) -> Optional[Dict]
        msg = rec[R_MSG]
        if not rxc_maybe.search(msg):
            return None
        for kind, fail, rxc in EVENT_KINDS:
            match = rxc.match(msg)
            if not match:
                continue
            name = ''
            if 'snatch' == kind:
                text = match.group(1) if fail else '%s from %s' % (match.group(1), match.group(2))
                name = '' if fail else match.group(1)
            elif 'process' == kind:
                name = base_name(match.group(1))
                text = name or match.group(2)
            else:
                text = '%s: %s' % (match.group(1), match.group(2))
            text = text if 90 >= len(text) else text[:89] + '...'
            return dict(id=rec[R_OFF], kind=kind, fail=fail, name=name, text=text, time=when, lines={}, links=set())
        return None

    @staticmethod
    def add_to(event, rec):
        event['lines'][rec[R_OFF]] = rec

    def add_line(self, rec, when):
        # type: (List, str) -> None
        thread, msg, secs = rec[R_THREAD], rec[R_MSG], rec[R_SECS]
        state = self.threads.get(thread)
        if None is state:
            state = self.threads[thread] = dict(search=[], proc=[], recent=[], tails=[], result=None, last=None,
                                                pending=[])
        if None is not state['last'] and 120 < secs - state['last']:
            # a gap of minutes is the run before
            state['search'], state['recent'] = [], []
        state['last'] = secs
        is_search_start = rxc_search_start.search(msg)
        is_proc_start = rxc_proc_start.match(msg)
        is_result = rxc_result.match(msg)
        is_end = rxc_proc_end.match(msg)

        # the lines just after an event in its thread
        for tail in list(state['tails']):
            event = tail['event']
            if 'snatch' == event['kind']:
                # the client reply and the IMDb look up, up to the next line of a provider
                if 12 > tail['count'] and not rec[R_SOURCE] and 120 > secs - tail['last']:
                    tail['count'] += 1
                    tail['last'] = secs
                    self.add_to(event, rec)
                else:
                    state['tails'].remove(tail)
            else:
                # the processing of a file goes on to its notifications and the bottom line
                if is_result or is_proc_start:
                    state['tails'].remove(tail)
                    continue
                tail['count'] += 1
                self.add_to(event, rec)
                if is_end or 60 <= tail['count']:
                    state['tails'].remove(tail)

        # a later line that names the release of a snatch, as the processing of its file
        if not rec[R_SOURCE] and self.snatches:
            if None is self.rx_releases:
                self.rx_releases = re.compile('|'.join([e['rx'].pattern for e in self.snatches]))
            low = msg.lower()
            if self.rx_releases.search(low):
                for cur_snatch in self.snatches:
                    if cur_snatch['rx'].search(low):
                        self.add_to(cur_snatch, rec)

        event = self.event_of(rec, when)
        if event:
            self.add_to(event, rec)
            self.events[event['id']] = event
            self.gen += 1
            kind = event['kind']
            if 'snatch' == kind and not event['fail']:
                self.snatch_lines(event, state['search'])
                # a retry, a snatch of the episode of a snatch before it, is in the one group of the download of it
                key = self.episode_key(event['name'])
                if key:
                    for cur_snatch in reversed(self.snatches):
                        if key == self.episode_key(cur_snatch['name']):
                            event['links'].add(cur_snatch['id'])
                            cur_snatch['links'].add(event['id'])
                            break
                state['tails'].append(dict(event=event, count=0, last=secs))
                words = plain(event['name']).split()
                if words:
                    event['rx'] = re.compile(r'(?<![a-z0-9])%s(?![a-z0-9])' % r'[^a-z0-9]+'.join(map(re.escape, words)))
                    self.snatches.append(event)
                    self.rx_releases = None
            elif 'process' == kind:
                for cur_rec in state['proc']:
                    self.add_to(event, cur_rec)
                state['tails'] = [t for t in state['tails'] if 'process' != t['event']['kind']]
                state['tails'].append(dict(event=event, count=0, last=secs))
                nzb = state.get('nzb')
                if nzb and (not event['name'] or plain(event['name']) == plain(nzb[0])) \
                        and plain(nzb[1]) != plain(nzb[0]):
                    # the nzb name tells what a file with a scrambled name is, both are in the menu
                    event['match'] = event['text']
                    event['nzb'] = nzb[1]
                    text = '%s (file %s)' % (nzb[1], nzb[0])
                    event['text'] = text if 90 >= len(text) else text[:89] + '...'
                if event['name'] or event.get('nzb'):
                    name = plain(event['name']) + plain(event.get('nzb') or '')
                    for cur_snatch in reversed(self.snatches):
                        if plain(cur_snatch['name']).strip() in name:
                            event['links'].add(cur_snatch['id'])
                            cur_snatch['links'].add(event['id'])
                            break
                if is_result:
                    state['result'] = event
                    # a notification sent while the file was processed, as Emby before the line of the result on .200
                    for cur_notify in state['pending']:
                        event['links'].add(cur_notify['id'])
                        cur_notify['links'].add(event['id'])
                    state['pending'] = []
            elif 'notify' == kind:
                if state['result']:
                    # the notification is a part of the processing of a file
                    result = state['result']
                    event['links'].add(result['id'])
                    result['links'].add(event['id'])
                else:
                    for cur_rec in state['recent'][-40:]:
                        self.add_to(event, cur_rec)
                    if state['proc'] and rxc_proc_start.match(state['proc'][0][R_MSG]):
                        state['pending'].append(event)
            else:
                # a failure: the lines of its thread before it, back to the start of the run
                for cur_rec in state['recent']:
                    self.add_to(event, cur_rec)

        # the runs of the thread
        if is_search_start:
            state['search'] = [rec]
        else:
            state['search'].append(rec)
            if 5000 < len(state['search']):
                del state['search'][:1000]
        if is_search_start or is_proc_start:
            state['recent'] = [rec]
        else:
            state['recent'].append(rec)
            if 300 < len(state['recent']):
                del state['recent'][:50]
        if is_proc_start:
            state['proc'], state['result'], state['pending'] = [rec], None, []
            match = rxc_proc_nzb.match(msg)
            state['nzb'] = match and (base_name(match.group(1)), base_name(match.group(2)))
        elif is_result:
            state['proc'] = []
        else:
            state['proc'].append(rec)
            if 800 < len(state['proc']):
                del state['proc'][:100]
        if is_end:
            state['result'] = None

    @staticmethod
    def episode_key(release):
        # type: (str) -> str
        """
        :return: the show and the episode of a release, as south park 29x6, or nothing when it has no season and episode
        """
        show, sxe = rxc_show.search(release or ''), rxc_sxe.search(release or '')
        return show and sxe and '%s %sx%s' % (plain(show.group(1)).strip(), int(sxe.group(1)), int(sxe.group(2))) or ''

    def snatch_lines(self, event, run):
        # type: (Dict, List) -> None
        """
        the lines of the search run of a snatch, from the logs of .200 and of live: the lines that name the release, its
        episode, or its show with no other episode (a backlog thread is one show and names it on every line), back to
        the start of the run
        """
        release = event['name']
        rel = plain(release)
        show = (rxc_show.search(release) or [None, ''])[1]
        show = plain(show) if show.strip() else ''
        sxe = rxc_sxe.search(release)
        ep = '%sx%s' % (int(sxe.group(1)), int(sxe.group(2))) if sxe else ''
        if run and rxc_one_show.match(run[-1][R_THREAD]):
            show = ''
        for cur_rec in reversed(run):
            text = plain(cur_rec[R_MSG])
            if rxc_search_start.search(cur_rec[R_MSG]):
                self.add_to(event, cur_rec)
                break
            if rel in text:
                self.add_to(event, cur_rec)
                continue
            eps = episodes_in(text)
            if (all(x == ep for x in eps) if eps else (show and show in text)):
                self.add_to(event, cur_rec)
            if 1500 <= len(event['lines']):
                break

    # --- what the page asks for
    @staticmethod
    def key_of(event):
        # type: (Dict) -> str
        return event['kind'] + ('-fail' if event['fail'] else '')

    def cover(self):
        # type: () -> Dict
        """
        :return: what the index covers, the days and their sizes, the time of its first line, and its speed
        """
        first = next((e['time'] for _, e in sorted(self.events.items())[:1]), None)
        if None is first:
            first = next((b[3] for b in self.blocks if b[3]), None)
        return dict(size=self.end, yesterday=self.previous and self.previous[2] or 0,
                    yesterday_name=self.previous and os.path.basename(self.previous[0]) or '',
                    skipped=bool(self.skipped), first=first, build_ms=self.build_ms, update_ms=self.update_ms,
                    today=time.strftime('%Y-%m-%d'))

    def events_for(self, gen=None, most=400):
        # type: (Any, int) -> Dict
        """
        :return: the events of yesterday and today, newest first, the same failure again as one with its count, the
        counts of each kind, and what the index covers
        """
        with self.lock:
            self.update()
            cover = self.cover()
            if None is not gen and str(gen) == str(self.gen):
                return dict(same=True, gen=self.gen, cover=cover)
            listed, seen, counts = [], {}, dict((k, 0) for k in KIND_KEYS)
            for cur_id in sorted(self.events, reverse=True):
                event = self.events[cur_id]
                key = self.key_of(event)
                counts[key] += 1
                if event['fail']:
                    same = seen.get((key, event['text']))
                    if same:
                        same['times'] += 1
                        continue
                item = dict(id=cur_id, key=key, kind=event['kind'], fail=event['fail'], text=event['text'],
                            name=event['name'], time=event['time'], times=1, match=event.get('match') or event['text'])
                if event['fail']:
                    seen[(key, event['text'])] = item
                listed.append(item)
            return dict(gen=self.gen, events=listed[:most], listed=len(listed), counts=counts, cover=cover)

    def flow_lines(self, event_id):
        # type: (int) -> Dict[int, List]
        """
        :return: the lines of the flow of an event and of the events it links to, as a snatch and the processing of its file
        """
        todo, flows, lines = [event_id], set(), {}
        while todo:
            cur_id = todo.pop()
            if cur_id in flows or cur_id not in self.events:
                continue
            flows.add(cur_id)
            lines.update(self.events[cur_id]['lines'])
            todo.extend(self.events[cur_id]['links'])
        return lines

    def flow_for(self, ids=(), kinds=(), most=5000, sig='', before=None, after=None):
        # type: (Any, Any, int, str, Optional[int], Optional[int]) -> Dict
        """
        :param ids: the ids of events picked
        :param kinds: the kinds picked, each of KIND_KEYS, or fail for all failures
        :param most: the most lines to give, the newest
        :param sig: the sig of the lines the page has, the same gives no lines
        :param before: give the newest lines before this offset, for the page to go back in time
        :param after: give the oldest lines after this offset, for the page to go forward again
        :return: the lines of the flows of the events picked and of each event of a kind picked, in file order, each line
        as its offset, text, if it is the line of a picked event, and if it is the first line of the flow of one
        """
        with self.lock:
            self.update()
            for _ in range(2):
                cover = self.cover()
                kinds = set(kinds)
                picked = set(i for i in ids if i in self.events)
                picked.update(i for i, e in self.events.items() if (
                    self.key_of(e) in kinds or ('fail' in kinds and e['fail'])))
                lines, starts, group = {}, set(), {}
                for cur_id in picked:
                    flow = self.flow_lines(cur_id)
                    # the first line of the flow of each event picked, for the page to step through; each line is in the
                    # group of the first flow that has it, so the page marks the first line of a group shown at its level
                    first = min(flow)
                    starts.add(first)
                    lines.update(flow)
                    for cur_off in flow:
                        group[cur_off] = min(group.get(cur_off, first), first)
                offsets = sorted(lines)
                new_sig = hashlib.md5(('%s|%s|%s|%s|%s' % (
                    self.head, self.previous, sorted(picked), len(offsets), offsets and lines[offsets[-1]][R_END])
                ).encode()).hexdigest()
                if sig and sig == new_sig and None is before and None is after:
                    return dict(same=True, sig=sig, cover=cover)
                if self.blocks_ok(offsets):
                    break
                # a part of the file changed on disk, the index is made again
                self.rebuild(self.path, self.previous, os.path.getsize(self.path))
            total = len(offsets)
            if None is not before:
                offsets = [o for o in offsets if o < before]
                at_start, at_end = len(offsets) <= most, False
                offsets = offsets[-most:]
            elif None is not after:
                offsets = [o for o in offsets if o > after]
                at_start, at_end = False, len(offsets) <= most
                offsets = offsets[:most]
            else:
                at_start, at_end = total <= most, True
                offsets = offsets[-most:]
            result = []
            with LineReader(self.path, self.previous) as reader:
                for cur_offset in offsets:
                    rec = lines[cur_offset]
                    result.append((cur_offset, reader.read(cur_offset, rec[R_END]).decode('utf-8', 'replace'),
                                   cur_offset in picked, cur_offset in starts, group[cur_offset]))
            return dict(sig=new_sig, lines=result, total=total, shown=len(result), events=len(picked), flows=len(starts),
                        cover=cover, at_start=at_start, at_end=at_end)


index = LogIndex()
