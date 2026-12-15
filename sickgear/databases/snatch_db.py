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

from .. import db, logger

MIN_DB_VERSION = 1
MAX_DB_VERSION = 1
TEST_BASE_VERSION = None  # the base production db version, only needed for TEST db versions (>=100000)

# the tables of the snatch cache, each made if missing at every start while the db is version 1; release_cache keeps
# its rows in the order added, seq, so the newest of a provider are read back from its index with no sort; a provider is
# kept as its pid of release_provider, the view gives its text id back; is_repack and properlevel are of the name as
# a search ranks it, kept as it is added so the cache page needs no parse of each name
TABLES = [
    'CREATE TABLE IF NOT EXISTS release_provider(pid INTEGER PRIMARY KEY, provider TEXT UNIQUE)',
    'CREATE TABLE IF NOT EXISTS release_cache(seq INTEGER PRIMARY KEY, id INTEGER NOT NULL UNIQUE, provider INTEGER,'
    ' name TEXT, season NUMERIC, episodes TEXT, indexer NUMERIC, indexerid NUMERIC, link_id INTEGER, link TEXT,'
    ' trackers TEXT, time NUMERIC, quality TEXT, release_group TEXT, version NUMERIC, size INTEGER, uid TEXT,'
    ' source_id INTEGER, is_repack INTEGER, properlevel INTEGER)',
    'CREATE TABLE IF NOT EXISTS release_link(link_id INTEGER PRIMARY KEY, provider INTEGER, prefix TEXT,'
    ' suffix TEXT, UNIQUE (provider, prefix, suffix))',
    'CREATE TABLE IF NOT EXISTS release_tracker(provider INTEGER, code TEXT, url TEXT,'
    ' PRIMARY KEY (provider, code), UNIQUE (provider, url))',
    'CREATE TABLE IF NOT EXISTS release_source(source_id INTEGER PRIMARY KEY, provider INTEGER, name TEXT,'
    ' UNIQUE (provider, name))',
]
# provider last, so one index serves a show and season of every provider, and of one provider
INDEXES = [
    'CREATE INDEX IF NOT EXISTS idx_release_cache_show ON release_cache (indexer, indexerid, season, provider)',
    'CREATE INDEX IF NOT EXISTS idx_release_cache_provider ON release_cache (provider)',
]
VIEW = ('CREATE VIEW IF NOT EXISTS release_cache_url AS SELECT c.seq, c.id, p.provider, c.name, c.season,'
        ' c.episodes, c.indexer, c.indexerid, c.link_id, c.link, c.trackers, c.time, c.quality, c.release_group,'
        ' c.version, c.size, c.uid, c.source_id, c.is_repack, c.properlevel,'
        " COALESCE(l.prefix, '') || c.link || COALESCE(l.suffix, '')"
        " || COALESCE((WITH RECURSIVE k(i, u) AS (SELECT 0, '' UNION ALL SELECT i + 2, u || '&tr=' ||"
        ' (SELECT t.url FROM release_tracker t WHERE t.provider = c.provider'
        ' AND t.code = substr(c.trackers, i + 1, 2))'
        " FROM k WHERE i < length(c.trackers)) SELECT u FROM k ORDER BY i DESC LIMIT 1), '') AS url,"
        " COALESCE(s.name, '') AS source"
        ' FROM release_cache c JOIN release_provider p ON p.pid = c.provider'
        ' LEFT JOIN release_link l ON l.link_id = c.link_id'
        ' LEFT JOIN release_source s ON s.source_id = c.source_id')
# the columns a version 1 db before release_provider and seq may have, copied over by update_layout
OLD_COLUMNS = {
    'release_cache': 'id, provider, name, season, episodes, indexer, indexerid, link_id, link, trackers, time, quality,'
                     ' release_group, version, size, uid, source_id',
    'release_link': 'link_id, provider, prefix, suffix',
    'release_tracker': 'provider, code, url',
    'release_source': 'source_id, provider, name',
}


