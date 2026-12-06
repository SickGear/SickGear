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
import threading

import sickgear
from exceptions_helper import ex
# import pushalot
# import api_trakt
from . import emby, kodi, plex, xbmc, \
    nmj, nmjv2, pushbullet, pushover, pytivo, synoindex, synologynotifier, \
    discord, emailnotify, libnotify, growl, ntfy, prowl, slack, telegram
from .. import logger

# the queue of shows for a library update is used by media processing and the show queue, each in its own thread
_library_lock = threading.Lock()


class NotifierFactory(object):

    def __init__(self):
        self.notifiers = dict(
            # home theater / nas
            EMBY=emby.EmbyNotifier,
            KODI=kodi.KodiNotifier,
            PLEX=plex.PLEXNotifier,
            # ### XBMC=xbmc.XBMCNotifier,
            NMJ=nmj.NMJNotifier,
            NMJV2=nmjv2.NMJv2Notifier,
            SYNOINDEX=synoindex.SynoIndexNotifier,
            SYNOLOGY=synologynotifier.SynologyNotifier,
            PYTIVO=pytivo.PyTivoNotifier,

            # devices,
            # PUSHALOT=pushalot.PushalotNotifier,
            PUSHBULLET=pushbullet.PushbulletNotifier,
            PUSHOVER=pushover.PushoverNotifier,
            GROWL=growl.GrowlNotifier,
            PROWL=prowl.ProwlNotifier,
            LIBNOTIFY=libnotify.LibnotifyNotifier,

            # social
            SLACK=slack.SlackNotifier,
            DISCORD=discord.DiscordNotifier,
            TELEGRAM=telegram.TelegramNotifier,
            NTFY=ntfy.NtfyNotifier,
            EMAIL=emailnotify.EmailNotifier,
        )

    @property
    def enabled(self):
        """
        Generator to yield iterable IDs for enabled notifiers
        :return: ID String
        :rtype: String
        """
        for n in filter(lambda v: v.is_enabled(), list(self.notifiers.values())):
            yield n.id()

    @property
    def enabled_onsnatch(self):
        for n in filter(lambda v: v.is_enabled() and v.is_enabled_onsnatch(), list(self.notifiers.values())):
            yield n.id()

    @property
    def enabled_ondownload(self):
        for n in filter(lambda v: v.is_enabled() and v.is_enabled_ondownload(), list(self.notifiers.values())):
            yield n.id()

    @property
    def enabled_onsubtitledownload(self):
        for n in filter(lambda v: v.is_enabled() and v.is_enabled_onsubtitledownload(), list(self.notifiers.values())):
            yield n.id()

    @property
    def enabled_library(self):
        for n in filter(lambda v: v.is_enabled() and v.is_enabled_library(), list(self.notifiers.values())):
            yield n.id()

    def get(self, nid):
        """
        Get a notifier instance
        :param nid: Notified ID
        :type nid: String
        :return: Notifier instance
        :rtype: Notifier
        """
        return self.notifiers[nid]()

    def get_enabled(self, kind=None):
        """
        Generator to yield iterable notifier instance(s) that are either enabled or enabled for requested actions
        :param kind: Action
        :type kind: String
        :return: Notifier instance
        :rtype: Notifier
        """
        for n in getattr(self, f'enabled{"" if None is kind else f"_{kind}"}'):
            yield self.get(n)


def notify_snatch(ep_obj):
    for n in NotifierFactory().get_enabled('onsnatch'):
        n.notify_snatch(ep_obj)


def notify_download(ep_obj):
    for n in NotifierFactory().get_enabled('ondownload'):
        n.notify_download(ep_obj)


def notify_subtitle_download(ep_obj, lang):
    for n in NotifierFactory().get_enabled('onsubtitledownload'):
        n.notify_subtitle_download(ep_obj, lang)


def notify_git_update(new_version=''):
    if sickgear.NOTIFY_ON_UPDATE:
        for n in NotifierFactory().get_enabled():
            n.notify_git_update(new_version)


def notify_update_library(ep_obj, flush_q=False, include_online=True):
    """
    Emby, Kodi and Plex update a show or the library it is in, so their calls wait in a queue of shows, one call for a
    show however many of its episodes changed, and go at a flush, as the end of a media process run or of a show
    update; a notifier of each file, as synoindex, is called at once

    :param ep_obj: the episode that changed, None at a flush
    :param flush_q: send the calls of the queued shows
    :param include_online: False to leave out notifiers derived from online services
    """
    by_show = (emby.EmbyNotifier, kodi.KodiNotifier, plex.PLEXNotifier)
    if not flush_q:
        for n in NotifierFactory().get_enabled('library'):
            if isinstance(n, by_show):
                with _library_lock:
                    sickgear.QUEUE_UPDATE_LIBRARY[ep_obj.show_obj.tvid_prodid] = ep_obj.show_obj
            else:
                n.update_library(show_obj=ep_obj.show_obj, show_name=ep_obj.show_obj.name, ep_obj=ep_obj,
                                 include_online=include_online)
        return

    # the queue is taken out under the lock and sent outside it, a show queued while this sends goes at the next flush
    with _library_lock:
        if not sickgear.QUEUE_UPDATE_LIBRARY:
            return
        queue, sickgear.QUEUE_UPDATE_LIBRARY = sickgear.QUEUE_UPDATE_LIBRARY, {}

    for n in NotifierFactory().get_enabled('library'):
        if not isinstance(n, by_show):
            continue
        folders = set()
        for cur_show_obj in queue.values():
            location = cur_show_obj._location or ''
            if isinstance(n, plex.PLEXNotifier):
                # Plex refreshes the library sections of a folder, one call for the shows of one parent folder
                folder = os.path.normcase(os.path.dirname(os.path.normpath(location)))
                if folder in folders:
                    continue
                folders.add(folder)
            try:
                n.update_library(show_obj=cur_show_obj, show_name=cur_show_obj.name, location=location)
            except (BaseException, Exception) as e:
                logger.error(f'Library update of {cur_show_obj.unique_name} failed: {ex(e)}')
