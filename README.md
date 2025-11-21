# Smart Home BDI Agent System

This project implements an intelligent **Belief-Desire-Intention (BDI)** multi-agent system for automated smart home control. The system uses sensor data to learn user behavior patterns and automatically controls home devices (lights, fans, AC, heater) using a combination of fuzzy logic for real-time decision-making and pattern learning for routine automation.

The system is built using the **Mesa** agent-based modeling framework and features a web-based visualization dashboard for real-time monitoring of agent behaviors, device states, and environmental conditions.

## System Architecture

```
├── main.py                         # Entry point - launches Mesa server
├── SmartHomeEnvironment.py         # Main simulation environment
├── RoomDashboard.py                # Web visualization dashboard
├── agents/                        
│   ├── SuperAgent.py               # Global pattern learning agent
│   ├── SubAgent.py                 # Room-level decision-making agent
│   └── DeviceAgent.py              # Individual device control agent
├── database/                       
│   └── Database.py                 # SQLite database for learned patterns
├── fuzzy/                         
│   └── FuzzySystem.py              # Fuzzy logic
├── models/                        
│   ├── Belief.py                   # Belief representation
│   ├── Routine.py                  # Learned routine model
│   ├── EntryTime.py                # User entry model
│   └── ExitTime.py                 # User exit model
└── enums/                         
    ├── BeliefValue.py              # Belief values
    ├── DeviceType.py               # Device types
    └── DeviceAction.py             # Device actions
```

## Steps to Run
1. **Clone the repository**
```bash
git clone https://github.com/raghuvansh-sahil/mini-project
cd mini-project
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run Simulation**
```bash
make run
```

3. **Access Dashboard**
Open browser and navigate to `http://localhost:8521`.
<br>

4. **Simulation Controls**
    * **Start:** Begin simulation with dataset
    * **Step:** Execute one timestep
    * **Reset:** Restart simulation
    * **Speed:** Adjust simulation speed (FPS)
<br>

5. **Observe Behaviour**
    * **Real-time Dashboard:** Monitor sensor readings, device states, agent logs
    * **Pattern Learning:** Watch as routines are created after repeated patterns
    * **Energy Tracking:** View cumulative energy consumption

## Module Descriptions

### 1. **main.py** - Application Entry Point
**Purpose:** Initializes and launches the Mesa simulation server with web visualization.

**Key Functions:**
- `launch_smart_home_simulator()`: Configures the Mesa server with room dashboard and model parameters
- Starts server on port 8521
- Loads sensor dataset (`smart_sensors_cleaned.csv`) for the specified room (e.g., 'bedroom')

### 2. **SmartHomeEnvironment.py** - Core Simulation Model
**Purpose:** Main Mesa model that orchestrates the entire simulation.

**Key Functions:**
- Loads and preprocesses sensor data (temperature, brightness, PIR motion)
- Initializes all agents (SuperAgent, SubAgent, DeviceAgents)
- Steps through time-series sensor data
- Maintains simulation state and progress tracking
- Provides state information for dashboard visualization

**Key Methods:**
- `_load_dataset()`: Loads CSV sensor data and converts to appropriate types
- `_initialize_agents()`: Creates SuperAgent and SubAgent instances
- `_initialize_devices()`: Creates DeviceAgent instances for each smart device
- `step()`: Executes one simulation timestep
- `get_current_state()`: Returns current environmental and device states
- `get_simulation_progress()`: Returns progress information for UI

**Attributes:**
- `temp`, `bright`, `pir`: Current sensor readings
- `time`: Current simulation timestamp
- `super_agent`: Global pattern learning agent
- `sub_agent`: Room-specific decision agent
- `light`, `fan`, `ac`, `heater`: Device agents

### 3. **agents/SuperAgent.py** - Pattern Learning Agent
**Purpose:** High-level BDI agent that learns long-term user behavior patterns and creates automation routines.

**BDI Components:**
- **Beliefs:** User entry/exit events received from SubAgent
- **Desires:** Learn consistent user patterns to automate device control
- **Intentions:** Create routines when patterns reach learned threshold (4 occurrences)

**Key Methods:**
- `step()`: Processes incoming beliefs from SubAgent
- `_process_incoming_belief()`: Analyzes user entry/exit beliefs
- `_handle_user_entry()`: Records entry time and creates routines if pattern is learned
- `_handle_user_exit()`: Records exit time and creates routines if pattern is learned
- `_create_entry_routines()`: Creates device activation routines (turn on lights, fan, AC, heater)
- `_create_exit_routines()`: Creates device deactivation routines (turn off all devices)
- `_analyze_long_term_patterns()`: Clusters similar time patterns to identify consistency
- `_cluster_times()`: Groups times within 5-minute windows to find routine patterns

