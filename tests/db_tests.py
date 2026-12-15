# coding=UTF-8
# Author: Dennis Lutter <lad1337@gmail.com>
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

import unittest
from unittest import mock

import test_lib as test
from six import integer_types

from sickgear import cache_db, db, mainDB, failed_db


class DBBasicTests(test.SickbeardTestDBCase):

    def setUp(self):
        super(DBBasicTests, self).setUp()
        self.db = test.db.DBConnection()

    def tearDown(self):
        try:
            self.db.close()
        except (BaseException, Exception):
            pass
        super(DBBasicTests, self).tearDown()

    def is_testdb(self, version):
        if isinstance(version, integer_types):
            return 100000 <= version

    def test_select(self):
        with self.db as sg_db:
            sg_db.select("SELECT * FROM tv_episodes WHERE showid = ? AND location != ''", [0000])
        self.assertEqual(cache_db.TEST_BASE_VERSION is not None, self.is_testdb(cache_db.MAX_DB_VERSION))
        self.assertEqual(mainDB.TEST_BASE_VERSION is not None, self.is_testdb(mainDB.MAX_DB_VERSION))
        self.assertEqual(failed_db.TEST_BASE_VERSION is not None, self.is_testdb(failed_db.MAX_DB_VERSION))

    def test_download_identity(self):
        from sickgear import failed_history, history
        from sickgear.common import DOWNLOAD_CLIENTS, SNATCHED, Quality

        puid = '[[provider]]-abc123'
        history._log_history_item(Quality.composite_status(SNATCHED, Quality.HDTV), 1, 123, 1, 2, Quality.HDTV,
                                  'Show.S01E02.720p.HDTV.x264-GRP', 'provider', puid=puid,
                                  client=DOWNLOAD_CLIENTS.SABNZBD, client_uid='SABnzbd_nzo_x1')
        row = history.find_data_by_puidstr(puid)
        self.assertEqual('Show.S01E02.720p.HDTV.x264-GRP', row['resource'])
        self.assertEqual('SABnzbd_nzo_x1', row['client_uid'])
        self.assertIsNone(history.find_data_by_puidstr('[[provider]]-other'))

        self.assertFalse(failed_history.has_failed(puid=puid))
        failed_history.add_failed('Show.S01E02.720p.HDTV.x264-GRP', puid=puid,
                                  client=DOWNLOAD_CLIENTS.SABNZBD, client_uid='SABnzbd_nzo_x1')
        self.assertTrue(failed_history.has_failed(puid=puid))
        self.assertTrue(failed_history.has_failed(client=DOWNLOAD_CLIENTS.SABNZBD, client_uid='SABnzbd_nzo_x1'))
        # only trusted clients are matched by client uid
        self.assertFalse(failed_history.has_failed(client=DOWNLOAD_CLIENTS.NZBGET, client_uid='SABnzbd_nzo_x1'))

    def test_show_queue_words(self):
        from sickgear import db
        with db.DBConnection('cache.db') as cache:
            cache.action('INSERT INTO show_queue (tvid, prodid, action_id, uid, rls_ignore_words, rls_require_words,'
                         ' rls_global_exclude_ignore, rls_global_exclude_require) VALUES (?,?,?,?,?,?,?,?)',
                         [1, 123, 2, 1, 'regex:^a, b', 'c', 'd,e', ''])
            row = cache.select('SELECT * FROM show_queue WHERE uid = 1')[0]
        self.assertEqual(('regex:^a, b', 'c', 'd,e', ''), tuple(
            row[k] for k in ('rls_ignore_words', 'rls_require_words',
                             'rls_global_exclude_ignore', 'rls_global_exclude_require')))

    def test_upgrade_with_existing_columns(self):
        from sickgear import db
        with db.DBConnection('cache.db') as cache:
            columns = cache.table_info('show_queue')
            # run the steps from 7 again, the columns that they add exist
            cache.action('UPDATE db_version SET db_version = ?', [7])
            db.upgrade_database(cache, cache_db.InitialSchema)
            self.assertEqual(cache_db.MAX_DB_VERSION, cache.check_db_version())
            self.assertEqual(list(columns), list(cache.table_info('show_queue')))

    def test_mass_action(self):
        field_list = ['show_id', 'indexer_id', 'indexer', 'show_name', 'location', 'network', 'genre', 'classification',
                      'runtime', 'quality', 'airs', 'status', 'flatten_folders', 'paused', 'startyear', 'air_by_date',
                      'lang', 'subtitles', 'notify_list', 'imdb_id', 'last_update_indexer', 'dvdorder',
                      'archive_firstmatch', 'rls_require_words', 'rls_ignore_words', 'sports', 'anime', 'scene',
                      'overview', 'tag', 'prune', 'rls_global_exclude_ignore', 'rls_global_exclude_require', 'airtime',
                      'network_id', 'network_is_stream', 'src_update_timestamp']
        insert_para = [123, 321, 1, 'Test Show', '', 'ABC', 'Comedy', '14', 45, 1, 'Mondays', 1, 0, 0, 2010, 0, 'en',
                       '', '', 'tt123456', 1234567, 0, 0, None, None, 0, 0, 0, 'Some Show', None, 0, None, None, 2000,
                       4, 0, 852645]
        with self.db as sg_db:
            result = sg_db.mass_action([
                ['REPLACE INTO tv_shows (show_id, indexer_id, indexer, show_name, location, network, genre, classification,'
                 ' runtime, quality, airs, status, flatten_folders, paused, startyear, air_by_date, lang, subtitles,'
                 ' notify_list, imdb_id, last_update_indexer, dvdorder, archive_firstmatch, rls_require_words,'
                 ' rls_ignore_words, sports, anime, scene, overview, tag, prune, rls_global_exclude_ignore,'
                 ' rls_global_exclude_require, airtime, network_id, network_is_stream, src_update_timestamp)'
                 ' VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                 insert_para],
                ['SELECT * FROM tv_shows WHERE show_id = ? AND indexer = ?', [123, 1]]
            ])
        for i, f in enumerate(field_list):
            self.assertEqual(str(result[-1][0][f]), str(insert_para[i]),
                             msg=f'Field {f}: {result[-1][0][f]} != {insert_para[i]}')

    def test_mass_action_count_line(self):
        # the count line is for a logged transaction only, and counts the rows a write changed, not a select
        queries = [['UPDATE tv_shows SET paused = 0'], ['SELECT * FROM tv_shows'], ['SELECT * FROM tv_shows']]
        for cur_log, cur_lines in ((False, []),
                                   (True, ['Transaction with 3 queries executed affected at least 1 row'])):
            with test.db.DBConnection() as sg_db, mock.patch.object(db.logger, 'debug') as debug, \
                    mock.patch.object(db.logger, 'log'):
                sg_db.action('INSERT INTO tv_shows (show_id, indexer_id, indexer) VALUES (1, 2, 1)')
                sg_db.mass_action(queries, log_transaction=cur_log)
                sg_db.action('DELETE FROM tv_shows')
            self.assertEqual(cur_lines, [cur_c.args[0] for cur_c in debug.call_args_list
                                         if cur_c.args[0].startswith('Transaction')])

    def test_upgrade_check_lines(self):
        # a database with no upgrade to do logs one line for its checks, not two lines per upgrade step
        with test.db.DBConnection('cache.db') as sg_db, mock.patch.object(db.logger, 'debug') as debug,                 mock.patch.object(db.logger, 'log'):
            db.upgrade_database(sg_db, cache_db.InitialSchema)
        # the line that names the database it checks is at debug too
        lines = [cur_c.args[0] for cur_c in debug.call_args_list
                 if not cur_c.args[0].startswith('Checking database structure')]
        self.assertEqual(1, len(lines), lines)
        self.assertRegex(lines[0], r'^cache\.db structure is up-to-date, \d+ checks$')

    def test_upgrade_step_whole_or_nothing(self):
        # a step that fails part way leaves no part of it, a VACUUM waits until the step is saved
        with test.db.DBConnection('cache.db') as sg_db:
            with self.assertRaises(ValueError):
                with sg_db.upgrade_step():
                    sg_db.action('ALTER TABLE lastUpdate ADD step_col_a NUMERIC')
                    sg_db.mass_action([['ALTER TABLE lastUpdate ADD step_col_b NUMERIC']])
                    sg_db.action('VACUUM')
                    raise ValueError('stop part way')
            self.assertFalse(sg_db.has_column('lastUpdate', 'step_col_a'))
            self.assertFalse(sg_db.has_column('lastUpdate', 'step_col_b'))
            self.assertEqual([], sg_db.after_upgrade_step)

            queries = []
            sg_db.connection.set_trace_callback(queries.append)
            with sg_db.upgrade_step():
                sg_db.action('ALTER TABLE lastUpdate ADD step_col_a NUMERIC')
                sg_db.action('VACUUM')
                self.assertTrue(sg_db.connection.in_transaction)
            sg_db.connection.set_trace_callback(None)
            self.assertTrue(sg_db.has_column('lastUpdate', 'step_col_a'))
            self.assertFalse(sg_db.connection.in_transaction)
            self.assertEqual('VACUUM', queries[-1])

    def test_new_db_made_at_latest_version(self):
        # a new db is made at the latest version in one go by its InitialSchema, it runs no other upgrade step
        import os
        for cur_module, cur_upgrade in ((mainDB, lambda _db: db.migration_code(_db)),
                                        (cache_db, lambda _db: db.upgrade_database(_db, cache_db.InitialSchema)),
                                        (failed_db, lambda _db: db.upgrade_database(_db, failed_db.InitialSchema))):
            cur_file = f'new_{cur_module.__name__.split(".")[-1]}.db'
            try:
                with test.db.DBConnection(cur_file) as sg_db, \
                        mock.patch.object(db.DBConnection, 'upgrade_step', autospec=True,
                                          side_effect=db.DBConnection.upgrade_step) as step:
                    cur_upgrade(sg_db)
                    self.assertEqual(cur_module.MAX_DB_VERSION, sg_db.check_db_version(), cur_file)
                    self.assertEqual(1, step.call_count, cur_file)
            finally:
                os.remove(os.path.join(test.TESTDIR, cur_file))


if '__main__' == __name__:
    print('==================')
    print('STARTING - DB TESTS')
    print('==================')
    print('######################################################################')
    suite = unittest.TestLoader().loadTestsFromTestCase(DBBasicTests)
    unittest.TextTestRunner(verbosity=2).run(suite)
