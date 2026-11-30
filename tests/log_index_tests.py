import os
import shutil
import sys
import tempfile
import unittest
import zipfile
from os.path import abspath, dirname, join

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear import log_index
from sickgear.log_index import LogIndex

REL = 'Dexter.Resurrection.S02E05.1080p.WEB.H264-CAKES'
BAD = 'South.Park.S29E05.720p.10bit.WEBRip.2CH.x265.HEVC-PSA'

# the messages as search.py, processTV.py, postProcessor.py and a notifier write them, in the order of a day
SNATCH = f"""
2026-11-28 01:56:00 INFO     RECENT-SEARCH :: Beginning recent search for episodes
2026-11-28 01:56:01 DEBUG    RECENT-SEARCH :: [Milkie] :: Checking if found episode 2x5 is wanted at quality 1080p WEB-DL
2026-11-28 01:56:01 DEBUG    RECENT-SEARCH :: [Milkie] :: Checking if found episode 3x1 is wanted at quality 1080p WEB-DL
2026-11-28 01:56:01 INFO     RECENT-SEARCH :: [Milkie] :: Found result {REL} at https://example/x
2026-11-28 01:56:02 DEBUG    RECENT-SEARCH :: [Milkie] :: Picked as the best [{REL}]
2026-11-28 01:56:02 INFO     SHOW-UPDATE :: a line of another thread
2026-11-28 01:56:02 INFO     RECENT-SEARCH :: Downloading {REL} from Milkie
2026-11-28 01:56:03 INFO     RECENT-SEARCH :: Saved .torrent data and moved to BlackHole
2026-11-28 01:56:03 DEBUG    RECENT-SEARCH :: Retrieving show info [Dexter: Resurrection] from IMDb
2026-11-28 01:56:04 DEBUG    RECENT-SEARCH :: [Milkie] :: Add to cache: [{REL}]
"""
PROCESS = f"""
2026-11-28 04:00:00 INFO     PROCESSMEDIA :: Processing folder... V:\\pp
2026-11-28 04:00:01 INFO     PROCESSMEDIA :: Processing... {REL}\\{REL}.mkv .. from nzb {REL}
2026-11-28 04:00:01 DEBUG    PROCESSMEDIA :: Found a match in history for Dexter: Resurrection
2026-11-28 04:00:02 INFO     RECENT-SEARCH :: We want 2 episodes for Futurama
2026-11-28 04:00:03 INFO     PROCESSMEDIA :: Successfully processed {REL}.mkv in 3 secs
2026-11-28 04:00:03 INFO     PROCESSMEDIA :: Emby: Success: update episode sent to host http://h:8096 in a library updated call
2026-11-28 04:00:04 INFO     PROCESSMEDIA :: Processing... {BAD}\\{BAD}.mkv
2026-11-28 04:00:04 DEBUG    PROCESSMEDIA :: Marking it unsafe to replace because the existing episode status is archived
2026-11-28 04:00:05 WARNING  PROCESSMEDIA :: Did not use file V:\\pp\\{BAD}\\{BAD}.mkv .. Post Processing Failed
2026-11-28 04:00:05 WARNING  PROCESSMEDIA :: Emby: Failed to authenticate with http://h:8096
2026-11-28 04:00:05 INFO     PROCESSMEDIA :: Successfully processed at least one video file and skipped another.
2026-11-28 04:00:06 INFO     PROCESSMEDIA :: MediaProcess(job_run) completed
"""
NOKEYS = """
2026-11-28 05:{0:02d}:00 WARNING  SHOW-UPDATE :: Emby: Not enough Api keys for hosts, check your settings
"""


def _text(text):
    return '\n'.join(_l.strip() for _l in text.strip().splitlines()) + '\n'


class LogIndexTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.path = os.path.join(self.folder, 'sickgear.log')
        open(self.path, 'w').close()
        self.now = [1000.0]
        self.index = LogIndex(lambda: self.path)

    def tearDown(self):
        shutil.rmtree(self.folder)

    def yesterday(self, text, day='2026-11-27'):
        # as the logger makes it at midnight, a zip of the log of the day before
        name = os.path.join(self.folder, 'sickgear_%s' % day)
        with zipfile.ZipFile(name + '.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr('sickgear_%s.log' % day, _text(text).replace('2026-11-28', day))

    def write(self, text, mode='a'):
        with open(self.path, mode, encoding='utf-8', newline='\n') as fh:
            fh.write(_text(text))
        # the index takes a file of the same size and time as unchanged, a test writes faster than the clock
        os.utime(self.path, (self.now[0], self.now[0] + len(self.index.events) + os.path.getsize(self.path)))

    def events(self, **kw):
        return self.index.events_for(**kw)

    def flow(self, **kw):
        result = self.index.flow_for(**kw)
        return [x[1].split(' :: ', 1)[-1].strip() for x in result['lines']], result

    def event(self, key, text_part=''):
        return next(e for e in self.events()['events'] if e['key'] == key and text_part in e['text'])

    def test_kinds(self):
        self.write(SNATCH + PROCESS)
        found = sorted((e['key'], e['text'][:30]) for e in self.events()['events'])
        self.assertEqual([('notify', 'Emby: Success: update episode '),
                          ('notify-fail', 'Emby: Failed to authenticate w'),
                          ('process', REL[:30]),
                          ('process-fail', BAD[:30]),
                          ('snatch', REL[:30])], found)

    def test_snatch_flow_end_to_end(self):
        self.write(SNATCH + PROCESS)
        lines, _ = self.flow(ids=[self.event('snatch')['id']])
        self.assertEqual('Beginning recent search for episodes', lines[0])
        # the episode of the release, not another one, and not a line of another thread
        self.assertIn('[Milkie] :: Checking if found episode 2x5 is wanted at quality 1080p WEB-DL', lines)
        self.assertNotIn('[Milkie] :: Checking if found episode 3x1 is wanted at quality 1080p WEB-DL', lines)
        self.assertNotIn('a line of another thread', lines)
        # the client reply, then the processing of its file through to the notification
        self.assertIn('Saved .torrent data and moved to BlackHole', lines)
        self.assertIn(f'Successfully processed {REL}.mkv in 3 secs', lines)
        self.assertEqual('Emby: Success: update episode sent to host http://h:8096 in a library updated call', lines[-1])
        self.assertNotIn('We want 2 episodes for Futurama', lines)

    def test_notify_is_part_of_processing(self):
        self.write(SNATCH + PROCESS)
        lines, _ = self.flow(ids=[self.event('notify')['id']])
        self.assertIn(f'Successfully processed {REL}.mkv in 3 secs', lines)
        self.assertIn('Downloading %s from Milkie' % REL, lines)

    def test_notify_before_its_result(self):
        # on .200 the Emby line of a processing is logged before the line of its result
        result = f'2026-11-28 04:00:03 INFO     PROCESSMEDIA :: Successfully processed {REL}.mkv in 3 secs\n'
        emby = 'in a library updated call\n'
        self.write(SNATCH + PROCESS.replace(result, '').replace(emby, emby + result, 1))
        lines, _ = self.flow(ids=[self.event('notify')['id']])
        self.assertIn('Downloading %s from Milkie' % REL, lines)
        self.assertIn(f'Successfully processed {REL}.mkv in 3 secs', lines)

    def test_scrambled_file_named_by_its_nzb(self):
        # as on .200, a file with a scrambled name, the nzb has the release name
        self.write(SNATCH + PROCESS.replace(
            f'Processing... {REL}\\{REL}.mkv .. from nzb {REL}', f'Processing... Ef62hJ8rrQ0qy6.mkv<br>.. from nzb {REL}.nzb').replace(
            f'Successfully processed {REL}.mkv in 3 secs', 'Successfully processed Ef62hJ8rrQ0qy6.mkv in 3 secs'))
        process = self.event('process')
        self.assertEqual(f'{REL} (file Ef62hJ8rrQ0qy6)', process['text'])
        self.assertEqual('Ef62hJ8rrQ0qy6', process['name'])
        self.assertEqual('Ef62hJ8rrQ0qy6', process['match'])
        # the snatch of the nzb name is the snatch of the file
        lines, _ = self.flow(ids=[process['id']])
        self.assertIn('Downloading %s from Milkie' % REL, lines)

    def test_failed_processing(self):
        self.write(SNATCH + PROCESS)
        lines, _ = self.flow(ids=[self.event('process-fail')['id']])
        self.assertEqual(f'Processing... {BAD}\\{BAD}.mkv', lines[0])
        self.assertEqual('Successfully processed at least one video file and skipped another.', lines[-1])
        self.assertEqual(5, len(lines))

    def test_many_picks_are_one_set_of_lines(self):
        self.write(SNATCH + PROCESS)
        both, result = self.flow(ids=[self.event('snatch')['id'], self.event('notify')['id']])
        alone, _ = self.flow(ids=[self.event('snatch')['id']])
        self.assertEqual(len(set(both)), len(both))
        self.assertEqual(alone, both)
        self.assertEqual(2, result['events'])
        anchors = [x[1] for x in result['lines'] if x[2]]
        self.assertEqual(2, len(anchors))
        # the first line of the flow of each, the snatch and the notification share the search start
        starts = [x[1].split(' :: ', 1)[-1].strip() for x in result['lines'] if x[3]]
        self.assertEqual(['Beginning recent search for episodes'], starts)
        # two events in one flow, the keys of the page step over flows
        self.assertEqual(1, result['flows'])

    def test_retry_is_one_group_with_its_first_try(self):
        # a backlog of one show snatches, a retry thread snatches the episode again: one group, a show line of the
        # backlog thread that is not about the episode is not in it
        sp = 'South.Park.S29E06.720p.WEB.h264-DiRT'
        self.write(f"""
            2026-11-28 01:38:57 INFO     BACKLOG-1:75897 :: Beginning backlog search for: [South Park]
            2026-11-28 01:38:58 DEBUG    BACKLOG-1:75897 :: [NZBgeek] :: South Park cache update, 40 items
            2026-11-28 01:38:59 DEBUG    BACKLOG-1:75897 :: [NZBgeek] :: Checking if found episode 29x6 is wanted at quality 720p WEB-DL
            2026-11-28 01:39:10 INFO     BACKLOG-1:75897 :: Downloading {sp} from NZBgeek
            2026-11-28 01:40:46 DEBUG    RETRY-1:75897 :: Using cached parse result for: {sp}
            2026-11-28 01:40:57 INFO     RETRY-1:75897 :: Downloading {sp} from NZBgeek
            """)
        lines, result = self.flow(kinds=['snatch'])
        self.assertEqual(2, result['events'])
        self.assertEqual(1, result['flows'])
        self.assertNotIn('[NZBgeek] :: South Park cache update, 40 items', lines)
        self.assertIn('Using cached parse result for: %s' % sp, lines)
        # each line says its group, all of the one group
        self.assertEqual(1, len(set(x[4] for x in result['lines'])))

    def test_flow_starts(self):
        self.write(SNATCH + PROCESS)
        _, result = self.flow(ids=[self.event('snatch')['id'], self.event('process-fail')['id']])
        starts = [x[1].split(' :: ', 1)[-1].strip() for x in result['lines'] if x[3]]
        self.assertEqual(['Beginning recent search for episodes', f'Processing... {BAD}\\{BAD}.mkv'], starts)

    def test_kind_picks_and_new_lines(self):
        self.write(SNATCH)
        lines, result = self.flow(kinds=['process'])
        self.assertEqual([], lines)
        self.write(PROCESS)
        lines, result2 = self.flow(kinds=['process'], sig=result['sig'])
        self.assertIn(f'Successfully processed {REL}.mkv in 3 secs', lines)
        self.assertNotEqual(result['sig'], result2['sig'])
        # nothing new, the same lines
        self.assertTrue(self.index.flow_for(kinds=['process'], sig=result2['sig']).get('same'))

    def test_all_failures(self):
        self.write(SNATCH + PROCESS)
        lines, result = self.flow(kinds=['fail'])
        self.assertEqual(2, result['events'])

    def test_repeated_failure_counted(self):
        self.write(SNATCH + ''.join(NOKEYS.format(n) for n in range(5)))
        fails = [e for e in self.events()['events'] if e['fail']]
        self.assertEqual(1, len(fails))
        self.assertEqual(5, fails[0]['times'])
        self.assertEqual(5, self.events()['counts']['notify-fail'])

    def test_same_gen_is_no_change(self):
        self.write(SNATCH)
        first = self.events()
        self.assertTrue(self.events(gen=first['gen'])['same'])
        self.write(PROCESS)
        self.assertNotIn('same', self.events(gen=first['gen']))

    def test_edit_on_disk_makes_the_index_again(self):
        self.write(SNATCH + PROCESS)
        snatch = self.event('snatch')
        builds = self.index.gen
        with open(self.path, 'r+b') as fh:
            # a hand edit in the first block, same size
            fh.seek(30)
            fh.write(b'X')
        lines, _ = self.flow(ids=[snatch['id']])
        self.assertLess(builds, self.index.gen)
        self.assertIn('Saved .torrent data and moved to BlackHole', lines)

    def test_smaller_file_is_new(self):
        self.write(SNATCH + PROCESS)
        self.write(PROCESS, mode='w')
        self.assertEqual([], [e for e in self.events()['events'] if 'snatch' == e['key']])
        self.assertEqual(4, len(self.events()['events']))

    def test_yesterday_and_today(self):
        self.yesterday(SNATCH)
        self.write(PROCESS)
        events = self.events()
        snatch = self.event('snatch')
        self.assertLess(snatch['id'], 0)
        self.assertTrue(snatch['time'].startswith('2026-11-27'))
        self.assertEqual(os.path.getsize(self.path), events['cover']['size'])
        self.assertLess(0, events['cover']['yesterday'])
        # the snatch of yesterday and the processing of its file today are one flow
        lines, _ = self.flow(ids=[self.event('notify')['id']])
        self.assertIn('Downloading %s from Milkie' % REL, lines)
        self.assertIn(f'Successfully processed {REL}.mkv in 3 secs', lines)
        self.assertEqual('Beginning recent search for episodes', lines[0])

    def test_another_zip_makes_the_index_again(self):
        self.yesterday(SNATCH)
        self.write(PROCESS)
        gen = self.events()['gen']
        self.yesterday(SNATCH + ''.join(NOKEYS.format(n) for n in range(3)), day='2026-11-27')
        os.utime(self.path.replace('.log', '_2026-11-27.zip'), (2000, 2000))
        result = self.events()
        self.assertNotEqual(gen, result['gen'])
        self.assertEqual(3, result['counts']['notify-fail'] - 1)

    def test_yesterday_too_slow_is_left_out(self):
        self.yesterday(SNATCH)
        self.write(PROCESS)
        old = log_index.YESTERDAY_MS
        log_index.YESTERDAY_MS = -1
        try:
            result = self.events()
            self.assertTrue(result['cover']['skipped'])
            self.assertEqual(0, result['cover']['yesterday'])
            self.assertTrue(all(0 <= e['id'] for e in result['events']))
            # not read again on each update
            gen = result['gen']
            self.assertTrue(self.events(gen=gen)['same'])
        finally:
            log_index.YESTERDAY_MS = old

    def test_most_lines_newest(self):
        self.write(SNATCH + PROCESS)
        lines, result = self.flow(kinds=['snatch'], most=3)
        self.assertEqual(3, len(lines))
        self.assertLess(3, result['total'])
        self.assertEqual('Emby: Success: update episode sent to host http://h:8096 in a library updated call', lines[-1])

    def test_flow_back_and_forward(self):
        self.write(SNATCH + PROCESS)
        whole, _ = self.flow(kinds=['snatch'])
        newest, result = self.flow(kinds=['snatch'], most=3)
        self.assertFalse(result['at_start'])
        self.assertTrue(result['at_end'])
        first = result['lines'][0][0]
        older, result = self.flow(kinds=['snatch'], most=100, before=first)
        self.assertEqual(whole[:-3], older)
        self.assertTrue(result['at_start'])
        self.assertFalse(result['at_end'])
        again, result = self.flow(kinds=['snatch'], most=2, after=result['lines'][-1][0])
        self.assertEqual(newest[:2], again)
        self.assertFalse(result['at_end'])

    def test_traceback_stays_with_its_line(self):
        self.write(SNATCH + PROCESS.replace(
            '.. Post Processing Failed\n', '.. Post Processing Failed\nTraceback (most recent call last):\n  File "x"\n'))
        _, result = self.flow(ids=[self.event('process-fail')['id']])
        self.assertTrue(any('Traceback' in x[1] for x in result['lines']))


if '__main__' == __name__:
    unittest.main()
