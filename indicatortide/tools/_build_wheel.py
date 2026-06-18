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


def copy_file_to_release_and_move_to_source( file_, out_path ):
    '''
    Place the generated files must in the release directory for inclusion in
    the wheel.

    Also place the generated files in the same directory as the indicator so
    that the indicator will run in development.
    '''
    shutil.copy( file_, out_path )

    file_name = Path( file_ ).name
    directory = Path( file_ ).parent.parent

    Path( file_ ).rename(
        Path( directory ) / "src" / "indicatortide" / file_name )


def build( out_path ):
    output_file_tar = filter_ticon4.run()
    output_file = create_countries_gauges.run()
    copy_file_to_release_and_move_to_source( output_file_tar, out_path )
    copy_file_to_release_and_move_to_source( output_file, out_path )

    return ""
