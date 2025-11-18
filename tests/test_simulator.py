"""
Tests for FlightSimulator class.
"""

import pytest
from flight_simulator_mcp.simulator import FlightSimulator
from flight_simulator_mcp.telemetry import PositionData, AttitudeData, AirspeedData


def test_simulator_initialization():
    """Test that simulator can be initialized."""
    sim = FlightSimulator(aircraft_model="c172p")
    assert sim is not None
    assert not sim.initialized
    
    # Initialize at default position
    sim.initialize()
    assert sim.initialized
    assert sim.fdm is not None


def test_simulator_custom_initialization():
    """Test simulator initialization with custom parameters."""
    sim = FlightSimulator(aircraft_model="c172p")
    
    # Initialize at specific position
    lat, lon, alt, hdg, spd = 40.0, -75.0, 3000.0, 180.0, 120.0
    sim.initialize(
        latitude=lat,
        longitude=lon,
        altitude_msl=alt,
        heading=hdg,
        airspeed=spd
    )
    
    assert sim.initialized
    
    # Verify position
    pos = sim.get_position()
    assert abs(pos.latitude - lat) < 0.01
    assert abs(pos.longitude - lon) < 0.01
    assert abs(pos.altitude_msl - alt) < 10.0  # Within 10 feet


def test_simulator_advance():
    """Test that simulation can advance."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()
    
    initial_time = sim.get_simulation_time()
    
    # Advance simulation
    for _ in range(10):
        result = sim.advance()
        assert result is True
    
    final_time = sim.get_simulation_time()
    
    # Time should have advanced
    assert final_time > initial_time
    assert abs(final_time - initial_time - 10 * sim.dt) < 0.001


def test_get_position():
    """Test getting aircraft position."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize(latitude=42.0, longitude=-71.0, altitude_msl=5000.0)
    
    pos = sim.get_position()
    
    assert isinstance(pos, PositionData)
    assert abs(pos.latitude - 42.0) < 0.01
    assert abs(pos.longitude + 71.0) < 0.01
    assert abs(pos.altitude_msl - 5000.0) < 10.0
    assert pos.altitude_agl >= 0


def test_get_attitude():
    """Test getting aircraft attitude."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize(heading=90.0)
    
    att = sim.get_attitude()
    
    assert isinstance(att, AttitudeData)
    assert abs(att.heading_true - 90.0) < 5.0  # Within 5 degrees
    assert -90 <= att.pitch <= 90
    assert -180 <= att.roll <= 180


def test_get_airspeed():
    """Test getting aircraft airspeed."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize(airspeed=120.0)
    
    spd = sim.get_airspeed()
    
    assert isinstance(spd, AirspeedData)
    assert spd.indicated > 0
    assert spd.true > 0
    assert spd.ground >= 0


def test_get_environment():
    """Test getting environmental data."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()
    
    env = sim.get_environment()
    
    assert env is not None
    assert env.wind_speed >= 0
    assert 0 <= env.wind_direction <= 360 or env.wind_speed == 0
    assert env.temperature is not None
    assert env.pressure > 0


def test_set_wind():
    """Test setting wind conditions."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()
    
    # Set wind from north at 20 fps
    sim.set_wind(wind_north_fps=20.0, wind_east_fps=0.0)
    
    env = sim.get_environment()
    
    # Wind should be from north (0 degrees or 360 degrees)
    assert env.wind_speed > 0
    assert abs(env.wind_north - 20.0) < 0.1


def test_set_throttle():
    """Test setting throttle."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()
    
    # Set throttle to 75%
    sim.set_throttle(0.75, engine=0)
    
    # Verify it was set (read back the property)
    throttle = sim.get_property('fcs/throttle-cmd-norm[0]')
    assert abs(throttle - 0.75) < 0.01


def test_property_access():
    """Test direct property get/set."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()
    
    # Get a property
    lat = sim.get_property('position/lat-geod-deg')
    assert lat is not None
    
    # Set a property
    sim.set_property('fcs/throttle-cmd-norm[0]', 0.5)
    throttle = sim.get_property('fcs/throttle-cmd-norm[0]')
    assert abs(throttle - 0.5) < 0.01


def test_simulator_not_initialized_error():
    """Test that operations fail if simulator not initialized."""
    sim = FlightSimulator(aircraft_model="c172p")

    with pytest.raises(RuntimeError):
        sim.advance()

    with pytest.raises(RuntimeError):
        sim.get_position()


def test_get_engines():
    """Test getting engine data."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()

    engines = sim.get_engines()

    assert len(engines) >= 1
    assert engines[0].engine_number == 0
    assert 0 <= engines[0].throttle <= 1
    assert engines[0].rpm >= 0


def test_get_fuel():
    """Test getting fuel data."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()

    fuel = sim.get_fuel()

    assert fuel.total_fuel >= 0
    assert fuel.fuel_capacity >= 0
    assert 0 <= fuel.fuel_percentage <= 100


def test_get_configuration():
    """Test getting aircraft configuration."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()

    config = sim.get_configuration()

    assert config.flaps_position >= 0
    assert config.gear_position in ["up", "down", "in_transit"]


def test_get_complete_telemetry():
    """Test getting complete telemetry."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()

    telemetry = sim.get_complete_telemetry()

    assert telemetry is not None
    assert telemetry.timestamp >= 0
    assert telemetry.position is not None
    assert telemetry.attitude is not None
    assert telemetry.airspeed is not None
    assert len(telemetry.engines) >= 1
    assert telemetry.fuel is not None
    assert telemetry.configuration is not None
    assert telemetry.environment is not None
    assert telemetry.autopilot is not None


def test_flight_controls():
    """Test setting flight controls."""
    sim = FlightSimulator(aircraft_model="c172p")
    sim.initialize()

    # Set controls
    sim.set_elevator(0.5)
    sim.set_aileron(-0.3)
    sim.set_rudder(0.2)
    sim.set_flaps(10.0)

    # Verify they were set
    elevator = sim.get_property('fcs/elevator-cmd-norm')
    aileron = sim.get_property('fcs/aileron-cmd-norm')
    rudder = sim.get_property('fcs/rudder-cmd-norm')

    assert abs(elevator - 0.5) < 0.01
    assert abs(aileron + 0.3) < 0.01
    assert abs(rudder - 0.2) < 0.01


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

