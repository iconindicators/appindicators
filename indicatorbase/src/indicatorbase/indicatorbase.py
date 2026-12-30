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
Base class for application indicators.

References
    https://lazka.github.io/pgi-docs/AyatanaAppIndicator3-0.1
    https://github.com/AyatanaIndicators/libayatana-appindicator
    https://wiki.ayatana-indicators.org/AyatanaIndicatorApplication
    https://wiki.ubuntu.com/DesktopExperienceTeam/ApplicationIndicators
    https://askubuntu.com/q/108035/67335
    https://python-gtk-3-tutorial.readthedocs.org
    https://pygobject.gnome.org/guide/threading.html
    https://stackoverflow.com/q/73665239/2156453
    https://wiki.ubuntu.com/NotifyOSD
    https://lazka.github.io/pgi-docs/Gtk-3.0
    https://pygobject.readthedocs.io/en/latest/getting_started.html
    https://packaging.python.org/en/latest/tutorials/packaging-projects/
    https://specifications.freedesktop.org/icon-theme-spec/latest/
    https://pypi.org/project/pystray/
    https://peps.python.org/pep-0008/
    https://docs.python-guide.org/writing/style/
    https://guicommits.com/organize-python-code-like-a-pro/
'''


import datetime
import email.policy
import gettext
import json
import logging.handlers
import pickle
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import webbrowser

from abc import ABC, abstractmethod
from bisect import bisect_right
from importlib import metadata
from pathlib import Path, PosixPath
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from zipfile import ZipFile

import gi

gi.require_version( "Gdk", "3.0" )
from gi.repository import Gdk

gi.require_version( "Gio", "2.0" )
from gi.repository import Gio

gi.require_version( "GLib", "2.0" )
from gi.repository import GLib

gi.require_version( "Gtk", "3.0" )
from gi.repository import Gtk

try:
    gi.require_version( "Notify", "0.7" )

except ValueError:
    gi.require_version( "Notify", "0.8" )

from gi.repository import Notify

gi.require_version( "Pango", "1.0" )
from gi.repository import Pango

try:
    gi.require_version( "AyatanaAppIndicator3", "0.1" )
    from gi.repository import AyatanaAppIndicator3 as AppIndicator

except ValueError:
    try:
        gi.require_version( "AppIndicator3", "0.1" )
        from gi.repository import AppIndicator3 as AppIndicator # For Fedora.

    except ValueError:
        print( "Unable to find neither AyatanaAppIndicator3 nor AppIndicator3.")
        sys.exit( 1 )


class IndicatorBase( ABC ):
    ''' Base class for all indicators. '''

    _CACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS = "%Y%m%d%H%M%S"

    _CONFIG_CHECK_LATEST_VERSION = "checklatestversion"
    _CONFIG_VERSION = "version"

    # On return from a screen lock/blank or suspend, need to refresh indicators
    # which have a text label (on some distributions).
    #
    # For the screen lock, the refresh needs to take place after the user has
    # successfully entered the password, so give about 20 seconds.
    # If the refresh occurs before the password is (successfully) entered,
    # each indicator (aside from indicatortest) will update on the next
    # scheduled update.
    #
    # For the screen blank and suspend, the refresh can take place immediately,
    # so waiting 20 seconds is not a problem.
    _DELAY_AFTER_SCREEN_LOCK = 20

    # Supported desktops; values are the result of calling
    #   echo $XDG_CURRENT_DESKTOP
    #
    # Different results come from calling
    #   os.environ.get( "DESKTOP_SESSION" )
    # giving 'plasma' rather than 'KDE' on 'Plasma (X11)' on Kubuntu.
    _DESKTOP_BUDGIE = "Budgie"
    _DESKTOP_BUDGIE_GNOME = "Budgie:GNOME"
    _DESKTOP_ICEWM = "ICEWM"
    _DESKTOP_KDE = "KDE"
    _DESKTOP_LXQT = "LXQt"
    _DESKTOP_MATE = "MATE"
    _DESKTOP_UNITY7 = "Unity:Unity7:ubuntu"
    _DESKTOP_X_CINNAMON = "X-Cinnamon"
    _DESKTOP_XFCE = "XFCE"

    _DOT_DESKTOP_AUTOSTART_DELAY = "X-GNOME-Autostart-Delay" # Not on Debian.
    _DOT_DESKTOP_AUTOSTART_ENABLED = "X-GNOME-Autostart-enabled"
    _DOT_DESKTOP_EXEC = "Exec"
    _DOT_DESKTOP_TERMINAL = "Terminal"

    _EXTENSION_JSON = ".json"

    # From (approximately) GNOME Shell version 46, the text in a radiomenuitem
    # is out of alignment with respect to text in a menuitem.
    _GNOME_SHELL_VERSION_FOR_RADIOMENUITEM_WORKAROUND = 46.0

    # When returning from a screen lock or suspend, indicators with a label
    # next to the icon do not refresh (until the indicator refreshes itself).
    _INDICATORS_REQUIRING_REFRESH_AFTER_RETURN_FROM_SCREEN_LOCK = (
        'indicatorlunar',
        'indicatorscriptrunner',
        'indicatorstardate',
        'indicatortest' )

    _TERMINALS_AND_EXECUTION_FLAGS = [ [ "gnome-terminal", "--" ] ]
    _TERMINALS_AND_EXECUTION_FLAGS.extend( [
        [ "konsole", "-e" ],
        [ "lxterminal", "-e" ],
        [ "mate-terminal", "-x" ],
        [ "ptyxis", "--" ],
        [ "qterminal", "-e" ],
        [ "tilix", "-e" ],
        [ "xfce4-terminal", "-x" ] ] )

    _UPDATE_PERIOD_IN_SECONDS_DEFAULT = 60

    DIALOG_DEFAULT_HEIGHT = 480
    DIALOG_DEFAULT_WIDTH = 640

    EXTENSION_SVG = ".svg"
    EXTENSION_SVG_SYMBOLIC = "-symbolic.svg"
    EXTENSION_TEXT = ".txt"

    INDENT_WIDGET_LEFT = 25
    INDENT_WIDGET_TOP = 10

    # Result of calling
    #   echo $XDG_SESSION_TYPE
    SESSION_TYPE_WAYLAND = "wayland"
    SESSION_TYPE_X11 = "x11"

    SYMBOL_BULLET = '\u2022'
    SYMBOL_DASH = '—'
    SYMBOL_EN_SPACE = '\u2002'
    SYMBOL_TICK = '✔'

    TIMEOUT_IN_SECONDS = 10

    INDICATOR_NAME = Path( sys.argv[ 0 ] ).stem

    gettext.install(
        INDICATOR_NAME,
        localedir = Path( sys.argv[ 0 ] ).parent / "locale" )


    def __init__(
        self,
        indicator_name_human_readable,
        comments,
        artwork = None,
        creditz = None,
        debug = False ):
        '''
        indicator_name_human_readable
            Must be a translated string.
            Used in the About dialog and the .desktop file.

        comments
            Must be a translated string.
            Used in the
                - About dialog
                - Project README.md
                - Indicator's README.md

        artwork, creditz
            A list of strings or string/URL pairs where the string is the name
            of credit.

        debug
            If True, shows update time and similar information in the menu.
        '''
        if IndicatorBase.INDICATOR_NAME is None:
            self._show_message_and_exit( "Unable to determine indicator name!" )

        self.indicator_name = IndicatorBase.INDICATOR_NAME

        self.project_metadata, error_message = (
            self.get_project_metadata( self.indicator_name ) )

        if error_message:
            self._show_message_and_exit( error_message )

        error_message = self._initialise_desktop_file_in_user_home()
        if error_message:
            # An error message will only arise when running in development and
            # the .desktop file could not be extracted from the .whl in the
            # release directory.
            self._show_message_and_exit( error_message )

        self.indicator_name_human_readable = indicator_name_human_readable
        self.comments = comments
        self.artwork = artwork
        self.creditz = creditz
        self.debug = debug

        self.initialise_logging()

        self.current_desktop = (
            self.process_run(
                "echo $XDG_CURRENT_DESKTOP",
                logger = self.get_logging() )[ 0 ] )

        # Initialised when required.
        self.play_sound_complete_command = None
        self.session_type = None

        self._initialise_system_bus_listeners()

        self.lock_update = Lock()
        self.id_update = 0 # ID returned when scheduling an update.

        self.lock_save_config = Lock()
        self.id_save_config = 0 # ID returned when scheduling a config save.

        # Respond to CTRL+C when running from terminal.
        signal.signal( signal.SIGINT, signal.SIG_DFL )

        Notify.init( self.indicator_name )

        self.indicator = (
            AppIndicator.Indicator.new(
                self.indicator_name, # ID
                self.get_icon_name(), # Icon name
                AppIndicator.IndicatorCategory.APPLICATION_STATUS ) )

        self.indicator.set_status( AppIndicator.IndicatorStatus.ACTIVE )

        menu = Gtk.Menu()
        self.create_and_append_menuitem( menu, _( "Initialising..." ) )
        menu.show_all()
        self.indicator.set_menu( menu )

        self._load_config()

        self.new_version_available = False
        if self.check_latest_version:
            threading.Thread( target = self._check_for_newer_version ).start()


    def _show_message_and_exit(
        self,
        message ):

        self.show_dialog_ok(
            None,
            message,
            "ERROR" if IndicatorBase.INDICATOR_NAME is None
            else IndicatorBase.INDICATOR_NAME,
            message_type = Gtk.MessageType.ERROR )

        sys.exit( 1 )


    @staticmethod
    def versiontuple(
        version_x_y_z ):
        '''
        Version numbers for all indicators are well behaved,
        following a numerical format of x.y.z and always increasing.

        Rather than using the external library packaging.version,
        parse the input string version_x_y_z and return a three element tuple.

        https://stackoverflow.com/a/11887825/2156453
        '''
        return tuple( map( int, ( version_x_y_z.split( '.' ) ) ) )


    def get_version( self ):
        '''
        Return the version (from the project metadata).
        '''
        return self.project_metadata[ "Version" ]


    def _get_metadata_section_project_url( self ):
        '''
        Return the project URL section (from the project metadata).
        '''
        return self.project_metadata.get_all( "Project-URL" )


    def get_project_url_homepage( self ):
        '''
        Return the project homepage URL (from the project metadata).
        '''
        return self.project_metadata.get_all( "Project-URL" )[ 0 ].split( ',' )[ 1 ].strip()


    def get_project_url_releases_api( self ):
        '''
        Return the project releases API URL.

        The releases API URL
            https://api.github.com/repos/iconindicators/appindicators/releases
        is a modification of the project homepage URL
            https://github.com/iconindicators/appindicators
        '''
        releases_api_url = self.get_project_url_homepage() + "/releases"
        return releases_api_url.replace( 'github.com', 'api.github.com/repos' )


    def get_project_authors_names_emails( self ):
        '''
        Extract the authors (and emails) from the project metadata.
        https://stackoverflow.com/a/75803208/2156453
        '''
        email_message_object = (
            email.message_from_string(
                f'To: { self.project_metadata[ "Author-email" ] }',
                policy = email.policy.default, ) )

        authors_emails = [ ]
        for address in email_message_object[ "to" ].addresses:
            authors_emails.append( [ address.display_name, address.addr_spec ] )

        return authors_emails


    def _check_for_newer_version( self ):
        data_json = (
            self.get_json(
                self.get_project_url_releases_api(),
                logger = self.get_logging() ) )

        version_github = ""
        if data_json:
            for item in data_json:
                if isinstance( item, dict ):
                    for key in item:
                        if key == "assets":
                            assets = item[ key ]
                            for asset in assets:
                                name = asset[ "name" ]
                                if self.indicator_name in name and "whl" in name:
                                    version_github = name.split( '-' )[ 1 ]
                                    break

                        if version_github:
                            break

                if version_github:
                    break

        if version_github:
            if self.versiontuple( self.get_version() ) < self.versiontuple( version_github ):
                self.new_version_available = True
                self.show_notification(
                    _( "New version of {0} available..." ).format( self.indicator_name ),
                    _( "Refer to the Preferences for details." ) )


    @staticmethod
    def get_json(
        url,
        data = None,
        logger = None ):
        '''
        Download JSON from a URL.

        If data is not None, the data is serialised to a JSON object and POSTed
        to the URL.

        Optional logger may be passed in.

        On success, returns the JSON.

        Returns None on exception (timeout, network error); further details, if
        available, are logged.

        https://stackoverflow.com/q/72388829/2156453
        https://stackoverflow.com/q/8763451/2156453
        '''
        try:
            data_ = data
            if data:
                data_ = json.dumps( data ).encode( "utf-8" ) # Convert to bytes.

            with (
                urlopen(
                    url,
                    data = data_,
                    timeout = IndicatorBase.TIMEOUT_IN_SECONDS ) ) as f:

                json_ = json.loads( f.read().decode( "utf-8" ) )

        except ( HTTPError, URLError, TimeoutError ) as e:
            if logger is not None:
                logger.error( f"Error downloading from { url }" )
                logger.exception( e )

            json_ = None

        return json_


    @staticmethod
    def download(
        url,
        filename,
        logger = None ):
        '''
        Download the contents of the given URL and save to file.

        Optional logger may be passed in.
        '''
        try:
            with urlopen( url, timeout = IndicatorBase.TIMEOUT_IN_SECONDS ) as f_in:
                IndicatorBase.write_text_file( filename, f_in.read().decode() )

            downloaded = True

        except ( HTTPError, URLError, TimeoutError ) as e:
            if logger is not None:
                logger.error( f"Error downloading from { url }" )
                logger.exception( e )

            downloaded = False

        return downloaded


    @staticmethod
    def url_is_okay(
        url ):
        '''
        Download the URL and if a response code of 200 is received, return True;
        otherwise, return False.
        '''
        url_is_okay = False
        try:
            with urlopen( url, timeout = 5 ) as response:
                if response.status == 200:
                    url_is_okay = True

        except ( HTTPError, URLError, TimeoutError ):
            url_is_okay = False

        return url_is_okay


    @staticmethod
    def get_project_metadata(
        indicator_name ):
        '''
        Read the pyproject.toml metadata either
            via pip (production)
        or
            parsing a .whl in the release folder (development).

        https://stackoverflow.com/q/75801738/2156453
        https://stackoverflow.com/q/76143042/2156453
        '''
        try:
            # Start by looking in production...
            project_metadata = metadata.metadata( indicator_name )
            error_message = None

        except metadata.PackageNotFoundError:
            # No pip information found so try development...
            wheel_in_release, error_message = (
                IndicatorBase._get_wheel_in_release( indicator_name ) )

            if wheel_in_release is None:
                project_metadata = None

            else:
                metadata_distributions = (
                    metadata.distributions( path = [ wheel_in_release ] ) )

                first_metadata = next( metadata_distributions, None )
                if first_metadata is None:
                    project_metadata = None
                    error_message = (
                        "No metadata was found in " +
                        f"{ wheel_in_release.absolute() }" )

                else:
                    project_metadata = first_metadata.metadata

        return project_metadata, error_message


    def _initialise_desktop_file_in_user_home( self ):
        '''
        If the .desktop file is not present in $HOME/.config/autostart
        copy from
            $HOME/.local/venv_indicators
        when running in production, or copy from
            release/wheel/dist_{indicator}/*.whl
        when running in development.
        '''
        home_config_autostart = self._get_home_config_autostart()
        home_config_autostart.mkdir( parents = True, exist_ok = True )

        desktop_file_in_home_config_autostart = (
            self._get_desktop_file_in_home_config_autostart() )

        # When running in production, this resolves to the .desktop file
        # within the installation from GitHub.
        #
        # When running in development, this resolves to a non-existent path.
        #
        # Use this difference to discriminate running in production versus
        # development.
        desktop_file_production = (
            Path( __file__ ).parent /
            "platform" /
            "linux" /
            self._get_desktop_file() )

        message = ""
        if desktop_file_in_home_config_autostart.exists():
            if desktop_file_production.exists():
                self._upgrade_desktop_file_in_home_config_autostart(
                    self.read_text_file( desktop_file_production ) )

            else:
                temporary_desktop_file = tempfile.NamedTemporaryFile()
                message = (
                    self._extract_desktop_file_from_wheel(
                        temporary_desktop_file.name ) )

                if message is None:
                    self._upgrade_desktop_file_in_home_config_autostart(
                        self.read_text_file( temporary_desktop_file.name ) )

        else:
            if desktop_file_production.exists():
                shutil.copy(
                    desktop_file_production,
                    desktop_file_in_home_config_autostart )

            else:
                message = (
                    self._extract_desktop_file_from_wheel(
                        desktop_file_in_home_config_autostart ) )

        return message


    @staticmethod
    def _get_home_config_autostart():
        return Path.home() / ".config" / "autostart"


    def _get_desktop_file( self ):
        return self.indicator_name + ".py.desktop"


    def _get_desktop_file_in_home_config_autostart( self ):
        return (
            IndicatorBase._get_home_config_autostart() /
            self._get_desktop_file() )


    def _extract_desktop_file_from_wheel(
        self,
        destination ):
        '''
        Extract the .desktop file from a .whl in the release directory.

        On success, returns None; otherwise returns an error message.
        '''
        wheel_in_release, error_message = (
            self._get_wheel_in_release( self.indicator_name ) )

        if wheel_in_release:
            desktop_file_in_wheel = (
                f"{ self.indicator_name }/platform/linux/"
                f"{ self._get_desktop_file() }" )

            with ZipFile( wheel_in_release, 'r' ) as z:
                if desktop_file_in_wheel in z.namelist():
                    desktop_file_in_tmp = (
                        z.extract( desktop_file_in_wheel, path = "/tmp" ) )

                    shutil.copy( desktop_file_in_tmp, destination )

                else:
                    error_message = (
                        f"Unable to locate { desktop_file_in_wheel } in "
                        f"{ wheel_in_release.absolute() }." )

            z.close()

        return error_message


    @staticmethod
    def _get_wheel_in_release(
        indicator_name ):

        error_message = None

        path_wheel = (
            Path( __file__ ).parent.parent.parent.parent /
            "release" /
            "wheel" /
            f"dist_{ indicator_name }" )

        first_wheel = next( path_wheel.glob( "*.whl" ), None )
        if first_wheel is None:
            error_message = (
                f"Unable to locate a .whl in { path_wheel.absolute() }" )

        return first_wheel, error_message


    def _upgrade_desktop_file_in_home_config_autostart(
        self,
        contents_of_desktop_file_in_production_or_wheel ):
        '''
        The .desktop may be an older version with
            - an Exec without a sleep
            - obsolete tags, such as X-GNOME-Autostart-Delay
            - missing tags since added

        Comment out obsolete tags, add missing tags and retrieve the delay.
        '''
        output = ""
        delay = ""
        autostart_enabled_present = False
        exec_with_sleep_present = False
        terminal_present = False
        made_a_change = False

        lines = (
            self.read_text_file(
                self._get_desktop_file_in_home_config_autostart() ) )

        for line in lines:
            if line.startswith( self._DOT_DESKTOP_AUTOSTART_ENABLED + '=' ):
                output += line
                autostart_enabled_present = True

            elif line.startswith( self._DOT_DESKTOP_AUTOSTART_DELAY + '=' ):
                # Does not work in Debian et al.
                # Capture the delay and comment out the line.
                delay = line.split( '=' )[ 1 ].strip()
                output += '#' + line
                made_a_change = True

            elif line.startswith( self._DOT_DESKTOP_EXEC + '=' ):
                if "sleep" in line:
                    # Assume to be part of the install and not user created.
                    output += line
                    exec_with_sleep_present = True

                else:
                    # Comment out and eventually replace with sleep version.
                    output += '#' + line
                    made_a_change = True

            elif line.startswith( self._DOT_DESKTOP_TERMINAL + '=' ):
                output += line
                terminal_present = True

            else:
                output += line

        tags_missing = (
            not autostart_enabled_present
            or
            not exec_with_sleep_present
            or
            not terminal_present )

        if tags_missing:
            # From the .desktop file, either from the production installation
            # directory, or the development release .whl, extract the
            #    Exec (with sleep)
            #    X-GNOME-Autostart-enabled
            #    Terminal
            # and update the .desktop in $HOME/.config/autostart
            for line in contents_of_desktop_file_in_production_or_wheel:
                if line.startswith( '#' ):
                    continue

                if line.startswith( self._DOT_DESKTOP_AUTOSTART_ENABLED ):
                    if not autostart_enabled_present:
                        output += line
                        made_a_change = True

                elif line.startswith( self._DOT_DESKTOP_EXEC ):
                    if not exec_with_sleep_present:
                        line_ = (
                            line.replace( "{indicator}", self.indicator_name ) )

                        if delay:
                            output += line_.replace( '0', delay )

                        made_a_change = True

                elif line.startswith( self._DOT_DESKTOP_TERMINAL ):
                    if not terminal_present:
                        output += line
                        made_a_change = True

        if made_a_change:
            self.write_text_file(
                self._get_desktop_file_in_home_config_autostart(),
                output )


    def initialise_logging( self ):
        logger = logging.getLogger( self.indicator_name )
        logger.setLevel( logging.DEBUG )

        handler = (
            TruncatedFileHandler(
                Path.home() / ( self.indicator_name + ".log" ) ) )

        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s" ) )

        logger.addHandler( handler )


    def _initialise_system_bus_listeners( self ):
        '''
        When returning from a screen lock/blank or suspend, on some
        distributions, indicators with a text label adjacent to the icon only
        displays the icon (until the indicator does a scheduled refresh and
        then the text label displays).

        More details of the issue:
            https://discourse.gnome.org/t/appindicator-icon-labels-absent-after-return-from-lock-screen/33863
            https://discussion.fedoraproject.org/t/appindicator-icon-labels-absent-after-return-from-lock-screen-in-gnome-except-on-fedora/181342

        To workaround this issue, listen for when the screen lock/blank and
        suspend are terminated (using D-BUS signals) and then kick off an
        update.

        References:
            https://api.pygobject.gnome.org/Gio-2.0/class-DBusConnection.html
            https://api.pygobject.gnome.org/Gio-2.0/functions.html
            https://bbs.archlinux.org/viewtopic.php?id=238749
            https://serverfault.com/q/573379/292752
            The application 'D-feet'

        When a screen blank/lock is in place, pressing a key immediately fires
        the property change for IdleHint with a value of False.

        For the screen blank, after pressing a key, the desktop is shown after
        a second or two.  Immediately updating will update the text.

        For a screen lock, after pressing a key, the password prompt appears
        after a second or two.  On entering the password, the desktop is
        displayed after a second or two.  If the update occurs immediately after
        the property change event, the desktop will not be visible and the text
        will not be displayed.  Therefore, want a delay before updating, rather
        that immediately.

        When a suspend is in place, pressing a key immediately fires the signal
        PrepareForSleep.  The desktop more or less is shown immediately, so
        updating will update the text.

        For simplicity, set a delay for screen lock, screen blank and suspend
        before updating.
        '''
        if self._refresh_required_on_return_from_screen_lock():
            # Need to keep a global reference to the system bus otherwise,
            # for reasons unknown, the signal handler functions are not called
            # on return from screen lock/blank and suspend.
            self.system_bus = Gio.bus_get_sync( Gio.BusType.SYSTEM, None )

            self.system_bus.signal_subscribe(
                'org.freedesktop.login1',
                'org.freedesktop.DBus.Properties',
                'PropertiesChanged',
                '/org/freedesktop/login1',
                None,
                Gio.DBusSignalFlags.NONE,
                self._dbus_properties_changed_idle_hint,
                None )

            self.system_bus.signal_subscribe(
                'org.freedesktop.login1',
                'org.freedesktop.login1.Manager',
                'PrepareForSleep',
                '/org/freedesktop/login1',
                None,
                Gio.DBusSignalFlags.NONE,
                self._dbus_prepare_for_sleep,
                None )


    def _refresh_required_on_return_from_screen_lock( self ):
        '''
        Return True if running on 
            Debian 12
            Debian 13
            openSUSE Tumbleweed
            Ubuntu 24.04

        False otherwise.
        '''
        etc_os_release = self.get_etc_os_release()
        os_requires_refresh = (
            (
                'ID=debian' in etc_os_release
                and
                'VERSION_ID="12"' in etc_os_release )
            or
            (
                'ID=debian' in etc_os_release
                and
                'VERSION_ID="13"' in etc_os_release )
            or
            (
                'ID="opensuse-tumbleweed"' in etc_os_release )
            or
            (
                'ID=ubuntu' in etc_os_release
                and
                'VERSION_ID="24.04"' in etc_os_release ) )

        indicator_requires_refresh = (
            self.indicator_name
            in
            IndicatorBase._INDICATORS_REQUIRING_REFRESH_AFTER_RETURN_FROM_SCREEN_LOCK )

        return os_requires_refresh and indicator_requires_refresh


    def _dbus_properties_changed_idle_hint(
        self,
        dbus_connection,
        unique_name,
        path,
        name,
        signal_name,
        parameters,
        data ):
        '''
        Called when screen lock/blank is terminated.
        '''
        if signal_name == "PropertiesChanged":
            for parameter in parameters:
                if isinstance( parameter, dict ):
                    if "IdleHint" in parameter and not parameter[ "IdleHint" ]:
                        self.request_update(
                            delay = IndicatorBase._DELAY_AFTER_SCREEN_LOCK )

                        break


    def _dbus_prepare_for_sleep(
        self,
        dbus_connection,
        unique_name,
        path,
        name,
        signal_name,
        parameters,
        data ):
        '''
        Called when suspend is terminated.
        '''
        if signal_name == "PrepareForSleep" and not parameters[ 0 ]:
            self.request_update(
                delay = IndicatorBase._DELAY_AFTER_SCREEN_LOCK )


    @staticmethod
    def get_changelog_markdown_path():
        '''
        Return the path to CHANGELOG.md.

        Assume to be running in production and look there.
        On failure, resort to the development environment.
        '''
        changelog = Path( __file__ ).parent / "CHANGELOG.md"
        if not Path( changelog ).exists():
            changelog = Path( sys.argv[ 0 ] ).parent / "CHANGELOG.md"

        return changelog


    @staticmethod
    def get_year_in_changelog_markdown(
        changelog_markdown,
        first_year = True ):
        '''
        If first_year = True, retrieves the first/earliest year from
        CHANGELOG.md otherwise retrieves the most recent year.
        '''
        year = ""

        lines = IndicatorBase.read_text_file( changelog_markdown )
        if first_year:
            lines = reversed( lines )

        for line in lines:
            if line.startswith( "## v" ):
                left_parenthesis = line.find( '(' )
                year = (
                    line[ left_parenthesis + 1 : left_parenthesis + 1 + 4 ] )

                break

        return year


    def main( self ):
        ''' Entry point to the indicator. '''
        self.request_update()
        Gtk.main()


    def request_update(
        self,
        delay = 1 ):
        '''
        The typical flow of events is:
            Indicator starts up and kicks off an initial update.

            Subsequent updates are scheduled either by:
                The indicator returning the amount of seconds from now until
                the next update needs to occur.

                or

                The user clicks OK in the Preferences.

                or

                An indicator experiences an event and requests an update.
                For example, starting a virtual machine will request an update
                to refresh the menu.

            If there is a pending (future) update and a new request for an
            update comes along, remove the previously pending update.
        '''
        if self.lock_update.acquire( blocking = False ):
            if self.id_update > 0:
                GLib.source_remove( self.id_update )

            self.id_update = GLib.timeout_add_seconds( delay, self._update )
            self.lock_update.release()

        else:
            self.request_update(
                self._UPDATE_PERIOD_IN_SECONDS_DEFAULT )


    @abstractmethod
    def update(
        self,
        menu ):
        ''' Main update loop to be implemented by indicator. '''
        raise NotImplementedError()


    def _update( self ):
        update_start = datetime.datetime.now()

        # Disable the menu to prevent the user interacting and wreaking havoc.
        # The menu will be rebuilt as part of the update so there is no need to
        # set back to True.
        self.set_menu_sensitivity( False )

        # The user can nominate any menuitem as a secondary activate target
        # during menu construction.  However the secondary activate target can
        # only be set once the menu is built.  Therefore, keep a variable for
        # the user to set as needed.  Then set the secondary activate target
        # once the menu is built/shown.
        self.secondary_activate_target = None

        menu = Gtk.Menu()

        # Call to implementation in indicator.
        next_update_in_seconds = self.update( menu )

        if self.is_debug():
            self._add_debug_information_to_menu(
            menu,
            update_start,
            next_update_in_seconds )

        else:
            if len( menu.get_children() ) > 0:
                menu.append( Gtk.SeparatorMenuItem() )

        titles = ( _( "Preferences" ), _( "About" ), _( "Quit" ) )
        functions = ( self._on_preferences, self._on_about, Gtk.main_quit )
        for title, function in zip( titles, functions ):
            self.create_and_append_menuitem(
                menu,
                title,
                activate_functionandarguments = ( function, ) )

        self.indicator.set_menu( menu )
        menu.show_all()

        self.indicator.set_secondary_activate_target(
            self.secondary_activate_target )

        self.id_update = 0
        if next_update_in_seconds:
            # Some indicators don't return a next update time.
            self.request_update( next_update_in_seconds )

        return False


    @staticmethod
    def _add_debug_information_to_menu(
        menu,
        update_start,
        next_update_in_seconds ):

        menu_has_children = len( menu.get_children() ) > 0

        menu.prepend( Gtk.SeparatorMenuItem() )

        if next_update_in_seconds:
            delta = datetime.timedelta( seconds = next_update_in_seconds )
            next_update_date_time = datetime.datetime.now() + delta
            label = (
                "Next update:  " +
                str( next_update_date_time ).split( '.', maxsplit = 1 )[ 0 ] )

            menu.prepend( Gtk.MenuItem.new_with_label( label ) )

        time_to_update = datetime.datetime.now() - update_start
        minutes, seconds = divmod( time_to_update.seconds, 60 )
        hours, minutes = divmod( minutes, 60 )
        milliseconds = round( time_to_update.microseconds / 1000, 0 )
        label = ""
        if hours > 0:
            label += f"{ hours } hours, "

        if minutes > 0:
            label += f"{ minutes } minutes, "

        if seconds > 0:
            label += f"{ seconds } seconds"

        if milliseconds > 0 and not label:
            label += f"{ int( milliseconds ) } milliseconds"

        if not label:
            label += f"{ time_to_update.microseconds } microseconds"

        menu.prepend(
            Gtk.MenuItem.new_with_label( "Time to update:  " + label ) )

        if menu_has_children:
            menu.append( Gtk.SeparatorMenuItem() )


    def set_label_or_tooltip(
        self,
        text ):
        '''
        Sets the label and tooltip assuming this is supported.
        Returns True if the operation is supported; False otherwise.
        For example, on Lubuntu 22.04 LXQt, there is no icon label and the
        tooltip contains the indicator source filename and so would return a
        False value.
        '''
        label_or_tooltip_update_supported = False
        if self._is_label_or_tooltip_update_supported():
            label_or_tooltip_update_supported = True
            self.indicator.set_label( text, text )
            self.indicator.set_title( text )

        return label_or_tooltip_update_supported


    def set_icon(
        self,
        icon ):
        '''
        Sets the icon assuming this is supported.
        Returns True if the operation is supported; False otherwise.
        For example, on Lubuntu 22.04 LXQt, the icon cannot be changed once set
        and so would return a False value.
        '''
        icon_update_supported = self._is_icon_update_supported()
        if icon_update_supported:
            self.indicator.set_icon_full( icon, "" )

        return icon_update_supported


    def get_icon_name( self ):
        '''
        Get the name of the icon for the indicator to be passed to the desktop
        environment for display.

        GTK will take an icon and display it as expected.

        The exception is if the icon filename ends with "-symbolic" (before the
        extension).

        In this case, GTK will take the colour in the icon (say a generic flat
        #777777) and replace it with a suitable colour to make the current
        theme/background/colour.

        Refer to this discussion:
            https://discourse.gnome.org/t/what-colour-to-use-for-a-custom-adwaita-icon/19064

        If the icon with "-symbolic" cannot be found, it appears the desktop
        environment as a fallback will look for the icon name without the
        "-symbolic" which is the hicolor.

        When updating/replacing an icon, the desktop environment appears to
        cache.  So perhaps first try:

            sudo touch $HOME/.local/share/icons/hicolor && sudo gtk-update-icon-cache

        and if that fails, either log out/in or restart.
        '''
        return self.indicator_name + "-symbolic"


    def is_debug( self ):
        ''' Return true if debug mode is enabled.  False otherwise. '''
        return self.debug


    def show_notification(
        self,
        summary,
        message,
        icon = None ):
        '''
        Shows an on-screen notification.
        If the icon is None, the indicator icon is shown.
        '''
        _icon = icon
        if icon is None:
            _icon = self.get_icon_name()

        if isinstance( _icon, PosixPath ):
            _icon = str( _icon )

        Notify.Notification.new( summary, message, _icon ).show()


    def set_secondary_activate_target(
        self,
        menuitem ):
        '''
        Assign the secondary activation target, typically mouse middle button
        click, to the menuitem.
        '''
        self.secondary_activate_target = menuitem


    def request_mouse_wheel_scroll_events(
        self,
        functionandarguments ):
        '''
        Registers a function (and arguments) to be called on mouse wheel scroll.

        The function must have the form:

            def on_mouse_wheel_scroll(
                self, indicator, delta, scroll_direction )

        The name of the function may be any name.
        The arguments must be present as specified.
        Additional arguments may be specified.
        '''
        self.indicator.connect(
            "scroll-event",
            self._on_mouse_wheel_scroll,
            functionandarguments )


    def _on_mouse_wheel_scroll(
        self,
        indicator,
        delta,
        scroll_direction,
        functionandarguments ):

        if self.indicator.get_menu().get_children()[ 0 ].get_sensitive():
            # Disabled during update/Preferences/About
            if len( functionandarguments ) == 1:
                functionandarguments[ 0 ]( indicator, delta, scroll_direction )

            else:
                functionandarguments[ 0 ](
                    indicator,
                    delta,
                    scroll_direction,
                    *functionandarguments[ 1 : ] )


    def _get_session_type( self ):
        ''' Get the session type as required. '''
        if self.session_type is None:
            self.session_type = (
                self.process_run(
                    "echo $XDG_SESSION_TYPE",
                    logger = self.get_logging() )[ 0 ] )

        return self.session_type


    def get_session_type( self ):
        '''
        Return the session type.
        '''
        return self._get_session_type()


    def is_session_type_wayland( self ):
        '''
        Return True if running under Wayland.
        '''
        return self.get_session_type() == self.SESSION_TYPE_WAYLAND


    def is_session_type_x11( self ):
        '''
        Return True if running under X11.
        '''
        return self.get_session_type() == self.SESSION_TYPE_X11


    def is_desktop_budgie( self ):
        '''
        Return True if the desktop is Budgie; False otherwise.

        Note that Budgie:GNOME desktop will return false.
        '''
        return self.get_current_desktop() == self._DESKTOP_BUDGIE


    def is_gnome_shell_extension_installed(
        self,
        extension ):
        '''
        Return True if the named extension is present; False otherwise.

        The parameter extension must be the same as that which will be present
        in the extension folder.  For example: 
            activate-window-by-title@lucaswerkmeister.de
        '''
        installed = True

        files = (
            self.process_run(
                "ls $HOME/.local/share/gnome-shell/extensions",
                ignore_stderr_and_non_zero_return_code = True,
                logger = self.get_logging() )[ 0 ] )

        if extension not in files:
            files = (
                self.process_run(
                    "ls /usr/share/gnome-shell/extensions",
                    ignore_stderr_and_non_zero_return_code = True,
                    logger = self.get_logging() )[ 0 ] )

            if extension not in files:
                installed = False

        return installed


    def _on_about(
        self,
        menuitem ):

        self.set_menu_sensitivity( False )
        self.indicator.set_secondary_activate_target( None )

        about_dialog = Gtk.AboutDialog()
        about_dialog.set_transient_for( menuitem.get_parent().get_parent() )

        authors_and_emails = self.get_project_authors_names_emails()

        website = self.get_project_url_homepage()

        authors_and_websites = [ ]
        for author_and_email in authors_and_emails:
            authors_and_websites.append(
                author_and_email[ 0 ] + " " + website )

        about_dialog.set_authors( authors_and_websites )
        about_dialog.set_artists(
            self.artwork if self.artwork else authors_and_websites )

        about_dialog.set_comments( self.comments )

        changelog_markdown_path = self.get_changelog_markdown_path()

        authors = [
            author_and_email[ 0 ]
            for author_and_email in authors_and_emails ]

        start_year = self.get_year_in_changelog_markdown( changelog_markdown_path )
        end_year = str( datetime.datetime.now().year )
        if start_year == end_year:
            years = f"{ end_year }"

        else:
            years = f"{ start_year } - { end_year }"

        about_dialog.set_copyright(
            f"Copyright \xa9 { years } { ' '.join( authors ) }" )

        about_dialog.set_license_type( Gtk.License.GPL_3_0 )
        about_dialog.set_logo_icon_name( self.get_icon_name() )
        about_dialog.set_program_name( self.indicator_name_human_readable )
        about_dialog.set_translator_credits( _( "translator-credits" ) )
        about_dialog.set_version( self.get_version() )
        about_dialog.set_website( website )
        about_dialog.set_website_label( website )

        if self.creditz:
            about_dialog.add_credit_section( _( "Credits" ), self.creditz )

        self._add_hyperlink_label(
            about_dialog,
            changelog_markdown_path,
            _( "View the" ),
            _( "changelog" ),
            _( "text file." ) )

        error_log = Path.home() / ( self.indicator_name + ".log" )
        if error_log.is_file():
            self._add_hyperlink_label(
                about_dialog,
                error_log,
                _( "View the" ),
                _( "error log" ),
                _( "text file." ) )

        about_dialog.run()
        about_dialog.destroy()
        self.set_menu_sensitivity( True )
        self.indicator.set_secondary_activate_target(
            self.secondary_activate_target )


    @staticmethod
    def _add_hyperlink_label(
        about_dialog,
        file_path,
        left_text,
        anchor_text,
        right_text ):

        file_ = f"\'file://{ str( file_path ) }\'"
        title = f"title=\'file://{ str( file_path ) }\'>"

        markup = (
            f"{ left_text }" +
            f" <a href={ file_ } { title }{ anchor_text }</a> " +
            f"{ right_text }" )

        label = Gtk.Label()
        label.set_markup( markup )
        label.show()
        about_dialog.get_content_area().get_children()[
            0 ].get_children()[
                2 ].get_children()[
                    0 ].pack_start( label, False, False, 0 )


    @abstractmethod
    def on_preferences(
        self,
        dialog ):
        '''
        Not implemented!
        '''
        raise NotImplementedError()


    def _on_preferences(
        self,
        menuitem ):

        self.set_menu_sensitivity( False )
        self.indicator.set_secondary_activate_target( None )

        dialog = self.create_dialog( menuitem, _( "Preferences" ) )

        # Call to implementation in indicator.
        response_type = self.on_preferences( dialog )
        dialog.destroy()

        if response_type == Gtk.ResponseType.OK:
            self.request_save_config()

            # Allow a second for the lock to release so the update will proceed.
            self.request_update( 1 )

        else:
            self.set_menu_sensitivity( True )
            self.indicator.set_secondary_activate_target(
                self.secondary_activate_target )


    def set_menu_sensitivity(
        self,
        toggle ):
        '''
        Set the sensitivity of the menu (and all menuitems) as per the value of
        toggle (either True or False).
        '''
        menuitems = self.indicator.get_menu().get_children()
        # On the first update, the menu only contains the "initialising"
        # menu item, so ignore.
        if len( menuitems ) > 1:
            for menuitem in self.indicator.get_menu().get_children():
                menuitem.set_sensitive( toggle )


    @staticmethod
    def get_etc_os_release():
        '''
        Return the result of calling
            cat /etc/os-release
        '''
        return IndicatorBase.process_run( "cat /etc/os-release" )[ 0 ]


    @staticmethod
    def is_calendar_supported():
        '''
        The calendar package is unavailable on some distributions.
        '''
        etc_os_release = IndicatorBase.get_etc_os_release()
        is_manjaro = "NAME=\"Manjaro Linux\"" in etc_os_release
        is_opensuse_tumbleweed = (
            "NAME=\"openSUSE Tumbleweed\"" in etc_os_release )

        return not is_manjaro and not is_opensuse_tumbleweed


    def is_clipboard_supported( self ):
        '''
        Returns true if clipboard/primary copy/paste is supported;
        false otherwise.

        On Ubuntu 20.04 calling wl-copy/wl-paste under Wayland,
        the desktop session crashes:

            https://gitlab.gnome.org/GNOME/mutter/-/issues/1690

        This was not fixed for the version of GNOME used in Ubuntu 20.04.
        '''
        return (
            self.is_session_type_x11()
            or (
                self.is_session_type_wayland()
                and
                "UBUNTU_CODENAME=focal" not in self.get_etc_os_release() ) )


    def copy_to_clipboard_or_primary(
        self,
        text,
        is_primary = False ):
        ''' Send text to the clipboard or primary. '''
        if self.is_session_type_wayland():
            command = f"echo \"{ text }\" | wl-copy "
            if is_primary:
                command += "--primary "

            # The call to wl-copy does not close stderr,
            # effectively not returning and so execution hangs.
            #
            # Workaround: pipe stderr to null.
            #
            # References:
            #   https://bbs.archlinux.org/viewtopic.php?id=291927
            #   https://github.com/bugaevc/wl-clipboard/issues/212
            #   https://github.com/bugaevc/wl-clipboard/pull/110
            #   https://github.com/bugaevc/wl-clipboard/pull/154
            command += "2>/dev/null"
            self.process_run( command, logger = self.get_logging() )

        else:
            selection = Gdk.SELECTION_CLIPBOARD
            if is_primary:
                selection = Gdk.SELECTION_PRIMARY

            Gtk.Clipboard.get( selection ).set_text( text, -1 )


    def copy_from_clipboard( self ):
        '''
        Obtain text from the clipboard.
        If there was no text copied or an error occurred, None is returned.
        '''
        text_in_clipboard = None
        if self.is_session_type_wayland():
            text_in_clipboard = (
                self.process_run(
                    "wl-paste",
                    logger = self.get_logging() )[ 0 ] )

        else:
            text_in_clipboard = (
                Gtk.Clipboard.get(
                    Gdk.SELECTION_CLIPBOARD ).wait_for_text() )

        return text_in_clipboard


    def copy_from_primary(
        self,
        primary_received_callback_function ):
        '''
        To receive the text from the primary input, a callback function
        is required, the simplest of which for example is:

            def primary_received_callback_function( text ):
                print( text )

        On success, the text parameter to the callback function
        will contain the primary text; otherwise None.
        '''
        if self.is_session_type_wayland():
            # GTK interacts with the X11 clipboard via a user callback
            # function to receive the selection.
            #
            # Under Wayland, there is no equivalent callback and instead,
            # wl-paste is called via a terminal.
            #
            # Shield the user from having to know about Wayland or X11 by
            # wrapping wl-paste within a callback function.
            #
            # Have found that text selected in Geany and calling
            #   wl-paste --primary
            # will throw an exception and is logged.
            stdout_, stderr_, return_code = (
                self.process_run(
                    "wl-paste --primary",
                    logger = self.get_logging() ) )

            if stderr_ or return_code != 0:
                text = None

            else:
                text = stdout_

            primary_received_callback_function( text )

        else:
            Gtk.Clipboard.get( Gdk.SELECTION_PRIMARY ).request_text(
                self._clipboard_primary_text_received_function,
                primary_received_callback_function )


    @staticmethod
    def _clipboard_primary_text_received_function(
        clipboard,
        text,
        primary_received_callback_function ):
        '''
        A callback function is required by GTK to obtain text from the primary
        when running under X11:

            https://lazka.github.io/pgi-docs/#Gtk-3.0/classes/Clipboard.html#Gtk.Clipboard.request_text

        When running under Wayland, the package wl-paste is called directly
        and no callback is required.

        However, so that a user can retrieve the text from the primary without
        having to know whether running under X11 or Wayland, the Wayland method
        also uses the same callback mechanism.
        '''
        primary_received_callback_function( text )


    def get_gnome_shell_version( self ):
        '''
        If GNOME Shell is installed, return the version as a floating point
        number.

        Otherwise, return -1.0
        '''
        version = -1.0
        result = (
            self.process_run(
                "which gnome-shell",
                ignore_stderr_and_non_zero_return_code = True,
                logger = self.get_logging() )[ 0 ] )

        if len( result ) > 0:
            result = (
                self.process_run(
                    "gnome-shell --version",
                    ignore_stderr_and_non_zero_return_code = True,
                    logger = self.get_logging() )[ 0 ] )

            try:
                version = float( result.split()[ -1 ] )

            except ValueError:
                version = -1.0

        return version


    def use_radiomenuitem_workaround( self ):
        '''
        On
            Debian 13 (GNOME Shell 48)
            Fedora 42 (GNOME Shell 48)
            Fedora 43 (GNOME Shell 49)
            Manjaro 26 (GNOME Shell 49)
            openSUSE Tumbleweed (GNOME Shell 49)
            Ubuntu 24.04 (GNOME Shell 46)

        a radiomenuitem's text is out of alignment with respect to a menuitem's
        text.

        Using a menuitem with a bullet symbol prepended to the text instead of
        a radiomenuitem results in the text being aligned.

        However, for the distributions
            Debian 12 (GNOME Shell 43)
            Kubuntu 24.04
            Linux Mint 22 Cinnamon
            Lubuntu 24.04
            Manjaro KDE 24
            Manjaro KDE 25
            Ubuntu 22.04 (GNOME Shell 42)
            Ubuntu Budgie 24.04
            Ubuntu MATE 24.04 MATE
            Ubuntu UNITY 24.04
            Xubuntu 24.04

        the text is no longer aligned, so continue to use a radiomenuitem.        

        Apply this workaround only to those distributions with gnome-shell
        with version 44+

        https://discourse.gnome.org/t/indent-for-radiomenuitem-changed-somewhere-around-gnome-version-46/33717
        '''
        return (
            self.get_gnome_shell_version()
            >=
            IndicatorBase._GNOME_SHELL_VERSION_FOR_RADIOMENUITEM_WORKAROUND )


    def _get_play_sound_complete_command( self ):
        '''
        Determine if paplay is present and if not, then pw-play.
        If neither are present, log.

        Have found on Kubuntu 22.04 et al that pw-play is unstable,
        so look look for paplay before pw-play.

        Determine if complete.oga is present; if not log.

        If pw-play / paplay are present, return the path to that executable.
        If complete.oga is present, return the path to the file.

        If either pw-play / paplay or complete.oga are not present, return None.
        '''
        if self.play_sound_complete_command is None:
            command = (
                self.process_run(
                    "which paplay",
                    ignore_stderr_and_non_zero_return_code = True,
                    logger = self.get_logging() )[ 0 ] )

            if len( command ) == 0:
                command = (
                    self.process_run(
                        "which pw-play",
                        ignore_stderr_and_non_zero_return_code = True,
                        logger = self.get_logging() )[ 0 ] )

                if len( command ) == 0:
                    command = None
                    self.get_logging().error(
                        "Unable to locate pw-play nor paplay." )

            complete_oga = "/usr/share/sounds/freedesktop/stereo/complete.oga"
            file_ = (
                self.process_run(
                    f"ls { complete_oga }",
                    ignore_stderr_and_non_zero_return_code = True,
                    logger = self.get_logging() )[ 0 ] )

            if len( file_ ) == 0:
                file_ = None
                self.get_logging().error( f"Could not find { complete_oga }." )

            if command and file_:
                self.play_sound_complete_command = f"{ command } { file_ }"

        return self.play_sound_complete_command


    def get_play_sound_complete_command( self ):
        '''
        Return the full command to play a sound,
        either pw-play for pipewire, or paplay for pulseaudio,
        followed by the full path to the sound file complete.oga.

        If neither pw-play nor paplay can be found,
        or complete.oga is not found, None is returned
        and the underlying issue is logged.
        '''
        return self._get_play_sound_complete_command()


    def create_dialog(
        self,
        parent_widget,
        title,
        content_widget = None,
        buttons_responsetypes = (
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK, Gtk.ResponseType.OK ),
        default_size = None ):
        '''
        Create a dialog.
        '''
        dialog = (
            Gtk.Dialog(
                title,
                self._get_parent( parent_widget ),
                Gtk.DialogFlags.MODAL ) )

        dialog.add_buttons( *buttons_responsetypes )

        if default_size:
            dialog.set_default_size( *default_size )

        if content_widget:
            dialog.get_content_area().pack_start(
                content_widget, True, True, 0 )

        dialog.set_border_width( 5 )

        return dialog


    def show_dialog_ok_cancel(
        self,
        parent_widget,
        message,
        title = None ):
        '''
        Show and ok/cancel dialog.
        '''
        return (
            self._show_dialog(
                parent_widget,
                message,
                Gtk.MessageType.QUESTION,
                Gtk.ButtonsType.OK_CANCEL,
                title = title ) )


    def show_dialog_yes_no(
        self,
        parent_widget,
        message,
        title = None ):
        '''
        Show a yes/no dialog.
        '''
        return (
            self._show_dialog(
                parent_widget,
                message,
                Gtk.MessageType.QUESTION,
                Gtk.ButtonsType.YES_NO,
                title = title ) )


    def show_dialog_ok(
        self,
        parent_widget,
        message,
        title = None,
        message_type = Gtk.MessageType.ERROR ):
        '''
        Show an ok dialog.
        '''
        return (
            self._show_dialog(
                parent_widget,
                message,
                message_type,
                Gtk.ButtonsType.OK,
                title = title ) )


    @staticmethod
    def show_dialog_message(
        text,
        secondary_text,
        message_type = Gtk.MessageType.ERROR ):
        '''
        Show dialog with a text message (and optional secondary text message).
        '''
        dialog = (
            Gtk.MessageDialog(
            message_type = message_type,
            buttons = Gtk.ButtonsType.OK,
            text = text ) )

        if secondary_text:
            dialog.format_secondary_text( secondary_text )

        dialog.run()
        dialog.destroy()


    def _show_dialog(
        self,
        parent_widget,
        message,
        message_type,
        buttons_type,
        title = None ):

        dialog = (
            Gtk.MessageDialog(
                self._get_parent( parent_widget ),
                Gtk.DialogFlags.MODAL,
                message_type,
                buttons_type,
                message ) )

        dialog.set_title( self.indicator_name if title is None else title )

        for child in dialog.get_message_area().get_children():
            if isinstance( child, Gtk.Label ):
                # Allow the label to be highlighted for copy/paste.
                child.set_selectable( True )

        response = dialog.run()
        dialog.destroy()
        return response


    def _get_parent(
        self,
        widget ):

        parent = widget
        while parent is not None:
            if isinstance( parent, ( Gtk.Dialog, Gtk.Window ) ):
                # Stop when the widget is a Dialog/Window.
                break

            parent = parent.get_parent()

        return parent


    def create_preferences_common_widgets( self ):
        '''
        Create the widgets common to all indicators for display in the
        Preferences dialog.
        '''
        autostart = False
        delay = 0

        lines = (
            self.read_text_file(
                self._get_desktop_file_in_home_config_autostart() ) )

        for line in lines:
            if line.startswith( self._DOT_DESKTOP_AUTOSTART_ENABLED + "=true" ):
                autostart = True

            starts_with_dot_desktop_exec = (
                line.startswith( self._DOT_DESKTOP_EXEC ) )

            if starts_with_dot_desktop_exec and "sleep" in line:
                delay = int(
                    line.split( "sleep" )[ 1 ].split( "&&" )[ 0 ].strip() )

        autostart_checkbutton = (
            self.create_checkbutton(
                _( "Autostart" ),
                tooltip_text = _( "Run the indicator automatically." ),
                active = autostart ) )

        autostart_spinner = (
            self.create_spinbutton(
                delay,
                0,
                1000,
                tooltip_text = _( "Start up delay (seconds)." ),
                sensitive = autostart_checkbutton.get_active() ) )

        autostart_checkbutton.connect(
            "toggled",
            self.on_radio_or_check_button,
            True,
            autostart_spinner )

        box_autostart = (
            self.create_box(
                (
                    ( autostart_checkbutton, False ),
                    ( autostart_spinner, False ) ),
                margin_top = self.INDENT_WIDGET_TOP ) )

        latest_version_checkbutton = (
            self.create_checkbutton(
                _( "Check Latest Version" ),
                tooltip_text = _(
                    "Check for the latest version " +
                    "of the indicator on start up." ),
                active = self.check_latest_version ) )

        box_latest_version = (
            self.create_box(
                ( ( latest_version_checkbutton, False ), ),
                margin_top = self.INDENT_WIDGET_TOP ) )

        if self.new_version_available and self.check_latest_version:
            url = f"{ self.get_project_url_homepage() }"

            label = Gtk.Label.new()
            label.set_markup( _(
                "An update is available at " +
                "<a href=\"{0}\">{1}</a>" ).format( url, url ) )

            box_new_version = (
                self.create_box(
                    ( ( label, False ), ),
                    orientation = Gtk.Orientation.VERTICAL ) )

            boxes = (
                ( ( box_autostart, False ),
                  ( box_latest_version, False ),
                  ( box_new_version, False ) ) )

        else:
            boxes = (
                ( ( box_autostart, False ),
                  ( box_latest_version, False ) ) )

        box = self.create_box( boxes, orientation = Gtk.Orientation.VERTICAL )

        return (
            autostart_checkbutton,
            autostart_spinner,
            latest_version_checkbutton,
            box )


    def set_preferences_common_attributes(
        self,
        is_set,
        delay,
        check_latest_version ):
        '''
        Set the values for the preferences common to all indicators.
        '''
        self.check_latest_version = check_latest_version

        output = ""
        lines = (
            self.read_text_file(
                self._get_desktop_file_in_home_config_autostart() ) )

        for line in lines:
            line_starts_with_dot_desktop_autostart_enabled = (
                line.startswith(
                    self._DOT_DESKTOP_AUTOSTART_ENABLED ) )

            if line_starts_with_dot_desktop_autostart_enabled:
                output += (
                    self._DOT_DESKTOP_AUTOSTART_ENABLED +
                    '=' +
                    str( is_set ).lower() +
                    '\n' )

            elif line.startswith( self._DOT_DESKTOP_EXEC ):
                parts = line.split( "sleep" )
                right = parts[ 1 ].split( "&&" )[ 1 ]
                output += (
                    parts[ 0 ] +
                    "sleep " + str( delay ) +
                    " &&" +
                    right )

            elif len( line.strip() ):
                output += line

        self.write_text_file(
            self._get_desktop_file_in_home_config_autostart(),
            output )


    def create_and_append_menuitem(
        self,
        menu,
        label,
        name = None,
        activate_functionandarguments = None,
        indent = ( 0, 0 ),
        is_secondary_activate_target = False,
        text_before_indent = "" ):
        '''
        indent:
            First element: indent level when adding to a non-detachable menu.
            Second element: equivalent for a detachable menu.
        '''
        indent_amount = self._get_menu_indent_amount( indent )
        label_ = text_before_indent + indent_amount + label
        menuitem = Gtk.MenuItem.new_with_label( label_ )

        if name:
            menuitem.set_name( name )

        if activate_functionandarguments:
            menuitem.connect( "activate", *activate_functionandarguments )

        if is_secondary_activate_target:
            self.secondary_activate_target = menuitem

        menu.append( menuitem )
        return menuitem


    def create_and_insert_menuitem(
        self,
        menu,
        label,
        index,
        name = None,
        activate_functionandarguments = None,
        indent = ( 0, 0 ),
        is_secondary_activate_target = False ):
        '''
        indent:
            First element: indent level when adding to a non-detachable menu.
            Second element: equivalent for a detachable menu.
        '''
        menuitem = (
            self.create_and_append_menuitem(
                menu,
                label,
                name = name,
                activate_functionandarguments = activate_functionandarguments,
                indent = indent,
                is_secondary_activate_target = is_secondary_activate_target ) )

        menu.reorder_child( menuitem, index )
        return menuitem


    def create_and_append_radiomenuitem(
        self,
        menu,
        label,
        activate_functionandarguments = None,
        indent = ( 0, 0 ) ):
        '''
        Creates a single (isolated, not part of a group) RadioMenuItem that is
        enabled/active.

        indent:
            First element: indent level when adding to a non-detachable menu.
            Second element: equivalent for a detachable menu.
        '''
        indent_amount = self._get_menu_indent_amount( indent )
        menuitem = (
            Gtk.RadioMenuItem.new_with_label( [ ], indent_amount + label ) )

        menuitem.set_active( True )

        if activate_functionandarguments:
            menuitem.connect( "activate", *activate_functionandarguments )

        menu.append( menuitem )
        return menuitem


    def _get_menu_indent_amount(
        self,
        indent = ( 0, 0 ) ):
        '''
        When adding a menuitem to a submenu,
        under GNOME the menuitem appears in the same menu as the submenu
        and requires an indent added to look correct.

        Under Kubuntu et al, menuitems of a submenu appear as a separate,
        detached menu and so require no indent.

        The first value of the indent argument refers to the indent for
        a submenu's menuitems under GNOME and similar layouts.
        The second value of the indent argument refers to the indent for
        a submenu's menuitems under Kubuntu and similar layouts.
        '''
        indent_amount = "      "
        indent_small = (
            self.get_current_desktop() == self._DESKTOP_KDE )

        if indent_small:
            indent_amount = "   "

        detatched_submenus = (
            self.get_current_desktop() == self._DESKTOP_BUDGIE or
            self.get_current_desktop() == self._DESKTOP_BUDGIE_GNOME or
            self.get_current_desktop() == self._DESKTOP_ICEWM or
            self.get_current_desktop() == self._DESKTOP_KDE or
            self.get_current_desktop() == self._DESKTOP_LXQT or
            self.get_current_desktop() == self._DESKTOP_MATE or
            self.get_current_desktop() == self._DESKTOP_UNITY7 or
            self.get_current_desktop() == self._DESKTOP_X_CINNAMON or
            self.get_current_desktop() == self._DESKTOP_XFCE )

        if detatched_submenus:
            indent_amount = indent_amount * indent[ 1 ]

        else:
            indent_amount = indent_amount * indent[ 0 ]

        return indent_amount


    @staticmethod
    def get_on_click_menuitem_open_browser_function():
        '''
        Return open webbrowswer function for when a menu item is clicked.
        '''
        return lambda menuitem: webbrowser.open( menuitem.get_name() )


    @staticmethod
    def get_textview_text(
        textview ):
        '''
        Takes a Gtk.TextView and returns the containing text, avoiding the
        additional calls to get the start/end positions.
        '''
        textview_buffer = textview.get_buffer()
        return (
            textview_buffer.get_text(
                textview_buffer.get_start_iter(),
                textview_buffer.get_end_iter(),
                True ) )


    @staticmethod
    def on_radio_or_check_button(
        radio_or_check_button,
        sense,
        *widgets ):
        '''
        Listens to radio/check button "toggled" events and toggles the
        visibility of the widgets according to the boolean value of 'sense'.
        '''
        for widget in widgets:
            widget.set_sensitive( sense and radio_or_check_button.get_active() )


    @staticmethod
    def create_grid():
        '''
        Return a widget grid.
        '''
        spacing = 10
        grid = Gtk.Grid()
        grid.set_column_spacing( spacing )
        grid.set_row_spacing( spacing )
        grid.set_margin_left( spacing )
        grid.set_margin_right( spacing )
        grid.set_margin_top( spacing )
        grid.set_margin_bottom( spacing )
        return grid


    @staticmethod
    def create_scrolledwindow(
        widget ):
        '''
        Return a scrolled window encapsulating the widget.
        '''
        scrolledwindow = Gtk.ScrolledWindow()
        scrolledwindow.set_hexpand( True )
        scrolledwindow.set_vexpand( True )
        scrolledwindow.add( widget )
        return scrolledwindow


    @staticmethod
    def create_box(
        widgets_and_expands,
        sensitive = True,
        margin_top = 0,
        margin_bottom = 0,
        margin_left = 0,
        spacing = 6,
        orientation = Gtk.Orientation.HORIZONTAL,
        halign = Gtk.Align.FILL,
        homogeneous = False ):
        '''
        Return a box.
        '''
        box = Gtk.Box( spacing = spacing, orientation = orientation )
        box.set_sensitive( sensitive )
        box.set_margin_top( margin_top )
        box.set_margin_bottom( margin_bottom )
        box.set_margin_left( margin_left )
        box.set_halign( halign )
        box.set_homogeneous( homogeneous )

        for widget, expand in widgets_and_expands:
            box.pack_start( widget, expand, expand, 0 )
            if expand:
                box.set_hexpand( True )

        return box


    @staticmethod
    def create_buttons_in_box(
        labels,
        tooltip_texts,
        clicked_functionandarguments ):
        '''
        Return a box created with labels, corresponding tooltips and functions
        with arguments.

        The labels, tooltips and function/arguments must be equal-sized tuples.
        '''
        buttons_and_expands = [ ]
        z = zip( labels, tooltip_texts, clicked_functionandarguments )
        for label, tooltip_text, clicked_functionandargument in z:
            button = (
                IndicatorBase.create_button(
                    label,
                    tooltip_text = tooltip_text,
                    clicked_functionandarguments =
                        clicked_functionandargument ) )

            buttons_and_expands.append( [ button, True ] )

        buttons = [
            button_and_expand[ 0 ]
            for button_and_expand in buttons_and_expands ]

        return (
            IndicatorBase.create_box(
                tuple( buttons_and_expands ),
                halign = Gtk.Align.CENTER,
                homogeneous = True ),
            *buttons )


    @staticmethod
    def create_entry(
        text,
        tooltip_text = "",
        sensitive = True,
        margin_top = 0,
        margin_left = 0,
        editable = True,
        make_longer = False ):
        '''
        Return an entry.
        '''
        entry = Gtk.Entry()
        IndicatorBase._set_widget_common_attributes(
            entry,
            tooltip_text = tooltip_text,
            sensitive = sensitive,
            margin_top = margin_top,
            margin_left = margin_left )

        entry.set_text( text )
        entry.set_editable( editable )

        # Give a little more space; sometimes too short due to packing.
        if make_longer and text:
            entry.set_width_chars( len( text ) * 5 / 4 )

        return entry


    @staticmethod
    def create_comboboxtext(
        data,
        tooltip_text = "",
        active = -1,
        editable = False ):
        '''
        Return a comboboxtext.
        '''
        if editable:
            comboboxtext = Gtk.ComboBoxText.new_with_entry()

        else:
            comboboxtext = Gtk.ComboBoxText.new()

        for d in data:
            comboboxtext.append_text( d )

        comboboxtext.set_tooltip_text( tooltip_text )
        comboboxtext.set_active( active )
        return comboboxtext


    @staticmethod
    def create_textview(
        text = "",
        tooltip_text = "",
        editable = True,
        wrap_mode = Gtk.WrapMode.WORD ):
        '''
        Return a textview.
        '''
        textview = Gtk.TextView()
        textview.get_buffer().set_text( text )
        textview.set_tooltip_text( tooltip_text )
        textview.set_editable( editable )
        textview.set_wrap_mode( wrap_mode )
        return textview


    @staticmethod
    def create_button(
        label,
        tooltip_text = "",
        sensitive = True,
        margin_top = 0,
        margin_left = 0,
        clicked_functionandarguments = None ):
        '''
        clicked_functionandarguments:
            Must be passed as a tuple.
            https://stackoverflow.com/a/6289656/2156453
       '''
        button = Gtk.Button.new_with_label( label )
        IndicatorBase._set_widget_common_attributes(
            button,
            tooltip_text = tooltip_text,
            sensitive = sensitive,
            margin_top = margin_top,
            margin_left = margin_left )

        if clicked_functionandarguments:
            button.connect( "clicked", *clicked_functionandarguments )

        return button


    @staticmethod
    def create_spinbutton(
        value,
        lower,
        upper,
        step_increment = 1,
        page_increment = 10,
        tooltip_text = "",
        sensitive = True,
        margin_top = 0,
        margin_left = 0 ):
        '''
        Return a spinbutton.
        '''
        spinner = Gtk.SpinButton()
        IndicatorBase._set_widget_common_attributes(
            spinner,
            tooltip_text = tooltip_text,
            sensitive = sensitive,
            margin_top = margin_top,
            margin_left = margin_left )

        spinner.set_adjustment(
            Gtk.Adjustment.new(
                value, lower, upper, step_increment, page_increment, 0 ) )

        spinner.set_numeric( True )
        spinner.set_update_policy( Gtk.SpinButtonUpdatePolicy.IF_VALID )
        return spinner


    @staticmethod
    def create_checkbutton(
        label,
        tooltip_text = "",
        sensitive = True,
        margin_top = 0,
        margin_left = 0,
        active = True ):
        '''
        Return a checkbutton.
        '''
        checkbutton = Gtk.CheckButton.new_with_label( label )
        IndicatorBase._set_widget_common_attributes(
            checkbutton,
            tooltip_text = tooltip_text,
            sensitive = sensitive,
            margin_top = margin_top,
            margin_left = margin_left )

        checkbutton.set_active( active )
        return checkbutton


    @staticmethod
    def create_radiobutton(
        radio_group_member,
        label,
        tooltip_text = "",
        sensitive = True,
        margin_top = 0,
        margin_left = 0,
        active = True ):
        '''
        Return a radiobutton.
        '''
        radiobutton = (
            Gtk.RadioButton.new_with_label_from_widget(
                radio_group_member, label ) )

        IndicatorBase._set_widget_common_attributes(
            radiobutton,
            tooltip_text = tooltip_text,
            sensitive = sensitive,
            margin_top = margin_top,
            margin_left = margin_left )

        radiobutton.set_active( active )
        return radiobutton


    @staticmethod
    def _set_widget_common_attributes(
        widget,
        tooltip_text = "",
        sensitive = True,
        margin_top = 0,
        margin_left = 0 ):

        widget.set_tooltip_text( tooltip_text )
        widget.set_sensitive( sensitive )
        widget.set_margin_top( margin_top )
        widget.set_margin_left( margin_left )


    @staticmethod
    def create_treeview_within_scrolledwindow(
        treemodel,
        titles,
        renderers_attributes_columnmodelids,
        alignments_columnviewids = None,
        celldatafunctionandarguments_renderers_columnviewids = None,
        default_sort_func = None,
        sortcolumnviewids_columnmodelids = None,
        clickablecolumnviewids_functionsandarguments = None,
        tooltip_text = "",
        cursorchangedfunctionandarguments = None,
        rowactivatedfunctionandarguments = None ):
        '''
        Creates a Gtk.TreeView encapsulated within a Gtk.ScrolledWindow.

        Parameters:

        treemodel: The Gtk.TreeModel (may be a filter and/or sort).

        titles: Tuple of strings for each column's title.

        renderers_attributes_columnmodelids:
            Tuple of tuples, each contains the Gtk.CellRenderer,
            data type and model column id for the column view.
            Columns will not be expanded as if calling
                treeviewcolumn.pack_start( renderer, False ).
            A tuple (for a given model column id) may contain tuples,
            each of which is for a different renderer.

        alignments_columnviewids:
            Tuple of tuples, each contains the xalign and view column id.

        celldatafunctionandarguments_renderers_columnviewids:
            Tuple of tuples, each contains a cell data renderer function,
            parameters to the function, a cell data renderer (the SAME renderer
            passed in to the renderers_attributes_columnmodelids) and the view
            column id.

        default_sort_func:
            Name of a comparison function to sort rows.

        sortcolumnviewids_columnmodelids:
            Tuple of tuples, each of which contains the view column id and
            corresponding model column id.
            The first column will be set as default sorted ascending.

        clickablecolumnviewids_functionsandarguments:
            Tuple of tuples, each contains the view column id and a
            corresponding function (and parameters) to be called on column
            header click.

        tooltip_text: Tooltip text for the entire TreeView.

        cursorchangedfunctionandarguments:
            A function (and parameters) to call on row selection.

        rowactivatedfunctionandarguments:
            A function (and parameters) to call on row double click.
        '''
        treeview = Gtk.TreeView.new_with_model( treemodel )

        z = zip( titles, renderers_attributes_columnmodelids )
        for i, ( title, renderer_attribute_columnmodelid ) in enumerate( z ):
            treeviewcolumn = Gtk.TreeViewColumn( title )

            # Expand the column unless the column contains a single checkbutton
            # and no column header title.
            is_checkbutton_column = (
                isinstance(
                    renderer_attribute_columnmodelid[ 0 ],
                    Gtk.CellRendererToggle )
                and
                not title )

            treeviewcolumn.set_expand( not is_checkbutton_column )

            # Add the renderer / attribute / column model id for each column.
            is_single_tuple = (
                not isinstance( renderer_attribute_columnmodelid[ 0 ], tuple ) )

            if is_single_tuple:
                treeviewcolumn.pack_start(
                    renderer_attribute_columnmodelid[ 0 ], False )

                treeviewcolumn.add_attribute(
                    *renderer_attribute_columnmodelid )

            else:
                # Assume a tuple of tuples of
                #   renderer, attribute, column model id.
                for renderer, attribute, columnmodelid in (
                    renderer_attribute_columnmodelid ):

                    treeviewcolumn.pack_start( renderer, False )
                    treeviewcolumn.add_attribute(
                        renderer, attribute, columnmodelid )

            if alignments_columnviewids:
                alignment = [
                    alignment_columnviewid[ 0 ]
                    for alignment_columnviewid in alignments_columnviewids
                    if alignment_columnviewid[ 1 ] == i ]

                if alignment:
                    treeviewcolumn.set_alignment( alignment[ 0 ] )
                    current_alignment = (
                        renderer_attribute_columnmodelid[ 0 ].get_alignment() )

                    renderer_attribute_columnmodelid[ 0 ].set_alignment(
                        alignment[ 0 ],
                        current_alignment[ 1 ] )

            treeview.append_column( treeviewcolumn )

        if celldatafunctionandarguments_renderers_columnviewids:
            for data_function_and_arguments, renderer, columnviewid in (
                celldatafunctionandarguments_renderers_columnviewids ):

                for i, treeviewcolumn in enumerate( treeview.get_columns() ):
                    if columnviewid == i:
                        treeviewcolumn.set_cell_data_func(
                            renderer, *data_function_and_arguments )

        if default_sort_func:
            treemodel.set_default_sort_func( default_sort_func, None )
            treemodel.set_sort_column_id(
                Gtk.TREE_SORTABLE_DEFAULT_SORT_COLUMN_ID,
                Gtk.SortType.ASCENDING )

        if sortcolumnviewids_columnmodelids:
            for columnviewid, columnmodelid in sortcolumnviewids_columnmodelids:
                for indexcolumn, treeviewcolumn in (
                    enumerate( treeview.get_columns() ) ):

                    if columnviewid == indexcolumn:
                        treeviewcolumn.set_sort_column_id( columnmodelid )
                        index = (
                            sortcolumnviewids_columnmodelids.index(
                                ( columnviewid, columnmodelid ) ) )

                        if index == 0:
                            # Set first sorted column as default ascending.
                            treemodel.set_sort_column_id(
                                columnmodelid, Gtk.SortType.ASCENDING )

        if clickablecolumnviewids_functionsandarguments:
            for columnviewid_functionandarguments in (
                clickablecolumnviewids_functionsandarguments ):

                for i, treeviewcolumn in enumerate( treeview.get_columns() ):
                    if columnviewid_functionandarguments[ 0 ] == i:
                        treeviewcolumn.set_clickable( True )
                        treeviewcolumn.connect(
                            "clicked", *columnviewid_functionandarguments[ 1 ] )

        treeview.set_tooltip_text( tooltip_text )
        treeview.get_selection().set_mode( Gtk.SelectionMode.BROWSE )
        treeview.expand_all()
        treeview.set_hexpand( True )
        treeview.set_vexpand( True )

        if cursorchangedfunctionandarguments:
            treeview.connect(
                "cursor-changed", *cursorchangedfunctionandarguments )

        if rowactivatedfunctionandarguments:
            treeview.connect(
                "row-activated", *rowactivatedfunctionandarguments )

        scrolledwindow = Gtk.ScrolledWindow()
        scrolledwindow.set_policy(
            Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC )

        scrolledwindow.add( treeview )

        return treeview, scrolledwindow


    @staticmethod
    def create_cell_renderer_toggle_for_checkbutton_within_treeview(
        store,
        model_column_id ):
        '''
        Return a cell renderer toggle containing a checkbutton used within a
        treeview.
        '''

        def on_checkbutton(
            cell_renderer_toggle,
            path,
            store,
            model_column_id ):

            path_ = path
            store_ = store
            if isinstance( store, Gtk.TreeModelSort ):
                path_ = (
                    store_.convert_path_to_child_path(
                        Gtk.TreePath.new_from_string( path_ ) ) )

                store_ = store_.get_model()

            store_[ path_ ][ model_column_id ] = (
                not store_[ path_ ][ model_column_id ] )


        cell_renderer_toggle = Gtk.CellRendererToggle()
        cell_renderer_toggle.connect(
            "toggled",
            on_checkbutton,
            store,
            model_column_id )

        return cell_renderer_toggle


    @staticmethod
    def create_filechooser_dialog(
        title,
        parent,
        filename,
        action = Gtk.FileChooserAction.OPEN,
        file_filter = None ):
        '''
        Return a filechooser dialog.
        '''
        dialog = (
            Gtk.FileChooserDialog(
                title = title,
                parent = parent,
                action = action ) )

        if file_filter:
            dialog.add_filter( file_filter )

        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN,
            Gtk.ResponseType.OK )

        dialog.set_transient_for( parent )
        dialog.set_filename( filename )
        return dialog


    def _create_fortune_or_calendar_preferences_panel(
        self,
        dialog,
        user_fortunes_or_calendars,
        system_fortunes_or_calendars,
        column_id_fortune_or_calendar_file,
        column_id_fortune_or_calendar_enabled,
        column_title_fortunes_or_calendars,
        treeview_tool_tip,
        file_chooser_title,
        message_fortune_or_calendar_exists,
        message_fortune_or_calendar_cannot_be_modified,
        message_fortune_or_calendar_add,
        message_fortune_or_calendar_remove,
        message_fortune_or_calendar_cannot_be_removed,
        message_fortune_or_calendar_confirm_removal,
        file_filter = None ):
        '''
        Create a Preferences panel for 'fortune' and 'on this day' to display
        in a treeview the system and user-defined fortunes/calendars,
        connecting functions to handle remove, add and edit.
        '''
        grid = self.create_grid()

        store = Gtk.ListStore( str, bool ) # Fortune/calendar path; enabled.
        for location, enabled in user_fortunes_or_calendars:
            if Path( location ).exists():
                store.append( [ location, enabled ] )

            else:
                store.append( [ location, False ] )

        # Ensure the system fortunes/calendars are present in the list of
        # fortunes/calendars, not just those selected/defined by the user.
        for system_fortune_or_calendar in system_fortunes_or_calendars:
            system_fortune_or_calendar_in_user_fortunes_or_calendars = (
                [ system_fortune_or_calendar, True ] in
                    user_fortunes_or_calendars
                or
                [ system_fortune_or_calendar, False ] in
                    user_fortunes_or_calendars )

            if not system_fortune_or_calendar_in_user_fortunes_or_calendars:
                store.append( [ system_fortune_or_calendar, False ] )

        store = Gtk.TreeModelSort.new_with_model( store )
        store.set_sort_column_id(
            column_id_fortune_or_calendar_file,
            Gtk.SortType.ASCENDING )

        renderer_column_name_text = Gtk.CellRendererText()

        treeview, scrolledwindow = (
            self.create_treeview_within_scrolledwindow(
                store,
                (
                    column_title_fortunes_or_calendars,
                    _( "Enabled" ) ),
                (
                    (
                        renderer_column_name_text,
                        "text",
                        column_id_fortune_or_calendar_file ),
                    (
                        self.create_cell_renderer_toggle_for_checkbutton_within_treeview(
                            store,
                            column_id_fortune_or_calendar_enabled ),
                        "active",
                        column_id_fortune_or_calendar_enabled ) ),
                alignments_columnviewids = (
                    ( 0.5, column_id_fortune_or_calendar_enabled ), ),
                celldatafunctionandarguments_renderers_columnviewids = (
                    (
                        (
                            self._fortune_or_calendar_column_name_renderer,
                            column_id_fortune_or_calendar_file ),
                        renderer_column_name_text,
                        column_id_fortune_or_calendar_file ), ),
                tooltip_text = treeview_tool_tip if len( store ) else "",
                rowactivatedfunctionandarguments =
                    (
                        self._on_fortune_or_calendar_double_click,
                        dialog,
                        file_chooser_title,
                        column_id_fortune_or_calendar_file,
                        system_fortunes_or_calendars,
                        message_fortune_or_calendar_exists,
                        message_fortune_or_calendar_cannot_be_modified,
                        file_filter ) ) )

        grid.attach( scrolledwindow, 0, 0, 1, 1 )

        box, add, remove = (
            self.create_buttons_in_box(
                (
                    _( "Add" ),
                    _( "Remove" ) ),
                (
                    message_fortune_or_calendar_add,
                    message_fortune_or_calendar_remove if len( store ) else "" ),
                (
                    None,
                    None ) ) )

        add.connect(
            "clicked",
            self._on_fortune_or_calendar_add,
            treeview,
            dialog,
            file_chooser_title,
            remove,
            column_id_fortune_or_calendar_file,
            message_fortune_or_calendar_exists,
            message_fortune_or_calendar_remove,
            treeview_tool_tip,
            file_filter )

        remove.connect(
            "clicked",
            self._on_fortune_or_calendar_remove,
            treeview,
            column_id_fortune_or_calendar_file,
            system_fortunes_or_calendars,
            message_fortune_or_calendar_cannot_be_removed,
            message_fortune_or_calendar_confirm_removal )

        if len( store ):
            treepath = Gtk.TreePath.new_from_string( '0' )
            treeview.get_selection().select_path( treepath )
            treeview.set_cursor( treepath, None, False )

        else:
            remove.set_sensitive( False )

        grid.attach( box, 0, 1, 1, 1 )

        return grid, store


    @staticmethod
    def _fortune_or_calendar_column_name_renderer(
        tree_column,
        cell_renderer,
        model,
        iter_,
        column_id_fortune_or_calendar_file ):
        '''
        Render a fortune/calendar italic if the underlying file does not exist.
        '''
        file_ = model.get_value( iter_, column_id_fortune_or_calendar_file )

        value = (
            Pango.Style.NORMAL
            if Path( file_ ).exists()
            else
            Pango.Style.ITALIC )

        cell_renderer.set_property( "style", value )


    def _on_fortune_or_calendar_remove(
        self,
        button,
        treeview,
        column_id_fortune_or_calendar_file,
        system_fortunes_or_calendars,
        message_fortune_or_calendar_cannot_be_removed,
        message_fortune_or_calendar_remove ):
        '''
        Functionality common to both 'fortune' and 'on this day' which prompts
        a user to remove the selected fortune/calendar, checking if the
        fortune/calendar is part of the system (and so cannot be deleted).

        On confirmation, the fortune/calendar is removed and the
        fortune/calendar above is selected or as appropriate.
        '''
        model_sort, iter_sort = treeview.get_selection().get_selected()
        selected_fortune_or_calendar = (
            model_sort[
                iter_sort ][ column_id_fortune_or_calendar_file ] )

        if selected_fortune_or_calendar in system_fortunes_or_calendars:
            self.show_dialog_ok(
                treeview, message_fortune_or_calendar_cannot_be_removed )

        else:
            response = (
                self.show_dialog_ok_cancel(
                    treeview, message_fortune_or_calendar_remove ) )

            if response == Gtk.ResponseType.OK:
                if len( model_sort ) == 1:
                    model_sort.get_model().remove(
                        model_sort.convert_iter_to_child_iter( iter_sort ) )

                    button.set_sensitive( False )
                    button.set_tooltip_text( "" )
                    treeview.set_tooltip_text( "" )

                else:
                    treepath = (
                        Gtk.TreePath.new_from_string(
                            model_sort.get_string_from_iter( iter_sort ) ) )

                    if not treepath.prev():
                        treepath = Gtk.TreePath.new_from_string( '0' )

                    treeview.get_selection().select_path( treepath )
                    treeview.set_cursor( treepath, None, False )
                    model_sort.get_model().remove(
                        model_sort.convert_iter_to_child_iter( iter_sort ) )


    def _on_fortune_or_calendar_add(
        self,
        button,
        treeview,
        preferences_dialog,
        file_chooser_title,
        button_remove,
        column_id_fortune_or_calendar_file,
        message_fortune_or_calendar_exists,
        message_fortune_or_calendar_remove,
        treeview_tool_tip,
        file_filter = None ):
        '''
        Functionality common to both 'fortune' and 'on this day' which prompts
        a user to add a fortune/calendar, preventing duplicates.

        On success, the fortune/calendar is added and selected.
        '''
        self._on_fortune_or_calendar_double_click_internal(
            treeview,
            None,
            preferences_dialog,
            file_chooser_title,
            column_id_fortune_or_calendar_file,
            message_fortune_or_calendar_exists,
            file_filter )

        if len( treeview.get_model() ):
            treeview.set_tooltip_text( treeview_tool_tip )
            button_remove.set_sensitive( True )
            button_remove.set_tooltip_text( message_fortune_or_calendar_remove )


    def _on_fortune_or_calendar_double_click(
        self,
        treeview,
        path,
        treeviewcolumn,
        preferences_dialog,
        file_chooser_title,
        column_id_fortune_or_calendar_file,
        system_fortunes_or_calendars,
        message_fortune_or_calendar_exists,
        message_fortune_or_calendar_cannot_be_modified,
        file_filter = None ):
        '''
        Functionality common to both 'fortune' and 'on this day' which prompts
        a user to edit the selected fortune/calendar, checking if the
        fortune/calendar is part of the system (and so cannot be modified).

        On confirmation, the fortune/calendar is modified and selected.
        '''
        model_sort, iter_sort = treeview.get_selection().get_selected()
        fortune_or_calendar = (
            model_sort[
                iter_sort ][ column_id_fortune_or_calendar_file ] )

        if fortune_or_calendar in system_fortunes_or_calendars:
            self.show_dialog_ok(
                preferences_dialog,
                message_fortune_or_calendar_cannot_be_modified )

        else:
            self._on_fortune_or_calendar_double_click_internal(
                treeview,
                path,
                preferences_dialog,
                file_chooser_title,
                column_id_fortune_or_calendar_file,
                message_fortune_or_calendar_exists,
                file_filter )


    def _on_fortune_or_calendar_double_click_internal(
        self,
        treeview,
        path,
        preferences_dialog,
        file_chooser_title,
        column_id_fortune_or_calendar_file,
        message_fortune_or_calendar_exists,
        file_filter = None ):
        '''
        Functionality common to both 'fortune' and 'on this day' to handle both
        the add and edit of a fortune/calendar.

        Not to be called directly.
        '''
        model_sort, iter_sort = treeview.get_selection().get_selected()
        adding = path is None

        dialog = (
            self.create_filechooser_dialog(
                file_chooser_title,
                preferences_dialog,
                str( Path.home() ) if adding else
                model_sort[ path ][ column_id_fortune_or_calendar_file ],
                file_filter = file_filter ) )

        response = dialog.run()
        filename = dialog.get_filename()
        dialog.destroy()

        if response == Gtk.ResponseType.OK:
            fortune_or_calendar_exists = False
            for row in model_sort:
                fortune_or_calendar = row[ column_id_fortune_or_calendar_file ]
                if fortune_or_calendar == filename:
                    self.show_dialog_ok(
                        preferences_dialog,
                        message_fortune_or_calendar_exists )

                    fortune_or_calendar_exists = True
                    break

            if not fortune_or_calendar_exists:
                if not adding:
                    model_sort.get_model().remove(
                        model_sort.convert_iter_to_child_iter( iter_sort ) )

                selected, iter_select = (
                    model_sort.convert_child_iter_to_iter(
                        model_sort.get_model().append( [ filename, True ] ) ) )

                treepath = (
                    Gtk.TreePath.new_from_string(
                        model_sort.get_string_from_iter( iter_select ) ) )

                treeview.get_selection().select_path( treepath )
                treeview.set_cursor( treepath, None, False )


    @staticmethod
    def get_menuitems_guess():
        '''
        Estimate the number of menu items which will fit into an indicator menu
        without exceeding the screen height.
        '''
        screen_heights_in_pixels = [ 600, 768, 800, 900, 1024, 1050, 1080 ]
        numbers_of_menuitems = [ 15, 15, 15, 20, 20, 20, 20 ]

        screen_height_in_pixels = Gtk.Window().get_screen().get_height()
        if screen_height_in_pixels < screen_heights_in_pixels[ 0 ]:
            number_of_menuitems = (
                numbers_of_menuitems[ 0 ]
                *
                screen_height_in_pixels
                /
                screen_heights_in_pixels[ 0 ] ) # Best guess.

        elif screen_height_in_pixels > screen_heights_in_pixels[ -1 ]:
            number_of_menuitems = (
                numbers_of_menuitems[ -1 ]
                *
                screen_height_in_pixels
                /
                screen_heights_in_pixels[ -1 ] ) # Best guess.

        else:
            number_of_menuitems = (
                IndicatorBase.interpolate(
                    screen_heights_in_pixels,
                    numbers_of_menuitems,
                    screen_height_in_pixels ) )

        return number_of_menuitems


    @staticmethod
    def interpolate(
        x_values,
        y_values,
        x ):
        ''' Reference: https://stackoverflow.com/a/56233642/2156453 '''
        if not x_values[ 0 ] <= x <= x_values[ -1 ]:
            raise ValueError( "x out of bounds!" )

        if any( y - x <= 0 for x, y in zip( x_values, x_values[ 1 : ] ) ):
            raise ValueError( "xValues must be in strictly ascending order!" )

        intervals = zip( x_values, x_values[ 1 : ], y_values, y_values[ 1 : ] )
        slopes = [ ( y2 - y1 ) / ( x2 - x1 ) for x1, x2, y1, y2 in intervals ]

        if x == x_values[ -1 ]:
            y = y_values[ -1 ]

        else:
            i = bisect_right( x_values, x ) - 1
            y = y_values[ i ] + slopes[ i ] * ( x - x_values[ i ] )

        return y


    def get_logging( self ):
        ''' Return a handle to the logger. '''
        return logging.getLogger( self.indicator_name )


    @staticmethod
    def is_number(
        number_as_string ):
        '''
        Return True if the number as a string is float; False otherwise.
        '''
        try:
            float( number_as_string )
            return True

        except ValueError:
            return False


    def get_current_desktop( self ):
        '''
        Return the current desktop.
        '''
        return self.current_desktop


    def _is_label_or_tooltip_update_supported( self ):
        '''
        Lubuntu 20.04/22.04 does not support setting/updating of icon
        label/tooltip.
        '''
        label_or_tooltip_update_unsupported = (
            self.get_current_desktop() == self._DESKTOP_ICEWM
            or
            self.get_current_desktop() == self._DESKTOP_LXQT )

        return not label_or_tooltip_update_unsupported


    def _is_icon_update_supported( self ):
        ''' Lubuntu 20.04/22.04 does not support updating of icon once set. '''
        icon_update_unsupported = (
            self.get_current_desktop() == self._DESKTOP_LXQT )

        return not icon_update_unsupported


    @staticmethod
    def is_qterminal_and_broken(
        terminal ):
        '''
        As a result of
            https://github.com/lxqt/qterminal/issues/335
        determine if qterminal is the current terminal and of a broken version.
        Fixed in version 1.2.0
            https://github.com/lxqt/qterminal/releases
        '''
        is_qterminal_and_broken_ = False
        if "qterminal" in terminal:
            qterminal_version = (
                IndicatorBase.process_run( "qterminal --version" )[ 0 ] )

            is_qterminal_and_broken_ = qterminal_version < "1.2.0"

        return is_qterminal_and_broken_


    @staticmethod
    def get_terminal_and_execution_flag():
        '''
        Return the full path and name of the executable for the current terminal
        and the corresponding execution flag; None otherwise.
        '''
        terminal = None
        execution_flag = None
        for _terminal, _execution_flag in (
            IndicatorBase._TERMINALS_AND_EXECUTION_FLAGS ):
            terminal = (
                IndicatorBase.process_run(
                    "which " + _terminal,
                    ignore_stderr_and_non_zero_return_code = True )[ 0 ] )

            if terminal:
                execution_flag = _execution_flag
                break

        return terminal, execution_flag


    @staticmethod
    def is_64_bit_or_more():
        '''
        Determines if the architecture is 64 bits (or better).

        https://stackoverflow.com/a/9964440/2156453
        https://docs.python.org/3/library/platform.html#cross-platform
        https://docs.python.org/3/library/sys.html#sys.maxsize
        '''
        return sys.maxsize > 2**32


    @abstractmethod
    def load_config(
        self,
        config ):
        '''
        Not implemented!
        '''
        raise NotImplementedError()


    def _load_config( self ):
        ''' Read a dictionary of configuration from a JSON text file. '''

        config_file = (
            self._get_config_directory() /
            ( self.indicator_name + self._EXTENSION_JSON ) )

        config = { }
        if config_file.is_file():
            with open( config_file, 'r', encoding = "utf-8" ) as f_in:
                config = json.load( f_in )

        self.check_latest_version = False

        self.load_config( config ) # Call to implementation in indicator.

        if self._CONFIG_CHECK_LATEST_VERSION not in config:
            config[ self._CONFIG_CHECK_LATEST_VERSION ] = False

        self.check_latest_version = (
            config[ self._CONFIG_CHECK_LATEST_VERSION ] )


    def get_version_from_config(
        self,
        config ):
        '''
        Return the version from the config file.

        If the user has never modified their preferences, or,
        the user is running an older version of the indicator
        which contains no version number in the .json,
        there will be no version number.

        In this case, return a version of "0.0.0"
        '''
        return config.get( self._CONFIG_VERSION, "0.0.0" )


    def request_save_config(
        self,
        delay = 0 ):
        '''
        Kicks off a config save with optional delay in seconds.
        '''
        if self.lock_save_config.acquire( blocking = False ):
            if self.id_save_config > 0:
                GLib.source_remove( self.id_save_config )

            self.id_save_config = (
                GLib.timeout_add_seconds( delay, self._save_config ) )

            self.lock_save_config.release()

        else:
            self.request_save_config(
                self._UPDATE_PERIOD_IN_SECONDS_DEFAULT )


    @abstractmethod
    def save_config( self ):
        '''
        Not implemented!
        '''
        raise NotImplementedError()


    def _save_config( self ):
        ''' Write a dictionary of user configuration to a JSON text file. '''
        config = self.save_config() # Call to implementation in indicator.
        config[ self._CONFIG_VERSION ] = self.get_version()
        config[ self._CONFIG_CHECK_LATEST_VERSION ] = (
            self.check_latest_version )

        config_file = (
            self._get_config_directory() /
            ( self.indicator_name + self._EXTENSION_JSON ) )

        with open( config_file, 'w', encoding = "utf-8" ) as f_out:
            f_out.write( json.dumps( config ) )

        self.id_save_config = 0
        return False


    def _get_config_directory( self ):
        '''
        Return the full directory path to the user config directory for the
        current indicator.
        '''
        return self._get_user_directory( ".config", self.indicator_name )


    def is_cache_stale(
        self,
        basename,
        maximum_age_in_hours ):
        '''
        Finds the most recent file in the cache with the given basename and if
        the timestamp is older than the current date/time plus the maximum age,
        returns True, otherwise False. If no file can be found, returns True.
        '''
        cache_date_time = self.get_cache_date_time( basename )
        if cache_date_time is None:
            stale = True

        else:
            cache_date_time_plus_maximum_age = (
                cache_date_time +
                datetime.timedelta( hours = maximum_age_in_hours ) )

            utc_now = datetime.datetime.now( datetime.timezone.utc )

            stale = cache_date_time_plus_maximum_age < utc_now

        return stale


    def get_cache_date_time(
        self,
        basename ):
        '''
        Find the date/time of the newest file in the cache matching the
        basename, where the basename is the text used to form the file name,
        typically the name of the calling application.
        Returns the datetime of the newest file in the cache;
        None if no file can be found.
        '''
        expiry = None
        the_file = ""
        for file in self.get_cache_directory().iterdir():
            if file.name.startswith( basename ) and file.name > the_file:
                the_file = file.name

        if the_file: # A value of "" evaluates to False.
            # YYYYMMDDHHMMSS is 14 characters.
            date_time_component = (
                    the_file[ len( basename ) : len( basename ) + 14 ] )

            expiry = (
                datetime.datetime.strptime(
                    date_time_component,
                    self._CACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS ) )

            expiry = expiry.replace( tzinfo = datetime.timezone.utc )

        return expiry


    def get_cache_filename_with_timestamp(
        self,
        basename,
        extension = EXTENSION_TEXT ):
        '''
        Create a filename with timestamp and extension to be used to save data
        to the cache.
        '''
        now_as_string = (
            datetime.datetime.now().strftime(
                self._CACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS ) )

        filename = basename + now_as_string + extension

        return self.get_cache_directory() / filename


    def get_cache_newest_filename(
        self,
        basename ):
        '''
        Search through the cache for all files matching the basename.
        Returns the newest filename matching the basename on success;
        None otherwise.
        '''
        cache_directory = self.get_cache_directory()
        cache_file = ""
        for file in cache_directory.iterdir():
            if file.name.startswith( basename ) and file.name > cache_file:
                cache_file = file.name

        if cache_file:
            cache_file = cache_directory / cache_file

        else:
            cache_file = None

        return cache_file


    def remove_file_from_cache(
        self,
        filename ):
        '''
        The file removed will be
            ~/.cache/application_base_directory/filename
        '''
        for file in self.get_cache_directory().iterdir():
            if file.name == filename:
                file.unlink()
                break


    def flush_cache(
        self,
        basename,
        maximum_age_in_hours ):
        '''
        Removes out of date cache files for a given basename.

        basename:
            The text used to form the file name, typically the name of the
            calling application.
        maximum_age_in_hours:
            Anything older than the maximum age (hours) is deleted.

        Any file in the cache directory matching the pattern
            ~/.cache/applicationBaseDirectory/basenameCACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS

        and is older than the cache maximum age is discarded.

        Any file extension is ignored in determining if the file should be
        deleted or not.
        '''
        cache_maximum_age_date_time = (
            datetime.datetime.now()
            -
            datetime.timedelta( hours = maximum_age_in_hours ) )

        for file_ in self.get_cache_directory().iterdir():
            # Sometimes the base name is shared
            # ("icon-" versus "icon-fullmoon-")
            # so use the date/time to ensure the correct group of files.
            if file_.name.startswith( basename ):
                # len( YYYYMMDDHHMMSS ) = 14.
                date_time = (
                    file_.name[ len( basename ) : len( basename ) + 14 ] )

                if date_time.isdigit():
                    file_date_time = (
                        datetime.datetime.strptime(
                            date_time,
                            self._CACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS ) )

                    if file_date_time < cache_maximum_age_date_time:
                        file_.unlink()


    def read_cache_binary(
        self,
        basename ):
        '''
        Read the most recent binary file from the cache.

        basename:
            The text used to form the file name, typically the name of the
            calling application.

        All files in cache directory are filtered based on the pattern
            ~/.cache/applicationBaseDirectory/basenameCACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS

        For example, for an application 'apple', the first file will pass
        through, whilst the second is filtered out
            ~/.cache/fred/apple-20170629174950
            ~/.cache/fred/orange-20170629174951

        Files which pass the filter are sorted by date/time and the most recent
        file is read.

        Returns the binary object; None when no suitable cache file exists;
        None on error and logs.
        '''
        cache_file = ""
        cache_directory = self.get_cache_directory()
        for file in cache_directory.iterdir():
            if file.name.startswith( basename ) and file.name > cache_file:
                cache_file = file.name

        data = None
        if cache_file: # A value of "" evaluates to False.
            filename = cache_directory / cache_file
            with open( filename, 'rb' ) as f_in:
                data = pickle.load( f_in )

        return data


    def write_cache_binary(
        self,
        binary_data,
        basename,
        extension = "" ):
        '''
        Writes an object as a binary file to the cache.

        binary_data:
            The object to write.
        basename:
        The text used to form the file name, typically the name of the
        calling application.
        extension:
            Added to the end of the basename and date/time.

        The object will be written to the cache directory using the pattern
            ~/.cache/applicationBaseDirectory/basenameCACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSS

        Returns filename written on success; None otherwise.
        '''
        file_ = self.get_cache_filename_with_timestamp( basename, extension )
        with open( file_, 'wb' ) as f_out:
            pickle.dump( binary_data, f_out )

        return file_


    def cache_file_exists(
        self,
        filename ):
        '''
        Return True if the file exists in the cache; False otherwise.
        '''
        return ( self.get_cache_directory() / filename ).exists()


    def read_cache_text_without_timestamp(
        self,
        filename ):
        '''
        Read the named text file from the cache.

        filename: The name of the file.

        Returns the contents of the text file; None on error and logs.
        '''
        return self._read_cache_text( self.get_cache_directory() / filename )


    def read_cache_text(
        self,
        basename ):
        '''
        Read the most recent text file from the cache.

        basename:
            The text used to form the file name, typically the name of the
            calling application.

        All files in cache directory are filtered based on the pattern
            ~/.cache/applicationBaseDirectory/basenameCACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSSextension

        For example, for an application 'apple', the first file will be caught,
        whilst the second is filtered out:
            ~/.cache/fred/apple-20170629174950
            ~/.cache/fred/orange-20170629174951

        Files which pass the filter are sorted by date/time and the most
        recent file is read.

        Returns the contents of the text; None when no suitable cache
        file exists; None on error and logs.
        '''
        cache_file = ""
        cache_directory = self.get_cache_directory()
        for file in cache_directory.iterdir():
            if file.name.startswith( basename ) and file.name > cache_file:
                cache_file = file.name

        if cache_file:
            cache_file = cache_directory / cache_file

        return self._read_cache_text( cache_file )


    def _read_cache_text(
        self,
        cache_file ):
        return ''.join( self.read_text_file( cache_file ) )


    def write_cache_text_without_timestamp(
        self,
        text,
        filename ):
        '''
        Writes text to a file in the cache.

        text: The text to write.
        filename: The name of the file.
        '''
        self.write_text_file( self.get_cache_directory() / filename, text )


    def write_cache_text(
        self,
        text,
        basename,
        extension = EXTENSION_TEXT ):
        '''
        Writes text to a file in the cache.

        text:
            The text to write.
        basename:
            The text used to form the file name, typically the name of the
            calling application.
        extension:
            Added to the end of the basename and date/time.

        The text will be written to the cache directory using the pattern
            ~/.cache/applicationBaseDirectory/basenameCACHE_DATE_TIME_FORMAT_YYYYMMDDHHMMSSextension

        Returns the full path to the written file.
        '''
        file_ = self.get_cache_filename_with_timestamp( basename, extension )
        self.write_text_file( file_, text )
        return file_


    def get_cache_directory( self ):
        '''
        Return the full directory path to the user cache directory for
        the current indicator.
        '''
        return self._get_user_directory( ".cache", self.indicator_name )


    @staticmethod
    def _get_user_directory(
        user_base_directory,
        application_base_directory ):
        '''
        Obtain (and create if not present) the directory for configuration,
        cache or similar.

        user_base_directory:
            The directory name used to hold the configuration/cache.
        application_base_directory:
            The directory name at the end of the final user directory to specify
            the application.

        The full directory path will be
            ~/user_base_directory/application_base_directory
        '''
        directory = (
            Path.home() /
            user_base_directory /
            application_base_directory )

        directory.mkdir( parents = True, exist_ok = True )
        return directory


    @staticmethod
    def read_text_file(
        file_ ):
        ''' Read a text file and return a list of lines. '''
        with open( file_, 'r', encoding = "utf-8" ) as f:
            lines = f.readlines()

        return lines


    @staticmethod
    def write_text_file(
        file_,
        text ):
        ''' Write text to a file. '''
        with open( file_, 'w', encoding = "utf-8" ) as f:
            f.write( text )


    @staticmethod
    def process_run(
        command,
        ignore_stderr_and_non_zero_return_code = False,
        capture_output = True,
        logger = None ):
        '''
        Executes the command, returning the tuple:
            stdout
            stderr
            return code

        On stderr, a non-zero return code, or exception, a log entry will be
        made (where logging is available).

        If ignore_stderr_and_non_zero_return_code is True and either stderr
        or a non-zero return code results, no log entry will be made.
        If ignore_stderr_and_non_zero_return_code is False and either stderr
        or a non-zero return code results, a log entry will be made only if
        capture_output is True.
        On an exception, a log entry will be made.

        If capture_output is True, stdout and stderr will be captured and
        returned to the user, along with the return code.
        On False, stdout and stderr will be set to None and returned to the
        user along with the return code.
        If an exception occurs, a log entry will be made.

        Optional logger may be passed in.
        '''

        def log(
            command,
            stdout_,
            stderr_,
            return_code,
            logger ):

            if logger is not None:
                logger.error( f"Error running: { command }" )
                if stdout_:
                    logger.error( f"stdout: { stdout_ }" )

                if stderr_:
                    logger.error( f"stderr: { stderr_ }" )

                if return_code != 0:
                    logger.error( f"Return code: { return_code }" )


        try:
            result = (
                # Don't want check = True as that throws an exception for
                # grep when grep finds no result and returns a code of 1.
                #
                # Despite check = False by default, Pylint complains if
                # check = False is not set explicitly.
                subprocess.run(
                    command,
                    check = False,
                    shell = True,
                    capture_output = capture_output ) )

            if capture_output:
                stdout_ = result.stdout.decode().strip()
                stderr_ = result.stderr.decode().strip()
                return_code = result.returncode

                if not ignore_stderr_and_non_zero_return_code:
                    if stderr_ or return_code != 0:
                        log( command, stdout_, stderr_, return_code, logger )

            else:
                stdout_ = None
                stderr_ = None
                return_code = result.returncode

        except subprocess.CalledProcessError as e:
            stdout_ = e.stdout.decode().strip()
            stderr_ = e.stderr.decode().strip()
            return_code = e.returncode
            log( command, stdout_, stderr_, return_code, logger )

        return stdout_, stderr_, return_code


    def get_timezone( self ):
        '''
        Get the timezone from the computer.

        On error, return "".
        '''
        command_timedatectl = "timedatectl show | grep Timezone"
        timezone = (
            self.process_run(
                command_timedatectl,
                ignore_stderr_and_non_zero_return_code = True,
                logger = self.get_logging() )[ 0 ] )

        if timezone.startswith( "Timezone=" ):
            timezone = timezone.split( '=' )[ 1 ]

        else:
            command_cat = "cat /etc/timezone"
            timezone = (
                self.process_run(
                    command_cat,
                    ignore_stderr_and_non_zero_return_code = True,
                    logger = self.get_logging() )[ 0 ] )

        if len( timezone ) == 0:
            self.get_logging().warning(
                f"Unable to locate neither '{ command_timedatectl }' "
                f"nor '{ command_cat }' to obtain the timezone." )

        return timezone


    def get_country( self ):
        '''
        Get the country from the computer's timezone.

        On error, return "".
        '''
        timezone = self.get_timezone()
        country = ""
        if timezone:
            country = timezone.split( '/' )[ 0 ]

        return country


class TruncatedFileHandler( logging.handlers.RotatingFileHandler ):
    '''
    Log file handler which truncates the file when the file size limit
    (in bytes) has been reached.

    References:
        https://docs.python.org/3/library/logging.handlers.html
        https://stackoverflow.com/q/24157278/2156453
        https://github.com/python/cpython/blob/main/Lib/logging/handlers.py
    '''

    def __init__(
        self,
        filename,
        maxBytes = 10000 ):

        super().__init__( filename, maxBytes = maxBytes, delay = True )


    def doRollover( self ):
        if self.stream:
            self.stream.close()

        # self.baseFilename is defined in the parent class.
        Path( self.baseFilename ).unlink( missing_ok = True )
        self.mode = 'a'
        self.stream = self._open()
