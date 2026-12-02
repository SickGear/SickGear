import unittest

import test_lib as test

from sickgear.common import Quality, DOWNLOADED, SNATCHED, WANTED
from sickgear.webserve import History


class HistoryMenuTests(test.SickbeardTestDBCase):
    """ the History new menu marks a show by the status of the episode in its latest history row, a status set by hand
    writes no history """

    def add(self, history_status, ep_status):
        with test.db.DBConnection() as sg_db:
            sg_db.action('INSERT INTO tv_shows (show_id, indexer_id, indexer, show_name) VALUES (1, 100, 1, ?)',
                         ['Show'])
            sg_db.action('INSERT INTO history (action, date, showid, season, episode, quality, resource, provider,'
                         ' version, indexer, hide) VALUES (?, 20261127000000, 100, 1, 5, ?, ?, ?, -1, 1, 0)',
                         [history_status, Quality.HDTV, 'Show.S01E05.720p', 'provider'])
            sg_db.action('INSERT INTO tv_episodes (indexer, showid, season, episode, airdate, status)'
                         ' VALUES (1, 100, 1, 5, 1, ?)', [ep_status])

    def menu_status(self):
        return Quality.split_composite_status(History.menu_tab(10)[0]['status'])[0]

    def test_status_set_by_hand_to_downloaded(self):
        self.add(Quality.composite_status(SNATCHED, Quality.HDTV), Quality.composite_status(DOWNLOADED, Quality.HDTV))
        self.assertEqual(DOWNLOADED, self.menu_status())

    def test_status_neither_snatched_nor_downloaded_keeps_history(self):
        self.add(Quality.composite_status(SNATCHED, Quality.HDTV), WANTED)
        self.assertEqual(SNATCHED, self.menu_status())


if '__main__' == __name__:
    unittest.main()
