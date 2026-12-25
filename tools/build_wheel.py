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
Build a Python3 .whl and .tar.gz for one or more indicators.

To view the contents of a .whl:
   unzip -l indicatortest-1.0.7-py3-none-any.whl

To view the contents of a .tar.gz:
   tar tf indicatortest-1.0.7.tar.gz
'''


import shutil

from pathlib import Path

from . import utils


if __name__ == "__main__":
    parser = (
        utils.get_parser(
            "Build a Python3 whl/tar.gz for one or more indicators at "
            f"{ utils.RELEASE_DIRECTORY }." ) )

    utils.add_argument_upgrade_venv_to_parser( parser )

    parser.add_argument(
        "tag",
        type = float,
        help = "The GitHub tag of the release for which this whl/tar.gz is built." )

    parser.add_argument(
        "indicators",
        nargs = '+',
        help = "List of indicators to build (separated by spaces)." )

    parser.add_argument(
        "--no-isolation",
        action = "store_true",
        help =
            "If present, the build will NOT require internet access "
            "and will set --upgrade-venv to False." )

    arguments = parser.parse_args()

    modules_to_install = [
        "build",
        "polib",
        utils.get_pygobject(), # Required as functions from indicatorbase are called.
        "setuptools" ] # Required when --no-isolation is in play.

    result = (
        utils.python_run(
            None,
            utils.VENV_BUILD,
            *modules_to_install,
            upgrade_venv =
                False
                if arguments.no_isolation
                else
                arguments.upgrade_venv ) )

    if utils.print_stdout_stderr_return_code( *result ):
        for indicator in arguments.indicators:
            directory_dist = (
                Path( '.' ) /
                utils.RELEASE_DIRECTORY /
                "wheel" /
                ( "dist_" + indicator ) )

            if directory_dist.exists():
                shutil.rmtree( str( directory_dist ) )

            directory_dist.mkdir( parents = True )

            command = (
                "python3 -c \"import tools.utils_build; "
                f"tools.utils_build.package_source( "
                f"\\\"{ indicator }\\\", "
                f"\\\"{ arguments.tag }\\\", "
                f"\\\"{ str( directory_dist ) }\\\" )\"" )

            result = utils.python_run( command, utils.VENV_BUILD )
            if not utils.print_stdout_stderr_return_code( *result ):
                break

            command = (
                "python3 -m build "
                f"{ '--no-isolation ' if arguments.no_isolation else '' }"
                f"--outdir { directory_dist } { directory_dist / indicator }" )

            result = utils.python_run( command, utils.VENV_BUILD )
            if not utils.print_stdout_stderr_return_code( *result ):
                break
