# coding=UTF-8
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

import datetime
import os
import unittest
from unittest import mock

import test_lib as test  # must be before import sickgear
import sickgear
from sickgear import db, webserve
from sickgear.common import DOWNLOADED, Quality, UNAIRED, SKIPPED, WANTED, WantedQualities, statusStrings
from sickgear.sgdatetime import Stopwatch
from sickgear.show_queue import QueueItemAdd, QueueItemRefresh
from sickgear.tv import TVEpisode, TVShow

# noinspection DuplicatedCode
wanted_tests = [
    dict(
        name='Start and End',
        show=dict(indexer=1, indexerid=1, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=4, end_wanted=1,
        result=dict(
            start=dict(
                count=2, episodes={
                    1: {1: WANTED, 2: WANTED, 3: UNAIRED, 4: UNAIRED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }),
            end=dict(
                count=0, episodes={
                    1: {1: WANTED, 2: WANTED, 3: UNAIRED, 4: UNAIRED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }))
    ),

    dict(
        name='Start and End, entire season',
        show=dict(indexer=1, indexerid=10, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 2)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=-1, end_wanted=-1,
        result=dict(
            start=dict(
                count=4, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: WANTED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }),
            end=dict(
                count=0, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: WANTED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }))
    ),

    dict(
        name='Start, entire season',
        show=dict(indexer=1, indexerid=210, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 2)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=-1, end_wanted=0,
        result=dict(
            start=dict(
                count=4, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: WANTED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }),
            end=dict(
                count=0, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: WANTED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }))
    ),

    dict(
        name='End only',
        show=dict(indexer=1, indexerid=2, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 3)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=0, end_wanted=1,
        result=dict(
            start=dict(
                count=0, episodes={
                    1: {1: SKIPPED, 2: SKIPPED, 3: UNAIRED, 4: UNAIRED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }),
            end=dict(
                count=1, episodes={
                    1: {1: SKIPPED, 2: WANTED, 3: UNAIRED, 4: UNAIRED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }))
    ),

    dict(
        name='End only, entire season',
        show=dict(indexer=1, indexerid=20, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 4)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=0, end_wanted=-1,
        result=dict(
            start=dict(
                count=0, episodes={
                    1: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: UNAIRED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }),
            end=dict(
                count=3, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: UNAIRED, 5: UNAIRED},
                    2: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED},
                    3: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED}
                }))
    ),

    dict(
        name='End only, multi season',
        show=dict(indexer=1, indexerid=3, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 5)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=0, end_wanted=1,
        result=dict(
            start=dict(
                count=0, episodes={
                    1: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED, 5: SKIPPED},
                    2: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED},
                    3: {1: SKIPPED, 2: SKIPPED, 3: UNAIRED}
                }),
            end=dict(
                count=1, episodes={
                    1: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED, 5: SKIPPED},
                    2: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED},
                    3: {1: SKIPPED, 2: WANTED, 3: UNAIRED}
                }))
    ),

    dict(
        name='End only, multi season, entire season',
        show=dict(indexer=1, indexerid=30, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 6)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=0, end_wanted=-1,
        result=dict(
            start=dict(
                count=0, episodes={
                    1: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED, 5: SKIPPED},
                    2: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED},
                    3: {1: SKIPPED, 2: SKIPPED, 3: UNAIRED}
                }),
            end=dict(
                count=2, episodes={
                    1: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED, 5: SKIPPED},
                    2: {1: SKIPPED, 2: SKIPPED, 3: SKIPPED, 4: SKIPPED},
                    3: {1: WANTED, 2: WANTED, 3: UNAIRED}
                }))
    ),

    dict(
        name='End only, multi season, cross season',
        show=dict(indexer=1, indexerid=33, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 7)),
            dict(season=1, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date(2019, 1, 1)),
            dict(season=1, episode=5, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=3, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=2, episode=4, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=1, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=2, status=SKIPPED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=3, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=7, end_wanted=3,
        result=dict(
            start=dict(
                count=7, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: WANTED, 5: WANTED},
                    2: {1: WANTED, 2: WANTED, 3: SKIPPED, 4: SKIPPED},
                    3: {1: SKIPPED, 2: SKIPPED, 3: UNAIRED}
                }),
            end=dict(
                count=3, episodes={
                    1: {1: WANTED, 2: WANTED, 3: WANTED, 4: WANTED, 5: WANTED},
                    2: {1: WANTED, 2: WANTED, 3: SKIPPED, 4: WANTED},
                    3: {1: WANTED, 2: WANTED, 3: UNAIRED}
                }))
    ),

    dict(
        name='all episodes unaired',
        show=dict(indexer=1, indexerid=35, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
            dict(season=1, episode=1, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=1, episode=2, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=1, episode=3, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=1, episode=4, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
            dict(season=1, episode=5, status=UNAIRED, quality=Quality.NONE, airdate=datetime.date.fromordinal(1)),
        ],
        start_wanted=7, end_wanted=3,
        result=dict(
            start=dict(
                count=0, episodes={
                    1: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED, 5: UNAIRED},
                }),
            end=dict(
                count=0, episodes={
                    1: {1: UNAIRED, 2: UNAIRED, 3: UNAIRED, 4: UNAIRED, 5: UNAIRED},
                }))
    ),

    dict(
        name='no episodes',
        show=dict(indexer=1, indexerid=36, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
        ],
        start_wanted=7, end_wanted=3,
        result=dict(
            start=dict(
                count=0, episodes={
                }),
            end=dict(
                count=0, episodes={
                }))
    ),

    dict(
        name='no episodes, whole first season',
        show=dict(indexer=1, indexerid=37, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
        ],
        start_wanted=-1, end_wanted=0,
        result=dict(
            start=dict(
                count=0, episodes={
                }),
            end=dict(
                count=0, episodes={
                }))
    ),

    dict(
        name='no episodes, whole last season',
        show=dict(indexer=1, indexerid=38, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
        ],
        start_wanted=0, end_wanted=-1,
        result=dict(
            start=dict(
                count=0, episodes={
                }),
            end=dict(
                count=0, episodes={
                }))
    ),

    dict(
        name='no episodes, whole first and last season',
        show=dict(indexer=1, indexerid=39, quality=Quality.combine_qualities([Quality.SDTV], [])),
        episodes=[
        ],
        start_wanted=-1, end_wanted=-1,
        result=dict(
            start=dict(
                count=0, episodes={
                }),
            end=dict(
                count=0, episodes={
                }))
    ),
]