**Pattern Learning:**
- Stores entry/exit times by day of week
- When a pattern occurs 4+ times at similar times (±5 minutes), creates automated routines
- Uses database to persist learned patterns across simulation runs

### 4. **agents/SubAgent.py** - Room Decision Agent
**Purpose:** Room-level BDI agent that makes real-time decisions about device control.

**BDI Components:**
- **Beliefs:** User presence (from PIR sensor), environmental conditions (temp, brightness)
- **Desires:** Maintain comfort while following learned routines and user presence
- **Intentions:** Execute device actions based on fuzzy logic and learned routines

**Key Methods:**
- `step()`: Main decision-making loop (updates presence → gets routines → processes environment → executes routines)
- `_update_presence()`: Detects user presence using PIR sensor with adaptive timeout
- `_update_adaptive_timeout()`: Adjusts presence timeout based on motion patterns (mean + 2*std)
- `_notify_super_agent()`: Sends beliefs about user entry/exit to SuperAgent
- `_get_routines()`: Queries database for learned routines matching current day/time
- `_process_environment()`: Uses fuzzy logic to compute optimal device levels
- `_get_effective_temperature()`: Simulates temperature changes from AC/heater effects
- `_execute_routines()`: Executes learned automation routines
- `_execute_device_action()`: Commands DeviceAgents to perform actions

**Adaptive Features:**
- Learns motion patterns and adjusts presence detection timeout
- Longer timeout at night (22:00-06:00) when movement is less frequent
- Combines fuzzy logic decisions with learned routines for intelligent control

### 5. **agents/DeviceAgent.py** - Individual Device Controller
**Purpose:** Represents and controls individual smart home devices.

**Key Methods:**
- `execute()`: Performs device action (TURN_ON, TURN_OFF, SET_LEVEL)
- `_turn_on()`: Activates device at specified level
- `_turn_off()`: Deactivates device
- `_set_level()`: Adjusts device intensity/level
- `_update_energy_tracking()`: Tracks energy consumption over time
- `_calculate_energy_consumption()`: Computes energy based on device type and level
- `get_energy_report()`: Returns total energy usage and operation hours

**Energy Consumption (base power per device type):**
- Light: 10W
- Fan: 50W
- AC: 1000W
- Heater: 1500W

### 6. **database/Database.py** - Pattern Storage System
**Purpose:** Persists learned patterns and routines in SQLite database.

**Tables:**
- `entry_times`: User room entry patterns (day, seconds, count)
- `exit_times`: User room exit patterns (day, seconds, count)
- `routines`: Automation routines (day, seconds, trigger, action, confidence)

**Key Methods:**
- `insert_entry_time()`: Records entry time; returns (day, seconds) when count ≥ 4 for routine creation
- `insert_exit_time()`: Records exit time; returns (day, seconds) when count ≥ 4
- `insert_routine()`: Stores or updates automation routine
- `get_routines()`: Retrieves routines for specific day/time
- `get_statistics()`: Returns database statistics for dashboard

**Pattern Matching:**
- Matches times within ±5 minute window
- Uses weighted average to refine pattern times as more occurrences are recorded
- Prevents duplicate routines using UNIQUE constraint

### 7. **fuzzy/FuzzySystem.py** - Fuzzy Logic Controller
**Purpose:** Implements fuzzy inference system for real-time device control based on environmental conditions.

**Fuzzy Variables:**

**Temperature:**
- Cold: ≤ 20°C
- Comfort: 20-26°C
- Hot: ≥ 26°C

**Brightness:**
- Dark: ≤ 1.0 
- Comfortable: 1.0-2.5 
- Light: ≥ 2.5 

**Time Periods:**
- Morning: 4:00-12:00
- Day: 12:00-16:00
- Evening: 16:00-22:00
- Night: 22:00-4:00

**Key Methods:**
- `evaluate_all_devices()`: Returns optimal levels for all devices
- `_evaluate_light_level()`: Fuzzy rules for lighting (0-100%)
  - Night: minimal lighting (20%)
  - Morning: bright light (80%)
  - Evening: ambient light (60%)
  - Adjusted based on ambient brightness
- `_evaluate_fan_level()`: Fuzzy rules for fan (0-100%)
  - High when hot (80%)
  - Medium for circulation in comfort zone (40%)
  - Low when cold (20%)
- `_evaluate_ac_level()`: AC control (0-100%)
  - Activated only when hot (100% if very hot)
- `_evaluate_heater_level()`: Heater control (0-100%)
  - Activated only when cold (100% if very cold)

