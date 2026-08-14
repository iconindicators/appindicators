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
# along with this program.  If not, see <htps://www.gnu.org/licenses/>.


''' Application indicator which displays tidal information. '''


from datetime import datetime, timedelta
from importlib.resources import files
from math import asin, cos, sqrt
from pathlib import Path

import gi

gi.require_version( "Gtk", "3.0" )
from gi.repository import Gtk

gi.require_version( 'WebKit2', '4.1' )
from gi.repository import WebKit2

import folium
import numpy
import pandas
import pyTMD
import timescale

from branca.element import Element

from .indicatorbase import IndicatorBase

# countries_gauges.py is generated during the build wheel process.
from .countries_gauges import COUNTRY_CODE_TO_COUNTRY_NAME
from .countries_gauges import COUNTRY_CODE_TO_TIDE_GAUGE_NAMES
from .countries_gauges import TIDE_GAUGE_NAME_TO_COUNTRY_CODE
from .countries_gauges import TIDE_GAUGE_NAME_TO_HUMAM_READABLE
from .countries_gauges import TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE

from .tide import Reading


class IndicatorTide( IndicatorBase ):
    ''' Main class which encapsulates the indicator. '''

    # Used in the About dialog and the .desktop file.
    INDICATOR_NAME_HUMAN_READABLE = _( "Indicator Tide" )

    # Used in the .desktop file.
    INDICATOR_CATEGORIES = "Categories=Utility"

    CONFIG_DATE_FORMAT = "dateFormat"
    CONFIG_DATE_FORMAT_DEFAULT = "%A, %d %B"
    CONFIG_MENU_ITEM_READING_FORMAT = "menuItemReadingFormat"
    CONFIG_METRIC = "metric"
    CONFIG_SHOW_AS_SUBMENUS = "showAsSubmenus"
    CONFIG_SHOW_AS_SUBMENUS_EXCEPT_FIRST_DAY = "showAsSubmenusExceptFirstDay"
    CONFIG_TIME_FORMAT = "timeFormat"
    CONFIG_TIME_FORMAT_DEFAULT = "%-I:%M %p"
    CONFIG_TIDE_GAUGE_NAME = "tideGaugeName"

    CREDIT = [
        "Global Extreme Sea Level Analysis https://gesla787883612.wordpress.com",
        "pyTMD https://github.com/pyTMD/pyTMD",
        "TICON-4: TIdal CONstants based on GESLA-4 sea-level records https://www.seanoe.org/data/00980/109129" ]

    LATITUDE_LONGITUDE_TO_TIDE_GAUGE_NAME = {
        v: k for k, v in TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE.items() }

    MENU_ITEM_TAG_LEVEL = "[LEVEL]"
    MENU_ITEM_TAG_TIME = "[TIME]"
    MENU_ITEM_TAG_TYPE = "[TYPE]"

    MENU_ITEM_READING_FORMAT_DEFAULT = (
        MENU_ITEM_TAG_TYPE + "  " +
        MENU_ITEM_TAG_TIME + "  " +
        MENU_ITEM_TAG_LEVEL + "m" )

    # 122848-filtered.tar.xz is generated during the build wheel process.
    TIDE_GAUGES_CONSTITUENTS_DATA_FILE = (
        files( Path( __file__ ).resolve().parent.name ).joinpath(
            "122848-filtered.tar.xz" ) )

    TIDE_READING_DATE_FORMAT = "%Y-%m-%d"
    TIDE_READING_TIME_FORMAT = "%H:%M"


    def __init__( self ):
        super().__init__(
            IndicatorTide.INDICATOR_NAME_HUMAN_READABLE,
            comments = _( "Displays tidal information." ),
            creditz = IndicatorTide.CREDIT )

        self.tide_gauge_constituents_data = (
            pandas.read_csv(
                IndicatorTide.TIDE_GAUGES_CONSTITUENTS_DATA_FILE,
                header = None,
                comment = "#" ) )


    def update( self, menu ):
        '''
        Refresh the indicator.
        '''
        self._build_menu(
            menu,
            self._get_tide_readings(
                self.tide_gauge_constituents_data,
                self.tide_gauge_name ) )

        # Refresh just after midnight...
        today = datetime.now()
        tomorrow = today + timedelta( days = 1 )
        just_after_midnight = (
            tomorrow.replace( hour = 0, minute = 0, second = 1 ) )

        return ( just_after_midnight - today ).total_seconds()


    def _build_menu( self, menu, tidal_readings ):
        self.create_and_append_menuitem(
            menu,
            TIDE_GAUGE_NAME_TO_HUMAM_READABLE[ self.tide_gauge_name ] )

        indent = ( 1, 1 )
        if self.show_as_submenus:
            if self.show_as_submenus_except_first_day:
                first_date_tidal_readings, after_first_date_tidal_readings = (
                    self._split_tidal_readings_after_first_date(
                        tidal_readings ) )

                self._create_menu_flat( first_date_tidal_readings, menu, indent )

                self._create_menu_sub(
                    after_first_date_tidal_readings, menu, indent )

            else:
                self._create_menu_sub( tidal_readings, menu, indent )

        else:
            self._create_menu_flat( tidal_readings, menu, indent )


    def _create_menu_flat( self, tidal_readings, menu, indent ):
        today_date = ""
        for reading in tidal_readings:
            if today_date != reading.get_date():
                shown_today = False

            menu_text = self._get_menu_text( reading )
            if shown_today:
                self.create_and_append_menuitem(
                    menu,
                    menu_text,
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = ( indent[ 0 ] + 1, indent[ 1 ] + 1 ) )

            else:
                self.create_and_append_menuitem(
                    menu,
                    self._format_reading_date( reading.get_date() ),
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = indent )

                self.create_and_append_menuitem(
                    menu,
                    menu_text,
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = ( indent[ 0 ] + 1, indent[ 1 ] + 1 ) )

                today_date = reading.get_date()
                shown_today = True


    def _create_menu_sub( self, tidal_readings, menu, indent ):
        today_date = ""
        shown_today = False
        submenu = None # Only declared here to keep the compiler happy.
        for reading in tidal_readings:
            if today_date != reading.get_date():
                shown_today = False

            menu_text = self._get_menu_text( reading )
            if shown_today:
                self.create_and_append_menuitem(
                    submenu,
                    menu_text,
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = ( indent[ 0 ] + 1, 0 ) )

            else:
                submenu = Gtk.Menu()
                self.create_and_append_menuitem(
                    menu,
                    self._format_reading_date( reading.get_date() ),
                    indent = indent ).set_submenu( submenu )

                self.create_and_append_menuitem(
                    submenu,
                    menu_text,
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = ( indent[ 0 ] + 1, 0 ) )

                today_date = reading.get_date()
                shown_today = True


    def _get_menu_text(
        self,
        reading ):

        high_or_low = _( "HIGH" ) if reading.is_high() else _( "LOW" )

        reading_time_as_time = (
            datetime.strptime(
                reading.get_time(),
                IndicatorTide.TIDE_READING_TIME_FORMAT ).time() )

        reading_time_as_formatted_string = (
            reading_time_as_time.strftime( self.time_format ) )

        level = float( reading.get_level() )
        if not self.metric:
            level *= 3.28084 # Metres to feet.

        level = str( round( level, 1 ) )

        return (
            self.reading_menu_item_format
                .replace(
                    IndicatorTide.MENU_ITEM_TAG_LEVEL,
                    level )
                .replace(
                    IndicatorTide.MENU_ITEM_TAG_TIME,
                    reading_time_as_formatted_string )
                .replace(
                    IndicatorTide.MENU_ITEM_TAG_TYPE,
                    high_or_low ) )


    def _format_reading_date(
        self,
        reading_date ):

        reading_date_as_date = (
            datetime.strptime(
                reading_date,
                IndicatorTide.TIDE_READING_DATE_FORMAT ).date() )

        return reading_date_as_date.strftime( self.date_format )


    def _split_tidal_readings_after_first_date( self, tidal_readings ):
        first_date_deadings = [ ]
        after_first_date_readings = [ ]
        for tidal_reading in tidal_readings:
            if tidal_reading.get_date() == tidal_readings[ 0 ].get_date():
                first_date_deadings.append( tidal_reading )

            else:
                after_first_date_readings.append( tidal_reading )

        return first_date_deadings, after_first_date_readings


    def _get_tide_readings(
        self,
        tide_gauges_constituents_dataframe,
        tide_gauge_name ):
        '''
        Read in tidal constituents for the tide gauge.

        Each line is of the format:
            tide_gauge_name,constituent,amplitude,phase,constituent,amplitude,phase,...

        https://github.com/orgs/pyTMD/discussions/550
        https://pytmd.readthedocs.io/en/latest/notebooks/Plot-TICON-Stations.html
        '''
        dataframe = (
            tide_gauges_constituents_dataframe[
                tide_gauges_constituents_dataframe.iloc[ :, 0 ] == tide_gauge_name ] )

        dataframe = dataframe.drop( columns = dataframe.columns[ 0 ] )

        dataframe = (
            pandas.DataFrame(
                dataframe.to_numpy().reshape( -1, 3 ),
                columns = [ "con", "amplitude", "phase" ] ) )

        dataframe[ "amplitude" ] = dataframe[ "amplitude" ].astype( float )
        dataframe[ "phase" ] = dataframe[ "phase" ].astype( float )

        dataframe.set_index( "con", inplace = True )

        dataframe.rename(
            index = {
                "3L2": "L2'",
                "3N2": "N2'" },
            inplace = True )

        dataframe.reset_index( inplace = True )
        dataframe.index.rename( "constNum", inplace = True )

        dataframe[ "constituent" ] = (
            dataframe[ "con" ].apply( pyTMD.constituents._parse_name ) )

        interval_days = 7
        interval_minutes = 5

        # Need to set the start date one day before today and the end date one
        # day longer than the desired 7 days because if not, the first and last
        # readings will be truncated.
        today = datetime.today()
        start_date = today - timedelta( days = 1 )
        end_date = today + timedelta( days = interval_days )

        date_format = "%Y%m%d"
        timescale_ = (
            timescale.from_range(
                start_date.strftime( date_format ),
                end_date.strftime( date_format ),
                interval_minutes,
                "m" ) )

        predications = (
            dataframe.tmd.predict(
                timescale_.tide,
                deltat = timescale_.tt_ut1,
                corrections = "GOT" ) )

        predications += (
            dataframe.tmd.infer(
                timescale_.tide,
                deltat = timescale_.tt_ut1,
                corrections = "GOT" ) )

        diff = numpy.zeros_like( timescale_.tide, dtype = numpy.float64 )
        diff[ 0 ] = predications.values[ 1 ] - predications.values[ 0 ]
        diff[ -1 ] = predications.values[ -1 ] - predications.values[ -2 ]
        diff[ 1 : -1 ] = (
            ( predications.values[ 2 : ] - predications.values[ 0 : -2 ] ) / 2.0 )

        ( indices_high, ) = (
            numpy.nonzero(
                ( numpy.sign( diff[ 0 : -1 ] ) >= 0 )
                &
                ( numpy.sign( diff[ 1 : ] ) < 0 ) ) )

        ( indices_low, ) = (
            numpy.nonzero(
            ( numpy.sign( diff[ 0 : -1 ] ) <= 0 )
            &
            ( numpy.sign( diff[ 1 : ] ) > 0 ) ) )

        dates_times = timescale_.to_datetime()
        predications_values = predications.to_numpy()
        readings = [ ]

        self._append_readings(
            readings,
            dates_times,
            predications_values,
            indices_high,
            True )

        self._append_readings(
            readings,
            dates_times,
            predications_values,
            indices_low,
            False )

        readings.sort( key = lambda x: ( x.get_date(), x.get_time() ) )

        date_format = "%Y-%m-%d"
        today = today.strftime( date_format )
        end_date = end_date.strftime( date_format )

        return ( [
            reading
            for reading in readings
            if reading.get_date() >= today and reading.get_date() < end_date ] )


    def _append_readings(
        self,
        readings,
        dates_times,
        predications_values,
        index,
        is_high ):

        for i in index:
            date_time_local = (
                numpy.datetime_as_string(
                    dates_times[ i ], timezone = "local" ) )

            readings.append(
                Reading(
                    date_time_local[ : 10 ],
                    date_time_local[ 11 : 16 ],
                    is_high,
                    str( predications_values[ i ] / 100.0 ) ) )


    def on_preferences(
        self,
        dialog ):
        '''
        Display preferences.
        '''
        notebook = Gtk.Notebook()
        notebook.set_margin_bottom( self.INDENT_WIDGET_TOP )

        tide_gauge_name_entry = (
            self.create_entry(
                TIDE_GAUGE_NAME_TO_HUMAM_READABLE[ self.tide_gauge_name ],
                tooltip_text = _( "Select a tide gauge from the map." ),
                editable = False ) )

        webview = WebKit2.WebView()

        content_manager = webview.get_user_content_manager()
        content_manager.register_script_message_handler( "markerClicked" )
        content_manager.connect(
            "script-message-received::markerClicked",
            self._on_marker_clicked,
            tide_gauge_name_entry
        )

        column_id_country_code = 0
        column_id_country_name = 1

        store_countries = Gtk.ListStore( str, str ) # Country code, country name.
        for code, name in COUNTRY_CODE_TO_COUNTRY_NAME.items():
            store_countries.append( [ code, name ] )

        store_countries = Gtk.TreeModelSort.new_with_model( store_countries )
        store_countries.set_sort_column_id(
            column_id_country_name,
            Gtk.SortType.ASCENDING )

        renderer_text = Gtk.CellRendererText()

        treeview_countries, scrolledwindow_countries = (
            self.create_treeview_within_scrolledwindow(
                store_countries,
                ( _( "Country" ), ),
                ( (
                    renderer_text,
                    "text",
                    column_id_country_name ), ),
                cursorchangedfunctionandarguments = (
                    self._on_country_click,
                    column_id_country_code,
                    webview,
                    tide_gauge_name_entry ) ) )

        countries_and_map = (
            self.create_box(
                (
                    ( scrolledwindow_countries, True ),
                    ( webview, True ) ),
                    orientation = Gtk.Orientation.HORIZONTAL,
                    homogeneous = True ) )

        tide_gauge = (
            self.create_box(
                (
                    ( Gtk.Label.new( _( "Tide gauge:" ) ), False ),
                    ( tide_gauge_name_entry, True ) ),
                orientation = Gtk.Orientation.HORIZONTAL,
                homogeneous = False ) )

        box = (
            self.create_box(
                (
                    ( countries_and_map, True ),
                    ( tide_gauge, False ) ),
                margin_bottom = 10,
                orientation = Gtk.Orientation.VERTICAL,
                homogeneous = False ) )

        notebook.append_page( box, Gtk.Label.new( _( "Tide Gauges" ) ) )

        # General options.
        grid = self.create_grid()

        box = Gtk.Box( spacing = 6 )
        box.set_margin_top( 10 )

        box.pack_start( Gtk.Label.new( _( "Date format" ) ), False, False, 0 )

        date_format_entry = Gtk.Entry()
        date_format_entry.set_text( self.date_format )
        date_format_entry.set_hexpand( True )
        date_format_entry.set_tooltip_text( _(
            "Formatting options for the date:\n\n" + \
            "    https://docs.python.org/3/library/datetime.html\n\n" + \
            "Leave empty to reset back to default." ) )

        box.pack_start( date_format_entry, True, True, 0 )

        grid.attach( box, 0, 0, 1, 1 )

        box = Gtk.Box( spacing = 6 )
        box.set_margin_top( 10 )

        box.pack_start( Gtk.Label.new( _( "Time format" ) ), False, False, 0 )

        time_format_entry = Gtk.Entry()
        time_format_entry.set_text( self.time_format )
        time_format_entry.set_hexpand( True )
        time_format_entry.set_tooltip_text( _(
            "Formatting options for the time:\n\n" + \
            "    https://docs.python.org/3/library/datetime.html\n\n" + \
            "Leave empty to reset back to default." ) )

        box.pack_start( time_format_entry, True, True, 0 )

        grid.attach( box, 0, 1, 1, 1 )

        box = Gtk.Box( spacing = 6 )
        box.set_margin_top( 10 )

        box.pack_start(
            Gtk.Label.new( _( "Tide reading format" ) ),
            False,
            False,
            0 )

        reading_format_entry = Gtk.Entry()
        reading_format_entry.set_text( self.reading_menu_item_format )
        reading_format_entry.set_hexpand( True )
        reading_format_entry.set_tooltip_text( _(
            "Each tide reading is specified using:\n\n"
            f"{ IndicatorTide.MENU_ITEM_TAG_TYPE }\n"
            "        the tide is HIGH or LOW;\n"
            f"{ IndicatorTide.MENU_ITEM_TAG_TIME }\n"
            "        the tide time;\n"
            f"{ IndicatorTide.MENU_ITEM_TAG_LEVEL }\n"
            "        the tide level (in metres or feet).\n\n" +
            "Leave empty to reset back to default." ) )

        box.pack_start( reading_format_entry, True, True, 0 )

        grid.attach( box, 0, 2, 1, 1 )

        metric_checkbutton = (
            self.create_checkbutton(
                _( "Show tide readings in metres" ),
                tooltip_text = _(
                    "Show tide readings in metres;\n"
                    "otherwise in feet.\n\n"
                    "Note that tide measurements\n"
                    "are relative to the tide\n"
                    "gauge's datum." ),
                margin_top = self.INDENT_WIDGET_TOP,
                active = self.metric ) )

        grid.attach( metric_checkbutton, 0, 3, 1, 1 )

        show_as_submenus_checkbutton = (
            self.create_checkbutton(
                _( "Show as submenus" ),
                tooltip_text = _( "Show each day's tides in a submenu." ),
                margin_top = self.INDENT_WIDGET_TOP,
                active = self.show_as_submenus ) )

        grid.attach( show_as_submenus_checkbutton, 0, 4, 1, 1 )

        show_as_submenus_except_first_day_checkbutton = (
            self.create_checkbutton(
                _( "Except first day" ),
                tooltip_text = _( "Show the first day's tide in full." ),
                sensitive = show_as_submenus_checkbutton.get_active(),
                margin_left = self.INDENT_WIDGET_LEFT,
                active = self.show_as_submenus_except_first_day ) )

        grid.attach( show_as_submenus_except_first_day_checkbutton, 0, 5, 1, 1 )

        show_as_submenus_checkbutton.connect(
            "toggled",
            self.on_radio_or_check_button,
            True,
            show_as_submenus_except_first_day_checkbutton )

        autostart_checkbutton, delay_spinner, latest_version_checkbutton, box = (
            self.create_preferences_common_widgets() )

        grid.attach( box, 0, 6, 1, 1 )

        notebook.append_page( grid, Gtk.Label.new( _( "General" ) ) )

        dialog.get_content_area().pack_start( notebook, True, True, 0 )
        dialog.show_all()

        self._select_country(
            TIDE_GAUGE_NAME_TO_COUNTRY_CODE[ self.tide_gauge_name ],
            treeview_countries,
            store_countries,
            column_id_country_code )

        self._update_map( webview, self.tide_gauge_name )

        tide_gauge_name_entry.set_text(
            TIDE_GAUGE_NAME_TO_HUMAM_READABLE[ self.tide_gauge_name ] )

        response_type = dialog.run()

        if response_type == Gtk.ResponseType.OK:
            self.tide_gauge_name = (
                { v: k for k, v in TIDE_GAUGE_NAME_TO_HUMAM_READABLE.items() }[
                    tide_gauge_name_entry.get_text() ] )

            if date_format_entry.get_text():
                self.date_format = date_format_entry.get_text()

            else:
                self.date_format = IndicatorTide.CONFIG_DATE_FORMAT_DEFAULT

            if time_format_entry.get_text():
                self.time_format = time_format_entry.get_text()

            else:
                self.time_format = IndicatorTide.CONFIG_TIME_FORMAT_DEFAULT

            if reading_format_entry.get_text():
                self.reading_menu_item_format = reading_format_entry.get_text()

            else:
                self.reading_menu_item_format = IndicatorTide.MENU_ITEM_READING_FORMAT_DEFAULT

            self.metric = metric_checkbutton.get_active()

            self.show_as_submenus = show_as_submenus_checkbutton.get_active()

            self.show_as_submenus_except_first_day = (
                show_as_submenus_except_first_day_checkbutton.get_active() )

            self.set_preferences_common_attributes(
                autostart_checkbutton.get_active(),
                delay_spinner.get_value_as_int(),
                latest_version_checkbutton.get_active() )

        return response_type


    def _select_country(
        self,
        country_code,
        treeview,
        store,
        column_id_country_code ):

        iter_ = store.get_model().get_iter_first()
        while iter_ is not None:
            country_code_ = (
                store.get_model().get_value(
                    iter_,
                    column_id_country_code ) )

            if country_code_ == country_code:
                countries_iter_as_string = (
                    store.get_model().get_string_from_iter( iter_ ) )

                treepath = (
                    store.convert_child_path_to_path(
                        Gtk.TreePath.new_from_string(
                            countries_iter_as_string ) ) )

                treeview.get_selection().select_path( treepath )
                treeview.set_cursor( treepath, None, False )
                treeview.scroll_to_cell( treepath, None, False, 0.0, 0.0 )
                break

            iter_ = store.get_model().iter_next( iter_ )


    def _on_country_click(
        self,
        tree,
        column_id_country_code,
        webview,
        tide_gauge_name_entry ):

        model, iter_ = tree.get_selection().get_selected()
        country_code = model[ iter_ ][ column_id_country_code ]

        self._update_map(
            webview,
            COUNTRY_CODE_TO_TIDE_GAUGE_NAMES[ country_code ][ 0 ] )

        tide_gauge_name_entry.set_text(
            TIDE_GAUGE_NAME_TO_HUMAM_READABLE[
                COUNTRY_CODE_TO_TIDE_GAUGE_NAMES[ country_code ][ 0 ] ] )


    def _update_map(
        self,
        webview,
        tide_gauge_name ):

        latitude, longitude = (
            TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE[ tide_gauge_name ] )

        map_ = (
            folium.Map(
                location = [ latitude, longitude ],
                zoom_start = 11,
                tiles = "cartodb positron" ) )

        country_code = TIDE_GAUGE_NAME_TO_COUNTRY_CODE[ tide_gauge_name ]
        for tide_gauge_name_ in COUNTRY_CODE_TO_TIDE_GAUGE_NAMES[ country_code ]:
            latitude_, longitude_ = (
                TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE[ tide_gauge_name_ ] )

            tooltip = (
                "<center>" +
                f"<h2>{ TIDE_GAUGE_NAME_TO_HUMAM_READABLE[ tide_gauge_name_ ] }</h2>" +
                "<h3>" + _( "Latitude {0}" ).format( latitude_ ) + "</h3>" +
                "<h3>" + _( "Longitude {0}" ).format( longitude_ ) + "</h3>" +
                "</center>" )

            z_index_offset = 1
            if tide_gauge_name == tide_gauge_name_:
                z_index_offset = 1000

            folium.Marker(
                location = [ latitude_, longitude_ ],
                tooltip = tooltip,
                z_index_offset = z_index_offset ).add_to( map_ )

        # From various sources including AI summaries...
        #     https://stackoverflow.com/a/78377662/2156453
        custom_js = """
            <script>
            document.addEventListener(
                "DOMContentLoaded",
                function() {
                    var map_element = document.querySelector( '.folium-map' );
                    var map_object = window[ map_element.id ];

                    map_object.eachLayer(
                        function( layer ) {
                            if ( layer instanceof L.Marker ) {
                                layer.on(
                                    'click',
                                    function( e ) {
                                        var payload =
                                        {
                                            lat: e.latlng.lat,
                                            lng: e.latlng.lng,
                                            popup: layer.getPopup() ? layer.getPopup().getContent() : ""
                                        };

                                        window.webkit.messageHandlers.markerClicked.postMessage(
                                            JSON.stringify( payload ) );
                                    }
                                );
                            }
                        }
                    );
                }
            );
            </script>
            """

        map_.get_root().html.add_child( Element( custom_js ) )

        # When rendering straight to text, the resultant HTML is different
        # to that which would have been saved to file.
        # Remove spurious text which causes the map to not take up the full
        # display.
        #
        # https://stackoverflow.com/q/79051048/2156453
        webview.load_html(
            map_._repr_html_().replace(
                "height:0;padding-bottom:60%;",
                "height:100%;" ) )


    def _on_marker_clicked(
        self,
        user_content_manager,
        javascript_result,
        tide_gauge_name_entry ):
        '''
        Called when a map marker is clicked.
        '''
        value = javascript_result.get_js_value()
        if value.is_string():
            json_data = value.to_string()
            data = json_data.split( ':' )
            latitude = data[ 1 ].split( ',' )[ 0 ]
            longitude = data[ 2 ].split( ',' )[ 0 ]

            tide_gauge_name_entry.set_text(
                TIDE_GAUGE_NAME_TO_HUMAM_READABLE[
                    IndicatorTide.LATITUDE_LONGITUDE_TO_TIDE_GAUGE_NAME[
                        ( latitude, longitude) ] ] )


    def _get_tide_gauge_name(
        self,
        tide_gauge_name_default ):
        '''
        Obtain the latitude/longitude via a network lookup and return the
        nearest tide gauge.

        If the latitude/longitude lookup fails, return the default.
        '''
        result = (
            self.process_run(
                "curl -s https://ipinfo.io | grep loc",
                ignore_stderr_and_non_zero_return_code = True )[ 0 ] )

        try:
            def distance( latitude_longitude_1, latitude_longitude_2 ):
                '''
                Compute the distance between two locations using the Haversine
                formula:

                    https://stackoverflow.com/a/41337005
                '''
                latitude_1 = float( latitude_longitude_1[ 0 ] )
                longitude_1 = float( latitude_longitude_1[ 1 ] )
                latitude_2 = float( latitude_longitude_2[ 0 ] )
                longitude_2 = float( latitude_longitude_2[ 1 ] )

                p = 0.017453292519943295
                hav = (
                    0.5
                    -
                    cos( ( latitude_2 - latitude_1 ) * p ) / 2
                    +
                    cos( latitude_1 * p )
                    *
                    cos( latitude_2 * p )
                    *
                    ( 1 - cos( ( longitude_2 - longitude_1 ) * p ) ) / 2 )

                return 12742 * asin( sqrt( hav ) )


            latitude_longitude = tuple( result.split( "\"" )[ 3 ].split( ',' ) )

            tide_gauge_name = (
                min(
                    TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE.keys(),
                    key = lambda tide_gauge_name :
                        distance(
                            TIDE_GAUGE_NAME_TO_LATITUDE_LONGITUDE[ tide_gauge_name ],
                            latitude_longitude ) ) )

        except IndexError:
            tide_gauge_name = tide_gauge_name_default

        return tide_gauge_name


    def load_config( self, config ):
        '''
        Load configuration.
        '''
        self.date_format = (
            config.get(
                IndicatorTide.CONFIG_DATE_FORMAT,
                IndicatorTide.CONFIG_DATE_FORMAT_DEFAULT ) )

        self.reading_menu_item_format = (
            config.get(
                IndicatorTide.CONFIG_MENU_ITEM_READING_FORMAT,
                IndicatorTide.MENU_ITEM_READING_FORMAT_DEFAULT ) )

        self.metric = (
            config.get(
                IndicatorTide.CONFIG_METRIC,
                True ) )

        self.show_as_submenus = (
            config.get(
                IndicatorTide.CONFIG_SHOW_AS_SUBMENUS,
                True ) )

        self.show_as_submenus_except_first_day = (
            config.get(
                IndicatorTide.CONFIG_SHOW_AS_SUBMENUS_EXCEPT_FIRST_DAY,
                True ) )

        country_name = self.get_country()
        country_code = (
            next(
                (
                    code
                    for code, name in COUNTRY_CODE_TO_COUNTRY_NAME.items()
                    if name == country_name ),
                    sorted( COUNTRY_CODE_TO_COUNTRY_NAME.keys() )[ 0 ] ) )

        # When getting a value from the config (a dictionary) and a default
        # value is specified which is a function, the function will ALWAYS be
        # called, regardless if the key is present.
        #
        # As the function call to obtain a default tide gauge name is costly,
        # only obtain the default tide gauge name if the tide gauge name key is
        # absent.
        if IndicatorTide.CONFIG_TIDE_GAUGE_NAME in config:
            self.tide_gauge_name = (
                config.get(
                    IndicatorTide.CONFIG_TIDE_GAUGE_NAME ) )

        else:
            self.tide_gauge_name = (
                self._get_tide_gauge_name(
                    COUNTRY_CODE_TO_TIDE_GAUGE_NAMES[ country_code ][ 0 ] ) )

            self.request_save_config( 1 )

        self.time_format = (
            config.get(
                IndicatorTide.CONFIG_TIME_FORMAT,
                IndicatorTide.CONFIG_TIME_FORMAT_DEFAULT ) )


    def save_config( self ):
        '''
        Save configuration.
        '''
        return {
            IndicatorTide.CONFIG_DATE_FORMAT:
                self.date_format,

            IndicatorTide.CONFIG_MENU_ITEM_READING_FORMAT:
                self.reading_menu_item_format,

            IndicatorTide.CONFIG_METRIC:
                self.metric,

            IndicatorTide.CONFIG_SHOW_AS_SUBMENUS:
                self.show_as_submenus,

            IndicatorTide.CONFIG_SHOW_AS_SUBMENUS_EXCEPT_FIRST_DAY:
                self.show_as_submenus_except_first_day,

            IndicatorTide.CONFIG_TIDE_GAUGE_NAME:
                self.tide_gauge_name,

            IndicatorTide.CONFIG_TIME_FORMAT:
                self.time_format
        }


IndicatorTide().main()
