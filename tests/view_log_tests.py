import os
import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear import logger
from sickgear.webserve import EventLogs


def _lines(text):
    return [f'{_l.strip()}\n' for _l in text.strip().splitlines()]


def _marks(text):
    # the page joins the lines, so an empty item adds nothing
    return [_l for _l in EventLogs.mark_runs(_lines(text)) if _l]


def _stops(lines):
    return [('log-stop', None)['log-stop' not in _l] for _l in lines]


class MarkRunsTests(unittest.TestCase):
    """ the log page marks each start of a run, the lines of the shutdown before it, and how long it was down """

    def test_restart(self):
        result = _marks("""
            2026-11-21 16:59:18 INFO     MAIN :: Loaded 599 shows in 1 second
            2026-11-21 16:59:16 INFO     TORNADO :: Starting SickGear on http://0.0.0.0:7081/
            2026-11-21 16:59:16 INFO     MAIN :: Forcing web server to port 7081
            2026-11-21 16:59:14 INFO     EVENT-QUEUE :: Restarting SickGear with ['sickgear.py']
            2026-11-21 16:59:14 INFO     EVENT-QUEUE :: Shutting down Tornado
            2026-11-21 16:59:14 INFO     RECENT-SEARCH :: a job that ends while the shutdown runs
            2026-11-21 16:59:13 INFO     EVENT-QUEUE :: Exiting threads
            2026-11-21 16:59:13 DEBUG    EVENT-QUEUE :: Shutdown ev_type:RESTART, sickgear.started:True
            2026-11-21 16:59:13 INFO     WEBSERVER_1 :: Trigger event restart
            2026-11-21 16:59:10 INFO     RECENT-SEARCH :: a line of the run before
            """)
        self.assertEqual('2026-11-21 16:59:18 INFO     MAIN :: Loaded 599 shows in 1 second\n', result[0])
        self.assertTrue(result[1].startswith('<span class="log-start">2026-11-21 16:59:16'))
        # the divider goes between the processes, below a line that the new process logged before its start line
        self.assertEqual('2026-11-21 16:59:16 INFO     MAIN :: Forcing web server to port 7081\n', result[2])
        self.assertEqual('<span class="log-run"><span>restart, down 3 seconds</span></span>', result[3])
        self.assertEqual(['log-stop', 'log-stop', None, 'log-stop', 'log-stop', 'log-stop', None], _stops(result[4:]))
        self.assertEqual('2026-11-21 16:59:10 INFO     RECENT-SEARCH :: a line of the run before\n', result[-1])

    def test_shutdown_and_masked_name(self):
        result = _marks("""
            2026-11-21 18:00:05 INFO     TORNADO :: Starting Sick**** on http://0.0.0.0:7081/
            2026-11-21 16:10:00 INFO     EVENT-QUEUE :: Shutting down Tornado
            2026-11-21 16:09:59 INFO     EVENT-QUEUE :: Exiting threads
            2026-11-21 16:09:58 INFO     SEARCHQUEUE :: a line of the run before
            """)
        self.assertEqual('<span class="log-run"><span>shutdown, down 1h 50 mins</span></span>', result[1])
        self.assertEqual(['log-stop', 'log-stop', None], _stops(result[2:]))

    def test_start_with_no_shutdown(self):
        result = _marks("""
            2026-11-21 16:59:16 INFO     TORNADO :: Starting SickGear on http://0.0.0.0:7081/
            2026-11-21 16:50:00 INFO     EVENT-QUEUE :: an event of the run before
            2026-11-21 16:49:00 INFO     RECENT-SEARCH :: a line of the run before
            """)
        self.assertEqual('<span class="log-run"><span>start, no shutdown logged</span></span>', result[1])
        self.assertEqual('2026-11-21 16:50:00 INFO     EVENT-QUEUE :: an event of the run before\n', result[2])
        self.assertEqual(3, len(result) - 1)

    def test_lines_with_no_start(self):
        lines = _lines("""
            2026-11-21 16:59:18 INFO     MAIN :: Loaded 599 shows in 1 second
            a line of a traceback
            """)
        self.assertEqual(lines, EventLogs.mark_runs(lines))