class ShowAddTests(test.SickbeardTestDBCase):

    def setUp(self):
        super(ShowAddTests, self).setUp()
        sickgear.showList = []
        sickgear.showDict = {}
        sickgear.WANTEDLIST_CACHE = WantedQualities()

    def test_getWanted(self):
        for ep_base, w in enumerate(wanted_tests):
            show_obj = TVShow(w['show']['indexer'], w['show']['indexerid'], 'en')
            show_obj.name = 'show name'
            show_obj.tvrname = 'show name'
            show_obj.quality = w['show']['quality']
            show_obj.network = 'cbs'
            show_obj.genre = 'crime'
            show_obj.runtime = 40
            show_obj.status = '5'
            show_obj.airs = 'monday'
            show_obj.startyear = 1987
            show_obj.save_to_db()
            sickgear.showList = [show_obj]
            sickgear.showDict[show_obj.sid_int] = show_obj
            sql_l = []
            ep_id = ep_base * 10000
            for ep in w['episodes']:
                ep_id += 1
                if ep['season'] not in show_obj.sxe_ep_obj:
                    show_obj.sxe_ep_obj[ep['season']] = {}
                show_obj.sxe_ep_obj[ep['season']][ep['episode']] = TVEpisode(show_obj, ep['season'], ep['episode'])
                episode = show_obj.sxe_ep_obj[ep['season']][ep['episode']]
                episode.status = Quality.composite_status(ep['status'], ep['quality'])
                episode.airdate = ep['airdate']
                episode.name = 'nothing'
                episode.epid = ep_id
                episode.show_obj = show_obj
                episode.tvid = show_obj.tvid
                sql_l.append(episode.get_sql())

            if sql_l:
                with db.DBConnection() as sg_db:
                    sg_db.mass_action(sql_l)

            qi = QueueItemAdd(w['show']['indexer'], w['show']['indexerid'], '', None, Quality.NONE,
                              None, None, None, False, False, False, None, None,
                              w['start_wanted'], w['end_wanted'], None, None)
            qi.show_obj = show_obj
            # start tests
            with db.DBConnection() as sg_db:
                tr = qi._get_wanted(sg_db, w['start_wanted'], False)
                self.assertEqual(
                    tr, w['result']['start'].get('count'),
                    msg=f'{w["name"]}: start: got: {tr}, expected: {w["result"]["start"].get("count")}')
                results = sg_db.select('SELECT status, season, episode FROM tv_episodes'
                                       ' WHERE indexer = ? AND showid = ?'
                                       ' ORDER BY season, episode',
                                       [show_obj.tvid, show_obj.prodid])
            for r in results:
                expected = w['result']['start'].get('episodes').get(r['season'], {}).get(r['episode'], None)
                self.assertEqual(
                    r['status'], expected,
                    msg='%s: start %sx%s: got: %s, expected: %s' %
                        (w['name'], r['season'], r['episode'], statusStrings[r['status']], statusStrings[expected]))

            # end tests
            with db.DBConnection() as sg_db:
                tr = qi._get_wanted(sg_db, w['end_wanted'], True)
                self.assertEqual(tr, w['result']['end'].get('count'),
                                 msg=f'{w["name"]}: end: got: {tr}, expected: {w["result"]["end"].get("count")}')
                results = sg_db.select('SELECT status, season, episode FROM tv_episodes'
                                       ' WHERE indexer = ? AND showid = ?'
                                       ' ORDER BY season, episode',
                                       [show_obj.tvid, show_obj.prodid])
            for r in results:
                expected = w['result']['end'].get('episodes').get(r['season'], {}).get(r['episode'], None)
                self.assertEqual(r['status'], expected,
                                 msg='%s: end %sx%s: got: %s, expected: %s' %
                                     (w['name'], r['season'], r['episode'], statusStrings[r['status']],
                                      statusStrings[expected]))


