import json
import unittest

import test_lib as test

import sickgear
from sickgear.webserve import ManageSearch


class FakeSearchQueue(object):
    def __init__(self, recent, propers):
        self.recent, self.propers = recent, propers

    def is_recentsearch_in_progress(self):
        return self.recent

    def is_propersearch_in_progress(self):
        return self.propers


class FakeScheduler(object):
    def __init__(self, action):
        self.action = action


class SearchStateTests(test.SickbeardTestDBCase):
    """ the state of the recent and propers searches, that the search tasks page asks for to set its Force buttons when
    a search ends """

    def setUp(self):
        super(SearchStateTests, self).setUp()
        self.scheduler_before = sickgear.search_queue_scheduler

    def tearDown(self):
        sickgear.search_queue_scheduler = self.scheduler_before
        super(SearchStateTests, self).tearDown()

    def state(self, recent, propers):
        sickgear.search_queue_scheduler = FakeScheduler(FakeSearchQueue(recent, propers))
        return json.loads(ManageSearch.search_state())

    def test_each_search_its_own_state(self):
        self.assertEqual({'recent': True, 'propers': False}, self.state(True, False))
        self.assertEqual({'recent': False, 'propers': True}, self.state(False, True))

    def test_no_search_running(self):
        self.assertEqual({'recent': False, 'propers': False}, self.state(False, False))


if '__main__' == __name__:
    unittest.main()