class LogEntriesTests(unittest.TestCase):
    """ the log page makes its entries front to back, the same for the first lines and for the lines pushed later """

    def test_repeats_fold_into_the_newest(self):
        entries = EventLogs.log_entries(_lines("""
            2026-11-28 10:00:01 INFO     SEARCHQUEUE :: Nothing found
            2026-11-28 10:00:02 INFO     SEARCHQUEUE :: Nothing found
            2026-11-28 10:00:03 INFO     SEARCHQUEUE :: Nothing found
            2026-11-28 10:00:04 INFO     SEARCHQUEUE :: Found one
            """), logger.MESSAGE)
        self.assertEqual(2, len(entries))
        self.assertEqual(3, entries[0][2])
        self.assertTrue(entries[0][0].startswith('2026-11-28 10:00:03'))
        self.assertIn('(...3 repeat lines)', EventLogs.entry_html(entries[0]))

    def test_traceback_joins_its_line(self):
        entries = EventLogs.log_entries(_lines("""
            2026-11-28 10:00:01 ERROR    MAIN :: It failed
            Traceback (most recent call last):
            ValueError: bad
            2026-11-28 10:00:02 INFO     MAIN :: Next
            """), logger.MESSAGE)
        self.assertEqual(2, len(entries))
        html = EventLogs.entry_html(entries[0])
        self.assertIn('<span class="prelight-num"> 1)</span> Traceback', html)
        self.assertIn('<span class="prelight-num"> 2)</span> ValueError: bad', html)

    def test_level_leaves_out_a_line_and_its_traceback(self):
        entries = EventLogs.log_entries(_lines("""
            2026-11-28 10:00:01 DEBUG    MAIN :: A detail
            a line under the detail
            2026-11-28 10:00:02 INFO     MAIN :: Shown
            """), logger.MESSAGE)
        self.assertEqual(['Shown'], [e[0].split(':: ')[1].strip() for e in entries])
        self.assertEqual([], entries[0][3])

    def test_html_is_escaped(self):
        entries = EventLogs.log_entries(_lines("""
            2026-11-28 10:00:01 INFO     MAIN :: Name <b>bold</b>
            """), logger.MESSAGE)
        self.assertIn('&lt;b&gt;bold&lt;/b&gt;', entries[0][0])