class ShowRefreshTests(test.SickbeardTestDBCase):

    def test_metadata_is_forced_by_a_user_only(self):
        org_xem = sickgear.scene_exceptions.MEMCACHE.get('release_map_xem')
        sickgear.scene_exceptions.MEMCACHE['release_map_xem'] = {1: []}
        # a folder that can not be listed gets the full refresh
        try:
            with mock.patch('sickgear.show_queue.dir_signature', return_value=None), \
                    mock.patch.object(sickgear, 'show_queue_scheduler', create=True):
                for cur_force, cur_scheduled, cur_expect in [
                    # the daily update forces the refresh of each show that it does not update
                    (True, True, False),
                    # a refresh that a user forces writes the metadata files again
                    (True, False, True),
                    (False, True, False),
                    (False, False, False),
                ]:
                    show_obj = mock.Mock(tvid=1, prodid=123, unique_name='Show')
                    QueueItemRefresh(show_obj, force=cur_force, scheduled_update=cur_scheduled).run()
                    show_obj.write_metadata.assert_called_once_with(force=cur_expect)
                    show_obj.refresh_dir.assert_called_once()
        finally:
            if None is org_xem:
                sickgear.scene_exceptions.MEMCACHE.pop('release_map_xem')
            else:
                sickgear.scene_exceptions.MEMCACHE['release_map_xem'] = org_xem

    def test_daily_update_skips_an_unchanged_folder(self):
        org_xem = sickgear.scene_exceptions.MEMCACHE.get('release_map_xem')
        sickgear.scene_exceptions.MEMCACHE['release_map_xem'] = {1: []}
        with db.DBConnection('cache.db') as sg_db:
            sg_db.upsert('lastUpdate', {'time': 7}, {'provider': 'refresh_sig_1:123'})
        try:
            with mock.patch('sickgear.show_queue.dir_signature', return_value=7), \
                    mock.patch('sickgear.show_queue.full_refresh_due', return_value=False), \
                    mock.patch.object(sickgear, 'show_queue_scheduler', create=True) as scheduler:
                for cur_scheduled, cur_kwargs, cur_scan in [
                    (True, {}, False),
                    # an update that changed the episodes of the show
                    (True, {'full_refresh': True}, True),
                    # a refresh by a user
                    (False, {}, True),
                ]:
                    show_obj = mock.Mock(tvid=1, prodid=123, tvid_prodid='1:123', unique_name='Show')
                    QueueItemRefresh(show_obj, force=True, scheduled_update=cur_scheduled, **cur_kwargs).run()
                    self.assertEqual(cur_scan, show_obj.refresh_dir.called)
                    self.assertEqual(cur_scan, show_obj.write_metadata.called)
                    show_obj.populate_cache.assert_called_once()
            self.assertEqual([mock.call('light'), mock.call('full')],
                             scheduler.action.count_daily_update.call_args_list)
        finally:
            if None is org_xem:
                sickgear.scene_exceptions.MEMCACHE.pop('release_map_xem')
            else:
                sickgear.scene_exceptions.MEMCACHE['release_map_xem'] = org_xem


