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

from gzip import GzipFile

from requests.utils import guess_json_utf

from _23 import decode_str


# noinspection PyUnreachableCode
if False:
    # noinspection PyUnresolvedReferences
    from requests.models import Response as requests_Response

JSON_INDENT = 2
try:
    import simplejson as json
except ImportError:
    import json

JSONEncoder = json.JSONEncoder


def invoke_json(method, *arg, **kwargs):
    return decode_str(getattr(json, method)(*arg, **kwargs))


def invoke_load(method, *arg, **kwargs):
    response = kwargs.pop('requests_response', False)  # type: requests_Response
    if response:
        # adapted from requests.models.Response().json()
        if not response.encoding and response.content and 3 < len(response.content):
            # No encoding set. JSON RFC 4627 section 3 states to expect
            # UTF-8, -16 or -32. Detect which one to use; If the detection or decoding fails,
            # fall back to `response.text` (using charset_normalizer to make the best guess)
            encoding = guess_json_utf(response.content)
            if encoding is not None:
                try:
                    return invoke_json(
                        method, response.content.decode(encoding), *arg, **kwargs
                    )
                except (BaseException, Exception):
                    pass

        return invoke_json(method, response.text, *arg, **kwargs)

    return invoke_json(method, *arg, **kwargs)


def json_dump(*arg, **kwargs):
    if not isinstance(arg[1], GzipFile):
        return invoke_json('dump', *arg, **kwargs)

    # necessary because standard json doesn't support GzipFile
    json_str = json_dumps(arg[0], **kwargs) + "\n"
    json_bytes = json_str.encode('utf-8')
    return arg[1].write(json_bytes)


def json_dumps(*arg, **kwargs):
    if not arg[0]:
        return '{}'
    return invoke_json('dumps', *arg, **kwargs)


def json_load(*arg, **kwargs):
    if not isinstance(arg[0], GzipFile):
        return invoke_load('load', *arg, **kwargs)

    res = arg[0].read().decode('utf-8')
    return invoke_json('loads', res, **kwargs)


def json_loads(*arg, **kwargs):
    return invoke_load('loads', *arg, **kwargs)
