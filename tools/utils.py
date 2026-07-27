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


''' Functions common to tools. '''


import argparse
import configparser
import re
import sys

from pathlib import Path

if "../" not in sys.path:
    sys.path.insert( 0, "../" )

from indicatorbase.src.indicatorbase import indicatorbase


# The directory of a .whl release.
RELEASE_DIRECTORY = "release"

# The virtual environment used when building the wheel et al.
VENV_BUILD = "venv_build"


# The virtual environment used when running an indicator.
VENV_RUN = "venv_run"


# The virtual environment into which indicators are installed.
VENV_INSTALL = "$HOME/.local/venv_indicators"


def is_debian11_or_debian12():
    '''
    Return True if running on
        Debian 11,
        Debian 12.

    False otherwise.
    '''
    etc_os_release = indicatorbase.IndicatorBase.get_etc_os_release()
    return (
        'ID=debian' in etc_os_release
        and (
            'VERSION_ID="11"' in etc_os_release
            or
            'VERSION_ID="12"' in etc_os_release ) )


def is_ubuntu2004_or_is_ubuntu2204_or_ubuntu2404():
    '''
    Return True if running on
        Ubuntu 20.04,
        Ubuntu 22.04,
        Ubuntu 24.04,
        or a derivative distribution.

    False otherwise.
    '''
    etc_os_release = indicatorbase.IndicatorBase.get_etc_os_release()

    is_ubuntu = (
        'ID=ubuntu' in etc_os_release
        and (
            'VERSION_ID="20.04"' in etc_os_release
            or
            'VERSION_ID="22.04"' in etc_os_release
            or
            'VERSION_ID="24.04"' in etc_os_release ) )

    # Linux Mint is different to all other Ubuntu derivatives.
    is_linux_mint = (
        'ID=linuxmint' in etc_os_release
        and (
            'UBUNTU_CODENAME=focal' in etc_os_release
            or
            'UBUNTU_CODENAME=jammy' in etc_os_release
            or
            'UBUNTU_CODENAME=noble' in etc_os_release ) )

    return is_ubuntu or is_linux_mint


def get_pygobject():
    '''
    PyGObject is required for running an indicator.

    On Debian based distributions, the most recent version of PyGObject
    requires libgirepository-2.0-dev, which is only available on
    Ubuntu 24.04+ and Debian 13+.

    For Debian 11/12 and Ubuntu 20.04/22.04/24.04, PyGObject must be pinned
    to version 3.50.1.

    This issue came to light through
        https://github.com/beeware/toga/issues/3143
        https://gitlab.gnome.org/GNOME/pygobject/-/blob/main/NEWS
    '''
    pygobject_needs_to_be_pinned = (
        is_debian11_or_debian12()
        or
        is_ubuntu2004_or_is_ubuntu2204_or_ubuntu2404() )

    if pygobject_needs_to_be_pinned:
        # Escape the < otherwise it will be interpreted as a redirect.
        pygobject = r"PyGObject\<=3.50.1"

    else:
        pygobject = "PyGObject"

    return pygobject


def python_run(
    command,
    venv_directory,
    *modules_to_install ):
    '''
    Creates the Python3 virtual environment, installs modules, runs the Python3
    command and returns stdout, stderr and the return code as a tuple.

    If the Python3 virtual environment is not present, it will be created.

    Modules are installed (if not present) but NEVER upgraded; ensures that
    if PyPI is slow or non-responsive, the command is executed (reasonably)
    quickly (when all modules are already present).

    The command may be None (useful if just wanting to install modules).
    '''
    venv_directory_ = venv_directory
    if "$HOME" in venv_directory_:
        venv_directory_ = (
            Path( venv_directory_.replace( "$HOME", '~' ) ).expanduser() )

    stdout_ = None
    stderr_ = None
    return_code = 0

    if not Path( venv_directory_ ).is_dir():
        command_ = f"python3 -m venv { venv_directory }"

        print( f"\n\nExecuting command:\n\t{ command_ }\n\n" )

        stdout_, stderr_, return_code = (
            indicatorbase.IndicatorBase.process_run(
                command_ ) )

    if return_code == 0:
        command_ = (
            f". { venv_directory }/bin/activate && "
            f"python3 -m pip install { ' '.join( modules_to_install ) }" )

        if command:
            command_ += f" && { command }"

        print( f"\n\nExecuting command:\n\t{ command_ }\n\n" )

        stdout_, stderr_, return_code = (
            indicatorbase.IndicatorBase.process_run(
                command_ ) )

    return stdout_, stderr_, return_code


def print_stdout_stderr_return_code(
    stdout_,
    stderr_,
    return_code ):
    '''
    Print non-empty stdout/stderr, along with the (non-zero) return code.

    Return True if the return code is 0; False otherwise.
    '''
    if stdout_:
        print( f"\n\nstdout:\n{ stdout_ }" )

    if stderr_:
        print( f"\n\nstderr:\n{ stderr_ }" )

    if return_code != 0:
        print( f"\n\nReturn code: { return_code }" )

    return return_code == 0


