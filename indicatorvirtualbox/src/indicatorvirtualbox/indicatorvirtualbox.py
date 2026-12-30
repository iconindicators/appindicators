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


''' Application indicator for VirtualBox™ virtual machines. '''


import datetime
import time

import gi

gi.require_version( "Gdk", "3.0" )
from gi.repository import Gdk

gi.require_version( "Gtk", "3.0" )
from gi.repository import Gtk

from .indicatorbase import IndicatorBase

from .virtualmachine import Group, VirtualMachine


class IndicatorVirtualBox( IndicatorBase ):
    ''' Main class which encapsulates the indicator. '''

    # Used in the About dialog and the .desktop file.
    INDICATOR_NAME_HUMAN_READABLE = _( "Indicator VirtualBox™" )

    # Used in the .desktop file.
    INDICATOR_CATEGORIES = "Categories=Utility"

    COMMAND_ACTIVATE_WINDOW_BY_TITLE = (
        "gdbus call --session "
        "--dest org.gnome.Shell "
        "--object-path /de/lucaswerkmeister/ActivateWindowByTitle "
        "--method de.lucaswerkmeister.ActivateWindowByTitle.activateByPrefix" )
    COMMAND_WLRCTL_TOPLEVEL_FOCUS = "wlrctl toplevel focus"
    COMMAND_WLRCTL_TOPLEVEL_LIST = "wlrctl toplevel list"

    CONFIG_DELAY_BETWEEN_AUTO_START_IN_SECONDS = "delayBetweenAutoStartInSeconds"
    CONFIG_REFRESH_INTERVAL_IN_MINUTES = "refreshIntervalInMinutes"
    CONFIG_SHOW_SUBMENU = "showSubmenu"
    CONFIG_SORT_GROUPS_AND_VIRTUAL_MACHINES_EQUALLY = "sortGroupsAndVirtualMachinesEqually"
    CONFIG_SUBMENUS_TO_SKIP = "submenusToSkip"
    CONFIG_VIRTUAL_MACHINE_PREFERENCES = "virtualMachinePreferences"

    VIRTUAL_MACHINE_STARTUP_COMMAND_DEFAULT = "VBoxManage startvm %VM%"

    # Virtual Machine model/view columns.
    COLUMN_GROUP_OR_VIRTUAL_MACHINE_NAME = 0 # Name of group or virtual machine.
    COLUMN_AUTOSTART = 1 # Icon name for the APPLY icon when the virtual machine is to autostart; None otherwise.
    COLUMN_START_COMMAND = 2 # Start command for the virtual machine.
    COLUMN_UUID = 3 # The UUID for the virtual machine (used to identify; not displayed).

    # Indices for preferences list (within a dictionary).
    PREFERENCES_AUTOSTART = 0
    PREFERENCES_START_COMMAND = 1

    MESSAGE_NOT_INSTALLED = _( "VirtualBox™ is not installed" )


    def __init__( self ):
        super().__init__(
            IndicatorVirtualBox.INDICATOR_NAME_HUMAN_READABLE,
            comments = _( "Shows VirtualBox™ virtual machines\nand allows them to be started." ) )

        self.auto_start_required = True
        self.date_time_of_last_notification = datetime.datetime.now()
        self.scroll_direction_is_up = True
        self.scroll_uuid = None

        window_operations_supported = (
            self.is_session_type_x11()
            or
            (
                self.is_session_type_wayland()
                and
                (
                    self.is_desktop_budgie()
                    or
                    self.get_gnome_shell_version() > -1.0 ) ) )

        if self.is_vboxmanage_installed() and window_operations_supported:
            self.request_mouse_wheel_scroll_events(
                ( self.on_mouse_wheel_scroll, ) )


    def update(
        self,
        menu ):
        '''
        Refresh the indicator.
        '''
        virtual_machines = [ ]
        vboxmanage_installed = self.is_vboxmanage_installed()
        if vboxmanage_installed:
            virtual_machines = self.get_virtual_machines()

            # Autostart virtual machines here rather than in __init__ ensures
            # the indicator icon/menu is displayed without delay.
            if self.auto_start_required:
                self.auto_start_required = False
                self.auto_start_virtual_machines( virtual_machines )

        self._build_menu( menu, vboxmanage_installed, virtual_machines )

        return int( 60 * self.refresh_interval_in_minutes )


    def _build_menu(
        self,
        menu,
        vboxmanage_installed,
        virtual_machines ):

        if vboxmanage_installed:
            if virtual_machines:
                running_names, running_uuids = (
                    self.get_running_virtual_machines() )

                self._build_menu_for_items(
                    menu,
                    virtual_machines,
                    ( 0, 0 ),
                    running_uuids,
                    len( running_uuids ) == 0 )

                menu.append( Gtk.SeparatorMenuItem() )

            self.create_and_append_menuitem(
                menu,
                _( "Launch VirtualBox™ Manager" ),
                activate_functionandarguments = (
                    lambda menuitem: self.on_launch_virtual_box_manager(), ),
                is_secondary_activate_target = True )

        else:
            self.create_and_append_menuitem(
                menu, '(' + IndicatorVirtualBox.MESSAGE_NOT_INSTALLED  + ')' )


    def _build_menu_for_items(
        self,
        menu,
        items,
        indent,
        running_uuids,
        no_running_virtual_machines ):

        sorted_items = (
            Group.sort(
                items,
                self.sort_groups_and_virtual_machines_equally ) )

        for item in sorted_items:
            if isinstance( item, Group ):
                self._build_menu_for_items(
                    self._add_group_to_menu(
                        menu,
                        item,
                        indent,
                        no_running_virtual_machines ),
                    item.get_items(),
                    ( indent[ 0 ] + 1, indent[ 1 ] + 1 ),
                    running_uuids,
                    no_running_virtual_machines )

            else:
                self._add_virtual_machine_to_menu(
                    menu,
                    item,
                    indent,
                    item.get_uuid() in running_uuids,
                    no_running_virtual_machines )


    def _add_group_to_menu(
        self,
        menu,
        group,
        indent,
        no_running_virtual_machines ):

        space = (
            ""
            if no_running_virtual_machines
            else
            IndicatorVirtualBox.SYMBOL_EN_SPACE * 2 )

        menuitem = (
            self.create_and_append_menuitem(
                menu,
                space + group.get_name(),
                indent = indent ) )

        if self.show_submenu and indent[ 0 ] >= self.submenus_to_skip:
            menu = Gtk.Menu()
            menuitem.set_submenu( menu )

        return menu


    def _add_virtual_machine_to_menu(
        self,
        menu,
        virtual_machine,
        indent,
        is_running,
        no_running_virtual_machines ):

        if self.use_radiomenuitem_workaround():
            # For GNOME Shell version 46+, the text in a radiomenuitem is out
            # of alignment with respect to text in a menuitem.
            # Instead of a radiomenuitem, use a menuitem with a bullet symbol.
            if is_running:
                text_before_indent = self.SYMBOL_BULLET + self.SYMBOL_EN_SPACE

            else:
                text_before_indent = (
                    ""
                    if no_running_virtual_machines else
                    IndicatorVirtualBox.SYMBOL_EN_SPACE * 2 )

            self.create_and_append_menuitem(
                menu,
                virtual_machine.get_name(),
                activate_functionandarguments = (
                    self._on_virtual_machine, virtual_machine ),
                indent = indent,
                text_before_indent = text_before_indent )

        else:
            # For GNOME Shell version 45 or lower (and non GNOME Shell)
            # use a radiomenuitem as usual.
            if is_running:
                self.create_and_append_radiomenuitem(
                    menu,
                    virtual_machine.get_name(),
                    activate_functionandarguments = (
                        self._on_virtual_machine, virtual_machine ),
                    indent = indent )

            else:
                self.create_and_append_menuitem(
                    menu,
                    virtual_machine.get_name(),
                    activate_functionandarguments = (
                        self._on_virtual_machine, virtual_machine ),
                    indent = indent )


    def _on_virtual_machine(
        self,
        menuitem,
        virtual_machine ):

        if self.is_virtual_machine_running( virtual_machine.get_uuid() ):
            self.bring_window_to_front( virtual_machine.get_name() )

        else:
            self.start_virtual_machine( virtual_machine.get_uuid() )

            # Delay the refresh as the virtual machine will have been started
            # in the background and VBoxManage will not have had time to
            # update.
            self.request_update( delay = 10 )


    def auto_start_virtual_machines(
        self,
        virtual_machines ):
        '''
        Start each of the virtual machines.
        '''
        virtual_machines_for_autostart = (
            self._get_virtual_machines_for_autostart( virtual_machines ) )

        # Start up each virtual machine, inserting a delay if the virtual
        # machine was not already running.
        previous_virtual_machine_was_already_running = True
        need_one_last_sleep = False
        for virtual_machine in virtual_machines_for_autostart:
            if self.is_virtual_machine_running( virtual_machine.get_uuid() ):
                self.bring_window_to_front( virtual_machine.get_name() )
                previous_virtual_machine_was_already_running = True

            else:
                if not previous_virtual_machine_was_already_running:
                    time.sleep( self.delay_between_autostart_in_seconds )

                self.start_virtual_machine( virtual_machine.get_uuid() )
                previous_virtual_machine_was_already_running = False
                need_one_last_sleep = True

        if need_one_last_sleep:
            # Delay ensuring the running status of the last virtual machine
            # starts up and is captured in the immediate update.
            time.sleep( 10 )


    def _get_virtual_machines_for_autostart(
        self,
        virtual_machines ):

        virtual_machines_for_autostart = [ ]
        for item in virtual_machines:
            if isinstance( item, Group ):
                virtual_machines_for_autostart += (
                    self._get_virtual_machines_for_autostart(
                        item.get_items() ) )

            else:
                if self.is_autostart( item.get_uuid() ):
                    virtual_machines_for_autostart.append( item )

        return virtual_machines_for_autostart


    def start_virtual_machine(
        self,
        uuid ):
        '''
        Start the virtual machine identified by UUID.
        '''
        command = f"VBoxManage list vms | grep { uuid }"
        virtual_machines = (
            self.process_run(
                command,
                ignore_stderr_and_non_zero_return_code = True,
                logger = self.get_logging() )[ 0 ] )

        if uuid not in virtual_machines:
            message = _(
                "The virtual machine could not be found - " +
                "perhaps it has been renamed or deleted.  " +
                "The list of virtual machines has been refreshed - " +
                "please try again." )

            self.show_notification( _( "Error" ), message )

        else:
            self.process_run(
                self.get_start_command( uuid ).replace( "%VM%", uuid ) + " &",
                capture_output = False,
                logger = self.get_logging() )


    def bring_window_to_front(
        self,
        virtual_machine_name,
        delay_in_seconds = 0 ):
        '''
        Bring the virtual machine window to front.

        Works for
            - X11 using wmctrl
            - Wayland with GNOME Shell using the extension activate-window-by-title
            - Wayland with Budgie using wlrctl
        '''
        found = False
        if self.is_session_type_x11():
            all_windows = (
                self.process_run(
                    "wmctrl -l",
                    logger = self.get_logging() )[ 0 ] )

            for window in all_windows.splitlines():
                window_information = window.split( maxsplit = 3 )
                window_name = window_information[ 3 ]
                if window_name.startswith( virtual_machine_name + ' ' ):
                    # The additional space after the virtual machine name
                    # ensures that when looking for 'ABC', 'ABCD' is not
                    # included.  However, 'ABC D' will be included.  Further,
                    # 'ABC' in group 'X' will also be included.
                    #
                    # Therefore, show every match; hopefully in most cases
                    # there will only be one match.
                    self.process_run(
                        f"wmctrl -i -a { window_information[ 0 ] }",
                        logger = self.get_logging() )

                    found = True

        elif self.is_session_type_wayland():
            if self.is_desktop_budgie():
                all_windows = (
                    self.process_run(
                        IndicatorVirtualBox.COMMAND_WLRCTL_TOPLEVEL_LIST,
                        logger = self.get_logging() )[ 0 ] )

                for window in all_windows.splitlines():
                    window_information = window.split( ": " )
                    window_match = (
                        window_information[ 0 ].startswith( "VirtualBox Machine" )
                        and
                        window_information[ 1 ].startswith( virtual_machine_name + ' ' ) )

                    if window_match:
                        # The additional space after the virtual machine name
                        # ensures that when looking for 'ABC', 'ABCD' is not
                        # included.  However, 'ABC D' will be included.
                        # Further, 'ABC' in group 'X' will also be included.
                        #
                        # Therefore, show every match; hopefully in most cases
                        # there will only be one match.
                        self.process_run(
                            f"{ IndicatorVirtualBox.COMMAND_WLRCTL_TOPLEVEL_FOCUS }"
                            f" title:'{ window_information[ 1 ] }'",
                            logger = self.get_logging() )

                        found = True

            elif self.get_gnome_shell_version() > -1.0:
                command = (
                    f"{ IndicatorVirtualBox.COMMAND_ACTIVATE_WINDOW_BY_TITLE }"
                    f" '{ virtual_machine_name } '" )

                # The additional space after the virtual machine name ensures
                # that when looking for 'ABC', 'ABCD' is not included.  However,
                # 'ABC D' will be included.  Further, 'ABC' in group 'X' will
                # also be included.
                #
                # Unfortunately the extension will only activate the first
                # match; hopefully there will not be many cases in which virtual
                # machines have identical or partially matching names.
                result = (
                    self.process_run(
                        command,
                        logger = self.get_logging() )[ 0 ] )

                if "true" in result:
                    found = True

        if not found:
            message = _(
                "Unable to find the window for the virtual machine '{0}' - "
                "perhaps it is running as headless." ).format( virtual_machine_name )

            self.show_notification_with_delay(
                _( "Warning" ),
                message,
                delay_in_seconds = delay_in_seconds )


    def show_notification_with_delay(
        self,
        summary,
        message,
        delay_in_seconds = 0 ):
        '''
        Zealous mouse wheel scrolling can cause too many notifications,
        subsequently popping the graphics stack!
        Prevent notifications from appearing until a set time has elapsed
        since the previous notification.
        '''
        date_time_of_last_notification_plus_delay = (
            self.date_time_of_last_notification
            +
            datetime.timedelta( seconds = delay_in_seconds ) )

        if date_time_of_last_notification_plus_delay < datetime.datetime.now():
            self.show_notification( summary, message )
            self.date_time_of_last_notification = datetime.datetime.now()


    def on_mouse_wheel_scroll(
        self,
        indicator,
        delta,
        scroll_direction ):
        '''
        When the mouse wheel is scrolled, cycle through each running virtual
        machine and bring to front.
        '''
        running_names, running_uuids = self.get_running_virtual_machines()
        if running_uuids:
            if self.scroll_uuid is None or self.scroll_uuid not in running_uuids:
                self.scroll_uuid = running_uuids[ 0 ]

            if scroll_direction == Gdk.ScrollDirection.UP:
                index = (
                    ( running_uuids.index( self.scroll_uuid ) + 1 )
                    %
                    len( running_uuids ) )

                self.scroll_uuid = running_uuids[ index ]
                self.scroll_direction_is_up = True

            else:
                index = (
                    ( running_uuids.index( self.scroll_uuid ) - 1 )
                    %
                    len( running_uuids ) )

                self.scroll_uuid = running_uuids[ index ]
                self.scroll_direction_is_up = False

            self.bring_window_to_front(
                running_names[ running_uuids.index( self.scroll_uuid ) ],
                10 )


    def on_launch_virtual_box_manager( self ):
        '''
        Launch the VirtualBox Manager user interface, or if already running,
        activate the window (where supported).

        Works for
            - X11 using wmctrl
            - Wayland with GNOME Shell using the extension activate-window-by-title
            - Wayland with Budgie using wlrctl
        '''

        def start_virtualbox_manager():
            self.process_run(
                self.process_run(
                    "which VirtualBox",
                    logger = self.get_logging() )[ 0 ] + " &",
                capture_output = False,
                logger = self.get_logging() )


        # The text of the title of the Oracle VirtualBox manager is version and
        # language dependent:
        #
        #    VirtualBox 7
        #        Oracle VirtualBox Manager
        #
        #    VirtualBox 6
        #        Oracle VM VirtualBox Manager
        #
        # where 'Manager' is language dependent.
        #
        # When obtaining the version from version 6 of VBoxManage, have gotten
        # the version number, but also a warning message, requiring parsing to
        # obtain the version number which could be prone to error.
        #
        # Instead, search for version 7 first, then if not found, try version 6.
        virtual_box_manager_title_7 = "Oracle VirtualBox"
        virtual_box_manager_title_6 = "Oracle VM VirtualBox"

        if self.is_session_type_x11():
            activated = False
            all_windows = (
                self.process_run(
                    "wmctrl -l",
                    ignore_stderr_and_non_zero_return_code = True,
                    logger = self.get_logging() )[ 0 ] )

            for window in all_windows.splitlines():
                information = window.split( maxsplit = 3 )
                title = information[ 3 ]
                found = (
                    title.startswith( virtual_box_manager_title_7 )
                    or
                    title.startswith( virtual_box_manager_title_6 ) )

                if found:
                    self.process_run(
                        f"wmctrl -ia { information[ 0 ] }",
                        logger = self.get_logging() )

                    activated = True
                    break

            if not activated:
                start_virtualbox_manager()

        elif self.is_session_type_wayland():
            if self.is_desktop_budgie():
                # It is possible to run multiple instances of the VirtualBox
                # manager via the main application menu; only need to detect if
                # an instance is running and if so, activate.
                command = (
                    f"{ IndicatorVirtualBox.COMMAND_WLRCTL_TOPLEVEL_LIST }"
                    " | grep 'VirtualBox Manager'" )

                is_running = (
                    self.process_run(
                        command,
                        ignore_stderr_and_non_zero_return_code = True,
                        logger = self.get_logging() )[ 0 ] )

                if is_running:
                    self.process_run(
                        f"{ IndicatorVirtualBox.COMMAND_WLRCTL_TOPLEVEL_FOCUS }"
                        " 'VirtualBox Manager'",
                        logger = self.get_logging() )

                else:
                    start_virtualbox_manager()

            elif self.get_gnome_shell_version() > -1.0:
                command = (
                    f"{ IndicatorVirtualBox.COMMAND_ACTIVATE_WINDOW_BY_TITLE }"
                    f" '{ virtual_box_manager_title_7 }'" )

                result = (
                    self.process_run(
                        command,
                        logger = self.get_logging() )[ 0 ] )

                if "false" in result:
                    command = (
                        f"{ IndicatorVirtualBox.COMMAND_ACTIVATE_WINDOW_BY_TITLE }"
                        f" '{ virtual_box_manager_title_6 }'" )

                    result = (
                        self.process_run(
                            command,
                            logger = self.get_logging() )[ 0 ] )

                    if "false" in result:
                        start_virtualbox_manager()


    def get_running_virtual_machines( self ):
        '''
        Returns a list of running virtual machine names and list of
        corresponding running virtual machine UUIDs.
        '''
        command = "VBoxManage list runningvms"
        running_vms = (
            self.process_run(
                command,
                logger = self.get_logging() )[ 0 ] )

        names = [ ]
        uuids = [ ]
        for line in running_vms.splitlines():
            if line.startswith( '\"' ) and line.endswith( '}' ):
                # VBoxManage may emit a warning message along with the virtual
                # machine information, so check each line as best as possible.
                info = line[ 1 : -1 ].split( "\" {" )
                names.append( info[ 0 ] )
                uuids.append( info[ 1 ] )

        return names, uuids


    def is_virtual_machine_running(
        self,
        uuid ):
        '''
        Return True if the virtual machine identified by UUID is running;
        False otherwise.
        '''
        virtual_machines_running = (
            self.process_run(
                "VBoxManage list runningvms | grep " + uuid,
                ignore_stderr_and_non_zero_return_code = True,
                logger = self.get_logging() )[ 0 ] )

        return uuid in virtual_machines_running


    def get_virtual_machines( self ):
        '''
        Get all virtual machines registered via VBoxManage.
        '''

        def add_virtual_machine(
            start_group,
            name,
            uuid,
            groups ):

            current_group = start_group
            for group in groups:
                group_to_find = None
                for item in current_group.get_items():
                    if (
                        isinstance( item, Group )
                        and
                        item.get_name() == group
                    ):
                        group_to_find = item
                        break # Assume group names within a group are unique.

                if group_to_find is None:
                    group_to_find = Group( group )
                    current_group.add_item( group_to_find )

                current_group = group_to_find

            current_group.add_item( VirtualMachine( name, uuid ) )


        top_group = Group( "" )
        command = "VBoxManage list vms --long"
        result = (
            self.process_run(
                command,
                logger = self.get_logging() )[ 0 ].splitlines() )

        for line in result:
            if line.startswith( "Name:" ):
                name = line.split( "Name:" )[ 1 ].strip()

            elif line.startswith( "Groups:" ):
                groups = line.split( '/' )[ 1 : ]
                if groups[ 0 ] == '':
                    del groups[ 0 ]

            elif line.startswith( "UUID:" ):
                uuid = line.split( "UUID:" )[ 1 ].strip()
                add_virtual_machine( top_group, name, uuid, groups )

        return top_group.get_items()


    def is_vboxmanage_installed( self ):
        '''
        Return True if VBoxManage is installed; False otherwise.
        '''
        which_vboxmanage = (
            self.process_run(
                "which VBoxManage",
                ignore_stderr_and_non_zero_return_code = True,
                logger = self.get_logging() )[ 0 ] )

        return which_vboxmanage.find( "VBoxManage" ) > -1


    def get_start_command(
        self,
        uuid ):
        '''
        Return the start command for the UUID.
        '''
        start_command = (
            IndicatorVirtualBox.VIRTUAL_MACHINE_STARTUP_COMMAND_DEFAULT )

        if uuid in self.virtual_machine_preferences:
            preferences = self.virtual_machine_preferences[ uuid ]
            start_command = (
                preferences[ IndicatorVirtualBox.PREFERENCES_START_COMMAND ] )

        return start_command


    def is_autostart(
        self,
        uuid ):
        '''
        Return True if autostart is checked; False otherwise.
        '''
        autostart = False
        if uuid in self.virtual_machine_preferences:
            preferences = self.virtual_machine_preferences[ uuid ]
            autostart = (
                preferences[ IndicatorVirtualBox.PREFERENCES_AUTOSTART ] )

        return autostart


    def on_preferences(
        self,
        dialog ):
        '''
        Display preferences.
        '''
        notebook = Gtk.Notebook()
        notebook.set_margin_bottom( self.INDENT_WIDGET_TOP )

        # Group name (remaining data is empty).
        #   or
        # Virtual machine name, autostart, start command, UUID.
        treestore = Gtk.TreeStore( str, bool, str, str )

        items = [ ]
        if self.is_vboxmanage_installed():
            items = self.get_virtual_machines()

        groups_exist = self._add_items_to_store( treestore, None, items )

        renderer_autostart = (
            self.create_cell_renderer_toggle_for_checkbutton_within_treeview(
                treestore,
                IndicatorVirtualBox.COLUMN_AUTOSTART ) )

        renderer_start_command = Gtk.CellRendererText()
        renderer_start_command.connect(
            "edited",
            self.on_edited_start_command,
            treestore,
            dialog )

        if self.is_vboxmanage_installed():
            if items:
                tooltip_text = _(
                    "Click on a virtual machine's start command to edit.\n\n" +
                    "The start command takes the form:\n\n" +
                    "\tVBoxManage startvm %VM%\n" +
                    "or\n" +
                    "\tVBoxHeadless --startvm %VM% --vrde off\n\n" +
                    "An empty start command resets to default." )

            else:
                tooltip_text = _( "No virtual machines found." )

        else:
            tooltip_text = IndicatorVirtualBox.MESSAGE_NOT_INSTALLED + '.'

        treeview, scrolledwindow = (
            self.create_treeview_within_scrolledwindow(
                treestore,
                (
                    _( "Groups / Virtual Machines" ),
                    _( "Autostart" ),
                    _( "Start Command" ) ),
                (
                    (
                        Gtk.CellRendererText(),
                        "text",
                        IndicatorVirtualBox.COLUMN_GROUP_OR_VIRTUAL_MACHINE_NAME ),
                    (
                        renderer_autostart,
                        "active",
                        IndicatorVirtualBox.COLUMN_AUTOSTART ),
                    (
                        renderer_start_command,
                        "text",
                        IndicatorVirtualBox.COLUMN_START_COMMAND ) ),
                alignments_columnviewids = (
                    ( 0.5, IndicatorVirtualBox.COLUMN_AUTOSTART ), ),
                tooltip_text = tooltip_text,
                celldatafunctionandarguments_renderers_columnviewids = (
                    (
                        ( self.column_renderer_function, ),
                        renderer_autostart,
                        IndicatorVirtualBox.COLUMN_AUTOSTART ),
                    (
                        ( self.column_renderer_function, ),
                        renderer_start_command,
                        IndicatorVirtualBox.COLUMN_START_COMMAND ) ) ) )


        notebook.append_page(
            scrolledwindow, Gtk.Label.new( _( "Virtual Machines" ) ) )

        # General settings.
        grid = self.create_grid()

        sort_groups_and_virtual_machines_equally_checkbutton = (
            self.create_checkbutton(
                _( "Sort groups and virtual machines equally" ),
                tooltip_text = _(
                    "If checked, groups and virtual machines\n" +
                    "are sorted without distinction.\n\n" +
                    "Otherwise, groups are sorted first,\n" +
                    "followed by virtual machines." ),
                active = self.sort_groups_and_virtual_machines_equally ) )

        row = 0

        if groups_exist:
            grid.attach(
                sort_groups_and_virtual_machines_equally_checkbutton,
                0,
                row,
                1,
                1 )

            row += 1

        show_as_submenus_checkbutton = (
            self.create_checkbutton(
                _( "Show groups as submenus" ),
                tooltip_text = _(
                    "If checked, groups are shown using submenus.\n\n" +
                    "Otherwise, groups are shown as an indented list." ),
                active = self.show_submenu ) )

        if groups_exist:
            grid.attach( show_as_submenus_checkbutton, 0, row, 1, 1 )
            row += 1

        spinner_submenus_to_skip = (
            self.create_spinbutton(
                self.submenus_to_skip,
                0,
                100,
                page_increment = 5,
                tooltip_text = _(
                    "Show the first number of submenus as indented," ),
                sensitive = show_as_submenus_checkbutton.get_active() ) )

        if groups_exist:
            grid.attach(
                self.create_box(
                    (
                        ( Gtk.Label.new( _( "Number of indented menus" ) ), False ),
                        ( spinner_submenus_to_skip, False ) ),
                    margin_left = self.INDENT_WIDGET_LEFT ),
                0, row, 1, 1 )

            row += 1

        show_as_submenus_checkbutton.connect(
            "toggled",
            self.on_radio_or_check_button,
            True,
            spinner_submenus_to_skip )

        spinner_refresh_interval = (
            self.create_spinbutton(
                self.refresh_interval_in_minutes,
                1,
                60,
                page_increment = 5,
                tooltip_text = _(
                    "How often the list of virtual machines\n" +
                    "and their running status are updated." ) ) )

        grid.attach(
            self.create_box(
                (
                    ( Gtk.Label.new( _( "Refresh interval (minutes)" ) ), False ),
                    ( spinner_refresh_interval, False ) ),
                margin_top = self.INDENT_WIDGET_TOP ),
            0, row, 1, 1 )

        row += 1

        spinner_delay = (
            self.create_spinbutton(
                self.delay_between_autostart_in_seconds,
                1,
                300,
                page_increment = 30,
                tooltip_text = _(
                    "Amount of time to wait from automatically\n" +
                    "starting one virtual machine to the next." ) ) )

        grid.attach(
            self.create_box(
                (
                    ( Gtk.Label.new( _( "Startup delay (seconds)" ) ), False ),
                    ( spinner_delay, False ) ),
                margin_top = self.INDENT_WIDGET_TOP ),
            0, row, 1, 1 )

        row += 1

        autostart_checkbutton, delay_spinner, latest_version_checkbutton, box = (
            self.create_preferences_common_widgets() )

        grid.attach( box, 0, row, 1, 1 )

        notebook.append_page( grid, Gtk.Label.new( _( "General" ) ) )

        dialog.get_content_area().pack_start( notebook, True, True, 0 )
        dialog.show_all()

        response_type = dialog.run()
        if response_type == Gtk.ResponseType.OK:
            self.delay_between_autostart_in_seconds = (
                spinner_delay.get_value_as_int() )

            self.show_submenu = show_as_submenus_checkbutton.get_active()

            self.sort_groups_and_virtual_machines_equally = (
                sort_groups_and_virtual_machines_equally_checkbutton.get_active() )

            self.submenus_to_skip = (
                spinner_submenus_to_skip.get_value_as_int() )

            self.refresh_interval_in_minutes = (
                spinner_refresh_interval.get_value_as_int() )

            self.virtual_machine_preferences.clear()

            self._update_virtual_machine_preferences(
                treestore, treeview.get_model().get_iter_first() )

            self.set_preferences_common_attributes(
                autostart_checkbutton.get_active(),
                delay_spinner.get_value_as_int(),
                latest_version_checkbutton.get_active() )

        return response_type


    def _add_items_to_store(
        self,
        model,
        parent,
        items ):

        groups_exist = False
        sorted_items = (
            Group.sort( items, self.sort_groups_and_virtual_machines_equally ) )

        for item in sorted_items:
            if isinstance( item, Group ):
                groups_exist = True
                self._add_items_to_store(
                    model,
                    model.append(
                        parent, [ item.get_name(), None, None, None ] ),
                    item.get_items() )

            else:
                row = [
                    item.get_name(),
                    self.is_autostart( item.get_uuid() ),
                    self.get_start_command( item.get_uuid() ),
                    item.get_uuid() ]
                model.append( parent, row )

        return groups_exist


    def column_renderer_function(
        self,
        treeviewcolumn,
        cell_renderer,
        model,
        iter_,
        data ):
        '''
        References
            https://stackoverflow.com/q/52798356/2156453
            https://stackoverflow.com/q/27745585/2156453
            https://stackoverflow.com/q/49836499/2156453
        '''
        uuid = model[ iter_ ][ IndicatorVirtualBox.COLUMN_UUID ]
        treeview = treeviewcolumn.get_tree_view()
        if treeview.get_column( IndicatorVirtualBox.COLUMN_AUTOSTART ) == treeviewcolumn:
            cell_renderer.set_visible( uuid is not None )

        if treeview.get_column( IndicatorVirtualBox.COLUMN_START_COMMAND ) == treeviewcolumn:
            cell_renderer.set_property( "editable", uuid is not None )


    def on_edited_start_command(
        self,
        cell_renderer,
        path,
        text_new,
        model,
        dialog ):
        '''
        Obtain the start command and add back into the model.
        '''
        start_command = text_new.strip()
        if len( start_command ) == 0:
            start_command = (
                IndicatorVirtualBox.VIRTUAL_MACHINE_STARTUP_COMMAND_DEFAULT )

        if "%VM%" in start_command:
            model[ path ][ IndicatorVirtualBox.COLUMN_START_COMMAND ] = (
                start_command )

        else:
            self.show_dialog_ok(
                dialog,
                _(
                    "The start command must contain\n" +
                    "\t%VM%\n\n" +
                    "which is substituted for the UUID." ) )


    def _update_virtual_machine_preferences(
        self,
        model,
        iter_ ):

        while iter_:
            row = model[ iter_ ]
            is_virtual_machine = row[ IndicatorVirtualBox.COLUMN_UUID ]
            is_autostart = row[ IndicatorVirtualBox.COLUMN_AUTOSTART ]
            is_default_start_command = (
                row[ IndicatorVirtualBox.COLUMN_START_COMMAND ]
                ==
                IndicatorVirtualBox.VIRTUAL_MACHINE_STARTUP_COMMAND_DEFAULT )

            if (
                ( is_virtual_machine and is_autostart )
                or
                ( is_virtual_machine and not is_default_start_command ) ):

                # Record virtual machines with settings other than default.
                key = row[ IndicatorVirtualBox.COLUMN_UUID ]
                value = [ is_autostart, row[ IndicatorVirtualBox.COLUMN_START_COMMAND ] ]
                self.virtual_machine_preferences[ key ] = value

            if model.iter_has_child( iter_ ):
                childiter = model.iter_children( iter_ )
                self._update_virtual_machine_preferences( model, childiter )

            iter_ = model.iter_next( iter_ )


    def load_config(
        self,
        config ):
        '''
        Load configuration.
        '''
        self.delay_between_autostart_in_seconds = (
            config.get(
                IndicatorVirtualBox.CONFIG_DELAY_BETWEEN_AUTO_START_IN_SECONDS,
                10 ) )

        self.refresh_interval_in_minutes = (
            config.get(
                IndicatorVirtualBox.CONFIG_REFRESH_INTERVAL_IN_MINUTES,
                15 ) )

        self.show_submenu = (
            config.get(
                IndicatorVirtualBox.CONFIG_SHOW_SUBMENU,
                True ) )

        self.sort_groups_and_virtual_machines_equally = (
            config.get(
                IndicatorVirtualBox.CONFIG_SORT_GROUPS_AND_VIRTUAL_MACHINES_EQUALLY,
                True ) )

        self.submenus_to_skip = (
            config.get(
                IndicatorVirtualBox.CONFIG_SUBMENUS_TO_SKIP,
                1 ) )

        # Store information about virtual machines.
        #   Key is virtual machine UUID
        #   Value is [ autostart (bool), start command (str) ]
        self.virtual_machine_preferences = (
            config.get(
                IndicatorVirtualBox.CONFIG_VIRTUAL_MACHINE_PREFERENCES,
                { } ) )


    def save_config( self ):
        '''
        Save configuration.
        '''
        return {
            IndicatorVirtualBox.CONFIG_DELAY_BETWEEN_AUTO_START_IN_SECONDS:
                self.delay_between_autostart_in_seconds,

            IndicatorVirtualBox.CONFIG_REFRESH_INTERVAL_IN_MINUTES:
                self.refresh_interval_in_minutes,

            IndicatorVirtualBox.CONFIG_SHOW_SUBMENU:
                self.show_submenu,

            IndicatorVirtualBox.CONFIG_SORT_GROUPS_AND_VIRTUAL_MACHINES_EQUALLY:
                self.sort_groups_and_virtual_machines_equally,

            IndicatorVirtualBox.CONFIG_SUBMENUS_TO_SKIP:
                self.submenus_to_skip,

            IndicatorVirtualBox.CONFIG_VIRTUAL_MACHINE_PREFERENCES:
                self.virtual_machine_preferences
        }


IndicatorVirtualBox().main()
