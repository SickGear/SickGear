#!/usr/bin/env python3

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


from __future__ import print_function
import os
import sys

try:
    import autoProcessTV
except ImportError:
    # 0  sys.argv[0] is the name of this script
    print(f'Can\'t import autoProcessTV.py, make sure it\'s in the same folder as {sys.argv[0]}')
    sys.exit(1)


def sab_value(index, env_name):
    # SABnzbd 5.2.0+ passes no arguments, only SAB_* environment variables
    return sys.argv[index] if index < len(sys.argv) else os.environ.get(env_name)


# SABnzbd user script parameters - see: https://sabnzbd.org/wiki/configuration/5.2/scripts/post-processing-scripts
# 1  The final directory of the job (full path)
dir_to_process = sab_value(1, 'SAB_COMPLETE_DIR')
if not dir_to_process:
    print('No folder supplied - is this being called from SABnzbd?')
    sys.exit(1)

autoProcessTV.process_files(
    dir_to_process,
    # 2  The original name of the NZB file
    sab_value(2, 'SAB_FILENAME'),
    # 7  Status of processing. 0 = OK, 1 = Failed verification, 2 = Failed unpack, 3 = 1+2, -1 = Failed post processing
    sab_value(7, 'SAB_PP_STATUS'),
    client='sabnzbd', nzbid=os.environ.get('SAB_NZO_ID')
)
