from mesa.visualization.modules import TextElement
from SmartHomeEnvironment import SmartHomeEnvironment
from typing import List

class RoomDashboard(TextElement):
    def __init__(self):
        super().__init__()
        
    def render(self, model: SmartHomeEnvironment) -> str:
        if model.time is None:
            return self._render_loading_screen()
        
        # Get current state and progress information
        current_state = model.get_current_state()
        progress_info = model.get_simulation_progress()
        db_stats = model.database.get_statistics()
        
        # Generate HTML components
        header = self._render_header(model, progress_info)
        room_card = self._render_room_card(model, current_state)
        environment_card = self._render_environment_card(model, current_state)
        devices_card = self._render_devices_card(model, current_state)
        subagent_card = self._render_agent_card(model, 'sub_agent', '🤖 SubAgent', '#3498db')
        superagent_card = self._render_agent_card(model, 'super_agent', '🧠 SuperAgent', '#9b59b6')
        devices_log_card = self._render_devices_log_card(model)
        statistics_card = self._render_statistics_card(db_stats, progress_info)
        
        # Combine all components
        html = f'''
        <div style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 20px; background: #f8f9fa; min-height: 100vh;">
            {header}
            
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-top: 20px;">
                {room_card}
                {environment_card}
                {devices_card}
                {statistics_card}
            </div>
            
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; margin-top: 20px;">
                {subagent_card}
                {superagent_card}
            </div>
            
            <div style="margin-top: 20px;">
                {devices_log_card}
            </div>
        </div>
        '''
        
        return html

    def _render_loading_screen(self) -> str:
        return '''
        <div style="display: flex; justify-content: center; align-items: center; height: 100vh; background: #f8f9fa;">
            <div style="text-align: center; padding: 40px; background: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <div style="font-size: 48px; margin-bottom: 20px;">🏠</div>
                <h2 style="color: #2c3e50; margin-bottom: 10px;">Smart Home Simulator</h2>
                <p style="color: #7f8c8d;">Initializing simulation environment...</p>
                <div style="margin-top: 20px; padding: 10px; background: #ecf0f1; border-radius: 5px; font-family: monospace;">
                    Loading sensor data and AI agents
                </div>
            </div>
        </div>
        '''

    def _render_header(self, model: SmartHomeEnvironment, progress_info: dict) -> str:
        progress_width = progress_info['progress_percent']
        elapsed_time = str(progress_info['elapsed_time']).split('.')[0]  # Remove microseconds
        
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
            <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 15px;">
                <div>
                    <h1 style="margin: 0; color: #2c3e50; font-size: 24px;">🏠 Smart Home Environment</h1>
                    <p style="margin: 5px 0 0 0; color: #7f8c8d; font-size: 14px;">
                        Room: {model.room_name.title()} | Simulation Time: {model.time.strftime('%Y-%m-%d %H:%M:%S') if model.time else 'N/A'}
                    </p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 12px; color: #7f8c8d;">Simulation Progress</div>
                    <div style="font-weight: bold; color: #2c3e50;">
                        {progress_info['current_step']} / {progress_info['total_steps']} steps
                    </div>
                </div>
            </div>
            
            <div style="background: #ecf0f1; height: 8px; border-radius: 4px; overflow: hidden;">
                <div style="background: #3498db; height: 100%; width: {progress_width}%; 
                         transition: width 0.3s ease; border-radius: 4px;"></div>
            </div>
            <div style="display: flex; justify-content: space-between; margin-top: 5px; font-size: 12px; color: #7f8c8d;">
                <span>{progress_info['progress_percent']:.1f}% Complete</span>
                <span>Elapsed: {elapsed_time}</span>
            </div>
        </div>
        '''

    def _render_room_card(self, model: SmartHomeEnvironment, state: dict) -> str:
        user_present = state['user_present']
        status_color = "#2ecc71" if user_present else "#e74c3c"
        status_text = "👤 User Present" if user_present else "🚶 User Absent"
        status_bg = "rgba(46, 204, 113, 0.1)" if user_present else "rgba(231, 76, 60, 0.1)"
        
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-top: 4px solid {status_color};">
            <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 16px; display: flex; align-items: center;">
                <span style="margin-right: 8px;">📍</span> Room Status
            </h3>
            
            <div style="background: {status_bg}; padding: 15px; border-radius: 8px; text-align: center; margin-bottom: 15px;">
                <div style="font-size: 32px; margin-bottom: 5px;">{'👤' if user_present else '🚶'}</div>
                <div style="font-weight: bold; color: {status_color}; font-size: 14px;">{status_text}</div>
            </div>
            
            <div style="font-size: 12px; color: #7f8c8d;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <span>Room:</span>
                    <span style="font-weight: bold; color: #2c3e50;">{model.room_name.title()}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 5px;">
                    <span>Last Motion:</span>
                    <span style="font-weight: bold; color: #2c3e50;">
                        {model.sub_agent.last_motion_time.strftime('%H:%M:%S') if model.sub_agent.last_motion_time else 'Never'}
                    </span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span>Adaptive Timeout:</span>
                    <span style="font-weight: bold; color: #2c3e50;">
                        {model.sub_agent.adaptive_timeout.total_seconds() // 60} min
                    </span>
                </div>
            </div>
        </div>
        '''

    def _render_environment_card(self, model: SmartHomeEnvironment, state: dict) -> str:
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-top: 4px solid #f39c12;">
            <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 16px; display: flex; align-items: center;">
                <span style="margin-right: 8px;">🌡️</span> Environment
            </h3>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                <div style="text-align: center; padding: 15px; background: #fff8e1; border-radius: 8px;">
                    <div style="font-size: 24px; color: #e67e22;">🌡️</div>
                    <div style="font-size: 18px; font-weight: bold; color: #2c3e50;">{state['temperature']:.1f}°C</div>
                    <div style="font-size: 11px; color: #7f8c8d;">Temperature</div>
                </div>
                
                <div style="text-align: center; padding: 15px; background: #e3f2fd; border-radius: 8px;">
                    <div style="font-size: 24px; color: #3498db;">💡</div>
                    <div style="font-size: 18px; font-weight: bold; color: #2c3e50;">{state['brightness']:.0f}</div>
                    <div style="font-size: 11px; color: #7f8c8d;">Brightness (lux)</div>
                </div>
                
                <div style="text-align: center; padding: 15px; background: #e8f5e8; border-radius: 8px;">
                    <div style="font-size: 24px; color: #27ae60;">📡</div>
                    <div style="font-size: 18px; font-weight: bold; color: #2c3e50;">
                        {'1' if state['motion'] else '0'}
                    </div>
                    <div style="font-size: 11px; color: #7f8c8d;">Motion Sensor</div>
                </div>
                
                <div style="text-align: center; padding: 15px; background: #fce4ec; border-radius: 8px;">
                    <div style="font-size: 24px; color: #e91e63;">🕒</div>
                    <div style="font-size: 14px; font-weight: bold; color: #2c3e50; line-height: 1.2;">
                        {model.time.strftime('%H:%M') if model.time else 'N/A'}
                    </div>
                    <div style="font-size: 11px; color: #7f8c8d;">Current Time</div>
                </div>
            </div>
        </div>
        '''

    def _render_devices_card(self, model: SmartHomeEnvironment, state: dict) -> str:
        devices = state['devices']
        
        def device_status(device_data, device_name, emoji, color):
            if not device_data['on']:
                return f'''
                <div style="display: flex; justify-content: between; align-items: center; padding: 10px; background: #f8f9fa; border-radius: 6px;">
                    <div style="display: flex; align-items: center;">
                        <span style="font-size: 20px; margin-right: 10px;">{emoji}</span>
                        <span style="font-weight: 500; color: #2c3e50;">{device_name}</span>
                    </div>
                    <span style="color: #95a5a6; font-size: 12px;">⚪ Off</span>
                </div>
                '''
            else:
                return f'''
                <div style="display: flex; justify-content: between; align-items: center; padding: 10px; background: {color}10; border-radius: 6px; border-left: 3px solid {color};">
                    <div style="display: flex; align-items: center;">
                        <span style="font-size: 20px; margin-right: 10px;">{emoji}</span>
                        <span style="font-weight: 500; color: #2c3e50;">{device_name}</span>
                    </div>
                    <span style="color: {color}; font-weight: bold; font-size: 12px;">
                        🟢 On ({device_data['level']}%)
                    </span>
                </div>
                '''
        
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-top: 4px solid #2ecc71;">
            <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 16px; display: flex; align-items: center;">
                <span style="margin-right: 8px;">⚡</span> Devices
            </h3>
            
            <div style="display: flex; flex-direction: column; gap: 8px;">
                {device_status(devices['light'], 'Light', '💡', '#f1c40f')}
                {device_status(devices['fan'], 'Fan', '🌬️', '#3498db')}
                {device_status(devices['ac'], 'AC', '❄️', '#1abc9c')}
                {device_status(devices['heater'], 'Heater', '🔥', '#e74c3c')}
            </div>
            
            <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid #ecf0f1;">
                <div style="font-size: 11px; color: #7f8c8d; text-align: center;">
                    Total Energy: {sum(device.get_energy_report()['total_energy_wh'] for device in [model.light, model.fan, model.ac, model.heater]):.1f} Wh
                </div>
            </div>
        </div>
        '''

    def _render_agent_card(self, model: SmartHomeEnvironment, agent_name: str, title: str, color: str) -> str:
        agent = getattr(model, agent_name, None)
        logs = getattr(agent, 'logs', []) if agent else []
        
        formatted_logs = self._format_logs(logs)
        
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-top: 4px solid {color};">
            <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 16px; display: flex; align-items: center;">
                <span style="margin-right: 8px;">{title.split()[0]}</span> {title}
            </h3>
            
            <div style="height: 300px; overflow-y: auto; background: #f8f9fa; border-radius: 6px; padding: 15px; font-family: 'Consolas', 'Monaco', monospace; font-size: 12px; line-height: 1.4;">
                {formatted_logs}
            </div>
            
            <div style="margin-top: 10px; font-size: 11px; color: #7f8c8d; text-align: right;">
                {len(logs)} log entries
            </div>
        </div>
        '''

    def _render_devices_log_card(self, model: SmartHomeEnvironment) -> str:
        device_logs = self._get_device_logs(model)
        formatted_logs = self._format_logs(device_logs)
        
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-top: 4px solid #e67e22;">
            <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 16px; display: flex; align-items: center;">
                <span style="margin-right: 8px;">📋</span> Device Action Logs
            </h3>
            
            <div style="height: 200px; overflow-y: auto; background: #f8f9fa; border-radius: 6px; padding: 15px; font-family: 'Consolas', 'Monaco', monospace; font-size: 12px; line-height: 1.4;">
                {formatted_logs}
            </div>
        </div>
        '''

    def _render_statistics_card(self, db_stats: dict, progress_info: dict) -> str:
        return f'''
        <div style="background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-top: 4px solid #9b59b6;">
            <h3 style="margin: 0 0 15px 0; color: #2c3e50; font-size: 16px; display: flex; align-items: center;">
                <span style="margin-right: 8px;">📊</span> Statistics & Learning
            </h3>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px;">
                <div style="text-align: center; padding: 10px; background: #f0f8ff; border-radius: 6px;">
                    <div style="font-size: 18px; font-weight: bold; color: #3498db;">{db_stats['total_entries']}</div>
                    <div style="font-size: 10px; color: #7f8c8d;">Entry Events</div>
                </div>
                
                <div style="text-align: center; padding: 10px; background: #f0f8ff; border-radius: 6px;">
                    <div style="font-size: 18px; font-weight: bold; color: #3498db;">{db_stats['total_exits']}</div>
                    <div style="font-size: 10px; color: #7f8c8d;">Exit Events</div>
                </div>
                
                <div style="text-align: center; padding: 10px; background: #f0f8ff; border-radius: 6px;">
                    <div style="font-size: 18px; font-weight: bold; color: #9b59b6;">{db_stats['total_routines']}</div>
                    <div style="font-size: 10px; color: #7f8c8d;">Learned Routines</div>
                </div>
                
                <div style="text-align: center; padding: 10px; background: #f0f8ff; border-radius: 6px;">
                    <div style="font-size: 18px; font-weight: bold; color: #2ecc71;">{progress_info['progress_percent']:.1f}%</div>
                    <div style="font-size: 10px; color: #7f8c8d;">Simulation</div>
                </div>
            </div>
            
            <div style="margin-top: 15px; padding: 10px; background: #f8f9fa; border-radius: 6px;">
                <div style="font-size: 11px; color: #7f8c8d;">
                    <div style="display: flex; justify-content: between; margin-bottom: 3px;">
                        <span>Pattern Learning:</span>
                        <span style="color: #27ae60; font-weight: bold;">Active</span>
                    </div>
                    <div style="display: flex; justify-content: between;">
                        <span>Adaptive Timeout:</span>
                        <span style="color: #27ae60; font-weight: bold;">Enabled</span>
                    </div>
                </div>
            </div>
        </div>
        '''

    def _get_device_logs(self, model: SmartHomeEnvironment) -> List[str]:
        device_logs = []
        devices = [model.light, model.fan, model.ac, model.heater]
        
        for device in devices:
            if hasattr(device, 'logs') and device.logs:
                # Add device-specific prefix to logs
                for log in device.logs:
                    if not any(prefix in log for prefix in ['💡', '🌬️', '❄️', '🔥']):
                        prefix = {
                            'light': '💡',
                            'fan': '🌬️', 
                            'ac': '❄️',
                            'heater': '🔥'
                        }.get(device.device_type.name.lower(), '⚡')
                        device_logs.append(f"{prefix} {log}")
                    else:
                        device_logs.append(log)
        
        return device_logs

    def _format_logs(self, logs: List[str]) -> str:
        if not logs:
            return '<div style="color: #bdc3c7; font-style: italic; text-align: center; padding: 20px;">No activity to display</div>'
        
        # Show latest logs first and limit to 50 entries
        recent_logs = list(reversed(logs))[:50]
        formatted = []
        
        for log in recent_logs:
            # Add color coding based on log content
            if any(keyword in log.lower() for keyword in ['error', 'failed', 'exception']):
                color = '#e74c3c'
            elif any(keyword in log.lower() for keyword in ['warning', 'caution']):
                color = '#f39c12'
            elif any(keyword in log.lower() for keyword in ['success', 'completed', 'turned on']):
                color = '#27ae60'
            elif any(keyword in log.lower() for keyword in ['learned', 'routine', 'pattern']):
                color = '#9b59b6'
            else:
                color = '#2c3e50'
                
            formatted.append(f'<div style="color: {color}; margin-bottom: 2px;">{log}</div>')
        
        return ''.join(formatted)