class ShowFolderCaseTests(test.SickbeardTestDBCase):

    def setUp(self):
        super().setUp()
        self.show_obj = TVShow(1, 1, 'en')
        self.show_obj._location = test.SHOWDIR

    def import_table(self, location):
        # the folders of the import page with the show folder stored in the db as location
        with db.DBConnection() as my_db:
            my_db.action('INSERT INTO tv_shows (indexer, indexer_id, show_name, location) VALUES (?,?,?,?)',
                         [1, 1, 'Show', location])
        with mock.patch.object(webserve, 'PageTemplate') as template, \
                mock.patch.object(sickgear, 'ROOT_DIRS', f'0|{test.TESTDIR}'), \
                mock.patch.object(sickgear, 'metadata_provider_dict', {}):
            webserve.AddShows.mass_add_table(mock.MagicMock(), root_dir=test.TESTDIR)
        return {_d['normpath']: _d['added_already'] for _d in template.return_value.dir_list}

    def refresh(self, *locations, prune=0):
        # the locations left in the db, newest episode first, after a refresh where the folder scan finds nothing
        with db.DBConnection() as my_db:
            for number, location in enumerate(locations, 1):
                os.makedirs(os.path.dirname(location), exist_ok=True)
                with open(location, 'w') as media_file:
                    media_file.write('media')
                my_db.action('INSERT INTO tv_episodes (indexer, showid, indexerid, season, episode, name, description,'
                             ' airdate, hasnfo, hastbn, subtitles, status, location)'
                             ' VALUES (1,1,?,1,?,?,?,1,0,0,?,?,?)',
                             [number, number, 'name', '', '',
                              Quality.composite_status(DOWNLOADED, Quality.SDTV), location])
        self.show_obj._prune = prune
        with mock.patch.object(self.show_obj, 'load_episodes_from_dir'), \
                mock.patch.object(TVEpisode, 'specify_episode', test.org_specify_episode), \
                mock.patch('sickgear.scene_numbering.xem_refresh'), \
                mock.patch.object(sickgear, 'SKIP_REMOVED_FILES', 0), \
                mock.patch.object(sickgear, 'TRASH_REMOVE_SHOW', 0):
            self.show_obj.refresh_dir()
        with db.DBConnection() as my_db:
            return [_r['location'] for _r in my_db.select('SELECT location FROM tv_episodes ORDER BY episode DESC')]

    def test_import_hides_the_folder_of_a_show(self):
        folders = self.import_table(test.SHOWDIR)
        self.assertTrue(folders[test.SHOWDIR])
        self.assertFalse(folders[test.FILEDIR])

    def test_import_letter_case(self):
        # the same folder on Windows, another folder elsewhere
        folders = self.import_table(test.SHOWDIR.swapcase())
        self.assertEqual('nt' == os.name, folders[test.SHOWDIR])

    @unittest.skipUnless('nt' == os.name, 'letter case matters in a path')
    def test_refresh_keeps_a_file_in_other_letter_case(self):
        location = os.path.join(test.SHOWDIR, 'one.mkv')
        self.show_obj._location = test.SHOWDIR.swapcase()
        self.assertEqual([location], self.refresh(location))

    @unittest.skipUnless('nt' == os.name, 'letter case matters in a path')
    def test_prune_counts_a_file_in_other_letter_case(self):
        old, new = (os.path.join(test.SHOWDIR, _n) for _n in ('one.mkv', 'two.mkv'))
        self.show_obj._location = test.SHOWDIR.swapcase()
        self.assertEqual([new, ''], self.refresh(old, new, prune=1))
        self.assertEqual([False, True], [os.path.isfile(_f) for _f in (old, new)])

    def test_prune_counts_a_double_episode_file_once(self):
        old, double = (os.path.join(test.SHOWDIR, _n) for _n in ('one.mkv', 'two and three.mkv'))
        self.assertEqual([double, double, old], self.refresh(old, double, double, prune=2))
        self.assertTrue(os.path.isfile(old))

    def test_prune_leaves_a_file_of_a_folder_with_a_longer_name(self):
        # "Show final" starts with "Show", its files stay linked, but are not counted or deleted as files of "Show"
        self.show_obj._location = test.FILEDIR
        inside = os.path.join(test.FILEDIR, 'two.mkv')
        old, new = (os.path.join(test.SHOWDIR, _n) for _n in ('one.mkv', 'three.mkv'))
        self.assertEqual([new, inside, old], self.refresh(old, inside, new, prune=1))
        self.assertTrue(all(os.path.isfile(_f) for _f in (old, inside, new)))


