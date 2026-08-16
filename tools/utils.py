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


# The directory containing all indicator builds/releases.
RELEASE_DIRECTORY = "release"


# The virtual environment used when building the wheel et al.
VENV_BUILD = "venv_build"


# The virtual environment used when running an indicator (in development).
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
    *modules_to_install,
    upgrade_venv = False ):
    '''
    Creates the Python3 virtual environment (if doesn't already exist),
    installs modules (if not already installed), then runs the Python3 command
    and returns stdout, stderr and a return code as a tuple.

    Set the command to None if wanting to only install modules.

    Modules are installed if not present, but are not upgraded.  This ensures
    that if, for example, PyPI is slow or non-responsive, the command is
    executed (when all modules are already present) without having to wait for
    a timeout.

    To force the upgrade of installed modules, set upgrade_venv to True.
    '''
    venv_directory_ = venv_directory
    if "$HOME" in venv_directory_:
        venv_directory_ = (
            Path( venv_directory_.replace( "$HOME", '~' ) ).expanduser() )

    command_ = f". { venv_directory_ }/bin/activate"

    if modules_to_install:
        command_ += (
            " && python3 -m pip install"
            f"{ ' --upgrade' if upgrade_venv else '' } "
            f"{ ' '.join( modules_to_install ) }" )

    if command:
        command_ = f"{ command_ } && { command }"

    if not Path( venv_directory_ ).is_dir():
        command_ = f"python3 -m venv { venv_directory_ } && { command_ }"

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


def get_parser(
    description,
    arg_upgrade_venv = False ):
    '''
    Create an argument parser:
        The program name is the source file name without the .py extension.
        The usage includes the -m parameter for module.

    If arg_upgrade_venv is True, the optional argument --upgrade-venv will be
    added to the argument parser (a boolean with default value of True).
    If the caller subsequently calls python_run(), the value of --upgrade-venv
    can be passed as the value for the parameter upgrade_venv.
    '''
    module = sys.argv[ 0 ].split( '/' )[ -1 ].split( '.' )[ 0 ]

    parser = (
        argparse.ArgumentParser(
            prog = module,
            usage = f"python3 -m { module } [options]",
            description = description,
            formatter_class = argparse.ArgumentDefaultsHelpFormatter ) )

    if arg_upgrade_venv:
        parser.add_argument(
            "--upgrade-venv",
            action = "store_true",
            help = "If present, the venv's modules will be upgraded." )

    return parser


def get_pyprojectbase_toml_config():
    '''
    Return the pyproject.toml in a ConfigParser object.
    '''
    pyprojectbase_toml = Path.cwd() / "indicatorbase" / "pyprojectbase.toml"
    config = configparser.ConfigParser()
    config.read( pyprojectbase_toml )
    return config


def get_project_url_homepage():
    '''
    Return the homepage URL from pyproject.toml project.urls.
    '''
    return (
        get_pyprojectbase_toml_config().get(
            "project.urls",
            "homepage" ).replace( "\"", '' ).strip() )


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
