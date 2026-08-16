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


''' Run an indicator from within the source tree. '''


import configparser
import sys

from pathlib import Path

if '../' not in sys.path:
    sys.path.insert( 0, '../' )

from . import utils


if __name__ == "__main__":
    parser = (
        utils.get_parser(
            "Run an indicator from within the source tree.",
            arg_upgrade_venv = True ) )

    parser.add_argument(
        "indicator",
        help = "Indicator to run from within the source tree." )

    arguments = parser.parse_args()

    command = (
        f"if [ ! -f { arguments.indicator }/src/{ arguments.indicator }/indicatorbase.py ]; "
        "then ln -sr indicatorbase/src/indicatorbase/indicatorbase.py "
        f"{ arguments.indicator }/src/{ arguments.indicator }/indicatorbase.py; fi && "
        f"cd { arguments.indicator }/src && "
        f"python3 -m { arguments.indicator }.{ arguments.indicator } && "
        "cd ../.." )

    modules_to_install = [
        f"{ utils.get_pygobject() }" ]

    config_indicator = configparser.ConfigParser()
    config_indicator.read(
        Path( '.' ) / arguments.indicator / "pyprojectspecific.toml" )

    if config_indicator.has_option( "project", "dependencies" ):
        dependencies = config_indicator.get( "project", "dependencies" )
        modules_to_install.extend(
            dependencies.
                replace( '[', '' ).
                replace( ']', '' ).
                replace( '"', '' ).
                replace( '\n', '' ).
                strip().
                split( ',' ) )

    result = (
        utils.python_run(
            command,
            utils.VENV_RUN,
            *modules_to_install,
            upgrade_venv = arguments.upgrade_venv ) )

    utils.print_stdout_stderr_return_code( *result )