class DailyUpdateEndTests(test.SickbeardTestDBCase):

    def test_end_of_daily_update_is_logged(self):
        from sickgear import show_queue
        queue = show_queue.ShowQueue()
        org_scheduler, org_log = getattr(sickgear, 'update_show_scheduler', None), show_queue.logger.log
        sickgear.update_show_scheduler = mock.Mock(is_running_job=False)
        lines = []
        # only the line of the end, the finish event writes to the DB, which logs too
        show_queue.logger.log = lambda msg, *args, **kwargs: msg.startswith('Daily show update') and lines.append(msg)
        try:
            queue.start_daily_update()
            queue.daily_update_watch.start -= 41 * 60
            for cur_action in [show_queue.ShowQueueActions.UPDATE] * 2 + [show_queue.ShowQueueActions.REFRESH] * 3:
                queue.count_daily_update(cur_action)
            # no line while the daily update is not running
            queue.check_events()
            self.assertEqual([], lines)
            queue.daily_update_running = True
            with mock.patch.object(queue, 'is_show_update_running', return_value=True):
                queue.check_events()
            self.assertEqual([], lines)
            queue.check_events()
            self.assertEqual(['Daily show update finished in 41 minutes: 2 shows updated, 3 refreshed'
                              ' (0 full, 0 with an unchanged folder skipped, 0 weekly full)'], lines)
            self.assertFalse(queue.daily_update_running)
        finally:
            sickgear.update_show_scheduler, show_queue.logger.log = org_scheduler, org_log

    def test_end_of_one_show_task_is_logged(self):
        from sickgear import show_queue
        show_obj = mock.Mock(unique_name='Test Show', release_episodes=mock.Mock(return_value=0))
        org_log = show_queue.logger.log
        lines = []
        show_queue.logger.log = lambda msg, *args, **kwargs: lines.append(msg)
        try:
            for cur_action, cur_scheduled, cur_line in (
                    (show_queue.ShowQueueActions.REFRESH, False, 'Finished refresh of Test Show in 3 seconds'),
                    (show_queue.ShowQueueActions.FORCEUPDATE, False, 'Finished update of Test Show in 3 seconds'),
                    # an item of the daily update is counted, its end is in the one line of the daily update
                    (show_queue.ShowQueueActions.REFRESH, True, None),
                    # other tasks have no line
                    (show_queue.ShowQueueActions.RENAME, False, None)):
                lines.clear()
                item = show_queue.ShowQueueItem(cur_action, show_obj, scheduled_update=cur_scheduled)
                item.watch = Stopwatch()
                item.watch.start -= 3
                with mock.patch.object(sickgear, 'show_queue_scheduler', create=True):
                    item.finish()
                self.assertEqual([cur_line] if cur_line else [], lines, msg=f'{cur_action}')
        finally:
            show_queue.logger.log = org_log


