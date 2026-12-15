import sys
import tempfile
import unittest
from os.path import abspath, dirname, join
from unittest import mock

sys.path.insert(1, abspath(join(dirname(__file__), '..')))
sys.path.insert(1, abspath(join(dirname(__file__), '..', 'lib')))

import sickgear
from sickgear import auto_media_process, logger, processTV, scheduler


class JobLogTests(unittest.TestCase):

    def test_job_completed_logs_debug(self):
        # each job logs its own result, its completion is at debug whatever it returns
        for result in (False, None, True):
            with mock.patch.object(scheduler.logger, 'log') as log, \
                    mock.patch.object(scheduler.logger, 'debug') as debug:
                scheduler.Job(lambda: result).run()
            self.assertFalse(log.called)
            self.assertIn('completed', debug.call_args[0][0])

    def test_media_process_did_work(self):
        job = auto_media_process.MediaProcess()
        with tempfile.TemporaryDirectory() as tv_dir, \
                mock.patch.object(sickgear, 'PROCESS_AUTOMATICALLY', True), \
                mock.patch.object(sickgear, 'TV_DOWNLOAD_DIR', tv_dir), \
                mock.patch.object(auto_media_process.processTV, 'ProcessTVShow') as processor:
            for passed, failed, expect in ((0, 0, False), (1, 0, True), (0, 1, True)):
                processor.return_value.files_passed, processor.return_value.files_failed = passed, failed
                self.assertIs(expect, job.job_run())

    def _bottom_line(self, scheduled, positive):
        # the last line of a run on an empty folder, its text and log level
        pt = processTV.ProcessTVShow(None, is_basedir=True, scheduled=scheduled)
        with tempfile.TemporaryDirectory() as tv_dir, \
                mock.patch.object(sickgear, 'PROCESS_POSITIVE_LOG', positive), \
                mock.patch.object(sickgear, 'TV_DOWNLOAD_DIR', tv_dir), \
                mock.patch.object(pt, 'find_parent', return_value=None), \
                mock.patch.object(pt, 'check_name', return_value=None), \
                mock.patch.object(pt, '_validate_dir', return_value=False), \
                mock.patch.object(processTV.history, 'find_show_by_client_uid', return_value=None), \
                mock.patch.object(processTV.notifiers, 'notify_update_library'), \
                mock.patch.object(pt, 'update_history_tab'), \
                mock.patch.object(processTV.logger, 'log') as log:
            result = pt.process_dir(tv_dir)
        return result.splitlines()[-1], log.call_args[0][1]

    def test_scheduled_run_with_no_file_logs_debug(self):
        self.assertEqual(('Success, no media to process.', logger.DEBUG), self._bottom_line(True, True))
        self.assertEqual(('Failed! Did not process any files.', logger.DEBUG), self._bottom_line(True, False))

    def test_other_run_with_no_file_logs_as_before(self):
        self.assertEqual(('Success, no media to process.', logger.MESSAGE), self._bottom_line(False, True))
        self.assertEqual(('Failed! Did not process any files.', logger.WARNING), self._bottom_line(False, False))


if '__main__' == __name__:
    unittest.main()
