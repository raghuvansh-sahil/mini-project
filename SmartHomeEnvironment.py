import pandas as pd
import uuid
from agents import SubAgent, SuperAgent, DeviceAgent
from database import Database
from datetime import datetime
from enums import DeviceType
from mesa import Model
from mesa.time import BaseScheduler
from typing import Dict, Any

class SmartHomeEnvironment(Model):
    def __init__(self, dataset: str, room_name: str):
        super().__init__()
        self.room_name = room_name
        self.schedule = BaseScheduler(self)
        self.database = Database()

        self.logs = []

        # Load and preprocess sensor data
        self._load_dataset(dataset)

        # Initialize agents
        self._initialize_agents()
        
        # Initialize devices
        self._initialize_devices()
        
        # Current sensor readings (updated each step)
        self.temp = None
        self.bright = None
        self.pir = None
        self.time = None
        
        # Simulation state
        self.index = 0
        self.simulation_start_time = datetime.now()

    def _load_dataset(self, dataset: str):
        '''Load and preprocess the sensor dataset'''

        try:
            self.df = pd.read_csv(dataset) 

            self.df['temp'] = self.df['temp'].astype(float)
            self.df['bright'] = self.df['bright'].astype(float)
            self.df['pir'] = self.df['pir'].astype(int)
            self.df['result_time'] = pd.to_datetime(self.df['result_time'])
            
        except Exception as e:
            self.log(f'Error loading dataset: {e}')
            raise Exception(f'Error loading dataset: {e}')
        
    def _initialize_agents(self):
        '''Initialize agents in the system'''

        # Super Agent - Global coordinator and pattern learner
        self.super_agent = SuperAgent(uuid.uuid4(), self, [self.room_name])
        self.schedule.add(self.super_agent)

        # Sub Agent - Room-specific decision maker
        self.sub_agent = SubAgent(uuid.uuid4(), self, self.room_name)
        self.schedule.add(self.sub_agent)

    def _initialize_devices(self):
        '''Initialize all smart devices in the room'''

        self.light = DeviceAgent(self.room_name, self, DeviceType.LIGHT)
        self.fan = DeviceAgent(self.room_name, self, DeviceType.FAN)
        self.ac = DeviceAgent(self.room_name, self, DeviceType.AC)
        self.heater = DeviceAgent(self.room_name, self, DeviceType.HEATER)

    def step(self):
        '''Execute one simulation step'''

        if self.index >= len(self.df):
            self.running = False
            self.log('Simulation completed - no more data')
            return
        
        try: 
            #self.logs = []

            row = self.df.iloc[self.index]
            self.index += 1

            self.temp = row['temp']
            self.bright = row['bright']
            self.pir = row['pir']
            self.time = row['result_time']

            self.log(f"[{self.time.strftime('%H:%M:%S')}] Temperature: {self.temp:.1f}°C, Brightness: {self.bright:.1f} lux, Motion: {'DETECTED' if self.pir == 1 else 'None'}")

            self.schedule.step()
        except Exception as e:
            self.log(f'Error in step {self.index}: {e}')

    def get_simulation_progress(self) -> Dict[str, Any]:
        '''Get simulation progress information for frontend display'''

        total_steps = len(self.df)
        progress_percent = (self.index / total_steps * 100) if total_steps > 0 else 0
        
        return {
            'current_step': self.index,
            'total_steps': total_steps,
            'progress_percent': progress_percent,
            'elapsed_time': datetime.now() - self.simulation_start_time,
            'room_name': self.room_name
        }
    
    def get_current_state(self) -> Dict[str, Any]:
        '''Get current system state for frontend display'''

        return {
            'time': self.time.strftime('%Y-%m-%d %H:%M:%S') if self.time else 'N/A',
            'temperature': self.temp,
            'brightness': self.bright,
            'motion': self.pir,
            'user_present': getattr(self.sub_agent, 'user_present', False),
            'devices': {
                'light': {
                    'on': self.light.on,
                    'level': self.light.level
                },
                'fan': {
                    'on': self.fan.on,
                    'level': self.fan.level
                },
                'ac': {
                    'on': self.ac.on,
                    'level': self.ac.level
                },
                'heater': {
                    'on': self.heater.on,
                    'level': self.heater.level
                }
            }
        }

    def log(self, message):
        '''Add message to logs'''

        self.logs.append(f'{self.time.strftime('%H:%M:%S')} - {message}')

    def reset(self):
        '''Reset simulation to initial state'''

        self.logs.clear()

        self.temp = None
        self.bright = None
        self.pir = None
        self.time = None

        self.index = 0
        self.simulation_start_time = datetime.now()
        
        # Reset agents and devices
        self._initialize_agents()
        self._initialize_devices()
        
        self.log('Simulation reset to initial state')
