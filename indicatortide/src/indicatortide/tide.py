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


''' Encapsulate a tide reading. '''


class Reading():
    ''' Information for a single tidal event. '''

    def __init__(
        self,
        date,
        time,
        is_high,
        level ):
        '''
        date: Date of reading, as a string, YYYY-MM-DD.
        time: Time of reading, as a string, HH:MM.
        is_high: True if the tide is high; False otherwise.
        level: The tide level, as a string, in metres.
        '''
        self.date = date
        self.time = time
        self._is_high = is_high
        self.level = level


    def get_date( self ):
        '''
        Return the date of the tidal reading.
        '''
        return self.date


    def get_time( self ):
        '''
        Return the time of the tidal reading.
        '''
        return self.time


    def is_high( self ):
        '''
        Return True if tide is high; False otherwise.
        '''
        return self._is_high


    def get_level( self ):
        '''
        Return the level for the tidal reading.
        '''
        return self.level


    def __str__( self ):
        return (
            self.date + " | " +
            self.time + " | " +
            str( self._is_high ) + " | " +
            str( self.level ) )


    def __repr__( self ):
        return self.__str__()


    def __eq__( self, other ):
        return (
            self.__class__ == other.__class__ and
            self.get_date() == other.get_date() and
            self.get_time() == other.get_time() and
            self.is_high() == other.is_high() and
            self.get_level() == other.get_level() )
