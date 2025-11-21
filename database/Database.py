import math
import sqlite3
from enums import BeliefValue
from models import EntryTime, ExitTime, Routine
from typing import Optional, Tuple

class Database:
    def __init__(self):
        '''Initialize database connection and create tabels if they don't exist'''

        self.connection = sqlite3.connect('database.sqlite', check_same_thread = False)
        self._init_tables()

    def _init_tables(self):
        '''Initialize database tabels with proper schemas'''

        cursor = self.connection.cursor()

        # Entry times table - stores when users enter rooms
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS entry_times (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day INTEGER NOT NULL,
                seconds REAL NOT NULL,
                count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Exit times table - stores when users exit rooms
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS exit_times (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day INTEGER NOT NULL,
                seconds REAL NOT NULL,
                count INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Routines table - stores learned automation routines
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS routines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day INTEGER NOT NULL,
                seconds INTEGER NOT NULL,
                trigger TEXT NOT NULL,
                do TEXT NOT NULL,
                confidence REAL DEFAULT 1.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(day, seconds, trigger, do)
            )
        ''')

        # Create indexes for better query performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_entry_times_day_seconds ON entry_times(day, seconds)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_exit_times_day_seconds ON exit_times(day, seconds)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_routines_day_seconds ON routines(day, seconds)')

        self.connection.commit()

    def insert_entry_time(self, entry_time: EntryTime) -> Optional[Tuple[int, float]]:
        '''Insert on update an entry time in the database'''

        cursor = self.connection.cursor()

        row = cursor.execute('''
            SELECT id, seconds, count FROM entry_times
            WHERE day=? AND seconds>=? AND seconds<=?
        ''', (entry_time.day, entry_time.seconds - 5 * 60, entry_time.seconds + 5 * 60)).fetchone()

        answer = None
        if row:
            # Update existing entry with weighted average
            id, existing_seconds, count = row
            new_seconds = (existing_seconds * count + entry_time.seconds) / (count + 1)
            cursor.execute('''
                UPDATE entry_times SET seconds=?, count=?, created_at=CURRENT_TIMESTAMP 
                WHERE id=?
            ''', (new_seconds, count + 1, id))
            
            if count + 1 >= 4:
                answer = entry_time.day, new_seconds
        else:
            # Insert new entry time
            cursor.execute('''
                INSERT INTO entry_times(day, seconds, count)
                VALUES (?, ?, ?)
            ''', (entry_time.day, entry_time.seconds, 1))

        self.connection.commit()
        return answer

    def insert_exit_time(self, exit_time: ExitTime) -> Optional[Tuple[int, float]]:
        '''Insert or update an exit time in the database'''

        cursor = self.connection.cursor()

        row = cursor.execute('''
            SELECT id, seconds, count FROM exit_times
            WHERE day=? AND seconds>=? AND seconds<=?
        ''', (exit_time.day, exit_time.seconds - 5 * 60, exit_time.seconds + 5 * 60)).fetchone()

        answer = None
        if row:
            # Update existing exit with weighted average
            id, existing_seconds, count = row
            new_seconds = (existing_seconds * count + exit_time.seconds) / (count + 1)
            cursor.execute('''
                UPDATE exit_times SET seconds=?, count=?, created_at=CURRENT_TIMESTAMP 
                WHERE id=?
            ''', (new_seconds, count + 1, id))

            if count + 1 >= 4:
                answer = exit_time.day, new_seconds
        else:
            cursor.execute('''
                INSERT INTO exit_times(day, seconds, count)
                VALUES (?, ?, ?)
            ''', (exit_time.day, exit_time.seconds, 1))

        self.connection.commit()
        return answer

    def insert_routine(self, routine: Routine):
        '''Insert or update a routine in the database'''

        cursor = self.connection.cursor()

        row = cursor.execute('''
            SELECT id FROM routines
            WHERE day=? AND trigger=? AND do=?
        ''', (routine.day, routine.trigger.name, routine.do.name)).fetchone()

        if row:
            # Update existing routine with new time
            (id, ) = row
            cursor.execute('''
                UPDATE routines SET seconds=?, created_at=CURRENT_TIMESTAMP 
                WHERE id=?
            ''', (math.floor(routine.seconds), id))
        else:
            # Insert new routine
            cursor.execute('''
                INSERT INTO routines(day, seconds, trigger, do)
                VALUES (?, ?, ?, ?)
            ''', (routine.day, math.floor(routine.seconds), routine.trigger.name, routine.do.name))

        self.connection.commit()

    def get_routines(self, day: int, seconds: float) -> list[BeliefValue]:
        '''Retrieve all routines for a specific day and time'''

        cursor = self.connection.cursor()

        rows = cursor.execute('''
            SELECT trigger, do FROM routines
            WHERE day=? AND seconds=?
        ''', (day, math.floor(seconds)))

        routines = []
        for row in rows:
            trigger, action = row
            
            if trigger == BeliefValue.USER_ENTERED.name:
                if action == BeliefValue.LIGHT_ON.name:
                    routines.append(BeliefValue.LIGHT_ON)
                elif action == BeliefValue.FAN_ON.name:
                    routines.append(BeliefValue.FAN_ON)
                elif action == BeliefValue.AC_ON.name:
                    routines.append(BeliefValue.AC_ON)
                elif action == BeliefValue.HEATER_ON.name:
                    routines.append(BeliefValue.HEATER_ON)
                    
            elif trigger == BeliefValue.USER_EXITED.name:
                if action == BeliefValue.LIGHT_OFF.name:
                    routines.append(BeliefValue.LIGHT_OFF)
                elif action == BeliefValue.FAN_OFF.name:
                    routines.append(BeliefValue.FAN_OFF)
                elif action == BeliefValue.AC_OFF.name:
                    routines.append(BeliefValue.AC_OFF)
                elif action == BeliefValue.HEATER_OFF.name:
                    routines.append(BeliefValue.HEATER_OFF)
                    
        return routines
    
    def get_statistics(self) -> dict:
        '''Get database statistics for frontend display'''
        
        cursor = self.connection.cursor()
        
        stats = {}
        
        # Count entries and exits
        stats['total_entries'] = cursor.execute('SELECT COUNT(*) FROM entry_times').fetchone()[0]
        stats['total_exits'] = cursor.execute('SELECT COUNT(*) FROM exit_times').fetchone()[0]
        stats['total_routines'] = cursor.execute('SELECT COUNT(*) FROM routines').fetchone()[0]
        
        # Get most common entry/exit times
        stats['common_entries'] = cursor.execute('''
            SELECT day, seconds, count FROM entry_times 
            ORDER BY count DESC LIMIT 5
        ''').fetchall()
        stats['common_exits'] = cursor.execute('''
            SELECT day, seconds, count FROM exit_times 
            ORDER BY count DESC LIMIT 5
        ''').fetchall()
        
        return stats

    def close(self):
        '''Close database connection'''

        self.connection.close()