"""
JSBSim Flight Simulator Wrapper

Provides a clean Python interface to the JSBSim flight dynamics engine.
"""

import jsbsim
import math
from typing import Optional, Dict, Any
from .telemetry import (
    CompleteTelemetry,
    PositionData,
    AttitudeData,
    AirspeedData,
    EngineData,
    FuelData,
    ConfigurationData,
    EnvironmentData,
    AutopilotData,
    rad_to_deg,
    deg_to_rad,
    fps_to_knots,
    calculate_wind_speed_direction,
)


# JSBSim property mappings
PROPERTY_MAP = {
    # Position
    'latitude': 'position/lat-geod-deg',
    'longitude': 'position/long-gc-deg',
    'altitude_msl': 'position/h-sl-ft',
    'altitude_agl': 'position/h-agl-ft',
    
    # Attitude
    'pitch_rad': 'attitude/pitch-rad',
    'roll_rad': 'attitude/roll-rad',
    'heading_deg': 'attitude/psi-deg',
    
    # Velocities
    'airspeed_indicated': 'velocities/vc-kts',
    'airspeed_true': 'velocities/vtrue-kts',
    'groundspeed': 'velocities/vg-kts',
    
    # Environment
    'wind_north': 'atmosphere/wind-north-fps',
    'wind_east': 'atmosphere/wind-east-fps',
    'wind_down': 'atmosphere/wind-down-fps',
    'temperature': 'atmosphere/T-R',  # Rankine
    'pressure': 'atmosphere/P-psf',  # psf
    
    # Controls
    'throttle': 'fcs/throttle-cmd-norm',
    'elevator': 'fcs/elevator-cmd-norm',
    'aileron': 'fcs/aileron-cmd-norm',
    'rudder': 'fcs/rudder-cmd-norm',
    'flaps': 'fcs/flap-pos-deg',
    'gear': 'gear/gear-cmd-norm',
    
    # Simulation
    'sim_time': 'simulation/sim-time-sec',
}


