# coding=UTF-8
#
# This file is part of SickGear.
#
# SickGear is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# SickGear is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with SickGear.  If not, see <http://www.gnu.org/licenses/>.
import threading
import unittest
from unittest import mock

# noinspection PyUnusedImports
import test_lib as test  # sets the paths to sickgear and lib, used by the imports below

from tornado import gen
from tornado.httpclient import HTTPClientError
from tornado.testing import AsyncHTTPTestCase, gen_test
from tornado.web import Application

from sickgear import ui
from sickgear.webserve import NotifyStreamHandler, UI


class NotificationsWakeTests(unittest.TestCase):

    def test_message_and_error_wake_waiters(self):
        notifications = ui.Notifications()
        woken = []
        notifications.waiters.add(lambda: woken.append(1))
        notifications.message('title')
        notifications.error('title')
        self.assertEqual(2, len(woken))

    def test_discarded_waiter_is_not_woken(self):
        notifications = ui.Notifications()
        woken = []
        waiter = lambda: woken.append(1)  # noqa: E731
        notifications.waiters.add(waiter)
        notifications.waiters.discard(waiter)
        notifications.message('title')
        self.assertEqual([], woken)


class TabTests(unittest.TestCase):

    def test_each_tab_gets_a_message_once(self):
        # two tabs of one browser ask from the same address, each with its own key
        notifications = ui.Notifications()
        notifications.message('the title')
        tab = lambda key: mock.Mock(request=mock.Mock(remote_ip='127.0.0.1'), get_argument=lambda *_: key)  # noqa: E731
        with mock.patch.object(ui, 'notifications', notifications):
            first, second, again = UI.get_messages(tab('a')), UI.get_messages(tab('b')), UI.get_messages(tab('a'))
        self.assertIn('the title', first)
        self.assertIn('the title', second)
        self.assertEqual('{}', again)


class NotifyStreamTests(AsyncHTTPTestCase):

    def setUp(self):
        self.notifications = ui.Notifications()
        patch = mock.patch.object(ui, 'notifications', self.notifications)
        patch.start()
        self.addCleanup(patch.stop)
        super().setUp()

    def get_app(self):
        return Application([('/ui/notify-stream', NotifyStreamHandler)])

    @gen.coroutine
    def read_stream(self, keep_alive):
        chunks = []
        # added from a worker thread while the stream waits
        threading.Timer(0.3, self.notifications.message, ('the title', 'the text')).start()
        with mock.patch.object(NotifyStreamHandler, 'keep_alive', keep_alive):
            try:
                yield self.http_client.fetch(self.get_url('/ui/notify-stream'), streaming_callback=chunks.append,
                                             request_timeout=1)
            except (HTTPClientError, Exception):
                pass  # the stream does not end, the client timeout closes it
            for _ in range(20):
                if not NotifyStreamHandler.open_streams:
                    break
                yield gen.sleep(0.05)
        self.assertEqual(0, NotifyStreamHandler.open_streams)
        self.assertEqual(set(), self.notifications.waiters)
        stream = b''.join(chunks).decode()
        self.assertTrue(stream.startswith('retry: 1000\nevent: ready\ndata: 1\n\n'))
        self.assertEqual(1, stream.count('the title'))
        return stream

    @gen_test(timeout=5)
    def test_wake_pushes_from_thread(self):
        # the wait is longer than the request, only the wake can bring the notification
        stream = yield self.read_stream(10)
        self.assertNotIn('keep-alive', stream)

    @gen_test(timeout=5)
    def test_keep_alive_on_timeout(self):
        stream = yield self.read_stream(0.2)
        self.assertIn(': keep-alive\n\n', stream)

    @gen_test(timeout=5)
    def test_over_max_streams_refused(self):
        with mock.patch.object(NotifyStreamHandler, 'open_streams', NotifyStreamHandler.max_streams):
            response = yield self.http_client.fetch(self.get_url('/ui/notify-stream'), raise_error=False)
        self.assertEqual(503, response.code)


if '__main__' == __name__:
    unittest.main()
