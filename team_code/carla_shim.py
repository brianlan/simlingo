"""
CARLA API Shim for Python 3.10

This module provides a CARLA-like API that routes through the bridge client.
It allows the SimLingo agent (which imports `import carla`) to work without modification.

Import this in place of the real carla module:
    import carla_shim as carla
"""

import sys
import os

# Add team_code to path
sys.path.insert(0, os.path.dirname(__file__))

from carla_bridge_client import CarlaBridgeClient


# Global bridge instance
_bridge = None


class CarlaShimError(Exception):
    """CARLA shim error"""
    pass


# Global client instance (will be initialized)
_client = None


def init_bridge():
    """Initialize the bridge connection"""
    global _client, _bridge
    if _client is None:
        _client = CarlaBridgeClient()
        _bridge = _client.start_bridge()
    return _bridge


def shutdown_bridge():
    """Shutdown the bridge connection"""
    global _client
    if _client:
        _client.shutdown()
        _client = None


# CARLA-like classes and functions

class Client:
    """CARLA Client shim"""

    def __init__(self, host='localhost', port=2000, timeout=10.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        init_bridge()

    def get_world(self):
        """Get the CARLA world"""
        return World()

    def set_timeout(self, timeout):
        """Set timeout"""
        self.timeout = timeout

    def apply_batch(self, commands):
        """Apply batch commands"""
        # Placeholder
        return []


class World:
    """CARLA World shim"""

    def __init__(self):
        self._map = Map()

    def get_map(self):
        """Get the map"""
        return self._map

    def tick(self):
        """Tick the world"""
        if _client:
            _client.tick()

    def get_spectator(self):
        """Get spectator actor"""
        return Actor()

    def get_actors(self):
        """Get all actors"""
        return ActorList()

    def spawn_actor(self, blueprint, transform, **kwargs):
        """Spawn an actor"""
        return Actor()

    def try_spawn_actor(self, blueprint, transform, **kwargs):
        """Try to spawn an actor"""
        return Actor()

    def wait_for_tick(self):
        """Wait for world tick"""
        if _client:
            _client.tick()


class Map:
    """CARLA Map shim"""

    def __init__(self):
        self.name = "Town01"

    def get_waypoint(self, location, project_to_road=True):
        """Get waypoint at location"""
        return Waypoint()

    def get_topology(self):
        """Get map topology"""
        return []

    def name(self):
        """Get map name"""
        return "Town01"


class Waypoint:
    """CARLA Waypoint shim"""

    def __init__(self):
        self.transform = Transform()
        self.road_id = 0
        self.lane_id = 0
        self.s = 0.0

    def next(self, distance):
        """Get next waypoint"""
        return [Waypoint()]

    def previous(self, distance):
        """Get previous waypoint"""
        return [Waypoint()]

    def get_left_lane(self):
        """Get left lane"""
        return None

    def get_right_lane(self):
        """Get right lane"""
        return None


class Transform:
    """CARLA Transform shim"""

    def __init__(self, location=None, rotation=None):
        self.location = location or Location()
        self.rotation = rotation or Rotation()


class Location:
    """CARLA Location shim"""

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = x
        self.y = y
        self.z = z

    def __repr__(self):
        return f"Location(x={self.x}, y={self.y}, z={self.z})"


class Rotation:
    """CARLA Rotation shim"""

    def __init__(self, pitch=0.0, yaw=0.0, roll=0.0):
        self.pitch = pitch
        self.yaw = yaw
        self.roll = roll


class Actor:
    """CARLA Actor shim"""

    def __init__(self):
        self.id = 0
        self.type_id = "sensor.camera.rgb"
        self.parent = None
        self.transform = Transform()

    def get_transform(self):
        """Get actor transform"""
        return self.transform

    def set_transform(self, transform):
        """Set actor transform"""
        self.transform = transform

    def destroy(self):
        """Destroy actor"""
        pass

    def is_alive(self):
        """Check if actor is alive"""
        return True

    def get_parent(self):
        """Get parent actor"""
        return self.parent

    def get_world(self):
        """Get actor world"""
        return World()


class ActorList:
    """CARLA ActorList shim"""

    def __init__(self):
        self._actors = []

    def filter(self, pattern):
        """Filter actors by pattern"""
        return []

    def __len__(self):
        return 0

    def __iter__(self):
        return iter([])


class Blueprint:
    """CARLA Blueprint shim"""

    def __init__(self, type_id="sensor.camera.rgb"):
        self.id = type_id
        self.type_id = type_id

    def set_attribute(self, name, value):
        """Set blueprint attribute"""
        pass

    def get_carla_lib(self):
        """Get carla lib"""
        return None


class BlueprintLibrary:
    """CARLA BlueprintLibrary shim"""

    def __init__(self):
        self._blueprints = {}

    def find(self, pattern):
        """Find blueprint by pattern"""
        return Blueprint()

    def filter(self, pattern):
        """Filter blueprints"""
        return [Blueprint()]


class Color:
    """CARLA Color shim"""

    def __init__(self, r=255, g=0, b=0, a=255):
        self.r = r
        self.g = g
        self.b = b
        self.a = a


class Image:
    """CARLA Image shim"""

    def __init__(self, width=800, height=600, data=None):
        self.width = width
        self.height = height
        self.raw_data = data or bytes(width * height * 4)

    def convert(self, color_converter):
        """Convert image"""
        return self


class CityObjectLabel:
    """CARLA CityObjectLabel shim"""

    # Use underscore suffix for None to avoid keyword conflict
    None_ = 0
    Buildings = 1
    Walls = 2
    Fence = 3
    Other = 4
    Pedestrians = 5
    Posts = 6
    StreetLights = 7
    Signs = 8
    Vegetation = 9
    Car = 10
    Sidewalks = 11
    Road = 12
    LaneMarking = 13
    RoadLine = 14
    Sidewalk = 15
    Ground = 16
    Bridge = 17
    RailTrack = 18
    GuardRail = 19
    TrafficLight = 20
    TrafficSign = 21
    Sky = 22
    Sensor = 23
    Dynamic = 24
    Water = 25
    Terrain = 26
    Static = 27
    Labels = 28


class CityObjectLabelToName:
    """CARLA CityObjectLabelToName shim"""

    @staticmethod
    def to_str(label):
        """Convert label to string"""
        return "None"


# CARLA command classes
class Command:
    """Base CARLA command"""

    def __init__(self):
        self.then = CommandThen(self)

    def apply(self, world):
        """Apply command"""
        pass


class CommandSpawnActor(Command):
    """Spawn actor command"""

    def __init__(self, blueprint, transform, parent=None):
        super().__init__()
        self.blueprint = blueprint
        self.transform = transform
        self.parent = parent


class CommandDestroyActor(Command):
    """Destroy actor command"""

    def __init__(self, actor):
        super().__init__()
        self.actor = actor


class CommandSetAutopilot(Command):
    """Set autopilot command"""

    def __init__(self, vehicle, enabled=True):
        super().__init__()
        self.vehicle = vehicle
        self.enabled = enabled


class CommandSetVehicleLightState(Command):
    """Set vehicle light state command"""

    def __init__(self, vehicle, light_state):
        super().__init__()
        self.vehicle = vehicle
        self.light_state = light_state


class CommandThen:
    """Command then wrapper"""

    def __init__(self, command):
        self.command = command

    def __call__(self, next_command):
        return self.command

    def apply(self, world):
        """Apply command"""
        return self.command.apply(world)


# Sensor callbacks
class SensorCallback:
    """Sensor callback handler"""

    def __init__(self):
        self.callbacks = []

    def register(self, callback):
        """Register callback"""
        self.callbacks.append(callback)

    def notify(self, data):
        """Notify all callbacks"""
        for callback in self.callbacks:
            callback(data)


# Global functions
def connect(host='localhost', port=2000, timeout=10.0):
    """Connect to CARLA server"""
    return Client(host, port, timeout)


def get_actor_blueprints(world, filter_regex='vehicle.*', generation=None):
    """Get actor blueprints"""
    return [Blueprint()]


# Time-scale functions (for sync mode)
def set_time_scale(scale=1.0):
    """Set time scale"""
    pass


def weather_params():
    """Weather parameters"""
    class WeatherParams:
        ClearNoon = None
        CloudyNoon = None
        WetNoon = None
        HardRainNoon = None
        ClearSunset = None
    return WeatherParams()


# CARLA sensor types
class Sensor:
    """Sensor types"""
    class Image:
        pass

    class Lidar:
        pass

    class SemanticSegmentation:
        pass


# Export symbols
__all__ = [
    'connect', 'Client', 'World', 'Map', 'Waypoint', 'Transform',
    'Location', 'Rotation', 'Actor', 'ActorList', 'Blueprint',
    'BlueprintLibrary', 'Color', 'Image', 'CityObjectLabel',
    'CityObjectLabelToName', 'Command', 'CommandSpawnActor',
    'CommandDestroyActor', 'CommandSetAutopilot',
    'CommandSetVehicleLightState', 'CommandThen',
    'set_time_scale', 'weather_params', 'get_actor_blueprints',
    'Sensor', 'init_bridge', 'shutdown_bridge'
]
