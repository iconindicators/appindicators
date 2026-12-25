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


''' Run Pylint, with several checks disabled. '''


from pathlib import Path

from . import utils


if __name__ == "__main__":

    # Ignore the following files and directories.
    ignore = [
        ".git",
        ".settings",
        "__pycache__",
        "astroskyfield.py",
        "release",
        "venv_build",
        "venv_run" ]

    # Ignore indicatorbase.py symbolic links.
    ignore_paths = [
        f".*/{ file.relative_to( Path.cwd() ) }"
        for file in Path.cwd().rglob( "indicatorbase.py" )
        if file.is_file() and file.is_symlink() ]

    pylint_disabled_checks = (
        "--disable=attribute-defined-outside-init "
        "--disable=fixme "
        "--disable=line-too-long "
        "--disable=no-name-in-module "
        "--disable=relative-beyond-top-level "
        "--disable=too-few-public-methods "
        "--disable=too-many-arguments "
        "--disable=too-many-instance-attributes "
        "--disable=too-many-lines "
        "--disable=too-many-locals "
        "--disable=too-many-positional-arguments "
        "--disable=too-many-public-methods "
        "--disable=too-many-statements "
        "--disable=undefined-variable "
        "--disable=unused-argument "
        "--disable=unused-variable "
        "--disable=wrong-import-position" )

    command_pylint = (
        "python3 -m pylint "
        "--recursive=y "
        f"--ignore={ ','.join( ignore ) } "
        f"--ignore-paths={ ','.join( ignore_paths ) } "
        "--output=pylint.txt " 
        f"{ pylint_disabled_checks } "
        f"../{ Path.cwd().parts[ -1 ] }" )

    command_sort = (
        "sort "
        "--output=pylint.txt "
        "-t ':' "
        "--key=4,4 --key=1,1 --key=2,2n "
        "pylint.txt" )

    command = f"{ command_pylint } ; { command_sort }" # Must be ; not && otherwise will stop.

    parser = utils.get_parser( "Run pylint over the source tree." )

    utils.add_argument_upgrade_venv_to_parser( parser )

    arguments = parser.parse_args()

    modules_to_install = [
        "pylint" ]

    result = (
        utils.python_run(
            command,
            utils.VENV_BUILD,
            *modules_to_install,
            upgrade_venv = arguments.upgrade_venv ) )

    utils.print_stdout_stderr_return_code( *result )
