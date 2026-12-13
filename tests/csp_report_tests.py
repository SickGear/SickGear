import json
import types
import unittest

import test_lib as test  # must be before import sickgear

from sickgear import webserve


class CspReportTest(unittest.TestCase):
    """ each place a report-only policy would stop is logged once, a body that is too big or not json is dropped """

    def setUp(self):
        self.org = webserve.CspReportHandler.seen, webserve.logger.debug
        webserve.CspReportHandler.seen = set()
        self.logged = []
        webserve.logger.debug = lambda msg, *a, **k: self.logged.append(msg)

    def tearDown(self):
        webserve.CspReportHandler.seen, webserve.logger.debug = self.org

    def post(self, body):
        handler = types.SimpleNamespace(request=types.SimpleNamespace(body=body), status=None)
        handler.set_status = lambda code: setattr(handler, 'status', code)
        handler.seen, handler.max_seen = webserve.CspReportHandler.seen, webserve.CspReportHandler.max_seen
        webserve.CspReportHandler.post.__wrapped__(handler)
        return handler.status

    @staticmethod
    def report(line=12, page='/home/view-show?tvid_prodid=1:2'):
        return json.dumps({'csp-report': {
            'document-uri': 'http://127.0.0.1:8081%s' % page, 'effective-directive': 'script-src-elem',
            'blocked-uri': 'inline', 'source-file': 'http://127.0.0.1:8081/home/view-show', 'line-number': line,
            'script-sample': 'var  a =\n 1;'}}).encode()

    def test_logged_once(self):
        self.assertEqual(204, self.post(self.report()))
        self.assertEqual(204, self.post(self.report(page='/home/view-show?tvid_prodid=1:3')))  # the same place
        self.assertEqual(1, len(self.logged))
        self.assertIn('script-src-elem inline on /home/view-show, at /home/view-show:12 [var a = 1;]', self.logged[0])
        self.post(self.report(line=13))
        self.assertEqual(2, len(self.logged))

    def test_dropped(self):
        self.assertEqual(204, self.post(b'not json'))
        self.assertEqual(204, self.post(b'x' * 20000))
        self.assertEqual(204, self.post(json.dumps(['not', 'a', 'report']).encode()))
        self.assertEqual([], self.logged)


if '__main__' == __name__:
    print('==================')
    print('STARTING - CSP REPORT TESTS')
    print('==================')
    unittest.main()
