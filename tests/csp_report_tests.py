import datetime
import json
import types
import unittest

import test_lib as test  # must be before import sickgear

from sickgear import webserve


class CspReportTest(unittest.TestCase):
    """ each place a report-only policy would stop is logged once, on one line with each field cut; a body that is not
    a report, too big, or not of a report type is dropped, with no error """

    def setUp(self):
        cls = webserve.CspReportHandler
        self.org = cls.seen, cls.seen_day, webserve.logger.debug
        cls.seen, cls.seen_day = set(), datetime.date.today()
        self.logged = []
        webserve.logger.debug = lambda msg, *a, **k: self.logged.append(msg)

    def tearDown(self):
        cls = webserve.CspReportHandler
        cls.seen, cls.seen_day, webserve.logger.debug = self.org

    @staticmethod
    def post(body, content_type='application/csp-report'):
        handler = webserve.CspReportHandler.__new__(webserve.CspReportHandler)
        handler.request = types.SimpleNamespace(body=body, headers={'Content-Type': content_type})
        handler.status = None
        handler.set_status = lambda code: setattr(handler, 'status', code)
        webserve.CspReportHandler.post.__wrapped__(handler)
        return handler.status

    @staticmethod
    def report(line=12, page='/home/view-show?tvid_prodid=1:2', **fields):
        data = {'document-uri': 'http://127.0.0.1:8081%s' % page, 'effective-directive': 'script-src-elem',
                'blocked-uri': 'inline', 'source-file': 'http://127.0.0.1:8081/home/view-show', 'line-number': line,
                'script-sample': 'var  a =\n 1;'}
        data.update(fields)
        return json.dumps({'csp-report': data}).encode()

    def test_logged_once(self):
        self.assertEqual(204, self.post(self.report()))
        self.assertEqual(204, self.post(self.report(page='/home/view-show?tvid_prodid=1:3')))  # the same place
        self.assertEqual(1, len(self.logged))
        self.assertIn('script-src-elem inline on /home/view-show, at /home/view-show:12 [var a = 1;]', self.logged[0])
        self.post(self.report(line=13))
        self.assertEqual(2, len(self.logged))

    def test_dropped(self):
        for cur_body, cur_type in ((b'not json', None), (b'x' * 20000, None), (json.dumps(['a']).encode(), None),
                                   (json.dumps({'csp-report': 'x'}).encode(), None),
                                   (self.report(**{'document-uri': 'http://['}), None),
                                   (self.report(), 'application/x-www-form-urlencoded'), (self.report(), 'text/plain')):
            self.assertEqual(204, self.post(cur_body, *([cur_type] if cur_type else [])), cur_body[:40])
        self.assertEqual([], self.logged)

    def test_one_line_cut(self):
        self.post(self.report(**{'effective-directive': 'script-src\nForged line',
                                 'source-file': 'http://h/' + 'a' * 500}))
        self.assertEqual(1, len(self.logged))
        self.assertNotIn('\n', self.logged[0])
        self.assertIn('script-src Forged line', self.logged[0])
        self.assertLess(len(self.logged[0]), 400)

    def test_cleared_each_day(self):
        cls = webserve.CspReportHandler
        cls.seen = set(('x%s' % n, '', '', '', 0) for n in range(cls.max_seen))
        self.post(self.report())
        self.assertEqual([], self.logged)  # full today
        cls.seen_day = datetime.date.today() - datetime.timedelta(days=1)
        self.post(self.report())
        self.assertEqual(1, len(self.logged))


class CspPolicyTest(unittest.TestCase):
    """ the policy of the pages, scripts from SickGear only, and another address only where a page asks one """

    def test_policy(self):
        policy = webserve.csp_policy()
        for cur_part in ("default-src 'self'", "script-src 'self' 'report-sample'", "object-src 'none'",
                         "connect-src 'self';", 'report-uri '):
            self.assertIn(cur_part, policy)
        self.assertNotIn("'unsafe-eval'", policy)
        self.assertIn("connect-src 'self' https://host:8082;", webserve.csp_policy('https://host:8082'))


class IsAliveTest(unittest.TestCase):
    """ the pages ask is-alive as plain json, a callback still gets jsonp """

    def ask(self, **args):
        import sickgear
        handler = webserve.IsAliveHandler.__new__(webserve.IsAliveHandler)
        handler.request = types.SimpleNamespace(arguments=dict((k, [v.encode()]) for k, v in args.items()))
        handler.headers, handler.out = {}, []
        handler.set_header = lambda k, v: handler.headers.__setitem__(k, v)
        handler.write = lambda text: handler.out.append(text)
        org = sickgear.started
        sickgear.started = True
        try:
            webserve.IsAliveHandler.get.__wrapped__(handler)
        finally:
            sickgear.started = org
        return handler.headers.get('Content-Type'), ''.join(handler.out)

    def test_json_and_jsonp(self):
        import sickgear
        kind, text = self.ask()
        self.assertEqual('application/json', kind)
        self.assertEqual(str(sickgear.PID), json.loads(text)['msg'])
        kind, text = self.ask(callback='cb1', _='1')
        self.assertEqual('text/javascript', kind)
        self.assertTrue(text.startswith('cb1({') and text.endswith(');'))


if '__main__' == __name__:
    print('==================')
    print('STARTING - CSP REPORT TESTS')
    print('==================')
    unittest.main()
