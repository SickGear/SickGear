import json
import sys
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sickgear
from sickgear.clients.qbittorrent import QbittorrentAPI

HASH = '0533792df26431e4ba2cf5f40a9b7af122dbe22f'


class FakeQb(object):
    """a qB that lists a new torrent only from the second look after the add, as a busy qB does"""

    def __init__(self, api_json=True, add_fails=False):
        self.api_json, self.add_fails = api_json, add_fails
        self.torrent = None
        self.looks = 0

    def _listed(self):
        if self.torrent:
            self.looks += 1
            return 2 <= self.looks

    def request(self, cmd='', params=None, post_data=None, **kwargs):
        if 'torrents/add' == cmd:
            if self.add_fails:
                return json.dumps({'added_torrent_ids': [], 'failure_count': 1, 'pending_count': 0, 'success_count': 0})
            self.torrent = {'hash': HASH, 'category': post_data.get('category', ''), 'state': 'stalledDL',
                            'addition_date': 4102444800, 'priority': 0}
            return (True, json.dumps({'added_torrent_ids': [HASH], 'failure_count': 0, 'pending_count': 0,
                                      'success_count': 1}))[self.api_json]
        if 'torrents/properties' == cmd:
            return dict(self.torrent) if self._listed() else None
        if 'torrents/info' == cmd:
            return [dict(self.torrent)] if self._listed() else []
        if 'torrents/setCategory' == cmd:
            self.torrent['category'] = post_data['category']
            return True
        raise AssertionError(cmd)


class QbittorrentAddTests(unittest.TestCase):

    def _send(self, qb):
        client = QbittorrentAPI(host='http://127.0.0.1:8080/', username='u', password='p')
        client.api_ns, client.api_json, client.auth = 'api/v2/', qb.api_json, True
        result = mock.Mock(url=f'magnet:?xt=urn:btih:{HASH}', hash=HASH, priority=0)
        with mock.patch.object(client, '_client_request', side_effect=qb.request), \
                mock.patch('sickgear.clients.qbittorrent.time.sleep'), \
                mock.patch.object(sickgear, 'TORRENT_LABEL', 'tv'), \
                mock.patch.object(sickgear, 'TORRENT_PAUSED', False), \
                mock.patch.object(sickgear, 'TORRENT_PATH', ''):
            added = client._add_torrent('download', result)
            return added, added and client._set_torrent_label(result)

    def test_label_after_a_json_add(self):
        # qB WebAPI 2.14 answers an add with json before the torrent is listed, the label waited for nothing and failed
        self.assertEqual((HASH, True), self._send(FakeQb()))

    def test_label_after_an_ok_add(self):
        # qB before WebAPI 2.14 answers an add with Ok.
        self.assertEqual((HASH, True), self._send(FakeQb(api_json=False)))

    def test_failed_json_add(self):
        self.assertEqual((None, None), self._send(FakeQb(add_fails=True)))


if '__main__' == __name__:
    unittest.main()
