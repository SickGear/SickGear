import os
import shutil
import tempfile
import types
import unittest

import test_lib as test  # must be before import sg_helpers and sickgear
from sickgear import db
from sickgear.sgdatetime import SGDatetime
from sickgear.show_queue import dir_signature, full_refresh_due, refresh_kind

DAY = 86400


class RefreshKindTests(unittest.TestCase):

    def test_kind(self):
        self.assertEqual('full', refresh_kind(None, None, False, False))  # folder not listed
        self.assertEqual('full', refresh_kind(1, None, False, False))  # new show
        self.assertEqual('full', refresh_kind(1, 2, False, True))  # folder changed
        self.assertEqual('full', refresh_kind(1, 1, True, False))  # episode in play
        self.assertEqual('rotation', refresh_kind(1, 1, False, True))
        self.assertEqual('light', refresh_kind(1, 1, False, False))


class DirSignatureTests(unittest.TestCase):

    def setUp(self):
        self.path = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.path, 'Season 1'))
        self.file = os.path.join(self.path, 'Season 1', 'show.s01e01.mkv')
        self.write(self.file, b'a')

    def tearDown(self):
        shutil.rmtree(self.path, ignore_errors=True)

    @staticmethod
    def write(path, data):
        with open(path, 'wb') as fh:
            fh.write(data)

    def test_signature(self):
        sig = dir_signature(self.path)
        self.assertIsNotNone(sig)
        self.assertEqual(sig, dir_signature(self.path))
        self.write(self.file, b'ab')
        sig_size = dir_signature(self.path)
        self.assertNotEqual(sig, sig_size)
        os.utime(self.file, (1000000, 1000000))
        sig_time = dir_signature(self.path)
        self.assertNotEqual(sig_size, sig_time)
        self.write(os.path.join(self.path, 'Season 1', 'show.s01e02.mkv'), b'a')
        self.assertNotEqual(sig_time, dir_signature(self.path))
        self.assertIsNone(dir_signature(os.path.join(self.path, 'missing')))


class FullRefreshDueTests(test.SickbeardTestDBCase):

    show_obj = types.SimpleNamespace(tvid_prodid='1:123')

    @staticmethod
    def set_time(stamp):
        with db.DBConnection('cache.db') as sg_db:
            sg_db.upsert('lastUpdate', {'time': stamp}, {'provider': 'refresh_full_1:123'})

    def test_due(self):
        # a first check seeds a random age within the period and is not due
        self.assertFalse(full_refresh_due(self.show_obj))
        self.set_time(SGDatetime.timestamp_near() - 8 * DAY)
        self.assertTrue(full_refresh_due(self.show_obj))
        self.set_time(SGDatetime.timestamp_near() - 6 * DAY)
        self.assertFalse(full_refresh_due(self.show_obj))


if '__main__' == __name__:
    unittest.main()
