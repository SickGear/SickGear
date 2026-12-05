import copy
import types
import unittest
from unittest import mock

import test_lib as test  # must be before import sg_helpers and sickgear
import sickgear
from fanart import core as fanart_core
from sickgear import db
from sickgear.image_cache import ImageCache
from sickgear.metadata.generic import GenericMetadata
from sickgear.sgdatetime import SGDatetime

DAY = 86400
REPLY = {'tvbanner': [{'id': '1', 'url': 'https://assets.fanart.tv/b.jpg', 'lang': '', 'likes': '0'}],
         'showbackground': [{'id': '2', 'url': 'https://assets.fanart.tv/f.jpg', 'lang': 'EN', 'likes': '0'}]}


class FanartReplyTests(unittest.TestCase):

    def setUp(self):
        fanart_core._replies.clear()

    def tearDown(self):
        fanart_core._replies.clear()

    def test_one_request_for_all_types(self):
        with mock.patch.object(fanart_core, 'get_url', side_effect=lambda *a, **kw: copy.deepcopy(REPLY)) as get_url:
            banner = fanart_core.Request('key', 123, types='tvbanner').response()
            background = fanart_core.Request('key', 123, types='showbackground').response()
        self.assertEqual(1, get_url.call_count)
        self.assertEqual('en (default)', banner['tvbanner'][0]['lang'])
        self.assertEqual('en', background['showbackground'][0]['lang'])
        # the kept reply is a copy, a change by a caller does not reach the next one
        self.assertEqual('', fanart_core._replies[str(fanart_core.Request('key', 123))][1]['tvbanner'][0]['lang'])

    def test_old_reply_requested_again(self):
        with mock.patch.object(fanart_core, 'get_url', side_effect=lambda *a, **kw: copy.deepcopy(REPLY)) as get_url:
            fanart_core.Request('key', 123, types='tvbanner').response()
            url = str(fanart_core.Request('key', 123))
            fanart_core._replies[url] = (fanart_core._replies[url][0] - fanart_core.REPLY_AGE, REPLY)
            fanart_core.Request('key', 123, types='tvbanner').response()
        self.assertEqual(2, get_url.call_count)

    def test_failed_request_not_kept(self):
        with mock.patch.object(fanart_core, 'get_url', return_value=None) as get_url:
            for _ in range(2):
                with self.assertRaises(fanart_core.ResponseFanartError):
                    fanart_core.Request('key', 123, types='tvbanner').response()
        self.assertEqual(2, get_url.call_count)
        self.assertFalse(fanart_core._replies)


class ImageMissTests(test.SickbeardTestDBCase):

    def setUp(self):
        super(ImageMissTests, self).setUp()
        self.show_obj = types.SimpleNamespace(tvid=1, prodid=123, tvid_prodid='1:123', name='Show', lang='en')
        self.metadata = GenericMetadata()

    def missed_time(self, image_type='banner'):
        with db.DBConnection('cache.db', row_type='dict') as sg_db:
            sql_result = sg_db.select('SELECT time FROM lastUpdate WHERE provider = ?',
                                      [f'imsg_miss_{image_type}_1:123'])
        return sql_result and int(sql_result[0]['time'])

    def look(self, urls, image='data'):
        with mock.patch.object(GenericMetadata, '_retrieve_image_urls', return_value=iter(urls)) as image_urls, \
                mock.patch('sickgear.metadata.helpers.get_show_image', return_value=image), \
                mock.patch.object(ImageCache, 'which_type', return_value=ImageCache.BANNER):
            result = self.metadata._retrieve_show_image('banner', self.show_obj, show_infos={1: None},
                                                        img_cache_type=ImageCache.BANNER)
        return result, image_urls.call_count

    def test_miss_looked_for_once_a_week(self):
        self.assertEqual((None, 1), self.look([]))
        self.assertTrue(self.missed_time())
        self.assertEqual((None, 0), self.look([]))
        self.metadata.set_image_missed(self.show_obj, 'banner')
        with db.DBConnection('cache.db') as sg_db:
            sg_db.upsert('lastUpdate', {'time': SGDatetime.timestamp_near() - 8 * DAY},
                         {'provider': 'imsg_miss_banner_1:123'})
        self.assertEqual(('data', 1), self.look(['https://image/b.jpg']))

    def test_failed_download_not_a_miss(self):
        self.assertEqual((None, 1), self.look(['https://image/b.jpg'], image=None))
        self.assertFalse(self.missed_time())

    def test_links_and_numbered_not_skipped(self):
        self.metadata.set_image_missed(self.show_obj, 'banner')
        with mock.patch.object(GenericMetadata, '_retrieve_image_urls', return_value=iter([])) as image_urls:
            self.metadata._retrieve_show_image('banner', self.show_obj, return_links=True, show_infos={1: None})
            self.metadata._retrieve_show_image('banner', self.show_obj, which=2, show_infos={1: None})
        self.assertEqual(2, image_urls.call_count)

    def test_cache_skips_miss_unless_forced(self):
        cache = ImageCache()
        self.metadata.set_image_missed(self.show_obj, 'banner_thumb')
        with mock.patch.object(GenericMetadata, 'retrieve_show_image', return_value=iter([])) as retrieve:
            self.assertFalse(cache._cache_info_source_images(self.show_obj, ImageCache.BANNER, show_infos={}))
            self.assertEqual(0, retrieve.call_count)
            self.assertFalse(cache._cache_info_source_images(self.show_obj, ImageCache.BANNER, force=True,
                                                             show_infos={}))
            self.assertEqual(1, retrieve.call_count)


if '__main__' == __name__:
    unittest.main()
