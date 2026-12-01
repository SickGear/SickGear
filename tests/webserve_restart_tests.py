import os
import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sickgear
from sickgear import webserve
from sickgear.webserve import get_class_methods, Home, RouteHandler


class RestartModeTests(unittest.TestCase):

    def test_same_port_and_scheme(self):
        self.assertEqual('overlay', Home.restart_mode('8081', 8081, False, False))

    def test_port_change_pending(self):
        self.assertEqual('page', Home.restart_mode('8081', 8082, False, False))

    def test_https_change_pending(self):
        self.assertEqual('page', Home.restart_mode('8081', 8081, False, True))
        self.assertEqual('page', Home.restart_mode('8081', 8081, True, False))

    def test_unknown_listen_port(self):
        # a browser that came through a proxy or docker keeps its own address, as the restart page does
        self.assertEqual('overlay', Home.restart_mode('', 8082, False, True))

    def test_gui_stamp_follows_the_newest_file(self):
        # a page that stays through a restart loads again when a file of the pages changed
        with tempfile.TemporaryDirectory() as prog_dir, \
                mock.patch.object(sickgear, 'PROG_DIR', prog_dir), \
                mock.patch.object(sickgear, 'GUI_NAME', 'slick'), \
                mock.patch.object(webserve, '_gui_stamp', ''):
            js = join(prog_dir, 'gui', 'slick', 'js')
            os.makedirs(js)
            open(join(js, 'a.js'), 'w').close()
            os.utime(join(js, 'a.js'), ns=(10 ** 18, 10 ** 18))
            before = webserve.gui_stamp()
            os.utime(join(js, 'a.js'), ns=(2 * 10 ** 18, 2 * 10 ** 18))
            # read once a run, a change on disk shows at the next start
            self.assertEqual(before, webserve.gui_stamp())
            webserve._gui_stamp = ''
            self.assertNotEqual(before, webserve.gui_stamp())

    def test_helpers_are_not_routes(self):
        # a route to the overlay restart would restart with no check of the pid
        routes = get_class_methods(Home, RouteHandler)
        self.assertIn('restart', routes)
        self.assertNotIn('restart_overlay', routes)
        self.assertNotIn('restart_mode', routes)
        self.assertNotIn('page_before', routes)


class PageBeforeTests(unittest.TestCase):

    @staticmethod
    def _page_before(referer, host='127.0.0.1:7081', web_root=''):
        handler = mock.Mock()
        handler.request.host = host
        handler.request.headers = {'Referer': referer} if None is not referer else {}
        with mock.patch.object(sickgear, 'WEB_ROOT', web_root):
            return Home.page_before(handler, '/home/')

    def test_back_to_the_page(self):
        # an action of the menu goes back to the page it was used on, with its query
        self.assertEqual('/history/', self._page_before('http://127.0.0.1:7081/history/'))
        self.assertEqual('/home/view-show?tvid_prodid=1:423901',
                         self._page_before('http://127.0.0.1:7081/home/view-show?tvid_prodid=1:423901'))
        self.assertEqual('/sg/history/', self._page_before('http://127.0.0.1:7081/sg/history/', web_root='/sg'))

    def test_home_when_not_this_sickgear(self):
        # no referer, another site, or a page outside the web root goes home, never elsewhere
        self.assertEqual('/home/', self._page_before(None))
        self.assertEqual('/home/', self._page_before('http://example.com/history/'))
        self.assertEqual('/home/', self._page_before('http://127.0.0.1:7081/other/', web_root='/sg'))


if '__main__' == __name__:
    unittest.main()