# Add new migrations at the bottom of the list; subclass the previous migration.
class InitialSchema(db.SchemaUpgrade):
    # the releases the snatch cache keeps; each row holds only the part of its link between a start and an end the
    # links of its provider share, which release_link keeps once; the trackers of a magnet link are kept once for
    # each provider in release_tracker, and a row holds their codes in their order, two characters each; the view
    # gives the whole link back; the indexer behind an aggregating provider, e.g. NZBHydra 2, is kept once in
    # release_source, a row holds its source_id
    def test(self):
        return self.has_table('release_cache')

    def execute(self):
        self.do_query(TABLES + INDEXES + [VIEW, 'CREATE TABLE IF NOT EXISTS db_version(db_version INTEGER)'])
        if not self.connection.select('SELECT db_version FROM db_version'):
            self.connection.action('INSERT INTO db_version (db_version) VALUES (?)', [MIN_DB_VERSION])


def update_layout(sg_db):
    # type: (db.DBConnection) -> None
    """
    at each start while the db is version 1, make what is missing; a db made before release_provider and seq is rebuilt
    once, its rows in time order; then the links no release uses go, and the trackers and sources of a provider with no
    releases
    """
    if sg_db.has_table('release_cache') and not sg_db.has_column('release_cache', 'seq'):
        # a failed rebuild stops the start, so the db is copied first, as before an upgrade step, e.g. snatch.db.v1
        db.backup_database(sg_db, sg_db.filename, MIN_DB_VERSION)
        logger.log('Rebuilding the snatch cache store, this may take a while')
        old = {_t: [_c for _c in OLD_COLUMNS[_t].split(', ') if sg_db.has_column(_t, _c)]
               for _t in OLD_COLUMNS if sg_db.has_table(_t)}
        providers = ' UNION '.join(f'SELECT provider FROM {_t}' for _t in old)
        con = sg_db.connection
        # one transaction on one connection, as mass_action runs a create, drop or alter outside of one; a stop or an
        # error part way leaves the tables as they were
        with db.db_lock:
            try:
                con.execute('BEGIN')
                con.execute('DROP VIEW IF EXISTS release_cache_url')
                con.execute(TABLES[0])
                con.execute(f'INSERT OR IGNORE INTO release_provider (provider)'
                            f' SELECT provider FROM ({providers}) WHERE provider IS NOT NULL ORDER BY provider')
                for cur_table in old:
                    con.execute(f'ALTER TABLE {cur_table} RENAME TO {cur_table}_old')
                for cur_sql in TABLES[1:]:
                    con.execute(cur_sql)
                for cur_table, cur_columns in old.items():
                    values = ', '.join(('o.' + _c, 'p.pid')['provider' == _c] for _c in cur_columns)
                    order = ('', ' ORDER BY o.time, o.id')['release_cache' == cur_table]
                    con.execute(f'INSERT INTO {cur_table} ({", ".join(cur_columns)}) SELECT {values}'
                                f' FROM {cur_table}_old o JOIN release_provider p ON p.provider = o.provider{order}')
                    con.execute(f'DROP TABLE {cur_table}_old')
                for cur_sql in INDEXES + [VIEW]:
                    con.execute(cur_sql)
                con.commit()
            except (BaseException, Exception):
                con.rollback()
                raise
        sg_db.action('VACUUM')
    if sg_db.has_table('release_cache') and not sg_db.has_column('release_cache', 'properlevel'):
        # the rows added before have none until fill_ranking or the cache page parses their names; the view is dropped
        # to be made again with the two columns
        sg_db.mass_action([['ALTER TABLE release_cache ADD COLUMN is_repack INTEGER'],
                           ['ALTER TABLE release_cache ADD COLUMN properlevel INTEGER'],
                           ['DROP VIEW IF EXISTS release_cache_url']])
    if sg_db.has_table('release_cache') and not sg_db.has_column('release_cache', 'source_id'):
        # a db made before the indexer of a release was kept, its rows have none; the view is made again with it
        sg_db.mass_action([['ALTER TABLE release_cache ADD COLUMN source_id INTEGER'],
                           ['DROP VIEW IF EXISTS release_cache_url']])
    sg_db.mass_action([[_sql] for _sql in TABLES + INDEXES + [VIEW]] + [
        ['DELETE FROM release_link WHERE link_id NOT IN'
         ' (SELECT link_id FROM release_cache WHERE link_id IS NOT NULL)'],
        # trackers and sources only of a provider with no releases; the code of a new tracker is given by the count of
        # its provider
        ['DELETE FROM release_tracker WHERE provider NOT IN (SELECT provider FROM release_cache)'],
        ['DELETE FROM release_source WHERE provider NOT IN (SELECT provider FROM release_cache)']])