**Adaptive Parameters:**
- Comfort temperature range adjusts based on user manual adjustments
- Brightness thresholds adapt to user preferences
- Preferred light levels by time period can be tuned

### 8. **models/** - Data Models

#### **Belief.py**
**Purpose:** Represents beliefs in the BDI architecture.
- `value`: BeliefValue enum
- `time`: Timestamp of belief
- `room_name`: Associated room
- `source`: Agent that generated the belief

#### **Routine.py**
**Purpose:** Represents learned automation routines.
- `day`: Day of week (0=Monday, 6=Sunday)
- `seconds`: Time of day in seconds since midnight
- `trigger`: Triggering belief (e.g., USER_ENTERED)
- `do`: Action to perform (e.g., LIGHT_ON)
- `confidence`: Confidence level (default: 1.0)

#### **EntryTime.py** and **ExitTime.py**
**Purpose:** Store temporal patterns of user room entry/exit.
- `day`: Day of week
- `seconds`: Time in seconds since midnight
- `confidence`: Pattern confidence

### 9. **RoomDashboard.py** - Web Visualization
**Purpose:** Provides real-time web-based visualization using Mesa's visualization framework.

**Dashboard Components:**
- **Header:** Progress bar, simulation time, elapsed time
- **Room Card:** Room name and user presence indicator
- **Environment Card:** Temperature, brightness, motion, and current time
- **Devices Card:** Real-time device states and energy consumption
- **Statistics Card:** Database statistics (entries, exits, routines)
- **Agent Cards:** SubAgent and SuperAgent activity logs
- **Devices Log:** Device action history

**Key Methods:**
- `render()`: Generates HTML dashboard
- `_render_header()`: Progress and timing information
- `_render_environment_card()`: Sensor readings display
- `_render_devices_card()`: Device states with visual indicators
- `_render_agent_card()`: Agent activity logs
- `_format_logs()`: Formats log messages for display

## System Flow

### Example Execution Flow

**Scenario:** User enters bedroom at 7:00 AM on a Monday (temperature: 28°C, brightness: 0.5 lux)

#### Step 1: Sensor Data Update
```
SmartHomeEnvironment.step()
├── Reads next row from sensor dataset
├── Updates: temp=28°C, bright=0.5, pir=1, time=07:00:00
└── Logs sensor readings
```

#### Step 2: SubAgent Processing
```
SubAgent.step()
├── _update_presence()
│   ├── PIR=1 detected → user_present = True
│   ├── Creates Belief(USER_ENTERED, 07:00:00, 'bedroom')
│   └── Sends belief to SuperAgent inbox
│
├── _get_routines()
│   └── Queries database for Monday 07:00 routines
│       Returns: [LIGHT_ON, FAN_ON, AC_ON] (if previously learned)
│
├── _process_environment()
│   ├── Calls FuzzySystem.evaluate_all_devices(28°C, 7, 0.5, True)
│   └── Returns: {light: 80, fan: 80, ac: 100, heater: 0}
│
└── _execute_routines([LIGHT_ON, FAN_ON, AC_ON], {light:80, fan:80, ac:100})
    ├── Executes: light.execute(TURN_ON, 80)
    ├── Executes: fan.execute(TURN_ON, 80)
    └── Executes: ac.execute(TURN_ON, 100)
```

#### Step 3: SuperAgent Learning
```
SuperAgent.step()
├── Processes Belief(USER_ENTERED) from inbox
├── _handle_user_entry(day=0, seconds=25200)
│   ├── Stores in entry_patterns[0]: [25200]
│   ├── Database.insert_entry_time(0, 25200)
│   │   └── Checks for similar times (±5 min window)
│   │       If count reaches 4 → Returns (0, 25200)
│   │
│   └── If returned: _create_entry_routines(0, 25200)
│       ├── Creates: Routine(0, 25200, USER_ENTERED, LIGHT_ON)
│       ├── Creates: Routine(0, 25200, USER_ENTERED, FAN_ON)
│       ├── Creates: Routine(0, 25200, USER_ENTERED, AC_ON)
│       └── Creates: Routine(0, 25200, USER_ENTERED, HEATER_ON)
│
└── Next simulation cycles will execute these routines automatically!
```

#### Step 4: Device Actions
```
DeviceAgent(LIGHT).execute(TURN_ON, 80)
├── on = True
├── level = 80
├── Tracks energy: 10W * 0.80 = 8W consumption
└── Logs: "LIGHT in bedroom turned ON at level 80"

DeviceAgent(AC).execute(TURN_ON, 100)
├── on = True
├── level = 100
├── Tracks energy: 1000W * 1.00 = 1000W consumption
└── Logs: "AC in bedroom turned ON at level 100"
```

