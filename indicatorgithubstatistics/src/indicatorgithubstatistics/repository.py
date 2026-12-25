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


''' Store a GitHub™ organisation's/user's repository information. '''


from enum import auto, IntEnum


class Asset():
    '''
    Holds an asset's name and download count.
    '''

    def __init__(
        self,
        name,
        download_count ):
        '''
        Name (string)
        Download count (integer)
        '''
        self.name = name
        self.download_count = download_count


    def get_name( self ):
        '''
        Return the name of this asset.
        '''
        return self.name


    def get_download_count( self ):
        '''
        Return the download count (integer) of this asset.
        '''
        return self.download_count


    def __str__( self ):
        return (
            self.get_name() + " : " +
            str( self.get_download_count() ) )


    def __repr__( self ):
        return self.__str__()


    def __eq__( self, other ):
        return (
            self.__class__ == other.__class__ and
            self.get_name() == other.get_name() and
            self.get_download_count() == other.get_download_count() )


class Repository():
    '''
    Contains:
        organisation/user
        repository
        forks
        stars
        subscribers
        assets
        filters
    '''

    class Status( IntEnum ):
        '''
        Status of a repository.
        '''
        CONNECTIONS_EXCEEDED = auto()
        GITHUB_ERROR = auto()
        NEEDS_DOWNLOAD = auto()
        NETWORK_ERROR = auto()
        NO_ASSETS = auto()
        NO_RELEASES = auto()
        OK = auto()
        UNKNOWN_ORGANISATION_OR_USER = auto()
        UNKNOWN_REPOSITORY = auto()


    def __init__(
        self,
        organisation_or_user,
        repository ):
        '''
        Creates an empty repository.

        Organisation/user (string)
        Repository (string)
        '''
        self.organisation_or_user = organisation_or_user
        self.repository = repository
        self.status = Repository.Status.NEEDS_DOWNLOAD
        self.assets = [ ]
        self.filters = [ ]
        self.forks = 0
        self.stars = 0
        self.subscribers = 0


    def get_organisation_or_user( self ):
        '''
        Return the organisation/user of this repository.
        '''
        return self.organisation_or_user


    def get_repository( self ):
        '''
        Return the name of the repository.
        '''
        return self.repository


    def get_status( self ):
        '''
        Return the status of this repository.
        '''
        return self.status


    def set_status(
        self,
        status ):
        '''
        Set the status of this repository.
        '''
        self.status = status


    def add_asset(
        self,
        asset ):
        '''
        Add the asset to this repository.
        '''
        self.assets.append( asset )


    def get_assets( self ):
        '''
        Return the list of assets for this repository.
        '''
        return self.assets


    def get_filters( self ):
        '''
        Return the list of filters for this repository.
        '''
        return self.filters


    def set_filters(
        self,
        filters ):
        '''
        Set a list of one or more filter strings.
        Each filter string must be plain text without whitespace.
        '''
        self.filters = filters


    def set_forks(
        self,
        forks ):
        '''
        Set the (integer) number of forks.
        '''
        self.forks = forks


    def get_forks( self ):
        '''
        Get the (integer) number of forks.
        '''
        return self.forks


    def set_stars(
        self,
        stars ):
        '''
        Set the (integer) number of stars.
        '''
        self.stars = stars


    def get_stars( self ):
        '''
        Get the (integer) number of stars.
        '''
        return self.stars


    def set_subscribers(
        self,
        subscribers ):
        '''
        Set the (integer) number of subscribers.
        '''
        self.subscribers = subscribers


    def get_subscribers( self ):
        '''
        Get the (integer) number of subscribers.
        '''
        return self.subscribers


    def __str__( self ):
        return (
            self.get_organisation_or_user() + " | " +
            self.get_repository() + " : " +
            "[ " + ' '.join( self.get_filters() ) + " ] | " +
            str( self.get_forks() ) + " | " +
            str( self.get_stars() ) + " | " +
            str( self.get_subscribers() ) + " | " +
            str( list( self.get_assets() ) ) )


    def __repr__( self ):
        return self.__str__()


    def __eq__( self, other ):
        return (
            self.__class__ == other.__class__
            and
            self.get_organisation_or_user() == other.get_organisation_or_user()
            and
            self.get_repository() == other.get_repository()
            and
            self.get_filters() == other.get_filters()
            and
            self.get_status() == other.get_status()
            and
            self.get_forks() == other.get_forks()
            and
            self.get_stars() == other.get_stars()
            and
            self.get_subscribers() == other.get_subscribers()
            and
            self.get_assets().__eq__( other.get_assets() ) )


    @staticmethod
    def identical(
        repository1,
        repository2 ):
        '''
        Return True if both repositories have the same organisation/user and
        repository name; False otherwise.
        '''
        return (
           repository1.get_organisation_or_user() == repository2.get_organisation_or_user()
           and
           repository1.get_repository() == repository2.get_repository() )
