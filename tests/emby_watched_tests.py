import os
import unittest

import test_lib as test  # must be before import sickgear

import sickgear
from sickgear import webserve
from sickgear.notifiers.emby import EmbyNotifier


class EmbyWatchedStateTests(test.SickbeardTestDBCase):
    """ the watched episodes of every Emby user reach the update, each folder is read from its first page """

    ROOT = os.path.join(os.sep, 'media', 'tv')
    PLAYED = {'u1': 3, 'u2': 600}  # u2 needs a second page of 500

    def setUp(self):
        super(EmbyWatchedStateTests, self).setUp()
        self.saved = dict(use=sickgear.USE_EMBY, host=sickgear.EMBY_HOST, key=sickgear.EMBY_APIKEY,
                          maps=sickgear.EMBY_PARENT_MAPS, roots=sickgear.ROOT_DIRS,
                          get_url=webserve.helpers.get_url, update=webserve.MainHandler.update_watched_state)
        sickgear.USE_EMBY, sickgear.EMBY_HOST, sickgear.EMBY_APIKEY = True, 'emby.test:8096', 'key1'
        sickgear.EMBY_PARENT_MAPS, sickgear.ROOT_DIRS = '', '0|%s' % self.ROOT
        EmbyNotifier.warned_config = None
        EmbyNotifier.route_prefix = {'emby.test:8096': ''}
        self.starts, self.states = [], {}
        webserve.helpers.get_url = self.fake_get_url
        webserve.MainHandler.update_watched_state = staticmethod(
            lambda states, as_json=True: self.states.update(states))

    def tearDown(self):
        s = self.saved
        sickgear.USE_EMBY, sickgear.EMBY_HOST, sickgear.EMBY_APIKEY = s['use'], s['host'], s['key']
        sickgear.EMBY_PARENT_MAPS, sickgear.ROOT_DIRS = s['maps'], s['roots']
        webserve.helpers.get_url = s['get_url']
        webserve.MainHandler.update_watched_state = s['update']
        super(EmbyWatchedStateTests, self).tearDown()

    def fake_get_url(self, url, params=None, **kwargs):
        self.assertNotIn('/emby/', url)  # Jellyfin 12 has no /emby routes
        self.assertEqual('MediaBrowser Token="key1"', kwargs['headers']['Authorization'])
        path = url.split(':8096', 1)[1]
        parts = path.strip('/').split('/')
        if ['Users'] == parts:
            return [{'Id': 'u1'}, {'Id': 'u2'}]
        if 2 == len(parts):  # a user
            return {'Name': parts[1].upper(), 'Policy': {'EnabledFolders': ['f-%s' % parts[1]]}}
        if 3 == len(parts):  # the played episodes of a user folder, newest first
            user, start, limit = parts[1], int(params['StartIndex']), int(params['Limit'])
            self.starts.append((user, start))
            names = ['%s-%03d' % (user, n) for n in range(self.PLAYED[user])]
            return {'Items': [{'Type': 'Episode', 'Id': name,
                               'Path': os.path.join(self.ROOT, 'Show', 'Season 01', '%s.mkv' % name)}
                              for name in names[start:start + limit]]}
        if parts[3].startswith('f-'):  # a user folder
            return {'CollectionType': 'tvshows'}
        return {'UserData': {'Played': True, 'PlayCount': 1, 'LastPlayedDate': '2026-11-30T04:24:40.0000000Z'}}

    def test_every_user_and_newest_episode_kept(self):
        webserve.History.update_watched_state_emby()
        self.assertEqual([('u1', 0), ('u2', 0), ('u2', 500)], self.starts)
        files = sorted(os.path.basename(v['path_file']) for v in self.states.values())
        self.assertEqual(603, len(files))
        self.assertIn('u1-000.mkv', files)  # the newest of the first user, once overwritten by the second
        self.assertIn('u2-000.mkv', files)  # the newest of the second user, once skipped
        self.assertEqual({'U1 {Emby}', 'U2 {Emby}'}, {v['label'] for v in self.states.values()})


if '__main__' == __name__:
    unittest.main()
