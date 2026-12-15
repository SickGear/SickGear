# coding=utf-8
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

import os

import sickgear
from .generic import Notifier
from ..image_cache import ImageCache


class NtfyNotifier(Notifier):

    def __init__(self):
        super(NtfyNotifier, self).__init__()

    @property
    def name(self):
        # the service writes its name in lower case
        return 'ntfy'

    @staticmethod
    def split_topic_url(topic_url):
        """
        Split a topic URL such as https://ntfy.example.lan/sickgear into server URL and topic name
        """
        server, _, topic = (topic_url or '').strip().rstrip('/').rpartition('/')
        # a URL without a topic splits as ('https:/', 'server')
        return ('', server)['://' in server], topic

    def _image_path(self, ep_obj):
        image_path = os.path.join(sickgear.PROG_DIR, 'gui', 'slick', 'images', 'banner_thumb.jpg')
        if not self._testing and ep_obj:
            show_obj = ep_obj.show_obj
            banner_path = ImageCache().banner_thumb_path(show_obj.tvid, show_obj.prodid)
            if os.path.isfile(banner_path):
                image_path = banner_path
        return image_path

    def _notify(self, title, body, topic_url='', access_token='', send_image='', ep_obj=None, **kwargs):
        server, topic = self.split_topic_url(self._choose(topic_url, sickgear.NTFY_TOPIC_URL))
        access_token = self._choose(access_token, sickgear.NTFY_ACCESS_TOKEN)
        send_image = bool(self._choose(send_image, sickgear.NTFY_SEND_IMAGE))
        title = (f'SickGear: {title}', title)['SickGear' in title]
        headers = access_token and {'Authorization': f'Bearer {access_token}'} or None

        result = None
        no_image = ''
        if not server or not topic:
            result = 'the topic URL must be like http://10.8.0.1/sickgear'
        else:
            resp = None
            if send_image:
                # upload the image as an attachment that stays on the ntfy server, query params carry any language
                with open(self._image_path(ep_obj), 'rb') as f:
                    resp = sickgear.helpers.get_url(
                        url=f'{server}/{topic}', parse_json=True, failure_monitor=False, headers=headers,
                        use_method='put', data=f.read(),
                        params=dict(title=title, message=body, tags='tv', filename='image.jpg'))
            if not (isinstance(resp, dict) and resp.get('id')):
                # publish as JSON to the server root so a title or message in any language needs no header encoding
                resp = sickgear.helpers.get_url(
                    url=f'{server}/', parse_json=True, failure_monitor=False, headers=headers,
                    post_json=dict(topic=topic, title=title, message=body, tags=['tv']))
                if send_image and isinstance(resp, dict) and resp.get('id'):
                    # the text got through, so the server refused only the image
                    no_image = ' without image, the server does not allow attachments'
                    self._log_warning(f'Sent message{no_image}')
            if not (isinstance(resp, dict) and resp.get('id')):
                result = 'check the topic URL and token, and that SickGear can reach the ntfy server'

        if result:
            self._log_error(f'Failed to send message, {result}')

        return self._choose((f'Success, notification sent{no_image}.',
                             f'Failed to send notification, {result}')[bool(result)], not result)


notifier = NtfyNotifier
