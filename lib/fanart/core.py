import copy
import time

import fanart
from exceptions_helper import ex
from .errors import ResponseFanartError
from sg_helpers import get_url

# the reply for a show holds every image type, keeping it a while saves a request for each type looked up
REPLY_AGE = 3600
_replies = {}


class Request(object):
    def __init__(self, apikey, tvdb_id, ws=fanart.WS.TV, types=None, **kwargs):
        self._apikey = apikey
        self._tvdb_id = tvdb_id
        self._ws = ws
        self._types = types
        self._kwargs = kwargs
        self._response = None

    def __str__(self):
        return fanart.BASEURL % (self._ws, self._tvdb_id, self._apikey)

    def response(self):

        try:
            url, now = str(self), time.time()
            reply = _replies.get(url)
            if reply and now - reply[0] < REPLY_AGE:
                rjson = copy.deepcopy(reply[1])
            else:
                rjson = get_url(url, parse_json=True, **self._kwargs)
                if not isinstance(rjson, dict):
                    raise Exception(rjson)
                for cur_url in [_u for _u, _r in list(_replies.items()) if now - _r[0] >= REPLY_AGE]:
                    _replies.pop(cur_url, None)
                _replies[url] = (now, copy.deepcopy(rjson))

            image_type = self._types or u'showbackground'
            for item in rjson.setdefault(image_type, []):
                item['lang'] = item.get('lang', '').lower()
                if item.get('lang') in ('00', ''):  # adjust data of no language to a default 'en (default)'
                    item['lang'] = u'en (default)'

            return rjson

        except (BaseException, Exception) as e:
            raise ResponseFanartError(ex(e))
