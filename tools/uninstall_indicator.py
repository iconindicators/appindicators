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
Uninstall one or more indicators, including the .desktop, run script, icons,
.config and .cache.

Remove the virtual environment if no further indicators are installed.

Note that any operating system packages installed for the indicator(s) will
still be present.
'''


from . import utils


if __name__ == "__main__":
    parser = (
        utils.get_parser(
            f"Uninstall one or more indicators, from the Python3 virtual "
            f"environment at { utils.VENV_INSTALL } including the "
            ".desktop, run script, icons, .config and .cache.  "
            "If all indicators have been uninstalled, the virtual environment "
            "will also be removed." ) )

    parser.add_argument(
        "indicators",
        nargs = '+',
        help = f"List of indicators to uninstall (separated by spaces)." )

    arguments = parser.parse_args()

    for indicator in arguments.indicators:
        command = (
            f"$(ls -d { utils.VENV_INSTALL }/lib/python3.* | head -1)/"
            f"site-packages/{ indicator }/platform/linux/uninstall.sh && "
            f"python3 -m pip uninstall --yes { indicator } && "
            f"count=$(python3 -m pip --disable-pip-version-check list | "
            f"grep -o \"indicator\" | wc -l) && "
            f"if [ \"$count\" -eq \"0\" ]; "
            f"then rm -f -r { utils.VENV_INSTALL }; fi" )

        result = (
            utils.python_run(
                command,
                utils.VENV_INSTALL ) )
        
        if not utils.print_stdout_stderr_return_code( *result ):
            break
