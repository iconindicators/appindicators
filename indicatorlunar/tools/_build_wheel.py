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
    planets.bsp
    stars.dat
used in astroskyfield.

NOTE: This script will fail quietly on 32 bit; however, the build wheel will
continue without failing.
'''


import gettext
import shutil
import sys

from datetime import date, timedelta
from pathlib import Path

if '../../' not in sys.path:
    sys.path.insert( 0, '../../' )

from indicatorbase.src.indicatorbase import indicatorbase
from tools import utils

# Needed otherwise '_' will be undefined when importing AstroBase.
gettext.install( "indicatorlunar.tools._build_wheel" )
from indicatorlunar.src.indicatorlunar.astrobase import AstroBase


# Location of input (and output) ephemerides.
BASE_DIRECTORY = Path( __file__ ).parent


# The input ephemeris for planets, obtained from
#    https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets
# and must be present in
#    indicatorlunar/tools
IN_BSP = BASE_DIRECTORY / "de442s.bsp"


# The input ephemeris for stars, obtained from
#    https://cdsarc.cds.unistra.fr/ftp/cats/I/239/hip_main.dat
# and must be present in
#    indicatorlunar/tools
HIP_MAIN_DAT = BASE_DIRECTORY / "hip_main.dat"


# Output ephemerides.
EPHEMERIS_PLANETS = BASE_DIRECTORY / "planets.bsp"
EPHEMERIS_STARS = BASE_DIRECTORY / "stars.dat"


def _initialise():
    message = ""
    stdout_, stderr_, return_code = (
        utils.python_run(
            None,
            utils.VENV_BUILD,
            "jplephem" ) )

    if stderr_:
        message = stderr_

    if return_code != 0 and not stderr_:
        # Non-zero return code and stderr is empty,
        # so return the return code.
        message = f"Return code: { return_code }"

    return message


def _create_ephemeris_planets():
    '''
    Create a planet ephemeris for astroskyfield, from today's date,
    ending at 10 (ten) years from today.

    The start date is wound back one month to take into account the Skyfield
    lunar eclipse algorithm.

    References:
        https://github.com/skyfielders/python-skyfield/issues/123
        https://github.com/skyfielders/python-skyfield/issues/531
    '''
    message = ""
    if IN_BSP.is_file():
        years_from_today = 10
        today = date.today()
        start_date = today - timedelta( days = 31 )
        end_date = today.replace( year = today.year + years_from_today )
        date_format = "%Y/%m/%d"

        stdout_, stderr_, return_code = (
            utils.python_run(
                f"python3 -m jplephem excerpt "
                f"{ start_date.strftime( date_format ) } "
                f"{ end_date.strftime( date_format ) } "
                f"{ IN_BSP } { EPHEMERIS_PLANETS }",
                utils.VENV_BUILD ) )

        if stderr_:
            message = stderr_

        if return_code != 0 and not stderr_:
            # Non-zero return code and stderr is empty,
            # so return the return code.
            message = f"Return code: { return_code }"

    else:
        message = f"Cannot locate { IN_BSP }"

    return message


def _create_ephemeris_stars():
    '''
    Create a star ephemeris for astroskyfield.
    '''
    message = ""
    if HIP_MAIN_DAT.is_file():
        content = ""
        hips = [ star[ 1 ] for star in AstroBase.STARS ]
        with open( HIP_MAIN_DAT, 'r', encoding = "utf-8" ) as f:
            for line in f:
                # HIP is located at bytes 9 - 14
                #    http://cdsarc.u-strasbg.fr/ftp/cats/I/239/ReadMe
                hip = int( line[ 9 - 1 : 14 - 1 + 1 ].strip() )
                if hip in hips:
                    content += line

        indicatorbase.IndicatorBase.write_text_file(
            f"{ EPHEMERIS_STARS }",
            content )

    else:
        message = f"Cannot locate { HIP_MAIN_DAT }"

    return message


def build( out_path ):
    '''
    Called by the build wheel process to build planets.bsp and stars.dat used
    by astroskyfield.

    Only do the build if astroskyfield is part of the release; otherwise skip.

    Further, the build will only work on 64 bit (based on current understanding)
    because the package numpy, which is used by
        skyfield to create stars.dat
        jplephem to create planets.bsp
    will not install on 32 bit.

    When running on 32 bit, skip building planets.bsp / stars.dat and return
    an empty message so that the build wheel process continues.
    However, emit a warning to the console!
    '''
    manifest_specific_dot_in = (
        Path.cwd() / "indicatorlunar" / "MANIFESTspecific.in" )

    content = (
        indicatorbase.IndicatorBase.read_text_file( manifest_specific_dot_in ) )

    content = ''.join( content )

    message = ""
    if "exclude src/indicatorlunar/astroskyfield.py" in content:
        if indicatorbase.IndicatorBase.is_64_bit_or_more():
            message = _initialise()
            if not message:
                message = _create_ephemeris_planets()
                if not message:
                    message = _create_ephemeris_stars()
                    if not message:
                        shutil.copy( EPHEMERIS_PLANETS, out_path )
                        shutil.copy( EPHEMERIS_STARS, out_path )

                        base = BASE_DIRECTORY.parent / "src" / "indicatorlunar"
                        EPHEMERIS_PLANETS.rename( base / EPHEMERIS_PLANETS.name )
                        EPHEMERIS_STARS.rename( base / EPHEMERIS_STARS.name )

        else:
            print(
                "\n\nWARNING: THIS IS A 32 BIT OPERATING SYSTEM,\n"
                "NEITHER PLANETS.BSP NOR STARS.DAT HAVE BEEN BUILT!\n\n" )

    return message
