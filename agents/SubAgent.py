import numpy as np
import uuid
from datetime import timedelta
from enums import BeliefValue, DeviceAction
from fuzzy import FuzzySystem
from mesa import Agent, Model
from models import Belief
from typing import List, Dict

class SubAgent(Agent):
    def __init__(self, unique_id: uuid.UUID, model: Model, room_name: str):
        self.unique_id = unique_id
        self.model = model
        self.room_name = room_name
        self.fuzzy = FuzzySystem()
        
        self.last_motion_time = None
        self.user_present = False
        self.motion_timeout = timedelta(minutes = 5)    

        self.adaptive_timeout = timedelta(minutes=5)
        self.motion_patterns = [] 
        self.last_presence_duration = None

        self.logs = []

    def step(self):
        '''Execute one step of the agent's behavior'''

        if self.model.time is None:
            return
    
        #self.logs = []

        self._update_presence()     # Update user presence based on motion detection
        routines = self._get_routines()     # Get learned routines for current time
        devices = self._process_environment()   # Process devices' levels
        if routines and self.user_present:  
            self._execute_routines(routines, devices)   # Execute routines if user is present

    def _update_presence(self):
        '''Presence detection using PIR sensor data with adaptive timeouts and pattern learning'''

        current_time = self.model.time
        motion_detected = self.model.pir == 1

        if motion_detected:     # Motion detected
            if not self.user_present:
                self.user_present = True    # User just entered
                self._notify_super_agent(BeliefValue.USER_ENTERED)
                self.log(f'[SubAgent {self.room_name}] User entered room')

            if self.last_motion_time:
                time_since_last_motion = current_time - self.last_motion_time
                if time_since_last_motion.total_seconds() > 1:      # Ignore very short intervals
                    self.motion_patterns.append(time_since_last_motion.total_seconds())

                    if len(self.motion_patterns) > 100:     # Keep only recent patterns (last 100)
                        self.motion_patterns.pop(0)

                    # Update adaptive timeout based on patterns
                    self._update_adaptive_timeout()

            self.last_motion_time = current_time

        elif self.user_present and self.last_motion_time:       # No motion but user was previously present
            time_since_last_motion = current_time - self.last_motion_time
            
            if time_since_last_motion >= self.adaptive_timeout:
                self.user_present = False       # User has left
                if self.last_motion_time:
                    self.last_presence_duration = current_time - self.last_motion_time
                self._notify_super_agent(BeliefValue.USER_EXITED)
                self.log(f'[SubAgent {self.room_name}] User exited room (adaptive timeout: {self.adaptive_timeout})')

    def _update_adaptive_timeout(self):
        '''Update timeout based on historical motion patterns'''

        if len(self.motion_patterns) < 5:
            return
        
        avg_interval = np.mean(self.motion_patterns)
        std_interval = np.std(self.motion_patterns)
        
        # Adaptive timeout: mean + 2 * std, but within reasonable bounds
        adaptive_seconds = min(600, max(60, avg_interval + 2 * std_interval))  
        
        self.adaptive_timeout = timedelta(seconds = adaptive_seconds)
        
        if 22 <= self.model.time.hour <= 6:  # Night hours, Longer timeout at night (people move less)
            self.adaptive_timeout = timedelta(seconds = min(900, adaptive_seconds * 1.5))

    def _notify_super_agent(self, value: BeliefValue):
        '''Notify super agent about user presence changes'''
        
        belief = Belief(value, self.model.time, self.room_name, f'SubAgent-{self.room_name}')
        self.model.super_agent.inbox.append(belief)


    def _get_routines(self) -> List[BeliefValue]:
        '''Get learned routines for current day and time'''

        day = self.model.time.weekday()
        seconds = self.model.time.hour * 3600 + self.model.time.minute * 60 + self.model.time.second

        return self.model.database.get_routines(day, seconds)

    def _process_environment(self) -> dict:
        '''Process environmental conditions and determine optimal device settings considering both fuzzy logic and learned routines'''

        time = self.model.time
        temp = self._get_effective_temperature()    # Consider device effects on temperature
        bright = self.model.bright
        pir = self.model.pir

        if pir == 1:
            self.last_motion_time = time

        devices = self.fuzzy.evaluate_all_devices(temp, time.hour, bright, self.user_present)
        
        return devices

    def _get_effective_temperature(self) -> float:
        '''This simulates how devices affect the room temperature'''

        base_temp = self.model.temp
        effective_temp = base_temp
        
        if self.model.ac.on:
            cooling_effect = self.model.ac.level / 100.0 * 5.0 
            effective_temp -= cooling_effect
            
        if self.model.heater.on:
            heating_effect = self.model.heater.level / 100.0 * 5.0  
            effective_temp += heating_effect
            
        if self.model.fan.on:
            fan_effect = self.model.fan.level / 100.0 * 1.5 
            effective_temp -= fan_effect
        
        return max(15.0, min(35.0, effective_temp))  
    
    def _execute_routines(self, routines: List[BeliefValue], devices: Dict[str, int]):
        '''Execute learned routines'''

        for routine in routines:
            if routine == BeliefValue.LIGHT_ON and devices['light'] > 0:
                self._execute_device_action('light', DeviceAction.TURN_ON, devices['light'], routine)
            elif routine == BeliefValue.FAN_ON and devices['fan'] > 0:
                self._execute_device_action('fan', DeviceAction.TURN_ON, devices['fan'], routine)
            elif routine == BeliefValue.AC_ON and devices['ac'] > 0:
                self._execute_device_action('ac', DeviceAction.TURN_ON, devices['ac'], routine)
            elif routine == BeliefValue.HEATER_ON and devices['heater'] > 0:
                self._execute_device_action('heater', DeviceAction.TURN_ON, devices['heater'], routine)
            elif routine == BeliefValue.LIGHT_OFF:
                self._execute_device_action('light', DeviceAction.TURN_OFF, 0, routine)
            elif routine == BeliefValue.FAN_OFF:
                self._execute_device_action('fan', DeviceAction.TURN_OFF, 0, routine)
            elif routine == BeliefValue.AC_OFF:
                self._execute_device_action('ac', DeviceAction.TURN_OFF, 0, routine)
            elif routine == BeliefValue.HEATER_OFF:
                self._execute_device_action('heater', DeviceAction.TURN_OFF, 0, routine)

    def _execute_device_action(self, device_type: str, action: DeviceAction, level: int, routine: BeliefValue):
        '''Execute device action'''

        device_agent = getattr(self.model, device_type)
        device_agent.execute(action, level)
            
        self.log(f'[SubAgent {self.room_name}] Executed routine: {routine.name} for {device_type}')

    def log(self, message):
        '''Add message to logs'''

        self.logs.append(f'{self.model.time.strftime('%H:%M:%S')} - {message}')