class ReadLogTests(unittest.TestCase):
    """ the newest entries are read from the end of the log file, and later lines from an offset, whole lines only """

    def setUp(self):
        fd, self.log_file = tempfile.mkstemp(suffix='.log')
        os.close(fd)
        self.patch = mock.patch.object(logger, 'current_log_file', return_value=self.log_file)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        os.remove(self.log_file)

    def write(self, text, mode='ab'):
        with open(self.log_file, mode) as fh:
            fh.write(text.encode('utf-8'))

    @staticmethod
    def line(n):
        return '2026-11-28 10:00:%02d INFO     MAIN :: line %s\n' % (n % 60, n)

    def test_tail_is_the_newest_lines(self):
        self.write(''.join(self.line(n) for n in range(1, 31)))
        entries, offset = EventLogs.read_log_tail(logger.MESSAGE, 10)
        self.assertEqual(['line %s' % n for n in range(21, 31)], [e[1].split(None, 1)[1].strip() for e in entries])
        self.assertEqual(os.path.getsize(self.log_file), offset)

    def test_a_line_being_written_is_left_for_later(self):
        self.write(self.line(1) + '2026-11-28 10:00:02 INFO     MAIN :: half')
        entries, offset = EventLogs.read_log_tail(logger.MESSAGE)
        self.assertEqual(1, len(entries))
        self.assertEqual(len(self.line(1)), offset)
        entries, offset = EventLogs.read_log_after(offset, logger.MESSAGE)
        self.assertEqual(([], len(self.line(1))), (entries, offset))
        self.write(' a line\n')
        entries, offset = EventLogs.read_log_after(offset, logger.MESSAGE)
        self.assertEqual(1, len(entries))
        self.assertIn('half a line', entries[0][0])
        self.assertEqual(os.path.getsize(self.log_file), offset)

    @staticmethod
    def names(entries):
        return [e[1].split(None, 1)[1].strip() for e in entries]

    def test_each_entry_has_its_offset(self):
        self.write(''.join(self.line(n) for n in range(1, 6)))
        entries, _ = EventLogs.read_log_tail(logger.MESSAGE)
        self.assertEqual([len(self.line(1)) * n for n in range(5)], [e[5] for e in entries])
        with open(self.log_file, 'rb') as fh:
            fh.seek(entries[3][5])
            self.assertTrue(fh.readline().endswith(b'line 4\n'))

    def test_back_and_forward_in_time(self):
        self.write(''.join(self.line(n) for n in range(1, 101)))
        tail, _ = EventLogs.read_log_tail(logger.MESSAGE, 10)
        older, at_start, _ = EventLogs.read_log_before(tail[0][5], logger.MESSAGE, 30)
        self.assertEqual(['line %s' % n for n in range(61, 91)], self.names(older))
        self.assertFalse(at_start)
        oldest, at_start, _ = EventLogs.read_log_before(older[0][5], logger.MESSAGE, 100)
        self.assertEqual(['line %s' % n for n in range(1, 61)], self.names(oldest))
        self.assertTrue(at_start)
        # forward again, after the last entry the page has, then on to the end of the file
        newer, at_end, _ = EventLogs.read_log_from(oldest[-1][5], logger.MESSAGE, 20, with_start=False)
        self.assertEqual(['line %s' % n for n in range(61, 81)], self.names(newer))
        self.assertFalse(at_end)
        newest, at_end, stop = EventLogs.read_log_from(newer[-1][5], logger.MESSAGE, 50, with_start=False)
        self.assertEqual(['line %s' % n for n in range(81, 101)], self.names(newest))
        self.assertTrue(at_end)
        self.assertEqual(os.path.getsize(self.log_file), stop)
        # from an offset, its entry first, as a jump to an event
        jump, _, _ = EventLogs.read_log_from(older[5][5], logger.MESSAGE, 3)
        self.assertEqual(['line 66', 'line 67', 'line 68'], self.names(jump))

    def test_a_traceback_is_not_cut_at_the_end_of_a_read(self):
        lines = [self.line(n) for n in range(1, 4)]
        lines[1] += ''.join('  File "x", line %s\n' % n for n in range(20000))
        self.write(''.join(lines))
        entries, at_end, _ = EventLogs.read_log_from(0, logger.MESSAGE, 2)
        self.assertEqual(['line 1', 'line 2'], self.names(entries))
        self.assertEqual(20000, len(entries[1][3]))
        self.assertFalse(at_end)

    def test_blocks_keep_their_offset_through_the_run_marks(self):
        self.write(self.line(1) + '2026-11-28 10:00:02 INFO     TORNADO :: Starting SickGear on http://0.0.0.0:8081/\n'
                   + self.line(3))
        entries, _ = EventLogs.read_log_tail(logger.MESSAGE)
        html = EventLogs.blocks_html(entries)
        for cur_entry in entries:
            self.assertIn('data-offset="%s"' % cur_entry[5], html)
        self.assertNotIn('\x01', html)
        self.assertIn('log-run', html)

    def test_restart_label_has_no_offset(self):
        self.write(self.line(1)
                   + '2026-11-28 10:00:02 INFO     WEBSERVER_1 :: Trigger event restart\n'
                   + '2026-11-28 10:00:02 DEBUG    EVENT-QUEUE :: Shutdown ev_type:RESTART, sickgear.started:True\n'
                   + '2026-11-28 10:00:03 INFO     EVENT-QUEUE :: Exiting threads\n'
                   + '2026-11-28 10:00:08 INFO     TORNADO :: Starting SickGear on http://0.0.0.0:8081/\n'
                   + self.line(9))
        entries, _ = EventLogs.read_log_tail(logger.MESSAGE)
        html = EventLogs.blocks_html(entries)
        self.assertIn('<span class="log-run"><span>restart, down 6 seconds</span></span>', html)
        self.assertNotIn('\x01', html)
    def test_back_into_yesterday_and_on_into_today(self):
        import zipfile
        name = self.log_file.rpartition('.')[0] + '_2026-11-27'
        with zipfile.ZipFile(name + '.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(os.path.basename(name) + '.log', ''.join(self.line(n) for n in range(1, 41)))
        try:
            self.write(''.join(self.line(n) for n in range(41, 61)))
            tail, offset = EventLogs.read_log_tail(logger.MESSAGE, 10)
            self.assertEqual(os.path.getsize(self.log_file), offset)
            # back from today's first lines into yesterday's zip, its offsets below 0
            back, at_start, _ = EventLogs.read_log_before(tail[0][5], logger.MESSAGE, 25)
            self.assertEqual(['line %s' % n for n in range(26, 51)], self.names(back))
            self.assertFalse(at_start)
            self.assertLess(back[0][5], 0)
            self.assertLessEqual(0, back[-1][5])
            html = EventLogs.blocks_html(back)
            self.assertIn('data-offset="%s"' % back[0][5], html)
            self.assertNotIn('\x01', html)
            oldest, at_start, _ = EventLogs.read_log_before(back[0][5], logger.MESSAGE, 100)
            self.assertEqual(['line %s' % n for n in range(1, 26)], self.names(oldest))
            self.assertTrue(at_start)
            # forward from yesterday on into today, to its end
            on, at_end, stop = EventLogs.read_log_from(oldest[-1][5], logger.MESSAGE, 100, with_start=False)
            self.assertEqual(['line %s' % n for n in range(26, 61)], self.names(on))
            self.assertTrue(at_end)
            self.assertEqual(os.path.getsize(self.log_file), stop)
        finally:
            os.remove(name + '.zip')

    def test_find_in_both_days(self):
        import zipfile
        name = self.log_file.rpartition('.')[0] + '_2026-11-27'
        with zipfile.ZipFile(name + '.zip', 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(os.path.basename(name) + '.log', self.line(1) + '2026-11-27 10:00:02 DEBUG    MAIN :: Needle low\n'
                        + self.line(3))
        try:
            self.write(self.line(4) + '2026-11-28 10:00:05 ERROR    MAIN :: an error\n  File "x", NEEDLE in a traceback\n'
                       + '2026-11-28 10:00:06 INFO     MAIN :: needle today\n')
            offsets, total = EventLogs.find_in_log('needle', logger.MESSAGE)
            # the debug line of yesterday is under the level, the traceback line finds its entry, case does not matter
            self.assertEqual(2, total)
            entries, _ = EventLogs.read_log_tail(logger.MESSAGE)
            by_offset = dict((e[5], e[1]) for e in entries)
            self.assertEqual(['MAIN an error', 'MAIN needle today'],
                             [' '.join(by_offset[o].split()[:1] + by_offset[o].split()[-2:]) for o in offsets])
            offsets, total = EventLogs.find_in_log('needle', logger.DEBUG)
            self.assertEqual(3, total)
            self.assertLess(offsets[0], 0)
        finally:
            os.remove(name + '.zip')

    def test_find_in_small_chunks(self):
        # a traceback line in the chunk after its entry finds that entry, a line still being written is left out
        text = (self.line(1) + '2026-11-28 10:00:05 ERROR    MAIN :: an error\n' + ''.join(
            '  File "x%s", in a traceback\n' % n for n in range(40)) + '  needle at the end of a traceback\n'
            + self.line(6) + '2026-11-28 10:00:07 INFO     MAIN :: needle being writ')
        self.write(text)
        entries, _ = EventLogs.read_log_tail(logger.DEBUG)
        error_at = [e[5] for e in entries if 'an error' in ' '.join(map(str, e))]
        with mock.patch.object(EventLogs, 'find_chunk', 64):
            offsets, total = EventLogs.find_in_log('NEEDLE', logger.DEBUG)
        self.assertEqual(error_at, offsets)
        self.assertEqual(1, total)
        # the most kept are the newest
        self.write(''.join('2026-11-28 10:01:%02d INFO     MAIN :: needle %s\n' % (n, n) for n in range(10)))
        offsets, total = EventLogs.find_in_log('needle', logger.DEBUG, most=3)
        self.assertEqual(11, total)
        self.assertEqual(3, len(offsets))
        self.assertEqual(sorted(offsets), offsets)
        self.assertEqual(os.path.getsize(self.log_file) - len('2026-11-28 10:01:09 INFO     MAIN :: needle 9\n'),
                         offsets[-1])

    def test_find_skips_time_level_and_thread(self):
        # a thread name, a level or a time is not a match, the message and a traceback line are
        self.write('2026-11-28 10:00:01 INFO     RECENT-SEARCH :: Beginning recent search\n'
                   '2026-11-28 10:00:02 INFO     SEARCH-QUEUE :: nothing here\n'
                   '2026-11-28 10:00:03 ERROR    MAIN :: failed\n  File "search.py", line 1\n')
        entries, _ = EventLogs.read_log_tail(logger.DEBUG)
        offsets, total = EventLogs.find_in_log('search', logger.DEBUG)
        self.assertEqual(2, total)
        self.assertEqual([entries[0][5], entries[2][5]], offsets)
        self.assertEqual(0, EventLogs.find_in_log('info', logger.DEBUG)[1])
        self.assertEqual(0, EventLogs.find_in_log('10:00', logger.DEBUG)[1])

    def test_newer_find_stops_older(self):
        self.write(''.join(self.line(n) for n in range(1, 9)))
        real = EventLogs.find_chunk

        def newer_find(*_):
            # a find that starts while this one reads
            EventLogs.find_gen += 1
            return real

        with mock.patch.object(EventLogs, 'find_chunk', 64):
            with mock.patch('sickgear.webserve.os.path.getsize', side_effect=lambda p: (newer_find(), 10 ** 6)[1]):
                with self.assertRaises(EventLogs.FindStale):
                    EventLogs.find_in_log('INFO', logger.DEBUG)

    def test_a_new_log_file_is_read_from_its_start(self):
        self.write(''.join(self.line(n) for n in range(1, 11)))
        _, offset = EventLogs.read_log_tail(logger.MESSAGE)
        self.write(self.line(99), 'wb')
        entries, new_offset = EventLogs.read_log_after(offset, logger.MESSAGE)
        self.assertEqual(['line 99'], [e[1].split(None, 1)[1].strip() for e in entries])
        self.assertEqual(len(self.line(99)), new_offset)


class EntryBlockTests(unittest.TestCase):
    """ each entry block carries its level, thread and a snatch, and the parts of its line start, for the page """

    def block(self, text):
        entries = EventLogs.log_entries(_lines(text), logger.DEBUG)
        return EventLogs.entry_block(EventLogs.entry_html(entries[0]))

    def test_level_thread_and_parts(self):
        html = self.block("""
            2026-11-28 10:00:01 WARNING  SEARCHQUEUE :: [NZBgeek] :: Nothing found
            """)
        self.assertTrue(html.startswith('<span class="log-entry log-warning" data-thread="SEARCHQUEUE">'))
        self.assertIn('<span class="log-level">WARNING</span>', html)
        self.assertIn('<span class="log-thread">SEARCHQUEUE</span>', html)
        self.assertIn('<span class="log-source">[NZBgeek]</span> :: Nothing found', html)

    def test_snatch(self):
        html = self.block("""
            2026-11-28 10:00:01 INFO     RECENT-SEARCH :: Downloading Show.S01E01.1080p.WEB-CAKES from Milkie
            """)
        self.assertIn('class="log-entry log-info log-snatch"', html)

    def test_no_snatch_for_other_lines(self):
        html = self.block("""
            2026-11-28 10:00:01 DEBUG    RECENT-SEARCH :: [Milkie] :: Found result Show.S01E01 at https://x
            """)
        self.assertNotIn('log-snatch', html)


if '__main__' == __name__:
    unittest.main()
