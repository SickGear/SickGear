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

import os.path

import sickgear
from . import logger, processTV
from .scheduler import Job


class MediaProcess(Job):
    def __init__(self):
        super(MediaProcess, self).__init__(self.job_run, kwargs={})

    @staticmethod
    def is_enabled():
        return sickgear.PROCESS_AUTOMATICALLY

    def job_run(self):
        # type: (...) -> bool
        """
        :return: False when there was no file to process, the line of the run then goes to debug
        """
        return bool(self.is_enabled() and self._main())

    @staticmethod
    def _main():

        if not os.path.isdir(sickgear.TV_DOWNLOAD_DIR):
            logger.error(f'Automatic media processing attempted but dir {sickgear.TV_DOWNLOAD_DIR} doesn\'t exist')
            return

        if not os.path.isabs(sickgear.TV_DOWNLOAD_DIR):
            logger.error('Automatic media processing attempted but dir %s is relative '
                         '(and probably not what you really want to process)' % sickgear.TV_DOWNLOAD_DIR)
            return

        processor = processTV.ProcessTVShow(None, is_basedir=True, scheduled=True)
        processor.process_dir(sickgear.TV_DOWNLOAD_DIR)
        return bool(processor.files_passed or processor.files_failed)