class FlightSimulator:
    """
    Wrapper around JSBSim flight dynamics model.
    
    Provides high-level interface for aircraft initialization, control,
    and telemetry access.
    """
    
    def __init__(self, aircraft_model: str = "C130", dt: float = 0.01):
        """
        Initialize flight simulator.
        
        Args:
            aircraft_model: Name of aircraft model to load (e.g., "C130", "c172p")
            dt: Simulation time step in seconds (default 0.01 = 100Hz)
        """
        self.aircraft_model = aircraft_model
        self.dt = dt
        self.fdm: Optional[jsbsim.FGFDMExec] = None
        self.initialized = False
        self._telemetry_cache: Optional[CompleteTelemetry] = None
        self._cache_time: float = -1.0
        
    def initialize(self, 
                   latitude: float = 42.3601,
                   longitude: float = -71.0589,
                   altitude_msl: float = 5000.0,
                   heading: float = 90.0,
                   airspeed: float = 150.0) -> None:
        """
        Initialize the flight simulator with aircraft at specified position.
        
        Args:
            latitude: Initial latitude in degrees
            longitude: Initial longitude in degrees
            altitude_msl: Initial altitude in feet MSL
            heading: Initial heading in degrees (0-360, true north)
            airspeed: Initial airspeed in knots
        """
        # Create FDM object
        self.fdm = jsbsim.FGFDMExec(None)
        
        # Set time step
        self.fdm.set_dt(self.dt)
        
        # Load aircraft model
        if not self.fdm.load_model(self.aircraft_model):
            raise RuntimeError(f"Failed to load aircraft model: {self.aircraft_model}")
        
        # Set initial conditions
        self.fdm.set_property_value('ic/lat-geod-deg', latitude)
        self.fdm.set_property_value('ic/long-gc-deg', longitude)
        self.fdm.set_property_value('ic/h-sl-ft', altitude_msl)
        self.fdm.set_property_value('ic/psi-true-deg', heading)
        self.fdm.set_property_value('ic/vc-kts', airspeed)
        
        # Run initial conditions
        self.fdm.run_ic()
        
        self.initialized = True
        
    def advance(self, dt: Optional[float] = None) -> bool:
        """
        Advance simulation by specified time step.

        Args:
            dt: Time step in seconds (uses default if None)

        Returns:
            True if simulation step successful
        """
        if not self.initialized or self.fdm is None:
            raise RuntimeError("Simulator not initialized")

        if dt is not None:
            # Temporarily change dt
            old_dt = self.fdm.get_dt()
            self.fdm.set_dt(dt)
            result = self.fdm.run()
            self.fdm.set_dt(old_dt)
            return result
        else:
            return self.fdm.run()

    def get_property(self, property_path: str) -> float:
        """
        Get value of JSBSim property.

        Args:
            property_path: JSBSim property path (e.g., 'position/lat-geod-deg')

        Returns:
            Property value
        """
        if not self.initialized or self.fdm is None:
            raise RuntimeError("Simulator not initialized")

        return self.fdm.get_property_value(property_path)

    def set_property(self, property_path: str, value: float) -> None:
        """
        Set value of JSBSim property.

        Args:
            property_path: JSBSim property path
            value: Value to set
        """
        if not self.initialized or self.fdm is None:
            raise RuntimeError("Simulator not initialized")

        self.fdm.set_property_value(property_path, value)

    def get_simulation_time(self) -> float:
        """Get current simulation time in seconds."""
        return self.get_property(PROPERTY_MAP['sim_time'])

    def get_position(self) -> PositionData:
        """Get current aircraft position."""
        return PositionData(
            latitude=self.get_property(PROPERTY_MAP['latitude']),
            longitude=self.get_property(PROPERTY_MAP['longitude']),
            altitude_msl=self.get_property(PROPERTY_MAP['altitude_msl']),
            altitude_agl=self.get_property(PROPERTY_MAP['altitude_agl']),
        )

    def get_attitude(self) -> AttitudeData:
        """Get current aircraft attitude."""
        pitch_rad = self.get_property(PROPERTY_MAP['pitch_rad'])
        roll_rad = self.get_property(PROPERTY_MAP['roll_rad'])
        heading_true = self.get_property(PROPERTY_MAP['heading_deg'])

        # For now, assume no magnetic variation (will add later)
        heading_magnetic = heading_true

        return AttitudeData(
            pitch=rad_to_deg(pitch_rad),
            roll=rad_to_deg(roll_rad),
            heading_true=heading_true,
            heading_magnetic=heading_magnetic,
        )

    def get_airspeed(self) -> AirspeedData:
        """Get current aircraft airspeed."""
        return AirspeedData(
            indicated=self.get_property(PROPERTY_MAP['airspeed_indicated']),
            true=self.get_property(PROPERTY_MAP['airspeed_true']),
            ground=self.get_property(PROPERTY_MAP['groundspeed']),
        )

    def get_environment(self) -> EnvironmentData:
        """Get current environmental conditions."""
        wind_north = self.get_property(PROPERTY_MAP['wind_north'])
        wind_east = self.get_property(PROPERTY_MAP['wind_east'])
        wind_down = self.get_property(PROPERTY_MAP['wind_down'])

        wind_speed, wind_direction = calculate_wind_speed_direction(wind_north, wind_east)

        # Convert temperature from Rankine to Celsius
        temp_rankine = self.get_property(PROPERTY_MAP['temperature'])
        temp_celsius = (temp_rankine - 491.67) * 5.0 / 9.0

        # Convert pressure from psf to inHg
        pressure_psf = self.get_property(PROPERTY_MAP['pressure'])
        pressure_inhg = pressure_psf * 0.014139

        return EnvironmentData(
            wind_north=wind_north,
            wind_east=wind_east,
            wind_down=wind_down,
            wind_speed=wind_speed,
            wind_direction=wind_direction,
            temperature=temp_celsius,
            pressure=pressure_inhg,
        )

    def set_throttle(self, value: float, engine: int = 0) -> None:
        """
        Set throttle position.

        Args:
            value: Throttle position (0-1)
            engine: Engine number (0-indexed)
        """
        value = max(0.0, min(1.0, value))  # Clamp to 0-1
        self.set_property(f'fcs/throttle-cmd-norm[{engine}]', value)

    def set_wind(self, wind_north_fps: float, wind_east_fps: float, wind_down_fps: float = 0.0) -> None:
        """
        Set wind conditions.

        Args:
            wind_north_fps: Wind from north in feet per second
            wind_east_fps: Wind from east in feet per second
            wind_down_fps: Wind from above in feet per second (usually 0)
        """
        self.set_property(PROPERTY_MAP['wind_north'], wind_north_fps)
        self.set_property(PROPERTY_MAP['wind_east'], wind_east_fps)
        self.set_property(PROPERTY_MAP['wind_down'], wind_down_fps)

    def set_elevator(self, value: float) -> None:
        """
        Set elevator position.

        Args:
            value: Elevator position (-1 to 1, negative = nose down)
        """
        value = max(-1.0, min(1.0, value))
        self.set_property(PROPERTY_MAP['elevator'], value)

    def set_aileron(self, value: float) -> None:
        """
        Set aileron position.

        Args:
            value: Aileron position (-1 to 1, positive = right roll)
        """
        value = max(-1.0, min(1.0, value))
        self.set_property(PROPERTY_MAP['aileron'], value)

    def set_rudder(self, value: float) -> None:
        """
        Set rudder position.

        Args:
            value: Rudder position (-1 to 1, positive = nose right)
        """
        value = max(-1.0, min(1.0, value))
        self.set_property(PROPERTY_MAP['rudder'], value)

    def set_flaps(self, degrees: float) -> None:
        """
        Set flaps position.

        Args:
            degrees: Flaps position in degrees (aircraft-specific range)
        """
        self.set_property(PROPERTY_MAP['flaps'], degrees)

    def get_engines(self) -> list[EngineData]:
        """
        Get engine data for all engines.

        Returns:
            List of EngineData for each engine
        """
        engines = []

        # Try to detect number of engines (C-130 has 4, c172p has 1)
        num_engines = 1
        if self.aircraft_model.upper() == "C130":
            num_engines = 4

        for i in range(num_engines):
            try:
                throttle = self.get_property(f'fcs/throttle-cmd-norm[{i}]')
                rpm = self.get_property(f'propulsion/engine[{i}]/engine-rpm')
                fuel_flow = self.get_property(f'propulsion/engine[{i}]/fuel-flow-rate-pps') * 3600  # pps to pph
                running = rpm > 100  # Simple check

                engines.append(EngineData(
                    engine_number=i,
                    throttle=throttle,
                    rpm=rpm,
                    fuel_flow=fuel_flow,
                    running=running
                ))
            except:
                # Engine doesn't exist
                break

        return engines

    def get_fuel(self) -> FuelData:
        """Get fuel system data."""
        # Simplified version - just get total fuel
        # Capacity calculation can be added later when we know the aircraft better
        total_fuel = 0.0
        try:
            total_fuel = self.get_property('propulsion/total-fuel-lbs')
        except:
            pass

        # Use a reasonable default capacity estimate
        # For c172p: ~50 gallons = ~300 lbs
        # For C-130: ~9,000 gallons = ~54,000 lbs
        if self.aircraft_model.upper() == "C130":
            capacity = 54000.0
        else:
            capacity = 300.0

        percentage = (total_fuel / capacity * 100.0) if capacity > 0 else 0.0

        return FuelData(
            total_fuel=total_fuel,
            fuel_capacity=capacity,
            fuel_percentage=percentage
        )

    def get_configuration(self) -> ConfigurationData:
        """Get aircraft configuration."""
        flaps = self.get_property(PROPERTY_MAP['flaps'])
        gear_cmd = self.get_property(PROPERTY_MAP['gear'])

        # Determine gear position
        if gear_cmd > 0.9:
            gear_position = "down"
        elif gear_cmd < 0.1:
            gear_position = "up"
        else:
            gear_position = "in_transit"

        return ConfigurationData(
            flaps_position=flaps,
            gear_position=gear_position,
            speedbrakes=0.0  # Not implemented yet
        )

    def get_complete_telemetry(self) -> CompleteTelemetry:
        """
        Get complete aircraft telemetry snapshot.

        Returns:
            CompleteTelemetry with all aircraft data
        """
        sim_time = self.get_simulation_time()

        # Use cache if available and current
        if self._telemetry_cache and abs(sim_time - self._cache_time) < 0.001:
            return self._telemetry_cache

        # Build complete telemetry
        telemetry = CompleteTelemetry(
            timestamp=sim_time,
            position=self.get_position(),
            attitude=self.get_attitude(),
            airspeed=self.get_airspeed(),
            engines=self.get_engines(),
            fuel=self.get_fuel(),
            configuration=self.get_configuration(),
            environment=self.get_environment(),
            autopilot=AutopilotData(engaged=False, mode="off")  # Autopilot not implemented yet
        )

        # Cache it
        self._telemetry_cache = telemetry
        self._cache_time = sim_time

        return telemetry

