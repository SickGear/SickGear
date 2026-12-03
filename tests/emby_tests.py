import sys
import unittest
from os.path import abspath, dirname, join

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear.notifiers.emby import EmbyNotifier


class CheckConfigLogTests(unittest.TestCase):
    """ a setting with more hosts than api keys is warned about once, the same setting again logs a debug line """

    def setUp(self):
        EmbyNotifier.warned_config = None
        self.lines = []
        self.client = EmbyNotifier()
        self.client._log_warning = lambda msg: self.lines.append(('warning', msg))
        self.client._log_debug = lambda msg: self.lines.append(('debug', msg))

    def levels(self):
        return [_l for _l, _ in self.lines]

    def test_same_setting_warns_once(self):
        for _ in range(3):
            self.assertEqual((False, False, 'Not enough Api keys for hosts'),
                             self.client.check_config('host1,host2', 'key1'))
        self.assertEqual(['warning', 'debug', 'debug'], self.levels())

    def test_changed_setting_warns_again(self):
        self.client.check_config('host1,host2', 'key1')
        self.client.check_config('host1', 'key1,key2')
        self.assertEqual(['warning', 'warning'], self.levels())

    def test_good_setting_then_same_bad_one_warns_again(self):
        self.client.check_config('host1,host2', 'key1')
        self.assertEqual((['host1'], ['key1'], 'OK'), self.client.check_config('host1', 'key1'))
        self.client.check_config('host1,host2', 'key1')
        self.assertEqual(['warning', 'warning'], self.levels())


class RequestFormTests(unittest.TestCase):
    """ a call has no /emby route and carries the token in the Authorization header, as Jellyfin 12 needs """

    def test_url_and_headers(self):
        import sickgear
        seen = {}
        org = sickgear.helpers.get_url
        sickgear.helpers.get_url = lambda url, **kwargs: seen.update(url=url, headers=kwargs.get('headers'))
        EmbyNotifier.route_prefix = {'host1:8096': ''}
        try:
            EmbyNotifier()._request('System/Info/Public', 'host1:8096', 'key1')
        finally:
            sickgear.helpers.get_url = org
        self.assertEqual('http://host1:8096/System/Info/Public', seen['url'])
        self.assertEqual('MediaBrowser Token="key1"', seen['headers']['Authorization'])
        self.assertEqual('key1', seen['headers']['X-MediaBrowser-Token'])

    def test_route_prefix_probe(self):
        # an Emby that answers only under /emby keeps it, a server that answers with no prefix gets none
        import sickgear
        org = sickgear.helpers.get_url

        class Resp(object):
            def __init__(self, code):
                self.status_code = code

        for only_emby, want in ((True, 'http://old:8096/emby'), (False, 'http://new:8096')):
            asked = []

            def fake(url, **kwargs):
                asked.append(url)
                kwargs['hooks']['response'](Resp((200, 404)[only_emby and '/emby/' not in url]))
            sickgear.helpers.get_url = fake
            EmbyNotifier.route_prefix = {}
            try:
                host = want.split('/')[2]
                self.assertEqual(want, EmbyNotifier.base_url(host))
                self.assertEqual(want, EmbyNotifier.base_url(host))  # found once, then kept
            finally:
                sickgear.helpers.get_url = org
            self.assertEqual((1, 2)[only_emby], len(asked))

    def test_notify_on_a_server_with_no_notifications(self):
        # Jellyfin 10.9 and later answer 404 to a notification, the test then checks the api key with System/Info
        import sickgear
        org = sickgear.helpers.get_url
        asked = []

        class Resp(object):
            def __init__(self, code):
                self.status_code, self.ok = code, 200 == code

        def fake(url, **kwargs):
            asked.append(url.rsplit(':8096', 1)[1])
            code = (200, 404)['Notifications' in url]
            kwargs['hooks']['response'](Resp(code))
            return 200 == code and {'Version': '12.4.0'} or None
        sickgear.helpers.get_url = fake
        EmbyNotifier.route_prefix = {'host1:8096': ''}
        try:
            client = EmbyNotifier()
            client._testing = True
            self.assertEqual('Success, all hosts tested', client._notify('t', 'b', 'host1:8096', 'key1'))
        finally:
            sickgear.helpers.get_url = org
        self.assertEqual(['/Notifications/Admin', '/System/Info'], asked)


if '__main__' == __name__:
    unittest.main()
