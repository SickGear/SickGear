import os
import shutil
import unittest
from types import SimpleNamespace
from unittest import mock

import test_lib as test

import sickgear
from sickgear.tv import TVShow


class ShowFolderRenameTests(test.SickbeardTestDBCase):
    """ a show renamed at its tv info source while its folder has the old name, the folder renamed to the new name """

    def setUp(self):
        super(ShowFolderRenameTests, self).setUp()
        sickgear.showList = []
        sickgear.showDict = {}
        self.auto = sickgear.SHOW_FOLDER_RENAME_AUTO
        self.root = os.path.join(test.TESTDIR, 'rename root')
        shutil.rmtree(self.root, ignore_errors=True)
        self.old_dir = os.path.join(self.root, 'Y Marshals')
        os.makedirs(self.old_dir)
        self.ep_file = os.path.join(self.old_dir, 'Y Marshals - S01E01.mkv')
        with open(self.ep_file, 'wb') as fh:
            fh.write(b'12345')
        self.show_obj = TVShow(1, 77, 'en')
        self.show_obj.name = 'Y Marshals'
        self.show_obj.location = self.old_dir
        sickgear.showList.append(self.show_obj)
        self.queue = mock.patch.object(sickgear, 'show_queue_scheduler',
                                       SimpleNamespace(action=SimpleNamespace(is_show_queued=lambda _s: False)))
        self.queue.start()

    def tearDown(self):
        self.queue.stop()
        sickgear.SHOW_FOLDER_RENAME_AUTO = self.auto
        shutil.rmtree(self.root, ignore_errors=True)
        super(ShowFolderRenameTests, self).tearDown()

    def add_episode(self, airdate, location=''):
        with sickgear.db.DBConnection() as my_db:
            my_db.action('INSERT INTO tv_episodes (indexer, showid, indexerid, season, episode, status, airdate,'
                         ' location) VALUES (1, 77, 1001, 1, 1, 5, ?, ?)', [airdate, location])

    def rename(self, new_name):
        old_name = self.show_obj.name
        self.show_obj.name = new_name
        self.show_obj.note_rename(old_name)

    def test_folder_of_old_name_is_noted(self):
        self.rename('Marshals')
        self.assertEqual('Y Marshals', self.show_obj.prev_name)
        self.assertTrue(self.show_obj.folder_has_prev_name())
        self.assertEqual(os.path.join(self.root, 'Marshals'), self.show_obj.folder_after_rename())

    def test_folder_named_otherwise_is_left_alone(self):
        own_dir = os.path.join(self.root, 'my marshals folder')
        os.makedirs(own_dir)
        self.show_obj.location = own_dir
        self.rename('Marshals')
        self.assertEqual('', self.show_obj.prev_name)
        self.assertFalse(self.show_obj.folder_has_prev_name())

    def test_rename_moves_folder_and_episode_paths(self):
        self.add_episode(1, self.ep_file)
        self.rename('Marshals')
        self.assertEqual('', self.show_obj.rename_folder())
        new_dir = os.path.join(self.root, 'Marshals')
        self.assertTrue(os.path.isdir(new_dir))
        self.assertFalse(os.path.exists(self.old_dir))
        self.assertEqual(new_dir, self.show_obj._location)
        self.assertEqual('', self.show_obj.prev_name)
        with sickgear.db.DBConnection() as my_db:
            self.assertEqual(os.path.join(new_dir, 'Y Marshals - S01E01.mkv'), my_db.select(
                'SELECT location FROM tv_episodes WHERE showid = 77')[0]['location'])

    def test_refused(self):
        self.rename('Marshals')
        os.makedirs(os.path.join(self.root, 'Marshals'))
        self.assertIn('exists', self.show_obj.rename_folder())
        shutil.rmtree(os.path.join(self.root, 'Marshals'))
        other = SimpleNamespace(_location=os.path.join(self.root, 'Marshals'))
        sickgear.showList.append(other)
        self.assertIn('another show uses', self.show_obj.rename_folder())
        sickgear.showList.remove(other)
        with mock.patch.object(sickgear.show_queue_scheduler.action, 'is_show_queued', lambda _s: True):
            self.assertIn('queued', self.show_obj.rename_folder())
            # the update of the show itself is the queued task
            with mock.patch('os.rename', side_effect=OSError('stop')):
                self.assertIn('could not be renamed', self.show_obj.rename_folder(updating=True))
        real_stat = os.stat
        # the folder and its parent on two drives; st_mode stays real, isdir reads it on Linux
        with mock.patch('os.stat', lambda _p, *_a, **_k: SimpleNamespace(
                st_dev=(1, 2)[_p == self.root], st_mode=real_stat(_p).st_mode)
                if _p in (self.old_dir, self.root) else real_stat(_p, *_a, **_k)):
            self.assertIn('another drive', self.show_obj.rename_folder())
        self.assertTrue(os.path.isdir(self.old_dir))
        self.assertEqual('Y Marshals', self.show_obj.prev_name)

    def test_auto_rename_only_with_nothing_aired_or_downloaded(self):
        sickgear.SHOW_FOLDER_RENAME_AUTO = True
        self.add_episode(99999999)
        self.rename('Marshals')
        self.assertTrue(os.path.isdir(os.path.join(self.root, 'Marshals')))
        self.assertEqual('', self.show_obj.prev_name)

    def test_auto_rename_not_with_an_aired_episode(self):
        sickgear.SHOW_FOLDER_RENAME_AUTO = True
        self.add_episode(2)
        self.rename('Marshals')
        self.assertTrue(os.path.isdir(self.old_dir))
        self.assertEqual('Y Marshals', self.show_obj.prev_name)

    def test_old_name_becomes_another_name(self):
        from sickgear import scene_exceptions
        self.show_obj.name = 'Marshals'
        self.show_obj.add_old_name('Y Marshals')
        # once only, and not the name itself in another case
        self.show_obj.add_old_name('y marshals')
        self.show_obj.add_old_name('MARSHALS')
        self.assertEqual({-1: ['Y Marshals']},
                         dict(scene_exceptions.ReleaseMap().get_show_exceptions(self.show_obj.tvid_prodid)))
        self.assertIn('Y Marshals', scene_exceptions.ReleaseMap().get_alt_names(1, 77))

    def test_setting_off_never_renames(self):
        sickgear.SHOW_FOLDER_RENAME_AUTO = False
        self.add_episode(99999999)
        self.rename('Marshals')
        self.assertTrue(os.path.isdir(self.old_dir))
        self.assertEqual('Y Marshals', self.show_obj.prev_name)


