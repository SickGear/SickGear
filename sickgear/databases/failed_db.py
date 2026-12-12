# Author: Tyler Fenby <tylerfenby@gmail.com>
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

from .. import db
from ..common import Quality

MIN_DB_VERSION = 1
MAX_DB_VERSION = 3
TEST_BASE_VERSION = None  # the base production db version, only needed for TEST db versions (>=100000)


# Add new migrations at the bottom of the list; subclass the previous migration.
# A new db is made by InitialSchema at the latest layout in one go, then the test() of each step finds it done. To change
# the layout, add a step at the bottom (an existing db is changed by the step), make the same change to the tables
# InitialSchema makes, and raise the version it inserts to MAX_DB_VERSION. Each step runs as one transaction
# (db.DBConnection.upgrade_step), so write it as the existing ones are, with no commit of its own.
class InitialSchema(db.SchemaUpgrade):
    def test(self):
        return self.has_table('failed')

    def execute(self):
        queries = [
            ('CREATE TABLE failed (`release` TEXT, size NUMERIC, provider TEXT, puid TEXT, client INTEGER,'
             ' client_uid TEXT);',),
            ('CREATE TABLE history (date NUMERIC, size NUMERIC, release TEXT, provider TEXT, old_status NUMERIC,'
             ' showid NUMERIC, season NUMERIC, episode NUMERIC, indexer NUMERIC, puid TEXT, client INTEGER,'
             ' client_uid TEXT);',),
            ('CREATE TABLE db_version (db_version INTEGER);',),
            ('INSERT INTO db_version (db_version) VALUES (?)', 3),
        ]
        for query in queries:
            if 1 == len(query):
                self.connection.action(query[0])
            else:
                self.connection.action(query[0], query[1:])


class SizeAndProvider(InitialSchema):
    def test(self):
        return self.has_column('failed', 'size') and self.has_column('failed', 'provider')

    def execute(self):
        self.add_column('failed', 'size')
        self.add_column('failed', 'provider', 'TEXT', '')


class History(SizeAndProvider):
    """Snatch history that can't be modified by the user"""

    def test(self):
        return self.has_table('history')

    def execute(self):
        self.connection.action('CREATE TABLE history (date NUMERIC, ' +
                               'size NUMERIC, release TEXT, provider TEXT);')


class HistoryStatus(History):
    """Store episode status before snatch to revert to if necessary"""

    def test(self):
        return self.has_column('history', 'old_status')

    def execute(self):
        self.add_column('history', 'old_status', 'NUMERIC', Quality.NONE)
        self.add_column('history', 'showid', 'NUMERIC', '-1')
        self.add_column('history', 'season', 'NUMERIC', '-1')
        self.add_column('history', 'episode', 'NUMERIC', '-1')


class AddIndexerToTables(HistoryStatus):
    def test(self):
        return self.has_column('history', 'indexer')

    def execute(self):
        self.add_column('history', 'indexer', 'NUMERIC')

        with db.DBConnection('sickbeard.db') as sg_db:
            show_ids = {s['prod_id']: s['tv_id'] for s in
                        sg_db.select('SELECT indexer AS tv_id, indexer_id AS prod_id FROM tv_shows')}
        sql_l = []
        for s_id, i in show_ids.items():
            sql_l.append(['UPDATE history SET indexer = ? WHERE showid = ?', [i, s_id]])
        self.connection.mass_action(sql_l)

        if self.connection.has_table('backup_history'):
            self.connection.action(
                'REPLACE INTO history '
                '(date, size, `release`, provider, old_status, showid, season, episode, indexer)'
                ' SELECT'
                ' date, size, `release`, provider, old_status, showid, season, episode, indexer'
                ' FROM backup_history')
            self.connection.remove_table('backup_history')

        self.connection.action('VACUUM')

        self.set_db_version(2, check_db_version=False)


class AddPuidToTables(AddIndexerToTables):
    def test(self):
        return self.has_column('history', 'puid')

    def execute(self):
        if not self.has_column('history', 'puid'):
            self.add_column('history', 'puid', 'TEXT', default=None)

        if not self.has_column('history', 'client'):
            self.add_column('history', 'client', 'INTEGER', default=None)

        if not self.has_column('history', 'client_uid'):
            self.add_column('history', 'client_uid', 'TEXT', default=None)

        if not self.has_column('failed', 'puid'):
            self.add_column('failed', 'puid', 'TEXT', default=None)

        if not self.has_column('failed', 'client'):
            self.add_column('failed', 'client', 'INTEGER', default=None)

        if not self.has_column('failed', 'client_uid'):
            self.add_column('failed', 'client_uid', 'TEXT', default=None)

        self.connection.action('VACUUM')

        self.set_db_version(3, check_db_version=False)
