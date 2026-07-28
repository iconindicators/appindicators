#!/usr/bin/env python3
# -*- coding: utf-8 -*-


# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


'''
Called by the build wheel process to create
    122848-filtered.tar.xz
    countries_gauges.py
'''


import shutil

from pathlib import Path

from . import create_countries_gauges
from . import filter_ticon4


def build( out_path ):
    '''
    Called by the build wheel process to filter the TICON-4 tidal constituent
    data and create a list of countries and tide gauges.
    '''
    output_file_tar = Path( filter_ticon4.run() )
    output_file = Path ( create_countries_gauges.run() )

    shutil.copy( output_file_tar, out_path )
    shutil.copy( output_file, out_path )

    base = Path( __file__ ).parent.parent / "src" / "indicatortide"
    output_file_tar.rename( base / output_file_tar.name )
    output_file.rename( base / output_file.name )

    return ""
