import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

from sickgear import piper


class PipUpdateTests(unittest.TestCase):

    def _update(self, env_version):
        todo = {'lxml': {'info': {'version': '6.2.0', 'latest_version': '6.2.1', 'latest_filetype': 'sdist'},
                         'require_spec': 'lxml >= 4.9.2\n'}}
        loading_msg = mock.Mock()
        with tempfile.TemporaryDirectory() as data_dir, \
                mock.patch.object(piper, 'is_pip_ok', return_value=True), \
                mock.patch.object(piper, 'run_pip', return_value=(
                    'Requirement already satisfied: lxml>=4.9.2 in site-packages (6.2.0)', None, 0)), \
                mock.patch.object(piper, 'check_pip_installed', return_value=([('lxml', env_version)], [])):
            result = piper.pip_update(loading_msg, todo, data_dir)
        return result, loading_msg.set_msg_progress.call_args_list[-1][0][1]

    def test_pip_kept_old_version(self):
        self.assertEqual((False, 'Kept version: 6.2.0'), self._update('6.2.0'))

    def test_pip_installed_new_version(self):
        self.assertEqual((True, 'Installed version: 6.2.1'), self._update('6.2.1'))


class PipEnvTests(unittest.TestCase):

    def test_requirement_files_parse(self):
        # each line of requirements.txt and recommended.txt keeps its line end, packaging must still read it
        import sickgear
        from sickgear import logger
        with tempfile.TemporaryDirectory() as data_dir, \
                mock.patch.object(sickgear, 'PROG_DIR', abspath(join(dirname(__file__), '..')), create=True), \
                mock.patch.object(sickgear, 'DATA_DIR', data_dir, create=True), \
                mock.patch.object(piper, 'is_pip_ok', return_value=True), \
                mock.patch.object(logger, 'error') as log_error:
            names = [cur_name for cur_name, _ in piper._check_pip_env()[2]]
        self.assertEqual([], log_error.call_args_list)
        self.assertIn('CT3', names)
        self.assertIn('lxml', names)


if '__main__' == __name__:
    unittest.main()
