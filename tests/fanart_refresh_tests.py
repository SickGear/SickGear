import os
import types
import unittest
import zlib
from unittest import mock

import test_lib as test  # must be before import sg_helpers and sickgear
import sickgear
from sickgear import db
from sickgear.image_cache import ImageCache
from sickgear.metadata.generic import GenericMetadata
from sickgear.sgdatetime import SGDatetime

DAY = 86400


class FanartRefreshTests(test.SickbeardTestDBCase):

    def setUp(self):
        super(FanartRefreshTests, self).setUp()
        self.show_obj = types.SimpleNamespace(tvid=1, prodid=123, tvid_prodid='1:123')
        self.cache = ImageCache()
        self.fanart_dir = self.cache._fanart_dir(1, 123)
        os.makedirs(self.fanart_dir)
        self.orig = sickgear.FANART_LIMIT, sickgear.FANART_REFRESH, sickgear.FANART_RATINGS
        sickgear.FANART_LIMIT, sickgear.FANART_REFRESH, sickgear.FANART_RATINGS = 3, 7, {}

    def tearDown(self):
        sickgear.FANART_LIMIT, sickgear.FANART_REFRESH, sickgear.FANART_RATINGS = self.orig
        super(FanartRefreshTests, self).tearDown()

    def add_file(self, name, age):
        path = os.path.join(self.fanart_dir, f'{name}.fanart.jpg')
        with open(path, 'wb') as fh:
            fh.write(name.encode())
        stamp = SGDatetime.timestamp_near() - age
        os.utime(path, (stamp, stamp))

    def files(self):
        return sorted(os.listdir(self.fanart_dir))

    def refresh(self, urls):
        with mock.patch.object(GenericMetadata, 'retrieve_show_image', return_value=urls), \
                mock.patch.object(ImageCache, 'which_type', return_value=ImageCache.FANART), \
                mock.patch('sg_helpers.get_url', side_effect=lambda url, **kw: url.encode()) as get_url:
            self.cache._refresh_fanart(self.show_obj)
        return [_c.args[0] for _c in get_url.call_args_list]

    @staticmethod
    def crc(url):
        return f'{zlib.crc32(url.encode()) & 4294967295:05X}'

    def set_time(self, stamp):
        with db.DBConnection('cache.db') as sg_db:
            sg_db.upsert('lastUpdate', {'time': stamp}, {'provider': 'imsg_fanart_1:123'})

    def test_due(self):
        self.set_time(SGDatetime.timestamp_near() - 8 * DAY)
        self.assertTrue(self.cache.should_refresh(self.show_obj))
        self.set_time(SGDatetime.timestamp_near() - 6 * DAY)
        self.assertFalse(self.cache.should_refresh(self.show_obj))

    def test_seed_spread(self):
        now = SGDatetime.timestamp_near()
        times = []
        for prodid in range(50):
            show_obj = types.SimpleNamespace(tvid_prodid=f'1:{prodid}')
            self.assertFalse(self.cache.should_refresh(show_obj))
            with db.DBConnection('cache.db', row_type='dict') as sg_db:
                times += [int(sg_db.select('SELECT time FROM lastUpdate WHERE provider = ?',
                                           [f'imsg_fanart_1:{prodid}'])[0]['time'])]
        self.assertTrue(all(now - 7 * DAY - 5 <= _t <= now + 5 for _t in times))
        self.assertLess(5, len(set(_t // DAY for _t in times)))

    def test_stale_record_spread(self):
        now = SGDatetime.timestamp_near()
        self.set_time(now - 30 * DAY)
        self.assertFalse(self.cache.should_refresh(self.show_obj))
        with db.DBConnection('cache.db', row_type='dict') as sg_db:
            stamp = int(sg_db.select('SELECT time FROM lastUpdate WHERE provider = ?',
                                     ['imsg_fanart_1:123'])[0]['time'])
        self.assertTrue(now - 7 * DAY - 5 <= stamp <= now + 5)
        self.set_time(now - 9 * DAY + 60)
        self.assertTrue(self.cache.should_refresh(self.show_obj))

    def test_add_to_free_slot(self):
        self.add_file('001.fatv.AAAAA', 100)
        self.refresh(['http://fanart.tv/new.jpg'])
        self.assertEqual(['001.fatv.AAAAA.fanart.jpg', f'002.fatv.{self.crc("http://fanart.tv/new.jpg")}.fanart.jpg'],
                         self.files())
        with db.DBConnection('cache.db', row_type='dict') as sg_db:
            stamp = int(sg_db.select('SELECT time FROM lastUpdate WHERE provider = ?',
                                     ['imsg_fanart_1:123'])[0]['time'])
        self.assertLess(SGDatetime.timestamp_near() - 5, stamp)

    def test_replace_oldest_unrated(self):
        self.add_file('001.fatv.AAAAA', 300)
        self.add_file('002.fatv.BBBBB', 200)
        self.add_file('003.fatv.CCCCC', 100)
        sickgear.FANART_RATINGS = {'1:123': {'001.fatv.AAAAA': 20}}
        self.refresh(['http://fanart.tv/new.jpg'])
        self.assertEqual(['001.fatv.AAAAA.fanart.jpg', f'002.fatv.{self.crc("http://fanart.tv/new.jpg")}.fanart.jpg',
                          '003.fatv.CCCCC.fanart.jpg'], self.files())
        self.assertEqual({'1:123': {'001.fatv.AAAAA': 20}}, sickgear.FANART_RATINGS)

    def test_replace_unnumbered_file(self):
        # a file copied from the show folder has no number
        self.add_file('AAAAA', 300)
        self.add_file('002.fatv.BBBBB', 200)
        self.add_file('003.fatv.CCCCC', 100)
        self.refresh(['http://fanart.tv/new.jpg'])
        self.assertEqual(['002.fatv.BBBBB.fanart.jpg', '003.fatv.CCCCC.fanart.jpg',
                          f'001.fatv.{self.crc("http://fanart.tv/new.jpg")}.fanart.jpg'], sorted(
            self.files(), key=lambda _f: _f.startswith('001')))

    def test_all_rated_adds_nothing(self):
        self.add_file('001.fatv.AAAAA', 300)
        self.add_file('002.fatv.BBBBB', 200)
        self.add_file('003.fatv.CCCCC', 100)
        sickgear.FANART_RATINGS = {'1:123': {'001.fatv.AAAAA': 20, '002.fatv.BBBBB': 30, '003.fatv.CCCCC': 10}}
        before = self.files()
        self.assertEqual([], self.refresh(['http://fanart.tv/new.jpg']))
        self.assertEqual(before, self.files())

    def test_seen_not_downloaded_again(self):
        self.add_file('001.fatv.AAAAA', 100)
        self.assertEqual(['http://fanart.tv/a.jpg'], self.refresh(['http://fanart.tv/a.jpg']))
        self.assertEqual(['http://fanart.tv/b.jpg'], self.refresh(['http://fanart.tv/a.jpg', 'http://fanart.tv/b.jpg']))
        self.assertEqual([], self.refresh(['http://fanart.tv/a.jpg', 'http://fanart.tv/b.jpg']))
        self.assertEqual(3, len(self.files()))


if '__main__' == __name__:
    unittest.main()
