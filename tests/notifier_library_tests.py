import threading
import types
import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear

import sickgear
from sickgear import notifiers
from sickgear.notifiers import emby, kodi, ntfy, plex, synoindex


def show(tvid_prodid, name, location):
    return types.SimpleNamespace(tvid_prodid=tvid_prodid, name=name, unique_name=name, _location=location)


def episode(show_obj):
    return types.SimpleNamespace(show_obj=show_obj)


class LibraryUpdateTest(unittest.TestCase):
    """Emby, Kodi and Plex are told once for a show at a flush, synoindex at once for each file"""

    def setUp(self):
        sickgear.QUEUE_UPDATE_LIBRARY = {}
        self.emby = mock.MagicMock(spec=emby.EmbyNotifier)
        self.kodi = mock.MagicMock(spec=kodi.KodiNotifier)
        self.plex = mock.MagicMock(spec=plex.PLEXNotifier)
        self.syno = mock.MagicMock(spec=synoindex.SynoIndexNotifier)
        self.enabled = [self.emby, self.kodi, self.plex, self.syno]
        patcher = mock.patch.object(notifiers.NotifierFactory, 'get_enabled', side_effect=lambda *a: self.enabled)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_one_call_a_show(self):
        a = show('1:1', 'Fortitude', '/v/tv/Fortitude')
        for _ in range(20):
            notifiers.notify_update_library(episode(a))
        self.emby.update_library.assert_not_called()
        self.assertEqual(20, self.syno.update_library.call_count)
        notifiers.notify_update_library(None, flush_q=True)
        self.assertEqual(1, self.emby.update_library.call_count)
        self.assertEqual(1, self.kodi.update_library.call_count)
        self.assertEqual(1, self.plex.update_library.call_count)
        self.assertEqual(20, self.syno.update_library.call_count)
        self.assertEqual({}, sickgear.QUEUE_UPDATE_LIBRARY)

    def test_plex_once_a_parent_folder(self):
        for cur_n, cur_loc in ((1, '/v/tv/A'), (2, '/v/tv/B'), (3, '/w/tv/C')):
            notifiers.notify_update_library(episode(show('1:%s' % cur_n, 'S%s' % cur_n, cur_loc)))
        notifiers.notify_update_library(None, flush_q=True)
        self.assertEqual(2, self.plex.update_library.call_count)
        self.assertEqual(3, self.emby.update_library.call_count)

    def test_empty_flush_calls_nothing(self):
        notifiers.notify_update_library(None, flush_q=True)
        for cur_n in self.enabled:
            cur_n.update_library.assert_not_called()

    def test_error_does_not_stop_others(self):
        self.emby.update_library.side_effect = ValueError('down')
        notifiers.notify_update_library(episode(show('1:1', 'The Office (US)', '/v/tv/The Office (US)')))
        notifiers.notify_update_library(episode(show('1:2', '*batteries [x', '/v/tv/*batteries')))
        notifiers.notify_update_library(None, flush_q=True)
        self.assertEqual(2, self.emby.update_library.call_count)
        self.assertEqual(2, self.kodi.update_library.call_count)
        self.assertEqual({}, sickgear.QUEUE_UPDATE_LIBRARY)

    def test_threads(self):
        self.enabled = [self.emby]
        sent = set()
        self.emby.update_library.side_effect = lambda show_obj=None, **kw: sent.add(show_obj.tvid_prodid)
        shows = [show('1:%s' % n, 'S%s' % n, '/v/tv/S%s' % n) for n in range(200)]

        def add(part):
            for cur_s in part:
                notifiers.notify_update_library(episode(cur_s))

        workers = [threading.Thread(target=add, args=(shows[n::4],)) for n in range(4)]
        for cur_w in workers:
            cur_w.start()
        while any(cur_w.is_alive() for cur_w in workers):
            notifiers.notify_update_library(None, flush_q=True)
        notifiers.notify_update_library(None, flush_q=True)
        self.assertEqual({cur_s.tvid_prodid for cur_s in shows}, sent)
        self.assertEqual({}, sickgear.QUEUE_UPDATE_LIBRARY)