class ShowPrevNameColumnTests(test.SickbeardTestDBCase):
    """ a db at 20019 from the file size branch, which also took 20019, gets the prev_name column at start """

    @staticmethod
    def make_file_size_db():
        # the test db is at 20019 with prev_name, made into the file size kind: size profiles and no prev_name
        with sickgear.db.DBConnection() as my_db:
            my_db.mass_action([
                ['ALTER TABLE tv_shows DROP COLUMN prev_name'],
                ['ALTER TABLE tv_shows ADD size_profiles TEXT DEFAULT ""'],
                ['CREATE TABLE IF NOT EXISTS profiles_sizes (id INTEGER PRIMARY KEY, name TEXT)'],
                ['CREATE TABLE IF NOT EXISTS size_profile_settings (id INTEGER PRIMARY KEY, setting TEXT)']])
            return my_db.has_column('tv_shows', 'prev_name')

    def test_sanity_check_adds_column_and_show_saves(self):
        from sickgear.databases import mainDB
        self.assertFalse(self.make_file_size_db())
        with sickgear.db.DBConnection() as my_db:
            self.assertEqual(20019, my_db.check_db_version())
            sickgear.db.sanity_check_db(my_db, mainDB.MainSanityCheck)
            self.assertTrue(my_db.has_column('tv_shows', 'prev_name'))
            self.assertTrue(my_db.has_column('tv_shows', 'size_profiles'))
        sickgear.showList = []
        sickgear.showDict = {}
        show_obj = TVShow(1, 78, 'en')
        show_obj.name = 'Marshals'
        show_obj.dirty = True
        show_obj.save_to_db()
        with sickgear.db.DBConnection() as my_db:
            self.assertEqual([('Marshals', '')], [tuple(_r) for _r in my_db.select(
                'SELECT show_name, prev_name FROM tv_shows WHERE indexer_id = 78')])


if '__main__' == __name__:
    unittest.main()
