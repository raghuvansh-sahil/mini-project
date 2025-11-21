from mesa.visualization.ModularVisualization import ModularServer
from RoomDashboard import RoomDashboard
from SmartHomeEnvironment import SmartHomeEnvironment

def launch_smart_home_simulator():
    room_dashboard = RoomDashboard()

    # Define simulation parameters
    model_params = {
        'dataset': 'smart_sensors_cleaned.csv',
        'room_name': 'bedroom'
    }

    # Create and configure the server
    server = ModularServer(
        SmartHomeEnvironment,
        [room_dashboard],
        'Smart Home Environment Simulator',
        model_params
    )

    server.port = 8521
    server.verbose = True  

    return server

if __name__ == '__main__':
    server = launch_smart_home_simulator()
    server.launch()