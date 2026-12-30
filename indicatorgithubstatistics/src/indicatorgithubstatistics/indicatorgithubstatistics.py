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
Application indicator which displays GitHub™ repository statistics.
'''


import locale
import time

from datetime import datetime, timedelta

import gi

gi.require_version( "Gtk", "3.0" )
from gi.repository import Gtk

from .indicatorbase import IndicatorBase

from .repository import Asset, Repository


class IndicatorGitHubStatistics( IndicatorBase ):
    ''' Main class which encapsulates the indicator. '''

    # Used in the About dialog and the .desktop file.
    INDICATOR_NAME_HUMAN_READABLE = _( "Indicator GitHub™ Statistics" )

    # Used in the .desktop file.
    INDICATOR_CATEGORIES = "Categories=Utility"

    CONFIG_COMBINE_ORGANISATION_USER_WITH_REPOSITORY = "combineOrganisationUserWithRepository"
    CONFIG_HIDE_ON_ZERO = "hideOnZero"
    CONFIG_REPOSITORIES = "repositories"
    CONFIG_SHOW_ORGANISATIONS_USERS_FLAT = "showOrganisationsUsersFlat"
    CONFIG_SHOW_REPOSITORIES_FLAT = "showRepositoriesFlat"

    # Data model columns used in the Preferences dialog and json config.
    COLUMN_ORGANISATION_OR_USER = 0
    COLUMN_REPOSITORY = 1
    COLUMN_FILTER_TEXT = 2

    MESSAGE_CONNECTIONS_EXCEEDED = _( "(connections exceeded; retry at {0})" )
    MESSAGE_FILTERED = _( "(assets filtered)" )
    MESSAGE_GITHUB_ERROR = _( "(GitHub error; retry at {0})" )
    MESSAGE_NETWORK_ERROR = _( "(network error; retry at {0})" )
    MESSAGE_NO_ASSETS = _( "(no assets)" )
    MESSAGE_NO_RELEASES = _( "(no releases)" )
    MESSAGE_UNKNOWN_ORGANISATION_OR_USER = _( "(unknown organisation/user)" )
    MESSAGE_UNKNOWN_REPOSITORY = _( "(unknown repository)" )

    URL_GITHUB = "https://github.com"
    URL_GITHUB_API = "https://api.github.com"
    URL_GITHUB_API_RATE_LIMIT = f"{ URL_GITHUB_API }/rate_limit"

    # Each repository requires two downloads (connections) to obtain:
    #    List of assets in the most recent release;
    #    Forks, stars and subscribers for the repository.
    CONNECTIONS_PER_REPOSITORY = 2

    # Anonymous access to the GitHub API is limited to 60 connections per hour.
    CONNECTIONS_MAXIMUM = 60

    # The maximum number of repositories without hitting the throttling limit.
    REPOSITORIES_MAXIMUM = int( CONNECTIONS_MAXIMUM / CONNECTIONS_PER_REPOSITORY )


    def __init__( self ):
        super().__init__(
            IndicatorGitHubStatistics.INDICATOR_NAME_HUMAN_READABLE,
            comments = _( "Displays statistics of GitHub™ repositories." ) )

        self.preferences_changed = False
        self.unscheduled_update = False


    def update(
        self,
        menu ):
        '''
        Refresh the indicator.
        '''
        self.connections_remaining = IndicatorGitHubStatistics.CONNECTIONS_MAXIMUM
        self.seconds_to_reset = 0

        self._determine_repositories_requiring_download()

        self.download_github_statistics()

        self._build_menu( menu )

        return self._get_next_update_in_seconds()


    def _determine_repositories_requiring_download( self ):
        '''
        Depending on what event kicks off an update, not all repositories need
        be downloaded.

        During a regular/typical update, all repositories are downloaded.

        When the user has added/modified any repository, that repository needs
        to be downloaded.

        If any repository fails with a network error or connections to GitHub
        have been throttled (only 60 connections per hour), that repository
        needs to be downloaded (in one hour, when is when throttling is
        suspended).
        '''
        if self.preferences_changed:
            self.preferences_changed = False

        elif self.unscheduled_update:
            self.unscheduled_update = False
            for repository in self.repositories:
                needs_download = (
                    repository.get_status() == Repository.Status.CONNECTIONS_EXCEEDED
                    or
                    repository.get_status() == Repository.Status.GITHUB_ERROR
                    or
                    repository.get_status() == Repository.Status.NETWORK_ERROR )

                if needs_download:
                    repository.set_status( Repository.Status.NEEDS_DOWNLOAD )

        else:
            for repository in self.repositories:
                repository.set_status( Repository.Status.NEEDS_DOWNLOAD )


    def _get_next_update_in_seconds( self ):
        '''
        Only need to update repository information every 12 hours, unless an
        error occurs, then update sooner.
        '''
        next_update_in_seconds = 12 * 60 * 60

        for repository in self.repositories:
            if repository.get_status() == Repository.Status.GITHUB_ERROR:
                next_update_in_seconds = 60 * 60
                break

        for repository in self.repositories:
            if repository.get_status() == Repository.Status.NETWORK_ERROR:
                next_update_in_seconds = 60 * 60
                break

        for repository in self.repositories:
            if repository.get_status() == Repository.Status.CONNECTIONS_EXCEEDED:
                next_update_in_seconds = min( self.seconds_to_reset, next_update_in_seconds )
                break

        return next_update_in_seconds


    def _build_menu(
        self,
        menu ):
        '''
        Build menu showing each organisation/user and repository.
        '''
        show_organisations_users_and_repositories_as_flat = (
            self.show_organisations_users_flat
            and
            self.show_repositories_flat )

        show_organisations_users_and_repositories_as_submenus = (
            not self.show_organisations_users_flat
            and
            not self.show_repositories_flat )

        combine = (
            self.combine_organisation_user_with_repository
            and (
                show_organisations_users_and_repositories_as_flat
                or
                show_organisations_users_and_repositories_as_submenus ) )

        if combine:
            self._build_menu_combined(
                menu,
                show_organisations_users_and_repositories_as_flat )

        else:
            self._build_menu_uncombined( menu )


    def _build_menu_combined(
        self,
        menu,
        show_organisations_users_and_repositories_as_flat ):
        '''
        Build menu for when both organisation/user and repository are shown as
        flat or as submenu, and the combine option is enabled.
        '''
        for repository in self.repositories:
            if not self._hide_repository( repository ):
                label = (
                    f"{ repository.get_organisation_or_user() }  |  "
                    f"{ repository.get_repository() }" )

                if show_organisations_users_and_repositories_as_flat:
                    # FLAT ORGS, FLAT REPOS, COMBINED
                    self.create_and_append_menuitem(
                        menu,
                        label,
                        name = self.get_url_github_repository( repository ),
                        activate_functionandarguments = (
                            self.get_on_click_menuitem_open_browser_function(), ),
                        indent = ( 0, 0 ) )

                    self._build_menu_repository_items( menu, repository, ( 1, 1 ) )

                    # Add a menu separator after each repository, except for the last.
                    if ( self.repositories.index( repository ) + 1 ) < len( self.repositories ):
                        menu.append( Gtk.SeparatorMenuItem() )

                else:
                    # SUBMENUS ORGS, SUBMENUS REPOS, COMBINED
                    menuitem =  self.create_and_append_menuitem( menu, label )
                    submenu = Gtk.Menu()
                    menuitem.set_submenu( submenu )
                    self._build_menu_repository_items( submenu, repository, ( 1, 0 ) )


    def _build_menu_uncombined(
        self,
        menu ):
        '''
        Build menu for when the combine option is disabled.
        '''
        organisations_or_users = [ ]
        for repository in self.repositories:
            if not self._hide_repository( repository ):
                organisation_or_user = repository.get_organisation_or_user()
                if organisation_or_user not in organisations_or_users:
                    organisations_or_users.append( organisation_or_user )

                    if self.show_organisations_users_flat:
                        self.create_and_append_menuitem(
                            menu,
                            f"{ organisation_or_user }",
                            name = self.get_url_github_organisation_or_user( repository ),
                            activate_functionandarguments = (
                                self.get_on_click_menuitem_open_browser_function(), ),
                            indent = ( 0, 0 ) )

                    else:
                        menuitem = (
                            self.create_and_append_menuitem(
                                menu,
                                f"{ repository.get_organisation_or_user() }" ) )

                        submenu = Gtk.Menu()
                        menuitem.set_submenu( submenu )

                if self.show_organisations_users_flat:
                    self._build_menu_uncombined_organisations_users_flat(
                        menu,
                        repository )

                else:
                    self._build_menu_uncombined_organisations_users_submenu(
                        submenu,
                        repository )


    def _build_menu_uncombined_organisations_users_flat(
        self,
        menu,
        repository ):
        '''
        Build menu for when organisations/users are flat.
        '''
        if self.show_repositories_flat:
            # FLAT ORGS, FLAT REPOS
            self.create_and_append_menuitem(
                menu,
                f"{ repository.get_repository() }",
                name = self.get_url_github_repository( repository ),
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                indent = ( 1, 1 ) )

            self._build_menu_repository_items( menu, repository, ( 2, 2 ) )
            if not self.is_last_organisation_user( repository ):
                if self.is_last_repository_for_organisation_user( repository ):
                    menu.append( Gtk.SeparatorMenuItem() )

        else:
            # FLAT ORGS, SUBMENUS REPOS
            menuitem = (
                self.create_and_append_menuitem(
                    menu,
                    f"{ repository.get_repository() }",
                    indent = ( 1, 1 ) ) )

            submenu = Gtk.Menu()
            menuitem.set_submenu( submenu )
            self._build_menu_repository_items( submenu, repository, ( 2, 0 ) )


    def _build_menu_uncombined_organisations_users_submenu(
        self,
        submenu,
        repository ):
        '''
        Build menu for when organisations/users are submenus.
        '''
        if self.show_repositories_flat:
            # SUBMENUS ORGS, FLAT REPOS
            self.create_and_append_menuitem(
                submenu,
                f"{ repository.get_repository() }",
                name = self.get_url_github_repository( repository ),
                activate_functionandarguments = (
                    self.get_on_click_menuitem_open_browser_function(), ),
                indent = ( 1, 0 ) )

            self._build_menu_repository_items( submenu, repository, ( 2, 1 ) )

            if not self.is_last_repository_for_organisation_user( repository ):
                submenu.append( Gtk.SeparatorMenuItem() )

        else:
            # SUBMENUS ORGS, SUBMENUS REPOS
            menuitem = (
                self.create_and_append_menuitem(
                    submenu,
                    f"{ repository.get_repository() }",
                    indent = ( 1, 0 ) ) )

            subsubmenu = Gtk.Menu()
            menuitem.set_submenu( subsubmenu )
            self._build_menu_repository_items( subsubmenu, repository, ( 2, 0 ) )


    def _build_menu_repository_items(
        self,
        menu,
        repository,
        indent ):
        '''
        Build the menu containing the repository's information;
        either the assets et al or a status message on error.
        '''
        if self._repository_has_error( repository ):
            self._build_menu_repository_error( menu, repository, indent )

        else:
            self._build_menu_forks_stars_subscribers( menu, repository, indent )
            self._build_menu_assets( menu, repository, indent )


    def _build_menu_repository_error(
        self,
        menu,
        repository,
        indent ):
        '''
        Build the menu for a repository when the repository has an error
        condition.
        '''
        if repository.get_status() == Repository.Status.CONNECTIONS_EXCEEDED:
            name = IndicatorGitHubStatistics.URL_GITHUB_API_RATE_LIMIT

        elif repository.get_status() == Repository.Status.GITHUB_ERROR:
            name = self.get_url_github_organisation_or_user( repository )

        elif repository.get_status() == Repository.Status.NETWORK_ERROR:
            name = self.get_url_github_organisation_or_user( repository )

        elif repository.get_status() == Repository.Status.UNKNOWN_ORGANISATION_OR_USER:
            name = IndicatorGitHubStatistics.URL_GITHUB

        elif repository.get_status() == Repository.Status.UNKNOWN_REPOSITORY:
            name = self.get_url_github_organisation_or_user( repository )

        else:
            raise ValueError( f"Unknown status: { repository.get_status() }" )

        self.create_and_append_menuitem(
            menu,
            self._get_status_message( repository.get_status() ),
            name = name,
            activate_functionandarguments = (
                self.get_on_click_menuitem_open_browser_function(), ),
            indent = indent )


    def _build_menu_forks_stars_subscribers(
        self,
        menu,
        repository,
        indent ):
        '''
        Build the menu containing the repository forks, stars and subscribers.
        '''
        forks_stars_subscribers = [
            ( _( "Forks" ), repository.get_forks() ),
            ( _( "Stars" ), repository.get_stars() ),
            ( _( "Subscribers" ), repository.get_subscribers() ) ]

        for item in forks_stars_subscribers:
            if not ( self.hide_on_zero and item[ 1 ] == 0 ):
                self.create_and_append_menuitem(
                    menu,
                    f"{ item[ 0 ] }:  { item[ 1 ] }",
                    name = self.get_url_github_repository( repository ),
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = indent )


    def _build_menu_assets(
        self,
        menu,
        repository,
        indent ):
        '''
        Build the menu containing the repository assets.
        '''
        def append_assets_menuitem():
            '''
            Create a menuitem containing the Assets label and add to the menu.
            '''
            self.create_and_append_menuitem(
                menu,
                _( "Assets" ),
                name =
                    self.get_url_github_repository_releases_latest( repository ),
                activate_functionandarguments = (
                    self.get_on_click_menuitem_open_browser_function(), ),
                indent = indent )


        indent_plus_one = ( indent[ 0 ] + 1, indent[ 1 ] + 1 )

        if repository.get_status() == Repository.Status.OK:
            assets = self._get_filtered_assets( repository )
            if assets:
                do_not_show_assets = (
                    self.hide_on_zero
                    and
                    self._repository_filtered_assets_all_have_zero_count( repository ) )

                if not do_not_show_assets:
                    append_assets_menuitem()
                    for asset in assets:
                        download_count = asset.get_download_count()
                        if not ( self.hide_on_zero and download_count == 0 ):
                            self.create_and_append_menuitem(
                                menu,
                                f"{ asset.get_name() }:  { str( download_count ) }",
                                name =
                                    self.get_url_github_repository_releases_latest(
                                        repository ),
                                activate_functionandarguments = (
                                    self.get_on_click_menuitem_open_browser_function(), ),
                                indent = indent_plus_one )

            else:
                if not self.hide_on_zero:
                    append_assets_menuitem()
                    self.create_and_append_menuitem(
                        menu,
                        IndicatorGitHubStatistics.MESSAGE_FILTERED,
                        name =
                            self.get_url_github_repository_releases_latest(
                                repository ),
                        activate_functionandarguments = (
                            self.get_on_click_menuitem_open_browser_function(), ),
                        indent = indent_plus_one )

        else: # No releases or no assets.
            if not self.hide_on_zero:
                append_assets_menuitem()
                self.create_and_append_menuitem(
                    menu,
                    self._get_status_message( repository.get_status() ),
                    name = self.get_url_github_repository( repository ),
                    activate_functionandarguments = (
                        self.get_on_click_menuitem_open_browser_function(), ),
                    indent = indent_plus_one )


    def is_last_organisation_user(
        self,
        repository ):
        '''
        Return True if the repository's organisation/user is the last in all
        the organisations/users; False otherwise.
        '''
        organisations_users = [ ]
        for repository_ in self.repositories:
            if repository_.get_organisation_or_user() not in organisations_users:
                organisations_users.append(
                    repository_.get_organisation_or_user() )

        return organisations_users[ -1 ] == repository.get_organisation_or_user()


    def is_last_repository_for_organisation_user(
        self,
        repository ):
        '''
        Return True if the repository is the last for all repositories with the
        same organisation/user; False otherwise.
        '''
        repositories = [ ]
        for repository_ in self.repositories:
            if repository_.get_organisation_or_user() == repository.get_organisation_or_user():
                if repository_.get_repository() not in repositories:
                    repositories.append(
                        repository_.get_repository() )

        return repositories[ -1 ] == repository.get_repository()


    def _repository_has_error(
        self,
        repository ):
        '''
        Return True if the repository status is an error condition;
        False otherwise.
        '''
        return (
            repository.get_status() in (
                Repository.Status.CONNECTIONS_EXCEEDED,
                Repository.Status.GITHUB_ERROR,
                Repository.Status.NETWORK_ERROR,
                Repository.Status.UNKNOWN_ORGANISATION_OR_USER,
                Repository.Status.UNKNOWN_REPOSITORY ) )


    def _hide_repository(
        self,
        repository ):
        '''
        Return True if a repository should be hidden; False otherwise.

        If the repository has an error, return False as errors are always shown.
        '''
        return (
            not self._repository_has_error( repository )
            and
            self.hide_on_zero
            and
            self._repository_items_all_have_zero_count( repository ) )


    def _repository_items_all_have_zero_count(
        self,
        repository ):
        '''
        Return True if all items in the repository have a zero count;
        False otherwise.

        Note only assets which pass through a filter, if any, are counted.
        '''
        return (
            repository.get_forks() == 0
            and
            repository.get_stars() == 0
            and
            repository.get_subscribers() == 0
            and
            self._repository_filtered_assets_all_have_zero_count( repository ) )


    def _repository_filtered_assets_all_have_zero_count(
        self,
        repository ):
        '''
        Return True if all filtered assets in the repository have a zero count;
        False otherwise.
        '''
        repository_assets_all_have_zero_count = True
        for asset in repository.get_assets():
            for filter_ in repository.get_filters():
                if asset.get_name().endswith( filter_ ):
                    if asset.get_download_count() > 0:
                        repository_assets_all_have_zero_count = False
                        break

            if not repository_assets_all_have_zero_count:
                break

        return repository_assets_all_have_zero_count


    def _get_filtered_assets(
        self,
        repository ):
        '''
        Return the repository's assets which match at least one filter.
        '''
        filtered_assets = [ ]
        if repository.get_filters():
            for asset in repository.get_assets():
                for filter_ in repository.get_filters():
                    if asset.get_name().endswith( filter_ ):
                        filtered_assets.append( asset )

        else:
            filtered_assets = repository.get_assets()

        return filtered_assets


    def _get_status_message(
        self,
        status ):
        '''
        Return the status message for the repository's status.
        '''
        time_to_reset_from_now = (
            ( datetime.now() + timedelta( seconds = self.seconds_to_reset ) ).strftime( "%H:%M" ) )

        if status == Repository.Status.CONNECTIONS_EXCEEDED:
            message = (
                IndicatorGitHubStatistics.MESSAGE_CONNECTIONS_EXCEEDED.format(
                    time_to_reset_from_now ) )

        elif status == Repository.Status.GITHUB_ERROR:
            message = (
                IndicatorGitHubStatistics.MESSAGE_GITHUB_ERROR.format(
                    time_to_reset_from_now ) )

        elif status == Repository.Status.NETWORK_ERROR:
            message = (
                IndicatorGitHubStatistics.MESSAGE_NETWORK_ERROR.format(
                    time_to_reset_from_now ) )

        elif status == Repository.Status.NO_ASSETS:
            message = IndicatorGitHubStatistics.MESSAGE_NO_ASSETS

        elif status == Repository.Status.NO_RELEASES:
            message = IndicatorGitHubStatistics.MESSAGE_NO_RELEASES

        elif status == Repository.Status.UNKNOWN_ORGANISATION_OR_USER:
            message = (
                IndicatorGitHubStatistics.MESSAGE_UNKNOWN_ORGANISATION_OR_USER )

        elif status == Repository.Status.UNKNOWN_REPOSITORY:
            message = IndicatorGitHubStatistics.MESSAGE_UNKNOWN_REPOSITORY

        else:
            raise ValueError( f"Unknown status: { status }" )

        return message


    def download_github_statistics( self ):
        '''
        Using the GitHub API anonymously is limited to 60 connections per hour.

        To maximise these connections, bearing in mind some other application
        may be using the same API anonymously, check the URL of the
        organisation/user and repository first without the API.
        '''
        for repository in self.repositories:
            if repository.get_status() == Repository.Status.NEEDS_DOWNLOAD:
                if self.connections_remaining == 0:
                    repository.set_status( Repository.Status.CONNECTIONS_EXCEEDED )

                else:
                    url = self.get_url_github_repository( repository )
                    if IndicatorBase.url_is_okay( url ):
                        self._download_github_statistics( repository )

                    else:
                        self._set_status_for_failed_repository_url( repository )


    def _download_github_statistics(
        self,
        repository ):
        '''
        For an organisation/user and repository, download the count for:
            Each asset for the most recent release;
            Forks, stars and subscribers.
        '''

        def handle_json_error( repository ):
            connections_remaining, seconds_to_reset = self.get_github_rate_limit()
            if connections_remaining is None:
                repository.set_status( Repository.Status.NETWORK_ERROR )

            elif connections_remaining == 0:
                self.connections_remaining = 0
                self.seconds_to_reset = int( seconds_to_reset )
                repository.set_status( Repository.Status.CONNECTIONS_EXCEEDED )

            else:
                repository.set_status( Repository.Status.GITHUB_ERROR )


        url = self.get_url_github_api_repository( repository )
        json_ = self.get_json( url, logger = self.get_logging() )
        if json_ is None:
            handle_json_error( repository )

        else:
            repository.set_forks( int( json_[ "forks_count" ] ) )
            repository.set_stars( int( json_[ "stargazers_count" ] ) )
            repository.set_subscribers( int( json_[ "subscribers_count" ] ) )

            url = self.get_url_github_api_repository_releases( repository )
            json_ = self.get_json( url, logger = self.get_logging() )
            if json_ is None:
                handle_json_error( repository )

            else:
                if json_:
                    assets = json_[ 0 ][ "assets" ]
                    if assets:
                        for asset in assets:
                            repository.add_asset(
                                Asset(
                                    asset[ "name" ],
                                    int( asset[ "download_count" ] ) ) )

                        repository.set_status( Repository.Status.OK )

                    else:
                        repository.set_status( Repository.Status.NO_ASSETS )

                else:
                    repository.set_status( Repository.Status.NO_RELEASES )


    def get_github_rate_limit( self ):
        '''
        Anonymous access to the GitHub API is limited to 60 connections per hour.

        Return the number of connections available and the time in seconds until
        the number of connections is restored back to full.

        On failure to obtain the information, both connections available and
        time in seconds are set to None.
        '''
        json_ = (
            self.get_json(
                IndicatorGitHubStatistics.URL_GITHUB_API_RATE_LIMIT,
                logger = self.get_logging() ) )

        if json_ is None:
            remaining = None
            reset = None

        else:
            resources_core = json_[ "resources" ][ "core" ]
            remaining = int( resources_core[ "remaining" ] )
            reset = int( resources_core[ "reset" ] ) - int( time.time() )

        return remaining, reset


    def _set_status_for_failed_repository_url(
        self,
        repository ):
        '''
        Set a repository's status on a failure to retrieve a repository's URL.
        '''
        url = IndicatorGitHubStatistics.URL_GITHUB
        if IndicatorBase.url_is_okay( url ):
            url = self.get_url_github_organisation_or_user( repository )
            if IndicatorBase.url_is_okay( url ):
                status = Repository.Status.UNKNOWN_REPOSITORY

            else:
                status = Repository.Status.UNKNOWN_ORGANISATION_OR_USER

        else:
            status = Repository.Status.NETWORK_ERROR

        repository.set_status( status )


    def get_url_github_organisation_or_user(
        self,
        repository ):
        '''
        Return the URL for the GitHub repository's organisation/user.

        Used to browse for an end-user.
        '''
        return (
            IndicatorGitHubStatistics.URL_GITHUB +
            f"/{ repository.get_organisation_or_user() }" )


    def get_url_github_repository(
        self,
        repository ):
        '''
        Return the URL for the GitHub repository's repository.
        '''
        return (
            self.get_url_github_organisation_or_user( repository ) +
            f"/{ repository.get_repository() }" )


    def get_url_github_repository_releases_latest(
        self,
        repository ):
        '''
        Return the URL for the GitHub repository's repository latest release.
        '''
        return (
            self.get_url_github_repository( repository ) +
            "/releases/latest" )


    def get_url_github_api_repository(
        self,
        repository ):
        '''
        Return the URL for the GitHub repository's repository using the
        GitHub API.
        '''
        return (
            IndicatorGitHubStatistics.URL_GITHUB_API +
            f"/repos/{ repository.get_organisation_or_user() }"
            f"/{ repository.get_repository() }" )


    def get_url_github_api_repository_releases(
        self,
        repository ):
        '''
        Return the URL for the GitHub repository's repository.
        '''
        return (
            self.get_url_github_api_repository( repository ) +
            "/releases" )


    def on_preferences(
        self,
        dialog ):
        '''
        Display preferences.
        '''
        notebook = Gtk.Notebook()
        notebook.set_margin_bottom( self.INDENT_WIDGET_TOP )

        page_repositories = 0
        page_general = 1

        # Repositories.
        grid = self.create_grid()

        store = Gtk.ListStore( str, str, str ) # Organisation/user, repository, filter.
        for repository in self.repositories:
            store.append( [
                repository.get_organisation_or_user(),
                repository.get_repository(),
                '\n'.join( repository.get_filters() ) ] )

        treeview_tooltip = _( "Double click to edit a repository." )
        remove_tooltip = _( "Remove the selected repository." )

        treeview, scrolledwindow = (
            self.create_treeview_within_scrolledwindow(
                store,
                (
                    _( "Organisation / User" ),
                    _( "Repository" ),
                    _( "Filter" ) ),
                (
                    (
                        Gtk.CellRendererText(),
                        "text",
                        IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ),
                    (
                        Gtk.CellRendererText(),
                        "text",
                        IndicatorGitHubStatistics.COLUMN_REPOSITORY ),
                    (
                        Gtk.CellRendererText(),
                        "text",
                        IndicatorGitHubStatistics.COLUMN_FILTER_TEXT ) ),
                default_sort_func = self._repository_sort,
                tooltip_text = treeview_tooltip if len( store ) else "",
                rowactivatedfunctionandarguments = (
                    self._on_repository_double_click, ) ) )

        grid.attach( scrolledwindow, 0, 0, 1, 1 )

        box, add, remove = (
            self.create_buttons_in_box(
                (
                    _( "Add" ),
                    _( "Remove" ) ),
                (
                    _( "Add a new repository." ),
                    remove_tooltip if len( store ) else "" ),
                (
                    None,
                    ( self._on_repository_remove, treeview ) ) ) )

        add.connect(
            "clicked",
            self._on_repository_add,
            treeview,
            treeview_tooltip,
            remove,
            remove_tooltip )

        grid.attach( box, 0, 1, 1, 1 )

        if len( store ):
            treepath = Gtk.TreePath.new_from_string( '0' )
            treeview.get_selection().select_path( treepath )
            treeview.set_cursor( treepath, None, False )

        else:
            remove.set_sensitive( False )

        notebook.append_page( grid, Gtk.Label.new( _( "Repositories" ) ) )

        # General settings.
        grid = self.create_grid()

        show_organisations_users_flat_checkbutton = (
            self.create_checkbutton(
                _( "Show organisations/users flat" ),
                tooltip_text = _(
                    "If checked, each organisation/user\n" +
                    "is shown in a flat layout.\n\n" +
                    "Otherwise, show in a submenu." ),
                active = self.show_organisations_users_flat ) )

        grid.attach( show_organisations_users_flat_checkbutton, 0, 0, 1, 1 )

        show_repositories_flat_checkbutton = (
            self.create_checkbutton(
                _( "Show repositories flat" ),
                tooltip_text = _(
                    "If checked, each repository is\n" +
                    "shown in a flat layout.\n\n" +
                    "Otherwise, show in a submenu." ),
                active = self.show_repositories_flat ) )

        grid.attach( show_repositories_flat_checkbutton, 0, 1, 1, 1 )

        combine_organisation_user_with_repository_checkbutton = (
            self.create_checkbutton(
                _( "Combine organisation/user with repository" ),
                tooltip_text = _(
                    "If checked, the menu items for the\n" +
                    "organisation/user and repository will\n" +
                    "be combined.\n\n" +
                    "Only applies when both organisation/user\n" +
                    "and repository are shown as flat or\n" +
                    "not shown as flat." ),
                sensitive =
                    self._both_show_checkbuttons_have_same_active_value(
                        show_organisations_users_flat_checkbutton,
                        show_repositories_flat_checkbutton ),
                active = self.combine_organisation_user_with_repository ) )

        show_organisations_users_flat_checkbutton.connect(
            "toggled",
            self._on_event_click_show_checkbutton,
            show_repositories_flat_checkbutton,
            combine_organisation_user_with_repository_checkbutton )

        show_repositories_flat_checkbutton.connect(
            "toggled",
            self._on_event_click_show_checkbutton,
            show_organisations_users_flat_checkbutton,
            combine_organisation_user_with_repository_checkbutton )

        grid.attach(
            combine_organisation_user_with_repository_checkbutton,
            0, 2, 1, 1 )

        hide_on_zero_checkbutton = (
            self.create_checkbutton(
                _( "Hide on zero" ),
                tooltip_text = _(
                    "If checked, hide any asset, fork,\n" +
                    "star or subscriber with a zero count.\n\n" +
                    "If every item in a repository has\n" +
                    "a zero count, hide the repository,\n"
                    "unless there is an error message.\n\n"
                    "If unchecked, show all results." ),
                active = self.hide_on_zero ) )

        grid.attach( hide_on_zero_checkbutton, 0, 3, 1, 1 )

        autostart_checkbutton, delay_spinner, latest_version_checkbutton, box = (
            self.create_preferences_common_widgets() )

        grid.attach( box, 0, 4, 1, 1 )

        notebook.append_page( grid, Gtk.Label.new( _( "General" ) ) )

        dialog.get_content_area().pack_start( notebook, True, True, 0 )
        dialog.show_all()

        while True:
            response_type = dialog.run()
            if response_type != Gtk.ResponseType.OK:
                break

            if len( store ) > IndicatorGitHubStatistics.REPOSITORIES_MAXIMUM:
                notebook.set_current_page( page_repositories )
                self.show_dialog_ok(
                    dialog,
                    _( "Cannot have more than {0} repositories; you have {1}." ).format(
                        IndicatorGitHubStatistics.REPOSITORIES_MAXIMUM,
                        len( store ) ) )

                scrolledwindow.grab_focus()
                continue

            self.combine_organisation_user_with_repository = (
                combine_organisation_user_with_repository_checkbutton.get_active() )

            self.show_organisations_users_flat = (
                show_organisations_users_flat_checkbutton.get_active() )

            self.show_repositories_flat = (
                show_repositories_flat_checkbutton.get_active() )

            self.hide_on_zero = hide_on_zero_checkbutton.get_active()

            repositories_original = self.repositories
            self.repositories = [ ]
            iter_ = store.get_iter_first()
            while iter_:
                row = store[ iter_ ]
                repository = (
                    Repository(
                        row[ IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ],
                        row[ IndicatorGitHubStatistics.COLUMN_REPOSITORY ] ) )

                repository.set_filters(
                    row[ IndicatorGitHubStatistics.COLUMN_FILTER_TEXT ].split( '\n' ) )

                for repository_original in repositories_original:
                    if Repository.identical( repository, repository_original ):
                        repository.set_status( repository_original.get_status() )

                        repository.set_forks( repository_original.get_forks() )
                        repository.set_stars( repository_original.get_stars() )
                        repository.set_subscribers(
                            repository_original.get_subscribers() )

                        for asset in repository_original.get_assets():
                            repository.add_asset( asset )

                        break

                self.repositories.append( repository )
                iter_ = store.iter_next( iter_ )

            self.repositories.sort(
                key = lambda repository: (
                    repository.get_organisation_or_user(),
                    repository.get_repository() ) )

            self.set_preferences_common_attributes(
                autostart_checkbutton.get_active(),
                delay_spinner.get_value_as_int(),
                latest_version_checkbutton.get_active() )

            self.preferences_changed = True

            break

        return response_type


    def _repository_sort(
        self,
        model,
        row_1,
        row_2,
        user_data ):
        '''
        Sort function for the treeview.

        Sort by organisation/user, then by repository.
        '''
        organisation_user_1 = (
            locale.strxfrm(
                model.get_value(
                    row_1,
                    IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ) ) )

        organisation_user_2 = (
            locale.strxfrm(
                model.get_value(
                    row_2,
                    IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ) ) )

        if organisation_user_1 < organisation_user_2:
            sort_value = -1

        elif organisation_user_1 > organisation_user_2:
            sort_value = 1

        else:
            repository_1 = (
                locale.strxfrm(
                    model.get_value(
                        row_1,
                        IndicatorGitHubStatistics.COLUMN_REPOSITORY ) ) )

            repository_2 = (
                locale.strxfrm(
                    model.get_value(
                        row_2,
                        IndicatorGitHubStatistics.COLUMN_REPOSITORY ) ) )

            if repository_1 < repository_2:
                sort_value = -1

            elif repository_1 > repository_2:
                sort_value = 1

            else:
                sort_value = 0

        return sort_value


    def _both_show_checkbuttons_have_same_active_value(
        self,
        show_checkbutton_one,
        show_checkbutton_two ):
        '''
        Return True if the 
            show_organisations_users_flat_checkbutton
        and the
            show_repositories_flat_checkbutton
        both are checked or both are unchecked; False otherwise.
        '''
        return (
            (
                show_checkbutton_one.get_active()
                and
                show_checkbutton_two.get_active() )
            or
            (
                not show_checkbutton_one.get_active()
                and
                not show_checkbutton_two.get_active() ) )


    def _on_event_click_show_checkbutton(
        self,
        source_checkbutton,
        other_checkbutton,
        combine_checkbutton ):
        '''
        When either
            show_organisations_users_flat_checkbutton
        or
            show_repositories_flat_checkbutton
        is checked, check
            combine_checkbutton
        if and only if
            show_organisations_users_flat_checkbutton
        or
            show_repositories_flat_checkbutton
        are both checked or both unchecked; otherwise, uncheck
            combine_checkbutton
        '''
        combine_checkbutton.set_sensitive(
            self._both_show_checkbuttons_have_same_active_value(
                source_checkbutton,
                other_checkbutton ) )


    def _on_repository_remove(
        self,
        button,
        treeview ):
        '''
        Remove the selected repository.
        '''
        response = (
            self.show_dialog_ok_cancel(
                treeview, _( "Remove the selected repository?" ) ) )

        if response == Gtk.ResponseType.OK:
            model, iter_ = treeview.get_selection().get_selected()
            if len( model ) == 1:
                model.remove( iter_ )
                button.set_sensitive( False )
                button.set_tooltip_text( "" )
                treeview.set_tooltip_text( "" )

            else:
                treepath = (
                    Gtk.TreePath.new_from_string(
                        model.get_string_from_iter( iter_ ) ) )

                if not treepath.prev():
                    treepath = Gtk.TreePath.new_from_string( '0' )

                treeview.get_selection().select_path( treepath )
                treeview.set_cursor( treepath, None, False )
                model.remove( iter_ )


    def _on_repository_add(
        self,
        button_add,
        treeview,
        treeview_tooltip,
        button_remove,
        button_remove_tooltip ):
        '''
        Add a repository.
        '''
        self._on_repository_double_click( treeview, None, None )

        if len( treeview.get_model() ):
            treeview.set_sensitive( True )
            treeview.set_tooltip_text( treeview_tooltip )
            button_remove.set_sensitive( True )
            button_remove.set_tooltip_text( button_remove_tooltip )


    def _on_repository_double_click(
        self,
        treeview,
        row_number,
        treeviewcolumn ):
        '''
        Handle a repository double click.
        '''
        model, iter_ = treeview.get_selection().get_selected()
        first_repository = len( model ) == 0
        adding_repository = row_number is None

        grid = self.create_grid()

        label = Gtk.Label.new( _( "Organisation / User" ) )
        label.set_halign( Gtk.Align.START )
        grid.attach( label, 0, 0, 1, 1 )

        if first_repository:
            organisation_or_user = self.create_entry( "" )

        else:
            organisations_or_users = [
                row[ IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ]
                for row in model ]

            organisations_or_users = list( set( organisations_or_users ) )
            organisations_or_users.sort( key = locale.strxfrm )
            if adding_repository:
                organisations_or_users.insert( 0, "" )
                active = 0

            else:
                active = (
                    organisations_or_users.index(
                        model[ iter_ ][ IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ] ) )

            organisation_or_user = (
                self.create_comboboxtext(
                    organisations_or_users,
                    active = active,
                    editable = True ) )

        grid.attach( organisation_or_user, 1, 0, 1, 1 )

        label = Gtk.Label.new( _( "Repository" ) )
        label.set_halign( Gtk.Align.START )
        grid.attach( label, 0, 1, 1, 1 )

        if first_repository:
            repository = self.create_entry( "" )

        else:
            repositories = [
                row[ IndicatorGitHubStatistics.COLUMN_REPOSITORY ]
                for row in model ]

            repositories = list( set( repositories ) )
            repositories.sort( key = locale.strxfrm )
            if adding_repository:
                repositories.insert( 0, "" )
                active = 0

            else:
                active = (
                    repositories.index(
                        model[ iter_ ][ IndicatorGitHubStatistics.COLUMN_REPOSITORY ] ) )

            repository = (
                self.create_comboboxtext(
                    repositories,
                    active = active,
                    editable = True ) )

        grid.attach( repository, 1, 1, 1, 1 )

        label = Gtk.Label.new( _( "Filter" ) )
        label.set_halign( Gtk.Align.START )
        label.set_valign( Gtk.Align.START )
        grid.attach( label, 0, 2, 1, 1 )

        if adding_repository:
            text = ""

        else:
            text = (
                model[ iter_ ][ IndicatorGitHubStatistics.COLUMN_FILTER_TEXT ] )

        textview = (
            self.create_textview(
                text = text,
                tooltip_text = _(
                    "Each line of plain text is compared\n" +
                    "against the name of each asset.\n\n" +
                    "If an asset's name ends with any filter,\n" +
                    "that package will be included in the\n" +
                    "download statistics." ) ) )

        grid.attach(
            self.create_box(
                (
                    ( Gtk.Label.new( "\n\n\n\n\n" ), False ),
                    ( self.create_scrolledwindow( textview ), True ) ) ),
                     1, 2, 1, 1 )

        title = _( "Edit Repository" )
        if adding_repository:
            title = _( "Add Repository" )

        dialog = (
            self.create_dialog(
             treeview,
             title,
             content_widget = grid ) )

        while True:
            dialog.show_all()
            if dialog.run() == Gtk.ResponseType.OK:
                if first_repository:
                    organisation_or_user_ = organisation_or_user.get_text().strip()
                    repository_ = repository.get_text().strip()

                else:
                    organisation_or_user_ = organisation_or_user.get_active_text().strip()
                    repository_ = repository.get_active_text().strip()

                if len( organisation_or_user_ ) == 0:
                    self.show_dialog_ok( dialog, _( "Organisation / user cannot be empty." ) )
                    organisation_or_user.grab_focus()
                    continue

                if len( repository_ ) == 0:
                    self.show_dialog_ok( dialog, _( "Repository cannot be empty." ) )
                    repository.grab_focus()
                    continue

                organisation_or_user_and_name_in_use = (
                    any(
                        row[ IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ] == organisation_or_user_
                        and
                        row[ IndicatorGitHubStatistics.COLUMN_REPOSITORY ] == repository_
                        for row in model ) )

                if not adding_repository:
                    row = model[ iter_ ]
                    organisation_or_user_original = row[ IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ]
                    repository_original = row[ IndicatorGitHubStatistics.COLUMN_REPOSITORY ]
                    if organisation_or_user_ == organisation_or_user_original and repository_ == repository_original:
                        organisation_or_user_and_name_in_use = False

                if organisation_or_user_and_name_in_use:
                    self.show_dialog_ok(
                        dialog, _( "Organisation / user and repository already in use!" ) )

                    continue

                # Remove blank lines.
                filter_text = self.get_textview_text( textview ).split( '\n' )
                filter_text = [ f for f in filter_text if f ]

                duplicates_in_filter_text = (
                    len( filter_text ) > len( set( filter_text ) ) )

                if duplicates_in_filter_text:
                    # Could have removed the duplicates using a set().
                    # However, assume the user made a mistake and allow the
                    # user to correct...
                    self.show_dialog_ok(
                        dialog, _( "Filter text may not contain duplicates." ) )

                    continue

                filter_text_contains_a_space = False
                for filter_ in filter_text:
                    if ' ' in filter_:
                        filter_text_contains_a_space = True
                        break

                if filter_text_contains_a_space:
                    self.show_dialog_ok(
                        dialog, _( "Filter text may not contain spaces." ) )

                    continue

                if not adding_repository:
                    model.remove( iter_ )

                iter_select = (
                    model.append( [
                        organisation_or_user_,
                        repository_,
                        '\n'.join( filter_text ) ] ) )

                treepath = (
                    Gtk.TreePath.new_from_string(
                        model.get_string_from_iter( iter_select ) ) )

                treeview.get_selection().select_path( treepath )
                treeview.set_cursor( treepath, None, False )

            break

        dialog.destroy()


    def load_config(
        self,
        config ):
        '''
        Load configuration.
        '''
        self.combine_organisation_user_with_repository = (
            config.get(
                IndicatorGitHubStatistics.CONFIG_COMBINE_ORGANISATION_USER_WITH_REPOSITORY,
                True ) )

        self.hide_on_zero = (
            config.get(
                IndicatorGitHubStatistics.CONFIG_HIDE_ON_ZERO,
                False ) )

        self.show_organisations_users_flat = (
            config.get(
                IndicatorGitHubStatistics.CONFIG_SHOW_ORGANISATIONS_USERS_FLAT,
                True ) )

        self.show_repositories_flat = (
            config.get(
                IndicatorGitHubStatistics.CONFIG_SHOW_REPOSITORIES_FLAT,
                False ) )

        repositories = (
            config.get(
                IndicatorGitHubStatistics.CONFIG_REPOSITORIES,
                [ ] ) )

        self.repositories = [ ]
        for repository in repositories:
            self.repositories.append(
                Repository(
                    repository[ IndicatorGitHubStatistics.COLUMN_ORGANISATION_OR_USER ],
                    repository[ IndicatorGitHubStatistics.COLUMN_REPOSITORY ] ) )

            self.repositories[ -1 ].set_filters(
                repository[ IndicatorGitHubStatistics.COLUMN_FILTER_TEXT ] )

        if len( self.repositories ) == 0:
            question = (
                _(
                    "No repositories are present.\n\n" +
                    "Restore the sample repositories?" ) )

            response = self.show_dialog_yes_no( None, question )
            if response == Gtk.ResponseType.YES:
                repositories = [ "appindicators", "systemtrayicons" ]
                filters = [ [ ".whl" ], [ ".exe", ".jar" ] ]
                for repository, filter_ in zip( repositories, filters ):
                    repository_ = Repository( "iconindicators", repository )
                    repository_.set_filters( filter_ )
                    self.repositories.append( repository_ )

                self.request_save_config( 1 )


    def save_config( self ):
        '''
        Save configuration.
        '''
        repositories = [ ]
        for repository in self.repositories:
            repositories.append( [
                repository.get_organisation_or_user(),
                repository.get_repository(),
                repository.get_filters() ] )

        return {
            IndicatorGitHubStatistics.CONFIG_COMBINE_ORGANISATION_USER_WITH_REPOSITORY:
                self.combine_organisation_user_with_repository,

            IndicatorGitHubStatistics.CONFIG_HIDE_ON_ZERO:
                self.hide_on_zero,

            IndicatorGitHubStatistics.CONFIG_SHOW_ORGANISATIONS_USERS_FLAT:
                self.show_organisations_users_flat,

            IndicatorGitHubStatistics.CONFIG_SHOW_REPOSITORIES_FLAT:
                self.show_repositories_flat,

            IndicatorGitHubStatistics.CONFIG_REPOSITORIES:
                repositories
        }


IndicatorGitHubStatistics().main()
