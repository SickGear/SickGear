import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

import sickgear
from sickgear import search_queue, webserve


class SearchEpisodeRetryTest(test.SickbeardTestDBCase):
    """ a url gives retry as text, e.g. retry=1, it chose a queue item by a text index and failed """

    def queued(self, retry):
        ep_obj = mock.MagicMock(status=0)
        added = []
        manual, retried = mock.Mock(kind='manual', success=None), mock.Mock(kind='retry', success=None)
        with mock.patch.object(search_queue, 'ManualSearchQueueItem', return_value=manual), \
                mock.patch.object(search_queue, 'FailedQueueItem', return_value=retried), \
                mock.patch.object(sickgear, 'search_queue_scheduler', mock.MagicMock()) as scheduler:
            scheduler.action.add_item.side_effect = lambda item: added.append(item.kind)
            webserve.Home.search_episode(mock.MagicMock(_get_episode=lambda *a: ep_obj), '1:1', 1, 1, retry)
        return added

    def test_retry_from_a_url(self):
        for cur_retry, cur_item in (('1', 'retry'), ('true', 'retry'), (True, 'retry'),
                                    ('0', 'manual'), (False, 'manual')):
            self.assertEqual([cur_item], self.queued(cur_retry), cur_retry)


if '__main__' == __name__:
    unittest.main()
