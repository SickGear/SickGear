import datetime
import unittest

import test_lib as test  # must be before import sickgear

from sickgear import db
from sickgear.tv import TVShow
from sickgear.tv_base import TVShowBase


class ShowEndedTests(test.SickbeardTestDBCase):

    def test_is_ended(self):
        show_obj = TVShowBase(1, 1, 'en')
        # each show info source words the status its own way
        for status in ('Ended', 'ended', 'Canceled', 'canceled', 'Cancelled'):
            show_obj._status = status
            self.assertTrue(show_obj.is_ended, status)
        for status in ('', None, 'Continuing', 'Returning Series', 'Running', 'Upcoming', 'In Production',
                       'To Be Determined', 'Pilot'):
            show_obj._status = status
            self.assertFalse(show_obj.is_ended, status)

    def test_should_update(self):
        today = datetime.date.today()
        with db.DBConnection() as sg_db:
            sg_db.action('INSERT INTO tv_episodes (indexer, showid, season, episode, airdate, status)'
                         ' VALUES (1, 1, 1, 1, ?, 1)', [(today - datetime.timedelta(days=730)).toordinal()])
        show_obj = TVShow(1, 1, 'en')
        show_obj._last_update_indexer = today.toordinal() - 1
        # a day after an update, only a show that may get new episodes is updated again
        for status, expected in (('Continuing', True), ('Ended', False), ('Canceled', False)):
            show_obj._status = status
            self.assertEqual(expected, show_obj.should_update(update_date=today), status)


if '__main__' == __name__:
    unittest.main()
