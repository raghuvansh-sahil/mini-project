import numpy as np
from typing import Dict, Tuple

class FuzzySystem:
    def __init__(self):
        self.adaptive_params = {
            'temp_comfort_min': 20.0,   # Will adapt based on user preferences
            'temp_comfort_max': 26.0,   # Will adapt based on user preferences
            'bright_dark_threshold': 1.0,   # Will adapt based on ambient light patterns
            'bright_light_threshold': 2.5,  # Will adapt based on user preferences
            'preferred_light_levels': {'morning': 80, 'evening': 60, 'night': 20}
        }

        self.user_preferences = {
            'light_adjustments': [],
            'temp_adjustments': [],
            'device_usage_patterns': []
        }

    def update_adaptive_parameters(self, user_actions: Dict):
        '''
        Update fuzzy system parameters based on user manual adjustments
        This allows the system to learn user preferences over time
        '''

        if 'light_level' in user_actions:
            self.user_preferences['light_adjustments'].append(user_actions['light_level'])
            if len(self.user_preferences['light_adjustments']) > 10:
                avg = np.mean(self.user_preferences['light_adjustments'][-10:])
                # Adjust brightness thresholds based on user preferences
                self.adaptive_params['bright_light_threshold'] = max(2.0, min(3.5, self.adaptive_params['bright_light_threshold'] * 0.9 + avg / 100 * 0.1))

        if 'temp_setting' in user_actions:
            self.user_preferences['temp_adjustments'].append(user_actions['temp_setting'])
            if len(self.user_preferences['temp_adjustments']) > 10:
                temp = np.mean(self.user_preferences['temp_adjustments'][-10:])
                # Adjust comfort temperature range based on user preferences
                comfort_center = (self.adaptive_params['temp_comfort_min'] + self.adaptive_params['temp_comfort_max']) / 2
                adjustment = (temp - comfort_center) * 0.1
                self.adaptive_params['temp_comfort_min'] += adjustment
                self.adaptive_params['temp_comfort_max'] += adjustment

    def _fuzzify_temperature(self, temp: float) -> Dict[str, float]:
        '''Convert crisp temperature to fuzzy values'''

        comfort_min = self.adaptive_params['temp_comfort_min']
        comfort_max = self.adaptive_params['temp_comfort_max']

        # Cold membership function
        if temp <= comfort_min - 2.0:
            cold = 1.0
        elif temp <= comfort_min:
            cold = (comfort_min - temp) / 2.0
        else:
            cold = 0.0

        # Comfort membership function (trapezoidal)
        if temp <= comfort_min or temp >= comfort_max:
            comfort = 0.0
        elif comfort_min < temp <= (comfort_min + comfort_max) / 2:
            comfort = (temp - comfort_min) / ((comfort_max - comfort_min) / 2)
        else:
            comfort = (comfort_max - temp) / ((comfort_max - comfort_min) / 2)

        # Hot membership function
        if temp >= comfort_max + 2:
            hot = 1.0
        elif temp >= comfort_max:
            hot = (temp - comfort_max) / 2.0
        else:
            hot = 0.0

        return {'cold': cold, 'comfort': comfort, 'hot': hot}
    
    def _fuzzify_time(self, hour: int) -> Dict[str, float]: 
        '''Convert time to fuzzy periods'''

        # Morning
        if 4 <= hour < 6:
            morning = (hour - 4) / 2.0
        elif 6 <= hour <= 10:
            morning = 1.0
        elif 10 < hour <= 12:
            morning = (12 - hour) / 2.0
        else:
            morning = 0.0
        
         # Evening
        if 16 <= hour < 18:
            evening = (hour - 16) / 2.0
        elif 18 <= hour <= 20:
            evening = 1.0
        elif 20 < hour <= 22:
            evening = (22 - hour) / 2.0
        else:
            evening = 0.0

        # Night
        if 20 <= hour < 22:
            night = (hour - 20) / 2.0
        elif hour >= 22 or hour <= 2:
            night = 1.0
        elif 2 < hour <= 4:
            night = (4 - hour) / 2.0
        else:
            night = 0.0

        day = max(0.0, 1.0 - (morning + evening + night))
            
        return {'morning': morning, 'evening': evening, 'night': night, 'day': day}
    
    def _fuzzify_brightness(self, bright: float) -> Dict[str, float]:
        '''Convert brightness to fuzzy values'''
        dark_threshold = self.adaptive_params['bright_dark_threshold']
        light_threshold = self.adaptive_params['bright_light_threshold']

        comfort_min = dark_threshold + 0.3
        comfort_max = light_threshold - 0.3

        # Dark membership function
        if bright <= dark_threshold:
            dark = 1.0
        elif bright <= comfort_min:
            dark = (comfort_min - bright) / (comfort_min - dark_threshold)
        else:
            dark = 0.0

        # Comfortable brightness membership function
        if bright <= comfort_min or bright >= comfort_max:
            comfortable = 0.0
        elif comfort_min < bright <= (comfort_min + comfort_max) / 2:
            comfortable = (bright - comfort_min) / ((comfort_max - comfort_min) / 2)
        else:
            comfortable = (comfort_max - bright) / ((comfort_max - comfort_min) / 2)

        # Light membership function
        if bright >= light_threshold:
            light = 1.0
        elif bright >= comfort_max:
            light = (bright - comfort_max) / (light_threshold - comfort_max)
        else:
            light = 0.0

        return {'dark': dark, 'comfortable': comfortable, 'light': light}

    def _evaluate_light_level(self, hour: int, bright: float, user_present: bool) -> int:
        '''Evaluate optimal light level considering time, brightness, and user presence'''

        if not user_present:
            return 0

        time_fuzzy = self._fuzzify_time(hour)
        brightness_fuzzy = self._fuzzify_brightness(bright)

        light_level = 0
        
        # Rule 1: Night time requires minimal lighting for safety
        light_level += time_fuzzy['night'] * self.adaptive_params['preferred_light_levels']['night']
        
        # Rule 2: Morning requires brighter light for wakefulness
        light_level += time_fuzzy['morning'] * self.adaptive_params['preferred_light_levels']['morning']
        
        # Rule 3: Evening requires comfortable ambient light
        light_level += time_fuzzy['evening'] * self.adaptive_params['preferred_light_levels']['evening']
        
        # Rule 4: Adjust based on ambient darkness
        light_level += brightness_fuzzy['dark'] * 50
        
        # Rule 5: Reduce light if ambient light is comfortable
        light_level -= brightness_fuzzy['comfortable'] * 30
        
        # Ensure within bounds
        light_level = max(0, min(100, int(light_level)))
        
        return light_level
    
    def _evaluate_fan_level(self, temp: float, user_present: bool) -> int:
        '''Evaluate fan level based on temperature and user presence'''

        if not user_present:
            return 0

        temperature_fuzzy = self._fuzzify_temperature(temp)
        
        fan_level = 0

        # High when slightly warm to hot
        fan_level += temperature_fuzzy['hot'] * 80
        
        # Medium when in comfort range (air circulation)
        fan_level += temperature_fuzzy['comfort'] * 40
        
        # Low when slightly cold (minimal circulation)
        fan_level += temperature_fuzzy['cold'] * 20
        
        return max(0, min(100, int(fan_level)))

    def _evaluate_ac_level(self, temp: float, user_present: bool) -> int:
        '''Evaluate AC level - only activate when significantly hot'''

        if not user_present:
            return 0

        temperature_fuzzy = self._fuzzify_temperature(temp)# Don't cool empty room
        
        ac_level = temperature_fuzzy['hot'] * 100
        
        # Add a small boost if very hot
        if temperature_fuzzy['hot'] > 0.8:
            ac_level = 100
        
        return max(0, min(100, int(ac_level)))

    def _evaluate_heater_level(self, temp: float, user_present: bool) -> int:
        '''Evaluate heater level - only activate when significantly cold'''

        if not user_present:
            return 0

        temperature_fuzzy = self._fuzzify_temperature(temp)
        
        heater_level = temperature_fuzzy['cold'] * 100
        
        # Add a small boost if very cold
        if temperature_fuzzy['cold'] > 0.8:
            heater_level = 100
        
        return max(0, min(100, int(heater_level)))
    

    def evaluate_all_devices(self, temp: float, hour: int, bright: float, user_present: bool) -> Dict[str, int]:
        '''Evaluate all device levels considering user presence and environmental factors'''

        return {
            'light': self._evaluate_light_level(hour, bright, user_present),
            'fan': self._evaluate_fan_level(temp, user_present),
            'ac': self._evaluate_ac_level(temp, user_present),
            'heater': self._evaluate_heater_level(temp, user_present)
        }