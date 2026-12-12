import os
import sqlite3
import unittest
from types import SimpleNamespace
from unittest import mock

import test_lib as test  # must be before import sickgear

import sickgear
from sickgear import db
from sickgear.tvcache import ReleaseLinks, ReleaseProviders, ReleaseTrackers, export_provider_cache, \
    form_links, handover_script, link_fill, link_form, release_id

KEY1, KEY2 = 'K1secret1234567890', 'K2secret0987654321'
OLD_URL, NEW_URL = 'https://api.nz.example/', 'https://new.nz.example/'


class LinkFormTest(test.SickbeardTestDBCase):
    """ a link is kept with placeholders for the address and dupe details of its provider, filled with those now """

    def setUp(self):
        super(LinkFormTest, self).setUp()
        for cur_cls in (ReleaseProviders, ReleaseLinks, ReleaseTrackers):
            cur_cls.reset()
        self.prov = SimpleNamespace(url=OLD_URL, key=KEY1)
        self.get_by_id = mock.patch('sickgear.providers.get_by_id', side_effect=lambda _p: {'nz': self.prov}.get(_p))
        self.get_by_id.start()

    def tearDown(self):
        self.get_by_id.stop()
        super(LinkFormTest, self).tearDown()

    @staticmethod
    def link(rid, url=OLD_URL, key=KEY1):
        return f'{url}api?t=get&id={rid}&apikey={key}'

    def test_form_and_fill(self):
        form = link_form('nz', self.link('abc'))
        self.assertEqual('{url}api?t=get&id=abc&apikey={key}', form)
        self.assertEqual(self.link('abc'), link_fill('nz', form))
        # a dupe detail or address changed since the link was kept, the link gets the new one
        self.prov.key = KEY2
        self.assertEqual(self.link('abc', key=KEY2), link_fill('nz', form))
        self.prov.url = NEW_URL
        self.assertEqual(self.link('abc', url=NEW_URL, key=KEY2), link_fill('nz', form))
        # a provider that is gone leaves the link as kept, a link with no placeholder is as it is
        self.assertEqual(form, link_fill('gone', form))
        self.assertEqual('magnet:?xt=urn:btih:abc', link_fill('nz', 'magnet:?xt=urn:btih:abc'))

    def test_short_key_only_where_it_stands_alone(self):
        self.prov.key = 'ab12'
        self.assertEqual('{url}api?t=get&id=xab12y&apikey={key}', link_form('nz', self.link('xab12y', key='ab12')))

    def test_id_and_pattern_stay_with_a_new_key(self):
        rid = release_id(link_form('nz', self.link('abc')))
        self.prov.key = KEY2
        self.assertEqual(rid, release_id(link_form('nz', self.link('abc', key=KEY2))))
        with db.DBConnection('snatch.db') as sg_db:
            for cur_rid in ('abc', 'def', 'ghi'):
                ReleaseLinks.split(sg_db, 'nz', link_form('nz', self.link(cur_rid, key=KEY2)))
            patterns = sg_db.select('SELECT prefix, suffix FROM release_link')
        self.assertEqual([('{url}api?t=get&id=', '&apikey={key}')], [tuple(_r) for _r in patterns])

    def add_row(self, sg_db, link_id, link, rid, seq):
        sg_db.action('INSERT INTO release_cache (seq, id, provider, name, season, episodes, indexerid, link_id, link,'
                     " time) VALUES (?,?,?,?,1,'|1|',1,?,?,?)",
                     [seq, rid, ReleaseProviders.get_id(sg_db, 'nz'), f'Show.S01E0{seq}', link_id, link, seq])

    def test_links_kept_before_get_placeholders_once(self):
        with db.DBConnection('snatch.db') as sg_db:
            pid = ReleaseProviders.get_id(sg_db, 'nz')
            # a pattern and a whole link as an older build kept them, with the address and dupe detail
            sg_db.action('INSERT INTO release_link (link_id, provider, prefix, suffix) VALUES (7, ?, ?, ?)',
                         [pid, f'{OLD_URL}api?t=get&id=', f'&apikey={KEY1}'])
            self.add_row(sg_db, 7, 'abc', release_id(self.link('abc')), 1)
            self.add_row(sg_db, 0, self.link('def'), release_id(self.link('def')), 2)
            # the same release again, added by this build after the dupe detail changed back, kept twice
            self.add_row(sg_db, 0, '{url}api?t=get&id=abc&apikey={key}',
                         release_id('{url}api?t=get&id=abc&apikey={key}'), 3)
        form_links()
        with db.DBConnection('snatch.db') as sg_db:
            self.assertEqual([('{url}api?t=get&id=', '&apikey={key}')], [tuple(_r) for _r in sg_db.select(
                'SELECT prefix, suffix FROM release_link')])
            rows = [tuple(_r) for _r in sg_db.select('SELECT seq, id, url FROM release_cache_url ORDER BY seq')]
            # the release kept twice stays once, as the row that already had the id of its link as kept now
            self.assertEqual([(2, release_id(link_form('nz', self.link('def'))), '{url}api?t=get&id=def&apikey={key}'),
                              (3, release_id(link_form('nz', self.link('abc'))), '{url}api?t=get&id=abc&apikey={key}')],
                             rows)
        with db.DBConnection() as main_db:
            self.assertTrue(main_db.has_flag('snatch_link_form'))
        # the first change keeps a copy of snatch.db as it was, for a return to a build without placeholders
        with db.DBConnection('snatch.db') as sg_db:
            copy_file = sg_db.connection.execute('PRAGMA database_list').fetchone()[2] + '.v1-link-form'
        self.assertTrue(os.path.isfile(copy_file))
        with sqlite3.connect(copy_file) as copy_db:
            self.assertEqual([(f'{OLD_URL}api?t=get&id=', f'&apikey={KEY1}')],
                             copy_db.execute('SELECT prefix, suffix FROM release_link').fetchall())
        copy_db.close()
        # a start with nothing to change writes nothing
        with mock.patch('sickgear.db.DBConnection.mass_action') as mass_action:
            form_links()
        mass_action.assert_not_called()
        # a build without placeholders run between adds a whole link, the next start changes it
        with db.DBConnection('snatch.db') as sg_db:
            self.add_row(sg_db, 0, self.link('ghi'), release_id(self.link('ghi')), 4)
        form_links()
        with db.DBConnection('snatch.db') as sg_db:
            self.assertEqual([(release_id(link_form('nz', self.link('ghi'))), '{url}api?t=get&id=ghi&apikey={key}')],
                             [tuple(_r) for _r in sg_db.select('SELECT id, url FROM release_cache_url WHERE seq = 4')])
        os.remove(copy_file)

    def test_hand_over_gets_whole_links(self):
        with db.DBConnection('snatch.db') as sg_db:
            self.add_row(sg_db, 0, link_form('nz', self.link('abc')), release_id(link_form('nz', self.link('abc'))), 1)
        self.prov.key = KEY2
        with db.DBConnection('cache.db') as cache_db:
            if not cache_db.has_table('provider_cache'):
                cache_db.action('CREATE TABLE provider_cache (provider TEXT, name TEXT, season NUMERIC, episodes TEXT,'
                                ' indexerid NUMERIC, url TEXT, time NUMERIC, quality TEXT, release_group TEXT,'
                                ' version NUMERIC, indexer NUMERIC, size INTEGER, uid TEXT)')
        export_provider_cache()
        with db.DBConnection('cache.db') as cache_db:
            self.assertEqual([self.link('abc', key=KEY2)], [_r['url'] for _r in cache_db.select(
                'SELECT url FROM provider_cache')])
            cache_db.action('DROP TABLE provider_cache')

    def test_hand_over_script_has_the_one_list_of_names(self):
        # the git hook script cannot read provider settings, so it leaves out a link with a placeholder; its names come
        # from LINK_ATTRS, as the names of link_form do
        script = handover_script()
        compile(script, 'handover', 'exec')
        self.assertNotIn('LINK_NAMES', script)
        self.assertIn(repr(('url',) + sickgear.GenericProvider.LINK_ATTRS), script)
        self.assertEqual(('passkey', 'api_key', 'key', 'digest', 'hash', 'uid', 'user_authkey', 'user_passkey',
                          '_token', '_dkey'), sickgear.GenericProvider.LINK_ATTRS)


if '__main__' == __name__:
    unittest.main()