#### Step 5: Dashboard Update
```
RoomDashboard.render()
├── Gets current state from SmartHomeEnvironment
├── Displays sensor readings: 28°C, 0.5 lux, motion detected
├── Shows devices: Light 80%, AC 100%, Fan 80%, Heater Off
├── Shows SubAgent logs: "User entered room"
├── Shows SuperAgent logs: "Entry time recorded for day 0"
└── Updates progress bar and statistics
```

#### Step 6: Subsequent Behavior

**After 4+ occurrences of entering at ~7:00 AM on Mondays:**
```
Database contains routine: (Monday, 07:00, USER_ENTERED, LIGHT_ON)
Next Monday at 7:00 AM when user enters:
  - SubAgent queries routines → finds LIGHT_ON routine
  - Automatically turns on light without needing fuzzy logic
  - System has "learned" the user's preference!
```

**When user exits (PIR=0 for 5+ minutes):**
```
SubAgent._update_presence()
├── No motion for adaptive_timeout (5 minutes)
├── user_present = False
├── Creates Belief(USER_EXITED)
└── Sends to SuperAgent

SubAgent._execute_routines([LIGHT_OFF, FAN_OFF, AC_OFF])
├── All devices turned OFF
└── Energy saving mode activated
```

## Dataset Format

**File:** `smart_sensors_cleaned.csv`

**Columns:**
- `temp`: Temperature in Celsius (float)
- `bright`: Brightness in lux (float)
- `pir`: Motion sensor (0=no motion, 1=motion detected)
- `result_time`: Timestamp (datetime format)

**Example:**
```csv
temp,bright,pir,result_time
25.3,1.2,1,2024-01-15 07:00:00
25.1,1.5,1,2024-01-15 07:00:30
25.0,1.8,0,2024-01-15 07:01:00
```

## Key Features

### 1. **BDI Architecture**
- **Beliefs:** Environmental sensors, user presence, device states
- **Desires:** User comfort, energy efficiency, pattern learning
- **Intentions:** Device control actions, routine creation

### 2. **Multi-Agent Collaboration**
- **SuperAgent:** Global orchestrator with long-term memory
- **SubAgent:** Room-specific executor with real-time adaptation
- **DeviceAgents:** Individual device controllers with energy tracking

### 3. **Adaptive Learning**
- **Pattern Recognition:** Identifies recurring entry/exit times
- **Routine Automation:** Creates automation rules after 4 occurrences
- **Adaptive Timeouts:** Adjusts presence detection based on motion patterns
- **Time Clustering:** Groups similar times (±5 min) to identify consistent patterns

### 4. **Fuzzy Logic Control**
- **Multi-variable Inference:** Temperature, time, brightness, presence
- **Smooth Transitions:** Gradual device level adjustments
- **Context-Aware:** Different lighting levels for morning/evening/night

### 5. **Energy Monitoring**
- Tracks device operation time
- Calculates energy consumption by device type
- Displays total energy usage in dashboard

## Technical Stack

- **Framework:** Mesa (Agent-Based Modeling)
- **Language:** Python 
- **Database:** SQLite3
- **Visualization:** HTML/CSS (Mesa ModularServer)
- **Data Processing:** Pandas, NumPy
- **AI Techniques:** BDI Architecture, Fuzzy Logic, Pattern Learning

## Learning Mechanisms

### 1. **Temporal Pattern Learning**
- Uses day-of-week and time-of-day to identify routines
- Weighted averaging of similar times for pattern refinement
- Threshold-based routine creation (4 occurrences)

### 2. **Adaptive Presence Detection**
- Motion pattern analysis (mean + 2*std deviation)
- Time-of-day adjustments (longer timeout at night)
- Reduces false "user left" detections

### 3. **Fuzzy Inference**
- Membership functions for environmental variables
- Rule-based device control
- Defuzzification for crisp output values (0-100%)

## Project Structure Summary

```
Smart Home BDI System
│
├── Simulation Layer (Mesa Framework)
│   ├── SmartHomeEnvironment: Orchestrates agents and devices
│   └── RoomDashboard: Web visualization
│
├── Agent Layer (BDI Architecture)
│   ├── SuperAgent: Pattern learning and routine creation
│   ├── SubAgent: Real-time decision-making
│   └── DeviceAgents: Device control and energy tracking
│
├── Intelligence Layer
│   ├── FuzzySystem: Fuzzy logic inference
│   └── Database: Pattern storage and retrieval
│
└── Data Layer
    ├── Models: Belief, Routine, EntryTime, ExitTime
    ├── Enums: BeliefValue, DeviceType, DeviceAction
    └── Dataset: Time-series sensor data
```