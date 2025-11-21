from datetime import timedelta
from enums import DeviceType, DeviceAction
from mesa import Model
from typing import Dict

class DeviceAgent:
    def __init__(self, room: str, model: Model, device_type: DeviceType):
        self.room = room
        self.model = model
        self.device_type = device_type
        self.level = 0
        self.on = False

        self.energy_consumption = 0.0  # Track energy usage
        self.operation_time = timedelta(0)  # Track total operation time
        self.last_state_change = None

        self.logs = []


    def execute(self, action: DeviceAction, level: int):
        '''Execute device action and track energy consumption'''

        #self.logs = []

        previous_state = (self.on, self.level)
        if action == DeviceAction.TURN_ON:
            self._turn_on(level)
        elif action == DeviceAction.TURN_OFF:
            self._turn_off()
        elif action == DeviceAction.SET_LEVEL:
            self._set_level(level)
        
        self._update_energy_tracking(previous_state)

    def _turn_on(self, level: int):
        '''Turn device on with specified level'''

        self.on = True
        self.level = level
        self.last_state_change = self.model.time
        self.log(f'{self.device_type.name} in {self.room} turned ON at level {self.level}')

    def _turn_off(self):
        '''Turn device off'''

        self.on = False
        self.level = 0
        if self.last_state_change:
            self.operation_time += self.model.time - self.last_state_change
        self.last_state_change = None
        self.log(f'{self.device_type.name} in {self.room} turned OFF')

    def _set_level(self, level: int):
        '''Set device level'''

        if not self.on:
            self.log(f'Warning: Setting level on OFF device {self.device_type.name}')
            
        old_level = self.level
        self.level = level
        
        if self.on:
            self.log(f'{self.device_type.name} in {self.room} level changed from {old_level} to {level}')

    def _update_energy_tracking(self, previous_state: tuple):
        '''Update energy consumption based on state change'''

        if self.last_state_change and previous_state[0]:
            time_on = self.model.time - self.last_state_change
            energy = self._calculate_energy_consumption(previous_state[1], time_on)
            self.energy_consumption += energy
            
        if self.on:
            self.last_state_change = self.model.time

    def _calculate_energy_consumption(self, level: int, duration: timedelta) -> float:
        '''Calculate energy consumption based on device type and level'''

        # Base power consumption in watts for each device type
        base_power = {
            DeviceType.LIGHT: 10.0,    # 10W per 100% level
            DeviceType.FAN: 50.0,      # 50W per 100% level  
            DeviceType.AC: 1000.0,     # 1000W per 100% level
            DeviceType.HEATER: 1500.0  # 1500W per 100% level
        }
        
        hours = duration.total_seconds() / 3600.0
        power = base_power.get(self.device_type, 100.0) * (level / 100.0)
        
        return power * hours  # Energy in watt-hours

    def get_energy_report(self) -> Dict[str, float]:
        '''Get energy consumption report'''

        return {
            'total_energy_wh': self.energy_consumption,
            'operation_hours': self.operation_time.total_seconds() / 3600.0,
            'current_power_w': self._calculate_energy_consumption(self.level, timedelta(hours = 1)) if self.on else 0.0
        }

    def log(self, message):
        '''Add message to logs'''

        self.logs.append(f'{self.model.time.strftime('%H:%M:%S')} - {message}')

