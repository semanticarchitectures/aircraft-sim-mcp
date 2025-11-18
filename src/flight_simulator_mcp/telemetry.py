"""
Telemetry data models for flight simulator.

Provides structured data classes for aircraft telemetry including position,
attitude, airspeed, engine parameters, fuel, and configuration.
"""

from dataclasses import dataclass, field
from typing import List, Optional
import math


@dataclass
class PositionData:
    """Aircraft position data."""
    latitude: float  # degrees
    longitude: float  # degrees
    altitude_msl: float  # feet above mean sea level
    altitude_agl: float  # feet above ground level


@dataclass
class AttitudeData:
    """Aircraft attitude data."""
    pitch: float  # degrees (nose up positive)
    roll: float  # degrees (right wing down positive)
    heading_true: float  # degrees (0-360, true north)
    heading_magnetic: float  # degrees (0-360, magnetic north)


@dataclass
class AirspeedData:
    """Aircraft airspeed data."""
    indicated: float  # knots (IAS)
    true: float  # knots (TAS)
    ground: float  # knots (ground speed)


@dataclass
class EngineData:
    """Single engine parameters."""
    engine_number: int
    throttle: float  # 0-1
    rpm: float  # revolutions per minute
    fuel_flow: float  # pounds per hour
    running: bool


@dataclass
class FuelData:
    """Fuel system data."""
    total_fuel: float  # pounds
    fuel_capacity: float  # pounds
    fuel_percentage: float  # 0-100


@dataclass
class ConfigurationData:
    """Aircraft configuration."""
    flaps_position: float  # degrees
    gear_position: str  # "up", "down", "in_transit"
    speedbrakes: float  # 0-1


@dataclass
class EnvironmentData:
    """Environmental conditions."""
    wind_north: float  # fps (feet per second)
    wind_east: float  # fps
    wind_down: float  # fps
    wind_speed: float  # knots
    wind_direction: float  # degrees (from)
    temperature: float  # Celsius
    pressure: float  # inHg


@dataclass
class AutopilotData:
    """Autopilot status."""
    engaged: bool
    mode: str  # "off", "heading", "altitude", "nav", "approach"
    target_heading: Optional[float] = None  # degrees
    target_altitude: Optional[float] = None  # feet
    target_airspeed: Optional[float] = None  # knots


@dataclass
class CompleteTelemetry:
    """Complete aircraft telemetry snapshot."""
    timestamp: float  # simulation time in seconds
    position: PositionData
    attitude: AttitudeData
    airspeed: AirspeedData
    engines: List[EngineData]
    fuel: FuelData
    configuration: ConfigurationData
    environment: EnvironmentData
    autopilot: AutopilotData


# Unit conversion utilities

def rad_to_deg(radians: float) -> float:
    """Convert radians to degrees."""
    return radians * 180.0 / math.pi


def deg_to_rad(degrees: float) -> float:
    """Convert degrees to radians."""
    return degrees * math.pi / 180.0


def fps_to_knots(fps: float) -> float:
    """Convert feet per second to knots."""
    return fps * 0.592484


def knots_to_fps(knots: float) -> float:
    """Convert knots to feet per second."""
    return knots / 0.592484


def mps_to_knots(mps: float) -> float:
    """Convert meters per second to knots."""
    return mps * 1.94384


def knots_to_mps(knots: float) -> float:
    """Convert knots to meters per second."""
    return knots / 1.94384


def calculate_wind_speed_direction(wind_north: float, wind_east: float) -> tuple[float, float]:
    """
    Calculate wind speed and direction from north/east components.
    
    Args:
        wind_north: Wind component from north (fps)
        wind_east: Wind component from east (fps)
    
    Returns:
        Tuple of (wind_speed_knots, wind_direction_degrees)
        Wind direction is "from" direction (meteorological convention)
    """
    # Calculate magnitude
    wind_speed_fps = math.sqrt(wind_north**2 + wind_east**2)
    wind_speed_knots = fps_to_knots(wind_speed_fps)
    
    # Calculate direction (atan2 gives direction TO, we want FROM)
    if wind_speed_fps < 0.1:  # Calm winds
        return 0.0, 0.0
    
    direction_to = math.atan2(wind_east, wind_north)
    direction_from = (direction_to + math.pi) % (2 * math.pi)
    wind_direction = rad_to_deg(direction_from)
    
    return wind_speed_knots, wind_direction

