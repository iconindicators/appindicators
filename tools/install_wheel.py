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
Install a wheel, for one or more indicators, from the release directory
to the Python3 virtual environment at $HOME/.local/venv_indicators
then run install.sh from the indicator's platform/linux directory.
'''


from . import utils


if __name__ == "__main__":
    parser = (
        utils.get_parser(
            f"Install a Python3 wheel for one or more indicators from "
            f"{ utils.RELEASE_DIRECTORY } into the Python3 virtual environment "
            f"{ utils.VENV_INSTALL } and copy across the .desktop, run script "
            "and icons." ) )

    utils.add_argument_upgrade_venv_to_parser( parser )

    parser.add_argument(
        "indicators",
        nargs = '+',
        help = "List of indicators to install (separated by spaces)." )

    parser.add_argument(
        "--no-deps",
        action = "store_true",
        help =
            "If present, the install will NOT update dependencies (no need for "
            "internet access) and will set --upgrade-venv to False." )

    arguments = parser.parse_args()

    modules_to_install = [
        utils.get_pygobject() ]

    for indicator in arguments.indicators:
        command = (
            f"python3 -m pip install --ignore-installed "
            f"{ '--no-deps ' if arguments.no_deps else ( '--upgrade ' if arguments.upgrade_venv else '' ) }"
            f"$(ls -d { utils.RELEASE_DIRECTORY }/wheel/dist_{ indicator }/{ indicator }*.whl | head -1) && "
            f"$(ls -d { utils.VENV_INSTALL }/lib/python3.* | head -1)/"
            f"site-packages/{ indicator }/platform/linux/install.sh "
            f"{ utils.VENV_INSTALL }" )

        stdout_, stderr_, return_code = (
            utils.python_run(
                command,
                utils.VENV_INSTALL,
                *modules_to_install ) )

        if not utils.print_stdout_stderr_return_code( stdout_, stderr_, return_code ):
            break