def _get_parser(
    description,
    formatter_class = argparse.ArgumentDefaultsHelpFormatter ):
    '''
    Create an argument parser, setting:
        The program name without the .py extension.
        The usage using including the -m parameter for module.
    '''

    # The module (file) name, without the .py extension.
    module = sys.argv[ 0 ].split( '/' )[ -1 ].split( '.' )[ 0 ]

    return (
        argparse.ArgumentParser(
            prog = module,
            usage = f"python3 -m { module } [options]",
            description = description,
            formatter_class = formatter_class ) )


def get_arguments(
    description,
    argument_names,
    argument_helps = None,
    argument_nargs = None,
    formatter_class = argparse.ArgumentDefaultsHelpFormatter ):
    '''
    Creates an argument parser from a tuple of argument names and returns the
    result of parsing the arguments.

    Associated help and nargs may also be provided as tuples,
    the same length of the arguments.
    '''
    if argument_helps is None:
        argument_helps = { }

    if argument_nargs is None:
        argument_nargs = { }

    parser = _get_parser( description, formatter_class )

    for argument_name in argument_names:
        parser.add_argument(
            argument_name,
            help = argument_helps.get( argument_name ),
            nargs = argument_nargs.get( argument_name ) )

    return parser.parse_args()


def get_indicators_to_process(
    positional_arguments_names,
    positional_arguments_helps,
    description,
    last_word ):
    '''
    If the positional arguments are both None, returns the list of indicators
    on the command line.

    If the positional arguments are both not None, they must be tuples of the
    same length.  The parsed arguments are returned, one of which is the
    `indicators` specified on the command line and the other positional
    arguments are available as they have been named by the caller.
    '''
    argument_names = [ "indicators" ]

    argument_helps = {
        "indicators" :
            f"List of indicators { last_word } (separated by spaces)." }

    argument_nargs = {
        "indicators" :
            "+" }

    positional_arguments_present = (
        positional_arguments_names
        and
        positional_arguments_helps )

    if positional_arguments_present:
        argument_names = (
            tuple(
                list( positional_arguments_names ) + argument_names ) )

        argument_helps.update(
            dict(
                zip(
                    positional_arguments_names,
                    positional_arguments_helps ) ) )

    return_value = (
        get_arguments(
            description,
            tuple( argument_names ),
            argument_helps,
            argument_nargs ) )

    if not positional_arguments_present:
        return_value = return_value.indicators

    return return_value


def get_pyprojectbase_toml_config():
    pyprojectbase_toml = Path.cwd() / "indicatorbase" / "pyprojectbase.toml"
    config = configparser.ConfigParser()
    config.read( pyprojectbase_toml )
    return config


def get_project_url_homepage():
    return (
        get_pyprojectbase_toml_config().get(
            "project.urls", "homepage" ).replace( "\"", '' ).strip() )


def get_pyproject_toml_authors(
    pyproject_toml_config ):
    '''
    Return the authors (and emails if present) from the config of a
    pyproject.toml file
    '''
    authors = (
        pyproject_toml_config.get( "project", "authors" )
        .replace( '[', '' )
        .replace( ']', '' )
        .replace( '{', '' )
        .replace( '},', '' )
        .replace( '}', '' )
        .strip() )

    names_emails = [ ]
    for line in authors.split( '\n' ):
        line_ = line.split( '=' )
        if "name" in line and "email" in line:
            name = line_[ 1 ].split( '\"' )[ 1 ]
            email = line_[ 2 ].split( '\"' )[ 1 ]
            names_emails.append( ( name, email ) )

        elif "name" in line:
            name = line_[ 1 ].split( '\"' )[ 1 ]
            names_emails.append( ( name, "" ) )

        elif "email" in line:
            email = line_[ 1 ].split( '\"' )[ 1 ]
            names_emails.append( ( "", email ) )

    return tuple( names_emails )


def get_name_categories_comments_from_indicator(
    indicator,
    directory_indicator ):
    '''
    Read from the indicator's main .py file and return as a tuple:
        Indicator name in human readable form
        The categories
        The comments
    '''

    def parse( line ):
        return line.split( '\"' )[ 1 ].replace( '\"', '' ).strip()


    indicator_source = (
        Path( '.' ) /
        directory_indicator /
        "src" /
        indicator /
        ( indicator + ".py" ) )

    name = ""
    categories = ""
    comments = ""
    message = ""
    lines = indicatorbase.IndicatorBase.read_text_file( indicator_source )
    for line in lines:
        if re.search( r"INDICATOR_NAME_HUMAN_READABLE = _\( ", line ):
            name = parse( line )

        if re.search( r"INDICATOR_CATEGORIES = ", line ):
            categories = parse( line )

        if re.search( r"comments = _\(", line ):
            comments = parse( line )

    if name == "":
        message += f"ERROR: Unable to obtain 'indicator_name' from \n\t{ indicator_source }\n"

    if categories == "":
        message += f"ERROR: Unable to obtain 'categories' from \n\t{ indicator_source }\n"

    if comments == "":
        message += f"ERROR: Unable to obtain 'comments' from the constructor of\n\t{ indicator_source }\n"

    return name, categories, comments, message