class ImdbRefusedTests(test.SickbeardTestDBCase):

    def test_refused_logs_once_and_stops_asking(self):
        # an IMDb API that refuses requests is one warning a run, the shows after it do not ask
        from sickgear import tv
        from api_imdb import imdb_api
        show_obj = TVShow(1, 1, 'en')
        show_obj._imdbid = 'tt0903747'
        refused = tv.requests.exceptions.HTTPError('403 Client Error: Forbidden for url',
                                                   response=mock.Mock(status_code=403))
        try:
            with mock.patch.object(sickgear, 'USE_IMDB_INFO', True), \
                    mock.patch.object(imdb_api, 'get_url', side_effect=refused) as get_url, \
                    mock.patch.object(tv.logger, 'warning') as warning:
                show_obj.load_imdb_info()
                show_obj.load_imdb_info()
            self.assertEqual(1, warning.call_count)
            self.assertTrue(warning.call_args[0][0].startswith('IMDb info is not available'))
            self.assertEqual(1, get_url.call_count)
        finally:
            TVShow.imdb_refused = False

    def test_graphql_answer(self):
        # one GraphQL answer gives the ratings, akas, show and certificates in the form the old API calls gave
        from sickgear import tv
        # an old id answers with the id it now points to
        title = {'id': 'tt0775431', 'titleText': {'text': 'Show'}, 'titleType': {'id': 'tvMiniSeries'},
                 'releaseYear': {'year': 2008},
                 'runtime': {'seconds': 2880}, 'episodes': {'episodes': {'total': 6}},
                 'genres': {'genres': [{'text': 'Crime'}, {'text': 'Drama'}]},
                 'countriesOfOrigin': {'countries': [{'id': 'US'}]},
                 'ratingsSummary': {'aggregateRating': 9.5, 'voteCount': 100},
                 'akas': {'edges': [{'node': {'text': 'Show AU', 'country': {'id': 'AU'}}}]},
                 'certificates': {'edges': [{'node': {'rating': 'TV-MA', 'country': {'id': 'US'}, 'attributes': []}},
                                            {'node': {'rating': '15', 'country': {'id': 'GB'},
                                                      'attributes': [{'text': 'video'}]}}]}}
        with mock.patch.object(tv.imdbgql.graphql, '_get_response', return_value={'data': {'title': title}}):
            actual_id, ratings, akas, show, certs = TVShow._imdb_graphql('tt1044014')
        self.assertEqual('tt0775431', actual_id)
        self.assertEqual({'rating': 9.5, 'ratingCount': 100}, ratings)
        self.assertEqual({'alternateTitles': [{'title': 'Show AU', 'region': 'AU'}]}, akas)
        self.assertEqual({'title': 'Show', 'year': 2008, 'runningTimes': [{'timeMinutes': 48}],
                          'titleType': 'tvMiniSeries', 'numberOfEpisodes': 6, 'genres': ['Crime', 'Drama'],
                          'origins': ['US']}, show)
        self.assertEqual({'certificates': {'US': [{'certificate': 'TV-MA', 'attributes': None}],
                                           'GB': [{'certificate': '15', 'attributes': ['video']}]}}, certs)
        for cur_title, cur_error in (({'titleText': None}, 'Title not found'),
                                     ({'titleText': {'text': 'Ep'}, 'titleType': {'id': 'tvEpisode'}},
                                      'Title was an episode')):
            with mock.patch.object(tv.imdbgql.graphql, '_get_response', return_value={'data': {'title': cur_title}}), \
                    self.assertRaisesRegex(LookupError, cur_error):
                TVShow._imdb_graphql('tt1')


