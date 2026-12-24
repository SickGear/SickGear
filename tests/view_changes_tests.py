import shutil
import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from types import SimpleNamespace
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sickgear
from sickgear import webserve

DEV = '\ufeff### 3.39.x (2026-xx-xx xx:xx:00 UTC)\n\n* Fix dev change\n\n\n' \
      '### 3.38.5 (2026-12-21 01:45:00 UTC)\n\n* Fix old\n'
MAIN = '\ufeff### 3.38.6 (2026-xx-xx xx:xx:00 UTC)\n\n* Fix hotfix change\n'


class ViewChangesTests(unittest.TestCase):
    """ the Changes page opens on the tab of the branch, main or dev, that the install is made from """

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp_dir)

    def view(self, installed, branch=None, fetched=None):
        with open(join(self.tmp_dir, 'CHANGES.md'), 'w', encoding='utf-8') as fh:
            fh.write(installed)
        page = SimpleNamespace(respond=lambda: None)
        with mock.patch.object(sickgear, 'PROG_DIR', self.tmp_dir), \
                mock.patch.object(webserve, 'PageTemplate', return_value=page), \
                mock.patch.object(webserve.helpers, 'get_url', return_value=fetched) as get_url:
            webserve.Home.view_changes(mock.Mock(), **({'branch': branch} if branch else {}))
        return page, [cur_call[0][0] for cur_call in get_url.call_args_list]

    def test_dev_install_shows_its_own_file(self):
        page, urls = self.view(DEV)
        self.assertEqual(('dev', 'dev', []), (page.installed, page.branch, urls))
        self.assertEqual([
            {'type': 'rel', 'ver': '3.39.x', 'date': 'in development'}, {'type': 'Fix', 'text': 'dev change'},
            {'type': 'rel', 'ver': '3.38.5', 'date': '2026-12-21 01:45:00 UTC'}, {'type': 'Fix', 'text': 'old'},
        ], page.changelist)

    def test_main_install_opens_main(self):
        # a hotfix not yet released has a number too
        page, urls = self.view(MAIN, fetched='# 65\n### 3.38.5 (2026-12-21 01:45:00 UTC)\n* Fix old\n')
        self.assertEqual(('main', 'main'), (page.installed, page.branch))
        self.assertIn('/wiki/', urls[0])
        self.assertEqual('3.38.5', page.changelist[0]['ver'])

    def test_main_install_fetches_dev(self):
        page, urls = self.view(MAIN, branch='dev', fetched=DEV)
        self.assertEqual(('main', 'dev'), (page.installed, page.branch))
        self.assertTrue(urls[0].endswith('/SickGear/SickGear/dev/CHANGES.md'))
        # the byte order mark of the file does not hide its first heading
        self.assertEqual('3.39.x', page.changelist[0]['ver'])

    def test_unknown_branch_or_no_answer(self):
        page, _ = self.view(DEV, branch='../x')
        self.assertEqual('dev', page.branch)
        page, _ = self.view(DEV, branch='main')
        self.assertEqual('main', page.branch)
        self.assertEqual('Nothing to display at this time', page.changelist[0]['date'])


if '__main__' == __name__:
    suite = unittest.TestLoader().loadTestsFromTestCase(ViewChangesTests)
    unittest.TextTestRunner(verbosity=2).run(suite)
