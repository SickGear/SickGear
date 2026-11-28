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

The index is kept in memory and is made as the file grows. The file is hashed in blocks, a block that changed on disk,
e.g. an edit by hand, makes the index again from the start; a file that is smaller, or has another start, is a new file.
A page that shows its lines too slowly asks for a smaller window, the part at the end of the file that the index covers.
"""

import hashlib
import io
import os
import re
import threading
import time
from bisect import bisect_right
from datetime import date

# noinspection PyUnreachableCode
if False:
    from typing import Any, Callable, Dict, List, Optional, Set, Tuple

BLOCK = 2 ** 18  # the bytes of a hashed block
HEAD = 4096  # the bytes at the start of the file that name it, a new file at midnight has another start
MIN_WINDOW = 2 ** 20  # the least a window covers
PAGE_GONE = 90  # seconds after the last request of a page that its window no longer counts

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
rxc_proc_end = re.compile(r'(?:Successfully processed\.|Successfully processed at least|Failed! Did not process'
                          r'|Success, no media)')
rxc_search_start = re.compile(r'(?i)\bbeginning (?:backlog|recent|manual|proper) search\b')
rxc_show = re.compile(r'(?i)^(.+?)[. _-](?:S\d{1,4}(?:E\d{1,4})?|\d{1,2}x\d{1,3}|\d{4}[. _-]\d{2}[. _-]\d{2})\b')
rxc_sxe = re.compile(r'(?i)S(\d{1,4})E(\d{1,4})')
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


class LogIndex(object):

    def __init__(self, path_func=None, clock=time.time):
        # type: (Optional[Callable[[], str]], Callable[[], float]) -> None
        """
        :param path_func: gives the path of the log file, the current one of the logger by default
        :param clock: the time now, for the age of a page window
        """
        if None is path_func:
            from . import logger
            path_func = logger.current_log_file
        self.path_func = path_func
        self.clock = clock
        self.lock = threading.RLock()
        self.windows = {}  # type: Dict[str, Tuple[float, float]]
        self.gen = 0
        self.build_ms = self.update_ms = 0
        self.reset(None, 0)

    # --- the state of the index
    def reset(self, path, start):
        # type: (Optional[str], int) -> None
        self.path, self.index_start, self.end = path, start, start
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

    # --- the windows of the pages
    def touch(self, page, share, view=None):
        # type: (str, float, Optional[int]) -> None
        """
        :param page: the id of a page
        :param share: the part of the file the page asks for, 0 or 1 or more is the whole file
        :param view: the offset of the first line the page shows
        """
        now = self.clock()
        self.windows[page or ''] = (share if 0 < share < 1 else 0, now, view)
        for cur_page, (_, seen, _) in list(self.windows.items()):
            if PAGE_GONE < now - seen:
                del self.windows[cur_page]

    @staticmethod
    def share_start(share, size, view=None):
        # type: (float, int, Optional[int]) -> int
        """
        :return: the start of the window of a page, its part of the file, and back to the first line it shows
        """
        start = 0 if not 0 < share < 1 else max(0, size - max(MIN_WINDOW, int(share * size)))
        return start if None is view else max(0, min(start, view))

    def target_start(self, size):
        # type: (int) -> int
        """
        :return: the offset the index covers from, the largest window of the open pages, a block border
        """
        if not self.windows:
            return 0
        return min(self.share_start(s, size, v) for s, _, v in self.windows.values()) // BLOCK * BLOCK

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
                self.reset(None, 0)
            return
        start = self.target_start(st.st_size)
        if path != self.path or st.st_size < self.end or start < self.index_start or not self.tail_ok(path, st):
            self.rebuild(path, start, st.st_size)
        else:
            if start - self.index_start >= 2 * BLOCK:
                self.trim(start)
            if self.end < st.st_size:
                began = time.time()
                self.read(path, st.st_size)
                self.update_ms = int((time.time() - began) * 1000)
        self.stat = (st.st_size, st.st_mtime)

    def rebuild(self, path, start, size):
        began = time.time()
        self.reset(path, start)
        self.read(path, size)
        self.build_ms = int((time.time() - began) * 1000)
        self.update_ms = 0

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
        :return: the blocks under the lines are as they were indexed
        """
        starts = [b[0] for b in self.blocks]
        at = set()
        for cur_offset in offsets:
            n = bisect_right(starts, cur_offset) - 1
            if 0 <= n:
                at.add(n)
        try:
            with io.open(self.path, 'rb') as fh:
                return all(self.block_ok(fh, self.blocks[n]) for n in sorted(at))
        except (IOError, OSError, TypeError):
            return False

    def trim(self, start):
        # type: (int) -> None
        """
        drop the index before a start, for a smaller window
        """
        keep = [b for b in self.blocks if b[1] > start]
        if not keep:
            return
        self.blocks = keep
        self.index_start = keep[0][0]
        for cur_id in [i for i in self.events if i < self.index_start]:
            del self.events[cur_id]
        self.snatches = [e for e in self.snatches if e['id'] >= self.index_start]
        self.rx_releases = None
        self.gen += 1

    def read(self, path, size):
        # type: (str, int) -> None
        with io.open(path, 'rb') as fh:
            if not self.head_len or HEAD > self.head_len:
                fh.seek(0)
                head = fh.read(min(HEAD, size))
                self.head, self.head_len = self.digest(head), len(head)
            pos = self.end
            if pos and pos == self.index_start and not self.blocks:
                # a window starts within a line, it starts at the next line
                fh.seek(pos - 1)
                if b'\n' != fh.read(1):
                    pos += len(fh.readline())
                self.index_start = self.end = pos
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
        frm = self.blocks.pop()[0] if self.blocks else self.index_start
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
                if event['name']:
                    name = plain(event['name'])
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
        elif is_result:
            state['proc'] = []
        else:
            state['proc'].append(rec)
            if 800 < len(state['proc']):
                del state['proc'][:100]
        if is_end:
            state['result'] = None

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

    def window(self, share, view=None):
        # type: (float, Optional[int]) -> Dict
        """
        :return: the window of a page, its start in the file and the time of its first line, and the speed of the index
        """
        size = self.end
        start = max(self.index_start, self.share_start(share, size, view))
        first = next((b[3] for b in self.blocks if b[1] > start and b[3]), None)
        return dict(start=start, size=size, bytes=size - start, whole=0 == start, first=first,
                    build_ms=self.build_ms, update_ms=self.update_ms)

    def events_for(self, page='', share=0.0, gen=None, most=400, view=None):
        # type: (str, float, Any, int, Optional[int]) -> Dict
        """
        :param view: the offset of the first line the page shows, the window reaches back to it
        :return: the events of the window of a page, newest first, the same failure again as one with its count, the
        counts of each kind, and the window
        """
        with self.lock:
            self.touch(page, share, view)
            self.update()
            window = self.window(share, view)
            # another start of the window lists other events, though the index is the same
            gen_now = '%s:%s' % (self.gen, window['start'])
            if None is not gen and str(gen) == gen_now:
                return dict(same=True, gen=gen_now, window=window)
            listed, seen, counts = [], {}, dict((k, 0) for k in KIND_KEYS)
            for cur_id in sorted(self.events, reverse=True):
                if cur_id < window['start']:
                    break
                event = self.events[cur_id]
                key = self.key_of(event)
                counts[key] += 1
                if event['fail']:
                    same = seen.get((key, event['text']))
                    if same:
                        same['times'] += 1
                        continue
                item = dict(id=cur_id, key=key, kind=event['kind'], fail=event['fail'], text=event['text'],
                            name=event['name'], time=event['time'], times=1,
                            cut=min(event['lines']) < window['start'])
                if event['fail']:
                    seen[(key, event['text'])] = item
                listed.append(item)
            return dict(gen=gen_now, events=listed[:most], listed=len(listed), counts=counts, window=window)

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

    def flow_for(self, page='', share=0.0, ids=(), kinds=(), most=5000, sig='', before=None, after=None, view=None):
        # type: (str, float, Any, Any, int, str, Optional[int], Optional[int], Optional[int]) -> Dict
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
            self.touch(page, share, view)
            self.update()
            for _ in range(2):
                window = self.window(share, view)
                kinds = set(kinds)
                picked = set(i for i in ids if i in self.events and i >= window['start'])
                picked.update(i for i, e in self.events.items() if i >= window['start'] and (
                    self.key_of(e) in kinds or ('fail' in kinds and e['fail'])))
                lines, starts = {}, set()
                for cur_id in picked:
                    flow = self.flow_lines(cur_id)
                    # the first line of the flow of each event picked, for the page to step through
                    starts.add(min(flow))
                    lines.update(flow)
                offsets = sorted(lines)
                new_sig = hashlib.md5(('%s|%s|%s|%s|%s' % (
                    self.head, self.index_start, sorted(picked), len(offsets), offsets and lines[offsets[-1]][R_END])
                ).encode()).hexdigest()
                if sig and sig == new_sig and None is before and None is after:
                    return dict(same=True, sig=sig, window=window)
                if self.blocks_ok(offsets):
                    break
                # a part of the file changed on disk, the index is made again
                self.rebuild(self.path, self.index_start, os.path.getsize(self.path))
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
            with io.open(self.path, 'rb') as fh:
                for cur_offset in offsets:
                    rec = lines[cur_offset]
                    fh.seek(cur_offset)
                    result.append((cur_offset, fh.read(rec[R_END] - cur_offset).decode('utf-8', 'replace'),
                                   cur_offset in picked, cur_offset in starts))
            return dict(sig=new_sig, lines=result, total=total, shown=len(result), events=len(picked), window=window,
                        at_start=at_start, at_end=at_end)


index = LogIndex()
