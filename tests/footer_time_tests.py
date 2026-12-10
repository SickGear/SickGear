import datetime
import time
import unittest

import test_lib as test  # noqa: F401, sets up sickgear for the import below

import sickgear
from sickgear.webserve import MainHandler


class FakeScheduler(object):
    def __init__(self, left):
        self.left = left

    def time_left(self):
        return self.left

    next_backlog_timeleft = time_left


class FooterTimeTests(unittest.TestCase):
    """ the footer gets each next search as text and as an epoch the page counts down to """

    def setUp(self):
        self.saved = [(k, getattr(sickgear, k, None)) for k in (
            'search_recent_scheduler', 'search_backlog_scheduler', 'DOWNLOAD_PROPERS', 'FOOTER_TIME_LAYOUT',
            'TIME_PRESET')]
        sickgear.DOWNLOAD_PROPERS = False
        sickgear.FOOTER_TIME_LAYOUT = 1
        sickgear.TIME_PRESET = '%H:%M'

    def tearDown(self):
        for k, v in self.saved:
            setattr(sickgear, k, v)

    def events(self, recent, backlog):
        sickgear.search_recent_scheduler = recent
        sickgear.search_backlog_scheduler = backlog
        return MainHandler.get_footer_time(change_layout=False, json_dump=False)

    def test_time_left_and_epoch(self):
        left = datetime.timedelta(hours=2, minutes=4, seconds=30)
        result = self.events(FakeScheduler(left), FakeScheduler(datetime.timedelta(days=1, hours=3)))
        self.assertEqual('in 2 h 4 min', result[0]['recent_timeleft'])
        self.assertAlmostEqual(time.time() + left.total_seconds(), result[0]['at'], delta=2)
        self.assertEqual('in 1 d 3 h', result[1]['backlog_timeleft'])

    def test_due_is_now_and_missing_is_stopped(self):
        result = self.events(FakeScheduler(datetime.timedelta(seconds=-5)), None)
        self.assertEqual({'recent_timeleft': 'now'}, {k: v for k, v in result[0].items() if 'at' != k})
        self.assertEqual({'backlog_timeleft': 'stopped', 'at': None}, result[1])

    def test_clock_time_layout(self):
        sickgear.FOOTER_TIME_LAYOUT = 0
        result = self.events(FakeScheduler(datetime.timedelta(days=2)), FakeScheduler(datetime.timedelta(0)))
        self.assertRegex(result[0]['recent_time'], r'^at \w+ <span')
        self.assertEqual('now', result[1]['backlog_time'])

    def test_time_left_words(self):
        for seconds, words in ((0, 'now'), (1, 'in 1 min'), (360, 'in 6 min'), (419, 'in 6 min'),
                               (7200, 'in 2 h'), (90000, 'in 1 d 1 h'), (86400, 'in 1 d')):
            self.assertEqual(words, MainHandler.footer_time_left(seconds))

    def test_free_space_warning(self):
        for free, warning in (('unavailable', 'Free space could not be read'), ('512.0bytes', 'Under 10 GB free'),
                              ('900.5MB', 'Under 10 GB free'), ('9.9GB', 'Under 10 GB free'), ('10.0GB', ''),
                              ('250.3GB', ''), ('1.2TB', ''), (' 3.0 GB ', 'Under 10 GB free')):
            self.assertEqual(warning, MainHandler.footer_free_warning(free))


if '__main__' == __name__:
    unittest.main()
