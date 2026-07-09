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
Create the README.md for the project or an indicator.

References:
    https://pygobject.gnome.org/getting_started.html
    https://stackoverflow.com/q/70508775/2156453
    https://stackoverflow.com/q/60779139/2156453
    https://stackoverflow.com/a/61164149/2156453
'''


import datetime
import re
import sys

from enum import auto, Enum
from pathlib import Path

if "../" not in sys.path:
    sys.path.insert( 0, "../" )

from indicatorbase.src.indicatorbase import indicatorbase

from . import utils


_URL_GNOME_EXTENSION = (
    "https://extensions.gnome.org/extension/615/appindicator-support" )


class OperatingSystem( Enum ):
    ''' Supported operating systems. '''
    DEBIAN_12 = auto()
    DEBIAN_13 = auto()
    FEDORA_43 = auto()
    FEDORA_44 = auto()
    KUBUNTU_2404 = auto()
    KUBUNTU_2604 = auto()
    LINUX_MINT_CINNAMON_21 = auto()
    LINUX_MINT_CINNAMON_22 = auto()
    LUBUNTU_2404 = auto()
    LUBUNTU_2604 = auto()
    MANJARO_26_GNOME = auto()
    OPENSUSE_TUMBLEWEED = auto()
    UBUNTU_2204 = auto()
    UBUNTU_2404 = auto()
    UBUNTU_2604 = auto()
    UBUNTU_BUDGIE_2404 = auto()
    UBUNTU_BUDGIE_2604 = auto()
    UBUNTU_CINNAMON_2604 = auto()
    UBUNTU_MATE_2404 = auto()
    UBUNTU_UNITY_2404 = auto()
    XUBUNTU_2404 = auto()
    XUBUNTU_2604 = auto()


OPERATING_SYSTEMS_DEBIAN_BASED = {
    OperatingSystem.DEBIAN_12,
    OperatingSystem.DEBIAN_13,
    OperatingSystem.KUBUNTU_2404,
    OperatingSystem.KUBUNTU_2604,
    OperatingSystem.LINUX_MINT_CINNAMON_21,
    OperatingSystem.LINUX_MINT_CINNAMON_22,
    OperatingSystem.LUBUNTU_2404,
    OperatingSystem.LUBUNTU_2604,
    OperatingSystem.UBUNTU_2204,
    OperatingSystem.UBUNTU_2404,
    OperatingSystem.UBUNTU_2604,
    OperatingSystem.UBUNTU_BUDGIE_2404,
    OperatingSystem.UBUNTU_BUDGIE_2604,
    OperatingSystem.UBUNTU_CINNAMON_2604,
    OperatingSystem.UBUNTU_MATE_2404,
    OperatingSystem.UBUNTU_UNITY_2404,
    OperatingSystem.XUBUNTU_2404,
    OperatingSystem.XUBUNTU_2604 }


OPERATING_SYSTEMS_FEDORA_BASED = {
    OperatingSystem.FEDORA_43,
    OperatingSystem.FEDORA_44 }


OPERATING_SYSTEMS_MANJARO_BASED = {
    OperatingSystem.MANJARO_26_GNOME }


OPERATING_SYSTEMS_OPENSUSE_BASED = {
    OperatingSystem.OPENSUSE_TUMBLEWEED }


class IndicatorName( Enum ):
    ''' Indicators. '''
    INDICATORFORTUNE = auto()
    INDICATORLUNAR = auto()
    INDICATORONTHISDAY = auto()
    INDICATORPPADOWNLOADSTATISTICS = auto()
    INDICATORPUNYCODE = auto()
    INDICATORSCRIPTRUNNER = auto()
    INDICATORSTARDATE = auto()
    INDICATORTEST = auto()
    INDICATORTIDE = auto()
    INDICATORVIRTUALBOX = auto()


def _is_indicator(
    indicator,
    *indicators ):

    return { IndicatorName[ indicator.upper() ] }.issubset( { *indicators } )


def _is_operating_system(
    operating_system,
    *operating_systems ):

    return { operating_system }.issubset( { *operating_systems } )


def _get_indicator_names_sans_current(
    indicator ):

    indicator_as_enum = IndicatorName[ indicator.upper() ]

    indicators = [ ]
    for indicator_name in IndicatorName:
        if indicator_name == indicator_as_enum:
            continue

        indicators.append( indicator_name.name.lower() )

    return indicators


def _get_indicator_comments(
    indicator ):

    pattern_tag = re.compile( r".*comments = _\(.*" )
    filename = indicator + '/src/' + indicator + '/' + indicator + ".py"
    lines = indicatorbase.IndicatorBase.read_text_file( filename )
    comments = ""
    for line in lines:
        matches = pattern_tag.search( line )
        if matches:
            # Remove \n and drop ending.
            comments = matches.group().split( "\"" )[ 1 ].replace( '\\n', ' ' )[ 0 : -1 ]

            # Lower case leading character.
            comments = comments[ 0 ].lower() + comments[ 1 : ]

            break

    return comments


def _get_introduction_project(
        project_url ):

    content = (
        "AppIndicators for Ubuntu et al\n"
        "------------------------------\n\n"

        "This project contains application indicators written in `Python3` "
        "for `Debian`, `Fedora`, `Manjaro`, `openSUSE Tumbleweed`, `Ubuntu` "
        "and theoretically, any platform which supports the "
        "`AyatanaAppIndicator3` / `AppIndicator3` library.\n\n"
        "For more details, including how to install, see below:\n" )

    for indicator in IndicatorName:
        indicator_ = indicator.name.lower()
        link = indicator_
        url = f"{ project_url }/blob/main/{ indicator_ }/README.md"
        description = _get_indicator_comments( indicator_ )
        content += f"- [{ link }]({ url }) { description }.\n"

    content += "\n\n"

    return content


def _get_introduction_indicator(
    indicator ):

    introduction = (
        f"{ indicator }\n"
        "---\n\n" )

    comments = _get_indicator_comments( indicator )

    introduction += f"`{ indicator }` { comments }."

    # Manjaro and openSUSE Tumbleweed do not contain the 'calendar' package.
    #
    # Therefore:
    #   indicatoronthisday is unsupported on Manjaro/openSUSE.
    #
    #   indicatortest uses the 'calendar' package, but test specific test is
    #   hidden on openSUSE/Manjaro so no need to flag to the user.
    if _is_indicator( indicator, IndicatorName.INDICATORONTHISDAY ):
        introduction += (
            "\n\nNote that `Manjaro` and `openSUSE Tumbleweed` are unsupported "
            "as these distrubutions do not contain the `calendar` package." )

    # indicatortide depends upon pandas and numpy which pip no longer supports
    # by direct installation and instead does a local compilation.
    if _is_indicator( indicator, IndicatorName.INDICATORTIDE ):
        introduction += (
            "\n\nNote that installing on 32 bit requires additional operating "
            "system packages; refer to the end of the `Installation / Updating`"
            " section." )

    introduction += "\n\n"

    return introduction


def _get_install_uninstall(
    indicator,
    version,
    tag,
    project_url_homepage,
    content_heading,
    content_install_uninstall_operating_system_packages,
    install_uninstall_command_debian,
    install_uninstall_command_fedora,
    install_uninstall_command_manjaro,
    install_uninstall_command_opensuse,
    get_python_virtual_environment_install_uninstall_function,
    get_extension_install_uninstall_function,
    get_additional_install_uninstall_function ):

    operating_system_to_content = { }
    for operating_system in OperatingSystem:
        if (
            _is_indicator( indicator, IndicatorName.INDICATORONTHISDAY )
            and
            _is_operating_system(
                operating_system,
                OperatingSystem.MANJARO_26_GNOME,
                OperatingSystem.OPENSUSE_TUMBLEWEED ) ):

            continue

        if _is_operating_system( operating_system, *OPERATING_SYSTEMS_DEBIAN_BASED ):
            install_uninstall_command = install_uninstall_command_debian
            _get_operating_system_packages_function = _get_operating_system_packages_debian

        elif _is_operating_system( operating_system, *OPERATING_SYSTEMS_FEDORA_BASED ):
            install_uninstall_command = install_uninstall_command_fedora
            _get_operating_system_packages_function = _get_operating_system_packages_fedora

        elif _is_operating_system( operating_system, *OPERATING_SYSTEMS_MANJARO_BASED ):
            install_uninstall_command = install_uninstall_command_manjaro
            _get_operating_system_packages_function = _get_operating_system_packages_manjaro

        elif _is_operating_system( operating_system, *OPERATING_SYSTEMS_OPENSUSE_BASED ):
            install_uninstall_command = install_uninstall_command_opensuse
            _get_operating_system_packages_function = _get_operating_system_packages_opensuse

        else:
            raise ValueError( f"Unknown operating system : { operating_system }" )

        operating_system_packages = (
            _get_operating_system_packages_function(
                indicator,
                operating_system ) )

        operating_system_to_content[ operating_system ] = (
            f"1. { content_install_uninstall_operating_system_packages }"
            "    ```\n"
            f"    { install_uninstall_command + ' ' }"
            f"{ ' '.join( sorted( operating_system_packages ) ) }\n"
            "    ```\n\n" )

        python_install_uninstall = (
            get_python_virtual_environment_install_uninstall_function(
                indicator,
                version,
                tag,
                operating_system,
                project_url_homepage ) )

        operating_system_to_content[ operating_system ] += (
            f"1. { python_install_uninstall }" )

        extension = get_extension_install_uninstall_function( operating_system )
        if extension:
            operating_system_to_content[ operating_system ] += (
                f"1. { extension }" )

        additional = (
            get_additional_install_uninstall_function(
                indicator,
                operating_system ) )

        if additional:
            operating_system_to_content[ operating_system ] += (
                f"1. { additional }" )

    # Group by operating systems with identical content.
    content_to_operating_systems = { }
    for operating_system, content in operating_system_to_content.items():
        content_to_operating_systems.setdefault( content, set() ).add( operating_system )

    # Sort within each of the groups.
    for content, operating_systems in content_to_operating_systems.items():
        content_to_operating_systems[ content ] = (
            tuple( sorted( operating_systems, key = lambda key_: key_.name ) ) )

    # Swap content with sorted groups.
    operating_systems_to_content = { }
    for content, operating_systems in content_to_operating_systems.items():
        operating_systems_to_content.setdefault( operating_systems, set() ).add( content )

    operating_system_groups = (
        sorted(
            operating_systems_to_content.keys(),
            key = lambda key_: key_[ 0 ].name ) )

    content = content_heading
    for operating_systems in operating_system_groups:
        # The content is contained within a set as a result of the key/value
        # swap, so extract from the set before use.
        content += (
            "<details>"
            f"<summary><b>{ _get_summary( operating_systems ) }</b></summary>\n\n"
            f"{ operating_systems_to_content[ operating_systems ].pop() }"
            "</details>\n\n" )

    return content + '\n'


def _get_install(
    indicator,
    version,
    tag,
    project_url_homepage ):

    return (
        _get_install_uninstall(
            indicator,
            version,
            tag,
            project_url_homepage,

            "Installation / Updating\n"
            "-----------------------\n\n",

            "Install operating system packages:\n\n",

            "sudo apt-get -y install",
            "sudo dnf -y install",
            "sudo pacman -S --noconfirm",
            "sudo zypper install -y",

             _get_python_virtual_environment_install,

             _get_extension_install,

             _get_additional_install )  )


def _get_32_bit(
    indicator ):

    message = ""

    if _is_indicator( indicator, IndicatorName.INDICATORTIDE ):
        message += (
            "### 32 Bit\n"
            "`indicatortide` depends upon `pandas`, `numpy` et al which `pip` "
            "compiles on your machine.  Ensure you have installed the operating"
            " system packages required for compilation.\n\n" )

    return message


def _get_uninstall(
    indicator,
    version,
    tag,
    project_url_homepage ):

    return (
        _get_install_uninstall(
            indicator,
            version,
            tag,
            project_url_homepage,

            "Uninstall\n"
            "---------\n\n",

            "Uninstall operating system packages:\n\n",

            "sudo apt-get -y remove",
            "sudo dnf -y remove",
            "sudo pacman -R --noconfirm",
            "sudo zypper remove -y",

             _get_python_virtual_environment_uninstall,

             _get_extension_uninstall,

             _get_additional_uninstall ) )


def _get_wheel_url(
    indicator,
    version,
    tag,
    project_url_homepage ):

    wheel_file = f"{ indicator }-{ version }-py3-none-any.whl"
    return f"{ project_url_homepage }/releases/download/{ tag }/{ wheel_file }"


def _get_python_virtual_environment_install(
    indicator,
    version,
    tag,
    operating_system,
    project_url_homepage ):

    # On Debian based distributions, PyGObject 3.51.0+ requires
    # libgirepository-2.0-dev which is only available on Debian 13+ and
    # Ubuntu 24.04+.
    #
    # Ubuntu 24.04 has both libgirepository-2.0-dev and libgirepository1.0-dev,
    # so run with libgirepository1.0-dev.
    #
    # Therefore, for Debian 11/12 and Ubuntu 20.04/22.04/24.04 pin PyGObject
    # to 3.50.0 which is compatible with libgirepository1.0-dev.
    #
    # This issue does not seem to affect Fedora, Manjaro nor openSUSE.
    #
    # References:
    #   https://gitlab.gnome.org/GNOME/pygobject/-/blob/main/NEWS
    #   https://github.com/beeware/toga/issues/3143#issuecomment-2727905226
    pygobject = "PyGObject"
    if (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.KUBUNTU_2404,
            OperatingSystem.LINUX_MINT_CINNAMON_21,
            OperatingSystem.LINUX_MINT_CINNAMON_22,
            OperatingSystem.LUBUNTU_2404,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.UBUNTU_2404,
            OperatingSystem.UBUNTU_BUDGIE_2404,
            OperatingSystem.UBUNTU_MATE_2404,
            OperatingSystem.UBUNTU_UNITY_2404,
            OperatingSystem.XUBUNTU_2404 ) ):

        pygobject = r"PyGObject\<=3.50.0"

    wheel_url = _get_wheel_url( indicator, version, tag, project_url_homepage )

    return (
        f"Create a `Python3` virtual environment at `{ utils.VENV_INSTALL }` "
        f"and install `{ indicator }`, including icons, .desktop and run"
        " script:\n"
        "    ```\n"
        f"    indicator={ indicator } && \\\n"
        f"    venv={ utils.VENV_INSTALL } && \\\n"
        f"    if [ ! -d ${{venv}} ]; then python3 -m venv ${{venv}}; fi && \\\n"
        f"    . ${{venv}}/bin/activate && \\\n"
        f"    python3 -m pip install --upgrade { pygobject } { wheel_url } && \\\n"
        "    deactivate && \\\n"
        f"    . $(ls -d ${{venv}}/lib/python3.* | head -1)/"
        f"site-packages/${{indicator}}/platform/linux/install.sh ${{venv}}\n"
        "    ```\n" )


def _get_python_virtual_environment_uninstall(
    indicator,
    version,
    tag,
    operating_system,
    project_url_homepage ):

    return (
        "Uninstall the indicator from the `Python3` virtual environment, "
        "including icons, .desktop and run script:\n"
        "    ```\n"
        f"    indicator={ indicator } && \\\n"
        f"    venv={ utils.VENV_INSTALL } && \\\n"
        f"    $(ls -d ${{venv}}/lib/python3.* | head -1)/"
        f"site-packages/${{indicator}}/platform/linux/uninstall.sh && \\\n"
        f"    . ${{venv}}/bin/activate && \\\n"
        f"    python3 -m pip uninstall --yes ${{indicator}} && \\\n"
        "    count=$(python3 -m pip --disable-pip-version-check list | grep -o \"indicator\" | wc -l) && \\\n"
        "    deactivate && \\\n"
        f"    if [ \"$count\" -eq \"0\" ]; then rm -f -r ${{venv}}; fi \n"
        "    ```\n\n"
        f"    The configuration directory `$HOME/.config/{ indicator }` "
        "will not be deleted.\n\n"
        f"    The cache directory `$HOME/.cache/{ indicator }` "
        "will be deleted.\n\n"
        "    If no other indicators remain installed, the virtual "
        "environment will be deleted.\n\n" )


def _get_extension_install(
    operating_system ):

    extension = ""

    if (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.DEBIAN_13 ) ):

        extension = (
            "For the `appindicator` extension to take effect, log out / in "
            "(or restart) and in a terminal run:\n"
            "    ```\n"
            "    gnome-extensions enable ubuntu-appindicators@ubuntu.com\n"
            "    ```\n\n" )

    if (
        _is_operating_system(
            operating_system,
            OperatingSystem.FEDORA_43,
            OperatingSystem.FEDORA_44,
            OperatingSystem.OPENSUSE_TUMBLEWEED ) ):

        extension = (
            "Install the "
            "`GNOME Shell` `AppIndicator and KStatusNotifierItem Support` "
            f"[extension]({ _URL_GNOME_EXTENSION }).\n\n" )

    return extension


def _get_extension_uninstall(
    operating_system ):

    extension = ""

    if (
        _is_operating_system(
            operating_system,
            OperatingSystem.FEDORA_43,
            OperatingSystem.FEDORA_44,
            OperatingSystem.OPENSUSE_TUMBLEWEED ) ):

        extension = (
            "The `GNOME Shell` `AppIndicator and KStatusNotifierItem Support` "
            f"extension may be turned [off]({ _URL_GNOME_EXTENSION }) if no "
            "longer in use by other indicators.\n\n" )

    return extension


def _get_additional_install(
    indicator,
    operating_system ):

    additional = ""

    operating_system_needs_extension_activate_window_by_title = (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.DEBIAN_13,
            OperatingSystem.FEDORA_43,
            OperatingSystem.FEDORA_44,
            OperatingSystem.LUBUNTU_2604,
            OperatingSystem.OPENSUSE_TUMBLEWEED,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.UBUNTU_2404,
            OperatingSystem.UBUNTU_2604 ) )

    indicator_needs_extension_activate_window_by_title = (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORTEST,
            IndicatorName.INDICATORVIRTUALBOX ) )

    if (
        operating_system_needs_extension_activate_window_by_title
        and
        indicator_needs_extension_activate_window_by_title ):

        additional = (
            "To locate windows and activate, install the extension "
            "[Activate Window By Title](https://extensions.gnome.org/extension/5021/activate-window-by-title).\n\n" )

    return additional


def _get_additional_uninstall(
    indicator,
    operating_system ):

    additional = ""

    operating_system_needs_extension_activate_window_by_title = (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.DEBIAN_13,
            OperatingSystem.FEDORA_43,
            OperatingSystem.FEDORA_44,
            OperatingSystem.LUBUNTU_2604,
            OperatingSystem.OPENSUSE_TUMBLEWEED,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.UBUNTU_2404,
            OperatingSystem.UBUNTU_2604 ) )

    indicator_needs_extension_activate_window_by_title = (
        _is_indicator( indicator, IndicatorName.INDICATORTEST ) )

            
    if (
        operating_system_needs_extension_activate_window_by_title
        and
        indicator_needs_extension_activate_window_by_title ):

            additional = (
                "The `GNOME Shell` `Activate Window By Title` extension may "
                f"be turned [off]({ _URL_GNOME_EXTENSION }) if no longer in use"
                " by other indicators.\n\n" )

    return additional


def _get_summary(
    operating_systems ):

    summary = [ ]
    for operating_system in operating_systems:
        human_readable_operating_system = ""
        for part in operating_system.name.split( '_' ):
            if part.isnumeric():
                if len( part ) == 2:
                    human_readable_operating_system += ' ' + part

                elif len( part ) == 4:
                    human_readable_operating_system += (
                        ' ' + part[ 0 : 2 ] + '.' + part[ 2 : ] )

                else:
                    raise ValueError(
                        f"Unhandled part '{ part }' for operating system '{ operating_system }'" )

            else:
                if human_readable_operating_system.endswith( "Manjaro" ):
                    human_readable_operating_system += (
                        ' ' + part[ 0 : 2 ] + '.' + part[ 2 : 3 ] + '.' + part[ 3 ].lower() )

                elif "MATE" == part:
                    human_readable_operating_system += ' ' + part # Keep capitalised.

                elif "OPENSUSE" == part:
                    human_readable_operating_system += ' ' + "openSUSE" # Keep partially capitalised.

                else:
                    human_readable_operating_system += ' ' + part.title()

        summary.append( human_readable_operating_system.strip() )

    return " | ".join( sorted( summary ) )


def _get_operating_system_packages_debian(
    indicator,
    operating_system ):

    packages = [
        "gir1.2-ayatanaappindicator3-0.1",
        "libcairo2-dev",
        "python3-pip",
        "python3-venv" ]

    if (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_13,
            OperatingSystem.KUBUNTU_2604,
            OperatingSystem.LUBUNTU_2604,
            OperatingSystem.UBUNTU_2604,
            OperatingSystem.UBUNTU_BUDGIE_2604,
            OperatingSystem.UBUNTU_CINNAMON_2604,
            OperatingSystem.XUBUNTU_2604 ) ):
        packages.append( "libgirepository-2.0-dev" )

    else:
        packages.append( "libgirepository1.0-dev" )

    if (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.DEBIAN_13 ) ):
        packages.append( "gnome-shell-extension-appindicator" )

    needs_calendar = (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.DEBIAN_13,
            OperatingSystem.KUBUNTU_2404,
            OperatingSystem.KUBUNTU_2604,
            OperatingSystem.LINUX_MINT_CINNAMON_21,
            OperatingSystem.LINUX_MINT_CINNAMON_22,
            OperatingSystem.LUBUNTU_2404,
            OperatingSystem.LUBUNTU_2604,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.UBUNTU_2404,
            OperatingSystem.UBUNTU_2604,
            OperatingSystem.UBUNTU_BUDGIE_2404,
            OperatingSystem.UBUNTU_BUDGIE_2604,
            OperatingSystem.UBUNTU_CINNAMON_2604,
            OperatingSystem.UBUNTU_MATE_2404,
            OperatingSystem.UBUNTU_UNITY_2404,
            OperatingSystem.XUBUNTU_2404,
            OperatingSystem.XUBUNTU_2604 ) )

    needs_notify = (
        _is_operating_system(
            operating_system,
            OperatingSystem.XUBUNTU_2604 ) )

    needs_pulseaudio = (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.KUBUNTU_2404,
            OperatingSystem.LINUX_MINT_CINNAMON_21,
            OperatingSystem.LINUX_MINT_CINNAMON_22,
            OperatingSystem.LUBUNTU_2404,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.UBUNTU_2404,
            OperatingSystem.UBUNTU_BUDGIE_2404,
            OperatingSystem.UBUNTU_MATE_2404,
            OperatingSystem.UBUNTU_UNITY_2404,
            OperatingSystem.XUBUNTU_2404 ) )

    needs_webkit = (
        _is_operating_system(
            operating_system,
            OperatingSystem.KUBUNTU_2404,
            OperatingSystem.KUBUNTU_2604,
            OperatingSystem.LUBUNTU_2404,
            OperatingSystem.LUBUNTU_2604,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.XUBUNTU_2604 ) )

    needs_wlrctl = (
        _is_operating_system(
            operating_system,
            OperatingSystem.UBUNTU_BUDGIE_2604 ) )

    needs_wmctrl = (
        _is_operating_system(
            operating_system,
            OperatingSystem.DEBIAN_12,
            OperatingSystem.DEBIAN_13,
            OperatingSystem.KUBUNTU_2404,
            OperatingSystem.LINUX_MINT_CINNAMON_21,
            OperatingSystem.LINUX_MINT_CINNAMON_22,
            OperatingSystem.LUBUNTU_2404,
            OperatingSystem.LUBUNTU_2604,
            OperatingSystem.UBUNTU_2204,
            OperatingSystem.UBUNTU_2404,
            OperatingSystem.UBUNTU_BUDGIE_2404,
            OperatingSystem.UBUNTU_CINNAMON_2604,
            OperatingSystem.UBUNTU_MATE_2404,
            OperatingSystem.UBUNTU_UNITY_2404,
            OperatingSystem.XUBUNTU_2404,
            OperatingSystem.XUBUNTU_2604 ) )

    if _is_indicator( indicator, IndicatorName.INDICATORFORTUNE ):
        packages.append( "fortune-mod" )
        packages.append( "fortunes" )
        packages.append( "wl-clipboard" )

        if needs_notify:
            packages.append( "gir1.2-notify-0.7" )

    if _is_indicator( indicator, IndicatorName.INDICATORONTHISDAY ):
        packages.append( "wl-clipboard" )

        if needs_calendar:
            packages.append( "calendar" )

        if needs_notify:
            packages.append( "gir1.2-notify-0.7" )

    if _is_indicator( indicator, IndicatorName.INDICATORPUNYCODE ):
        packages.append( "wl-clipboard" )

        if needs_notify:
            packages.append( "gir1.2-notify-0.7" )

    if _is_indicator( indicator, IndicatorName.INDICATORSCRIPTRUNNER ):
        packages.append( "libnotify-bin" )
        packages.append( "wget" )

        if needs_notify:
            packages.append( "gir1.2-notify-0.7" )

        if needs_pulseaudio:
            packages.append( "pulseaudio-utils" )

    if _is_indicator( indicator, IndicatorName.INDICATORTEST ):
        packages.append( "fortune-mod" )
        packages.append( "fortunes" )
        packages.append( "libnotify-bin" )
        packages.append( "wl-clipboard" )

        if needs_calendar:
            packages.append( "calendar" )

        if needs_notify:
            packages.append( "gir1.2-notify-0.7" )

        if needs_pulseaudio:
            packages.append( "pulseaudio-utils" )

        if needs_webkit:
            packages.append( "gir1.2-webkit2-4.1" )

        if needs_wlrctl:
            packages.append( "wlrctl" )

        if needs_wmctrl:
            packages.append( "wmctrl" )

    if _is_indicator( indicator, IndicatorName.INDICATORTIDE ):
        if needs_webkit:
            packages.append( "gir1.2-webkit2-4.1" )

    if _is_indicator( indicator, IndicatorName.INDICATORVIRTUALBOX ):
        if needs_notify:
            packages.append( "gir1.2-notify-0.7" )

        if needs_wlrctl:
            packages.append( "wlrctl" )

        if needs_wmctrl:
            packages.append( "wmctrl" )

    return packages


def _get_operating_system_packages_fedora(
    indicator,
    operating_system ):

    packages = [
        "cairo-gobject-devel",
        "gcc",
        "gobject-introspection-devel",
        "libappindicator-gtk3",
        "python3-devel",
        "python3-pip" ]

    if _is_indicator( indicator, IndicatorName.INDICATORFORTUNE ):
        packages.append( "fortune-mod" )
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORONTHISDAY ):
        packages.append( "calendar" )
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORPUNYCODE ):
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORSCRIPTRUNNER ):
        packages.append( "wget" )

    if _is_indicator( indicator, IndicatorName.INDICATORTEST ):
        packages.append( "calendar" )
        packages.append( "fortune-mod" )
        packages.append( "wl-clipboard" )

    return packages


def _get_operating_system_packages_manjaro(
    indicator,
    operating_system ):

    packages = [
        "cairo",
        "gcc",
        "libayatana-appindicator",
        "pkgconf" ]

    if _is_indicator( indicator, IndicatorName.INDICATORFORTUNE ):
        packages.append( "fortune-mod" )
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORONTHISDAY ):
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORPUNYCODE ):
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORSCRIPTRUNNER ):
        packages.append( "wget" )

    if _is_indicator( indicator, IndicatorName.INDICATORTEST ):
        packages.append( "fortune-mod" )
        packages.append( "wl-clipboard" )

    return packages


def _get_operating_system_packages_opensuse(
    indicator,
    operating_system ):

    packages = [
        "cairo-devel",
        "gcc",
        "gobject-introspection-devel",
        "python3-devel",
        "typelib-1_0-AyatanaAppIndicator3-0_1" ]

    if _is_indicator( indicator, IndicatorName.INDICATORFORTUNE ):
        packages.append( "fortune" )
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORONTHISDAY ):
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORPUNYCODE ):
        packages.append( "wl-clipboard" )

    if _is_indicator( indicator, IndicatorName.INDICATORSCRIPTRUNNER ):
        packages.append( "wget" )

    if _is_indicator( indicator, IndicatorName.INDICATORTEST ):
        packages.append( "fortune" )
        packages.append( "wl-clipboard" )

    return packages


def _get_usage(
    indicator,
    indicator_human_readable ):

    # Remove the ™ from VirtualBox™.
    indicator_human_readable_cleaned = (
        indicator_human_readable.split( ' ', 1 )[ 1 ].lower().replace( '™', '' ) )

    usage = (
        "Usage\n"
        "-----\n\n"

        f"To run `{ indicator }`, press the `Super` key to show the "
        "applications overlay (or similar), type "
        f"`{ indicator_human_readable_cleaned }` into the search bar and the "
        "icon should be present for you to select.  "
        "If the icon does not appear, or appears as generic or broken, you may "
        "have to log out / in (or restart).\n\n"
        "Alternatively, to run from the terminal:\n\n"
        f"```. $HOME/.local/bin/{ indicator }.sh```\n\n" )

    if _is_indicator( indicator, IndicatorName.INDICATORSCRIPTRUNNER ):
        usage += (
            f"Note that any `Python3` scripts you add to `{ indicator }` may "
            "require additional modules installed to the virtual environment at"
            f" `{ utils.VENV_INSTALL }`.\n\n" )

    if _is_indicator( indicator, IndicatorName.INDICATORTIDE ):
        usage += (
            "Note that you will need to write a `Python3` script to retrieve "
            "your tidal data.  In addition, your `Python` script may require "
            "additional modules installed to the virtual environment at "
            f"`{ utils.VENV_INSTALL }`.\n\n" )

    return usage + '\n'


def _get_cache_config_log(
    indicator ):

    indicator_writes_to_cache = (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORFORTUNE,
            IndicatorName.INDICATORLUNAR,
            IndicatorName.INDICATORONTHISDAY,
            IndicatorName.INDICATORTEST ) )

    title = "Config / Log"
    cache = ""
    if indicator_writes_to_cache:
        title = "Cache / " + title
        cache = f"the cache at `$HOME/.cache/{ indicator }` and/or "

    return (
        f"{ title }\n"
        f"{ '-' * len( title ) }\n\n"
        "During the course of normal operation, the indicator may write to "
        f"{ cache }"
        f"the config at `$HOME/.config/{ indicator }`.\n\n"
        "In the event an error occurs, a log file should be written to "
        f"`$HOME/{ indicator }.log`.  Running the indicator from the terminal "
        "(refer to the previous section `Usage`) should show any "
        "warnings/errors which do not appear in the log.\n\n\n" )


def _get_limitations(
    indicator ):

    messages = [ ]

    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORTEST,
            IndicatorName.INDICATORVIRTUALBOX ) ):
        messages.append(
            "- `Wayland`: The command `wmctrl` is unsupported.\n" )

    # Kubuntu 24.04     KDE     No mouse wheel scroll.
    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORSTARDATE,
            IndicatorName.INDICATORTEST,
            IndicatorName.INDICATORVIRTUALBOX ) ):
        messages.append(
            "- `KDE`: Mouse wheel scroll over icon is unsupported.\n" )

    # Kubuntu 24.04         KDE         Tooltip in lieu of label.
    # Linux Mint 21         X-Cinnamon  Tooltip in lieu of label.
    # Linux Mint 22         X-Cinnamon  Tooltip in lieu of label.
    # Lubuntu 24.04         LXQt        No label; tooltip is indicator filename.
    # Lubuntu 26.04         LXQt        No label; tooltip is indicator filename.
    # openSUSE Tumbleweed   ICEWM       No label/tooltip.
    # Ubuntu Cinnamon 26.04 X-Cinnamon  Tooltip in lieu of label.
    # Xubuntu 24.04         XFCE        Tooltip in lieu of label.
    # Xubuntu 26.04         XFCE        Tooltip in lieu of label.
    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORLUNAR,
            IndicatorName.INDICATORSCRIPTRUNNER,
            IndicatorName.INDICATORSTARDATE,
            IndicatorName.INDICATORTEST ) ):
        messages.append(
            "- `KDE`: The icon label is unsupported; "
            "the icon tooltip is used in lieu where available.\n" )
        messages.append(
            "- `X-Cinnamon`: The icon label is unsupported; "
            "the icon tooltip is used in lieu.\n" )
        messages.append(
            "- `XFCE`: The icon label is unsupported; "
            "the icon tooltip is used in lieu.\n" )
        messages.append(
            "- `LXQt`: The icon label is unsupported; icon tooltip shows the "
            "indicator filename (effectively unsupported).\n" )
        messages.append(
            "- `ICEWM`: The icon label and icon tooltip are unsupported.\n" )

    # Linux Mint 21     X-Cinnamon      When icon is changed, it disappears.
    # Linux Mint 22     X-Cinnamon      When icon is changed, it disappears.
    # Lubuntu 24.04     LXQt            Cannot change the icon once initially set.
    # Lubuntu 26.04     LXQt            Cannot change the icon once initially set.
    # Ubuntu Cinnamon 26.04 X-Cinnamon  When icon is changed, it disappears.
    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORLUNAR,
            IndicatorName.INDICATORTEST ) ):
        messages.append(
            "- `LXQt`: The icon cannot be changed once set.\n" )
        messages.append(
            "- `X-Cinnamon`: The icon disappears when changed from that "
            "originally set, leaving a blank space.\n" )

    # Lubuntu 24.04     LXQt    Default terminal (qterminal) all good.
    # Lubuntu 26.04     LXQt    Default terminal (qterminal) all good.
    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORSCRIPTRUNNER,
            IndicatorName.INDICATORTEST ) ):
        messages.append(
            "- `LXQt`: Commands cannot be sent to `qterminal` with version < `1.2.0`"
            " as the arguments are not "
            "[preserved](https://github.com/lxqt/qterminal/issues/335). "
            "Install `gnome-terminal` as a workaround.\n" )

    # openSUSE Tumbleweed   No `calendar` command.
    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORTEST ) ):
        messages.append(
            "- `Manjaro 24`: Does not contain the `calendar` command.\n" )
        messages.append(
            "- `Manjaro 25`: Does not contain the `calendar` command.\n" )
        messages.append(
            "- `openSUSE Tumbleweed`: Does not contain the `calendar` command.\n" )

    # openSUSE Tumbleweed    ICEWM      No notifications.
    if (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORFORTUNE,
            IndicatorName.INDICATORLUNAR,
            IndicatorName.INDICATORONTHISDAY,
            IndicatorName.INDICATORPUNYCODE,
            IndicatorName.INDICATORSCRIPTRUNNER,
            IndicatorName.INDICATORTEST,
            IndicatorName.INDICATORTIDE,
            IndicatorName.INDICATORVIRTUALBOX )  ):
        messages.append(
            "- `ICEWM`: Notifications are unsupported.\n" )

    # Kubuntu 24.04     No autostart.
    messages.append(
        "- `Kubuntu 24.04`: No autostart.\n" )

    # As indicatoronthisday is unsupported on Manjaro and openSUSE as there is
    # no calendar package, only flag that that autostart does not work for all
    # the indicators other than indicatoronthisday.
    if not (
        _is_indicator(
            indicator,
            IndicatorName.INDICATORONTHISDAY ) ):
        messages.append(
            "- `Manjaro 24`: No autostart.\n" )
        messages.append(
            "- `Manjaro 25`: No autostart.\n" )

    message = ""
    if messages:
        message = (
            "Limitations\n"
            "-----------\n\n"
            f"{ ''.join( sorted( messages, key = str.casefold ) ) }\n" )

    return message + '\n'


def _get_license(
    authors_emails,
    start_year ):

    end_year = datetime.datetime.now( datetime.timezone.utc ).strftime( '%Y' )
    authors = [ author_email[ 0 ] for author_email in authors_emails ]

    return (
        "License\n"
        "-------\n\n"
        "This project in its entirety is licensed under the terms of the "
        "GNU General Public License v3.0 license.\n\n"
        f"Copyright { start_year }-{ end_year } { ', '.join( authors ) }.\n" )


def build_readme_for_indicator(
    indicator,
    version,
    authors_emails,
    tag ):
    '''
    Build the README.md for the indicator.
    '''
    changelog_markdown = (
        Path( indicator ) / "src" / indicator / "CHANGELOG.md" )

    start_year = (
        indicatorbase.IndicatorBase.get_year_in_changelog_markdown(
            changelog_markdown ) )

    name_human_readable, categories, comments, message = (
        utils.get_name_categories_comments_from_indicator(
            indicator,
            Path( indicator ) ) )

    separator = "\n---\n"

    project_url_homepage = utils.get_project_url_homepage()

    content = (
        _get_introduction_indicator( indicator ) +
        separator +
        _get_install( indicator, version, tag, project_url_homepage ) +
        _get_32_bit( indicator ) +
        separator +
        _get_usage( indicator, name_human_readable ) +
        separator +
        _get_cache_config_log( indicator ) +
        separator +
        _get_limitations( indicator ) +
        separator +
        _get_uninstall( indicator, version, tag, project_url_homepage ) +
        separator +
        _get_license( authors_emails, start_year ) )

    readme_md = Path.cwd() / indicator / "README.md"
    indicatorbase.IndicatorBase.write_text_file( readme_md, content )


def build_readme_for_project():
    '''
    Build the README.md for the project.
    '''
    introduction = _get_introduction_project( utils.get_project_url_homepage() )

    authors_emails = (
        utils.get_pyproject_toml_authors(
            utils.get_pyprojectbase_toml_config() ) )

    start_year_earliest = "9999"
    for indicator in IndicatorName:
        indicator_ = indicator.name.lower()

        changelog_markdown = (
            Path( indicator_ ) / "src" / indicator_ / "CHANGELOG.md" )

        start_year = (
            indicatorbase.IndicatorBase.get_year_in_changelog_markdown(
                changelog_markdown ) )

        start_year_earliest = min( start_year, start_year_earliest )

    license_ = _get_license( authors_emails, start_year_earliest )

    indicatorbase.IndicatorBase.write_text_file(
        Path( Path.cwd(), "README.md" ),
        introduction + license_ )
