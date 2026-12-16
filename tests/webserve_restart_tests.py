import json
import os
import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sickgear
from sickgear import webserve, webserveInit
from sickgear.webserve import get_class_methods, Home, RouteHandler
from tornado.testing import AsyncHTTPTestCase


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
        self.assertNotIn('next_web_port', routes)


class RestartOverlayCheckTests(unittest.TestCase):

    @staticmethod
    def _check(blocking='', web_port=8081, enable_https=False, host='127.0.0.1:8081', protocol='http', listen=8081,
               args=None):
        handler = mock.Mock()
        handler.request.host = host
        handler.request.protocol = protocol
        handler.request.connection.stream.socket.getsockname.return_value = ('0.0.0.0', listen)
        handler.restart_mode = Home.restart_mode
        handler.next_web_port = Home.next_web_port
        with mock.patch.object(sickgear, 'WEB_PORT', web_port), \
                mock.patch.object(sickgear, 'ENABLE_HTTPS', enable_https), \
                mock.patch.object(sickgear, 'MY_ARGS', args or []), \
                mock.patch.object(webserve.Scheduler, 'blocking_jobs', return_value=blocking):
            return Home.restart_overlay_check(handler)

    def test_port_given_at_the_command_line(self):
        # a restart starts with the same arguments, the port of the config does not move SickGear, the overlay stays
        self.assertEqual('', self._check(web_port=7098, listen=8081, args=['--port', '8081']))

    def test_next_web_port(self):
        for args, port in ((['--nolaunch'], 7098), (['--port', '7099'], 7099), (['--port=7099'], 7099),
                           (['-p', '7099', '--nolaunch'], 7099), (['-p7099'], 7099), (['--pidfile', 'x'], 7098)):
            with mock.patch.object(sickgear, 'WEB_PORT', 7098), mock.patch.object(sickgear, 'MY_ARGS', args):
                self.assertEqual(port, Home.next_web_port(), args)

    def test_goes_ahead(self):
        self.assertEqual('', self._check())

    def test_refused_by_a_job(self):
        # a job that blocks a restart refuses it, with the job named, and the page says so in the overlay
        self.assertEqual({'restart': 'refused', 'reason': 'Media processing'},
                         json.loads(self._check(blocking='Media processing')))

    def test_restart_page_for_a_new_address(self):
        # a saved change of port or https moves SickGear, the restart page follows it to the new address
        self.assertEqual({'restart': 'page'}, json.loads(self._check(web_port=8082)))
        self.assertEqual({'restart': 'page'}, json.loads(self._check(enable_https=True)))

    def test_overlay_through_a_proxy(self):
        # a browser that came in at another port keeps its address, a change of the port does not move it
        self.assertEqual('', self._check(web_port=8082, host='sg.example.com'))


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


class LoadingRoutesTests(AsyncHTTPTestCase):

    def get_app(self):
        # only the routes of the loading page, without the config checks of a real start
        server = webserveInit.WebServer.__new__(webserveInit.WebServer)
        server.options = {'web_root': '', 'data_root': join(dirname(__file__), '..', 'gui', 'slick')}
        server.app = webserveInit.MyApplication([], cookie_secret='test', xsrf_cookies=True,
                                                default_handler_class=webserve.WrongHostWebHandler)
        server.re_host_pattern = webserveInit.re_valid_hostname()
        server._add_loading_rules()
        return server.app

    def test_csp_report_while_loading(self):
        # a report the browser sends from the loading page has no form token, so the loading route would refuse it
        with mock.patch.object(sickgear, 'WEB_ROOT', ''):
            response = self.fetch('/csp-report', method='POST', body='{"csp-report": {}}',
                                  headers={'Content-Type': 'application/csp-report'})
        self.assertEqual(204, response.code)


if '__main__' == __name__:
    unittest.main()
