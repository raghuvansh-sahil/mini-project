import uuid
from datetime import datetime
from enums import BeliefValue
from mesa import Agent, Model
from models import Belief, EntryTime, ExitTime, Routine
from typing import List

class SuperAgent(Agent):
    def __init__(self, unique_id: uuid.UUID, model: Model, rooms: list[str]):
        self.unique_id = unique_id
        self.model = model
        self.rooms = rooms
        self.inbox = []  
        self.logs = []

        self.entry_patterns = {}  
        self.exit_patterns = {}   
        self.learned_threshold = 4 

    def step(self):
        '''Process all incoming beliefs from sub-agents'''

        #self.logs = []
        while self.inbox:
            belief = self.inbox.pop(0)
            self.log(f'Processing belief: {belief.value.name} from {belief.source} at {belief.time}')
            self._process_incoming_belief(belief)
            
        # Periodic pattern analysis (could be called less frequently)
        self._analyze_long_term_patterns()

    
    def _process_incoming_belief(self, belief: Belief):
        '''Process incoming beliefs and learn patterns from user behavior'''

        seconds = belief.time.hour * 3600 + belief.time.minute * 60 + belief.time.second
        day = belief.time.weekday()

        if belief.value == BeliefValue.USER_ENTERED:
            self._handle_user_entry(day, seconds, belief.time)
        elif belief.value == BeliefValue.USER_EXITED:
            self._handle_user_exit(day, seconds, belief.time)
            
    def _handle_user_entry(self, day: int, seconds: float, timestamp: datetime):
        '''Handle user entry and learn entry patterns'''

        # Store entry pattern for learning
        if day not in self.entry_patterns:
            self.entry_patterns[day] = []
        self.entry_patterns[day].append(seconds)
        
        # Insert into database and check if routine should be created
        answer = self.model.database.insert_entry_time(EntryTime(day, seconds))
        self.log(f'Entry time recorded for day {day} at {seconds}s')
        
        if answer is not None:
            learned_day, learned_seconds = answer
            self._create_entry_routines(learned_day, learned_seconds)
            self.log(f'Created entry routines for day {learned_day} at {learned_seconds}s')

    def _handle_user_exit(self, day: int, seconds: float, timestamp: datetime):
        '''Handle user exit and learn exit patterns'''

        # Store exit pattern for learning
        if day not in self.exit_patterns:
            self.exit_patterns[day] = []
        self.exit_patterns[day].append(seconds)
        
        # Insert into database and check if routine should be created
        answer = self.model.database.insert_exit_time(ExitTime(day, seconds))
        self.log(f'Exit time recorded for day {day} at {seconds}s')
        
        if answer is not None:
            learned_day, learned_seconds = answer
            self._create_exit_routines(learned_day, learned_seconds)
            self.log(f'Created exit routines for day {learned_day} at {learned_seconds}s')

    def _create_entry_routines(self, day: int, seconds: float):
        '''Create routines for user entry'''

        routines = [
            (BeliefValue.USER_ENTERED, BeliefValue.LIGHT_ON),
            (BeliefValue.USER_ENTERED, BeliefValue.FAN_ON),
            (BeliefValue.USER_ENTERED, BeliefValue.AC_ON),
            (BeliefValue.USER_ENTERED, BeliefValue.HEATER_ON)
        ]
        
        for trigger, action in routines:
            routine = Routine(day, seconds, trigger, action)
            self.model.database.insert_routine(routine)

    def _create_exit_routines(self, day: int, seconds: float):
        '''Create routines for user exit'''

        routines = [
            (BeliefValue.USER_EXITED, BeliefValue.LIGHT_OFF),
            (BeliefValue.USER_EXITED, BeliefValue.FAN_OFF),
            (BeliefValue.USER_EXITED, BeliefValue.AC_OFF),
            (BeliefValue.USER_EXITED, BeliefValue.HEATER_OFF)
        ]
        
        for trigger, action in routines:
            routine = Routine(day, seconds, trigger, action)
            self.model.database.insert_routine(routine)

    def _analyze_long_term_patterns(self):
        """
        Analyze long-term patterns to improve routine creation
        This could be called periodically (e.g., once per week simulation)
        """
        # Analyze consistency of patterns
        for day in range(7):
            if day in self.entry_patterns and len(self.entry_patterns[day]) > 10:
                entries = self.entry_patterns[day]
                # Check if entries form consistent clusters
                clusters = self._cluster_times(entries)
                self.log(f'Day {day} entry clusters: {clusters}')
                
            if day in self.exit_patterns and len(self.exit_patterns[day]) > 10:
                exits = self.exit_patterns[day]
                clusters = self._cluster_times(exits)
                self.log(f'Day {day} exit clusters: {clusters}')

    def _cluster_times(self, times: List[float], window: float = 300.0) -> List[float]:
        """
        Cluster times that are close together (within window seconds)
        Returns the centroid of each cluster
        """
        if not times:
            return []
            
        times.sort()
        clusters = []
        current_cluster = [times[0]]
        
        for time in times[1:]:
            if time - current_cluster[0] <= window:
                current_cluster.append(time)
            else:
                # New cluster
                clusters.append(sum(current_cluster) / len(current_cluster))
                current_cluster = [time]
                
        if current_cluster:
            clusters.append(sum(current_cluster) / len(current_cluster))
            
        return clusters

    def log(self, message):
        '''Add message to logs'''

        self.logs.append(f'{self.model.time.strftime('%H:%M:%S')} - {message}')