class EmbyHostsTest(unittest.TestCase):
    """each Emby host gets the call of its own version, a show with no folder goes by its TVDB id"""

    def run_update(self, hosts, location='V:/tv/A'):
        n = emby.EmbyNotifier()

        def request(*args, **kwargs):
            n.response = dict(status_code=200, ok=True)

        with mock.patch.object(n, '_check_config', return_value=(hosts, ['k'] * len(hosts), '')), \
                mock.patch.object(n, 'is_min_server_version', side_effect=lambda v, h, k: 'new' == h), \
                mock.patch.object(n, '_request', side_effect=request) as req:
            n.update_library(show_obj=types.SimpleNamespace(ids={1: {'id': 5}}, _location=location, unique_name='A'))
        return [(c.args[0], c.kwargs) for c in req.call_args_list]

    def test_new_then_old_host(self):
        calls = self.run_update(['new', 'old'])
        self.assertEqual('Library/Media/Updated', calls[0][0])
        self.assertEqual('Library/Series/Updated', calls[1][0])
        self.assertEqual({'post_json': {'TvdbId': '5'}}, calls[1][1])

    def test_no_folder_goes_by_id(self):
        calls = self.run_update(['new'], location='')
        self.assertEqual([('Library/Series/Updated', {'post_json': {'TvdbId': '5'}})], calls)


class NtfyTest(unittest.TestCase):
    """ntfy publishes JSON to the server root with the topic in the body"""

    def test_split_topic_url(self):
        for cur_url, cur_expect in (('https://ntfy.lan/sickgear', ('https://ntfy.lan', 'sickgear')),
                                    (' https://ntfy.lan:8080/sub/sg/ ', ('https://ntfy.lan:8080/sub', 'sg')),
                                    ('https://ntfy.lan', ('', 'ntfy.lan')),
                                    ('sickgear', ('', 'sickgear')),
                                    ('', ('', ''))):
            self.assertEqual(cur_expect, ntfy.NtfyNotifier.split_topic_url(cur_url), cur_url)

    @staticmethod
    def run_test_notify(reply, **kwargs):
        with mock.patch.object(sickgear.helpers, 'get_url', return_value=reply) as get_url:
            result = ntfy.NtfyNotifier().test_notify(**kwargs)
        return result, get_url

    def test_send(self):
        result, get_url = self.run_test_notify({'id': 'x1'}, topic_url='https://ntfy.lan/sg', access_token='tk_a')
        self.assertEqual('Success, notification sent.', result)
        kw = get_url.call_args.kwargs
        self.assertEqual('https://ntfy.lan/', kw['url'])
        self.assertEqual({'Authorization': 'Bearer tk_a'}, kw['headers'])
        self.assertEqual('sg', kw['post_json']['topic'])
        # the test title already names SickGear
        self.assertEqual('SickGear notification test', kw['post_json']['title'])

    def test_snatch_title_names_sickgear(self):
        with mock.patch.object(sickgear.helpers, 'get_url', return_value={'id': 'x1'}) as get_url:
            n = ntfy.NtfyNotifier()
            n._testing = True  # use the given topic URL, not the saved setting
            n._notify('Started download', 'Show - S01E01', topic_url='https://ntfy.lan/sg')
        self.assertEqual('SickGear: Started download', get_url.call_args.kwargs['post_json']['title'])

    def test_no_token_no_auth_header(self):
        _, get_url = self.run_test_notify({'id': 'x1'}, topic_url='https://ntfy.lan/sg')
        self.assertIsNone(get_url.call_args.kwargs['headers'])

    def test_send_image(self):
        result, get_url = self.run_test_notify(
            {'id': 'x1'}, topic_url='https://ntfy.lan/sg', access_token='tk_a', send_image=True)
        self.assertEqual('Success, notification sent.', result)
        kw = get_url.call_args.kwargs
        self.assertEqual(('https://ntfy.lan/sg', 'put'), (kw['url'], kw['use_method']))
        self.assertEqual('SickGear notification test', kw['params']['title'])
        self.assertTrue(kw['data'].startswith(b'\xff\xd8'))  # the default banner jpeg
        self.assertNotIn('post_json', kw)

    def test_failures(self):
        result, get_url = self.run_test_notify(None, topic_url='https://ntfy.lan')
        get_url.assert_not_called()
        self.assertIn('topic URL', result)
        result, _ = self.run_test_notify(None, topic_url='https://ntfy.lan/sg')
        self.assertIn('can reach the ntfy server', result)
        # a bad token fails both the image upload and the text fallback
        result, get_url = self.run_test_notify(None, topic_url='https://ntfy.lan/sg', send_image=True)
        self.assertEqual(2, get_url.call_count)
        self.assertIn('can reach the ntfy server', result)

    def test_image_refused_sends_text(self):
        with mock.patch.object(sickgear.helpers, 'get_url', side_effect=[None, {'id': 'x1'}]) as get_url:
            result = ntfy.NtfyNotifier().test_notify(topic_url='https://ntfy.lan/sg', send_image=True)
        self.assertEqual('Success, notification sent without image, the server does not allow attachments.', result)
        self.assertEqual('put', get_url.call_args_list[0].kwargs['use_method'])
        self.assertIn('post_json', get_url.call_args_list[1].kwargs)


if '__main__' == __name__:
    unittest.main()