class ImdbIdLookupTests(unittest.TestCase):

    def test_id_lookup_reads_graphql(self):
        # a show looked up by its IMDb id comes from the GraphQL API, a title IMDb does not have is no result
        import tempfile
        from api_imdb import imdb_api
        from sickgear.indexers.indexer_config import TVINFO_IMDB
        indexer = imdb_api.IMDbIndexer(diskcache_dir=tempfile.mkdtemp())
        indexer.config['cache_search'] = False
        title = {'id': 'tt0903747', 'titleText': {'text': 'Show'}, 'releaseYear': {'year': 2008},
                 'genres': {'genres': [{'text': 'Crime'}]}, 'plot': {'plotText': {'plainText': 'Plot'}},
                 'primaryImage': {'url': 'https://x/p.jpg'}}
        with mock.patch.object(imdb_api.imdbgql.graphql, '_get_response', return_value={'data': {'title': title}}):
            show = indexer._search_show(ids={TVINFO_IMDB: 903747})[0]
        self.assertEqual(('Show', 903747, 2008, ['Crime'], 'Plot', 'https://x/p.jpg'),
                         (show.seriesname, show.id, show.firstaired, show.genre_list, show.overview, show.poster))
        with mock.patch.object(imdb_api.imdbgql.graphql, '_get_response',
                               return_value={'data': {'title': {'titleText': None}}}):
            self.assertEqual([], indexer._search_show(ids={TVINFO_IMDB: 1}))

    def test_name_search_finds_shows_only(self):
        # a film, short or video of a name search is no show
        import tempfile
        from api_imdb import imdb_api
        indexer = imdb_api.IMDbIndexer(diskcache_dir=tempfile.mkdtemp())
        found = [{'title': 'Show', 'year': '2008', 'imdb_id': 'tt0903747', 'type': 'TV series'},
                 {'title': 'Mini', 'year': '2010', 'imdb_id': 'tt0000002', 'type': 'TV mini-series'},
                 {'title': 'Film', 'year': '2019', 'imdb_id': 'tt0000003', 'type': 'feature'},
                 {'title': 'Short', 'year': '2020', 'imdb_id': 'tt0000004', 'type': 'short'}]
        with mock.patch.object(indexer, 'search', return_value=found):
            self.assertEqual(['Show', 'Mini'], [_s.seriesname for _s in indexer._search_show(name='Show')])

    def test_failed_title_search_logged_not_kept(self):
        # a failed search is a warning, and the next search asks again
        import tempfile
        from api_imdb import imdb_api
        indexer = imdb_api.IMDbIndexer(diskcache_dir=tempfile.mkdtemp())
        indexer.config['cache_search'] = True
        imdb = mock.MagicMock()
        imdb.return_value.search_for_title.side_effect = [ValueError('no answer'), [{'title': 'Show'}]]
        with mock.patch.object(imdb_api.imdbpie, 'Imdb', imdb), mock.patch.object(imdb_api.log, 'warning') as warning:
            self.assertEqual([], indexer.search('Show'))
            self.assertEqual([{'title': 'Show'}], indexer.search('Show'))
        self.assertEqual(1, warning.call_count)
        self.assertIn('IMDb title search for Show failed', warning.call_args[0][0])

    def test_failed_person_search_logged_not_kept(self):
        # a failed person search is a warning, and the next search asks again
        import tempfile
        from api_imdb import imdb_api
        indexer = imdb_api.IMDbIndexer(diskcache_dir=tempfile.mkdtemp())
        imdb = mock.MagicMock()
        imdb.return_value.search_for_name.side_effect = [ValueError('no answer'), [{'imdb_id': 'nm0186505',
                                                                                    'name': 'Person'}]]
        with mock.patch.object(imdb_api.imdbpie, 'Imdb', imdb), mock.patch.object(imdb_api.log, 'warning') as warning:
            self.assertEqual([], indexer._search_person(name='Person'))
            self.assertEqual(['Person'], [_p.name for _p in indexer._search_person(name='Person')])
        self.assertEqual(1, warning.call_count)
        self.assertIn('IMDb person search for Person failed', warning.call_args[0][0])


class ImdbPersonTests(unittest.TestCase):

    def test_person_reads_graphql(self):
        # a person comes from the GraphQL person with its tv show credits, a person IMDb does not have is none
        import tempfile
        from api_imdb import imdb_api
        indexer = imdb_api.IMDbIndexer(diskcache_dir=tempfile.mkdtemp())
        with mock.patch.object(indexer, 'get_person_tvshow_filmography', return_value='person') as person:
            self.assertEqual('person', indexer.get_person(186505))
        person.assert_called_once_with(186505)
        with mock.patch.object(indexer, 'get_person_tvshow_filmography',
                               side_effect=imdb_api.IMDbPersonNotFound('not found')):
            self.assertIsNone(indexer.get_person(1))


class StopwatchTests(unittest.TestCase):

    def test_text(self):
        watch = Stopwatch()
        self.assertEqual('0 seconds', watch.text())
        for cur_seconds, cur_text in (
                (1, '1 second'), (3.4, '3 seconds'), (59, '59 seconds'), (60, '1 minute'), (89, '1 minute'),
                (20 * 60, '20 minutes'), (41 * 60 + 20, '41 minutes'), (59 * 60 + 29, '59 minutes'),
                (59 * 60 + 31, '1h'), (60 * 60, '1h'), (61 * 60, '1h 1 min'), (69 * 60, '1h 9 mins'),
                (2 * 3600 + 5, '2h')):
            watch.start = watch.start - cur_seconds
            self.assertEqual(cur_text, watch.text(), msg=f'{cur_seconds}')
            watch.start = watch.start + cur_seconds


if '__main__' == __name__:
    print('==================')
    print('STARTING - SHOW TESTS')
    print('==================')
    print('######################################################################')
    for cur_case in (ShowAddTests, ShowRefreshTests, DailyUpdateEndTests, StopwatchTests):
        suite = unittest.TestLoader().loadTestsFromTestCase(cur_case)
        unittest.TextTestRunner(verbosity=2).run(suite)
