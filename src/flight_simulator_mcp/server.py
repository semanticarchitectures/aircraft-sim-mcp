"""
Flight Simulator MCP Server

Provides MCP tools for controlling and monitoring a JSBSim flight simulator.
Implements role-based access control for multi-agent aviation simulations.
"""

from typing import Optional, Any
from mcp.server.fastmcp import FastMCP, Context

from .simulator import FlightSimulator
from .telemetry import CompleteTelemetry
from .access_control import check_permission, get_role_from_context, format_permission_error


# Create MCP server
mcp = FastMCP(
    "Flight Simulator",
    instructions=(
        "A high-fidelity flight simulator MCP server powered by JSBSim. "
        "Provides realistic flight dynamics for aircraft simulation and training. "
        "Supports role-based access control for multi-agent crew coordination."
    )
)

# Global simulator instance
simulator: Optional[FlightSimulator] = None


def get_simulator() -> FlightSimulator:
    """Get or create the global simulator instance."""
    global simulator
    if simulator is None:
        # Initialize with C-130 by default
        simulator = FlightSimulator(aircraft_model="C130", dt=0.01)
        # Initialize at a reasonable cruise altitude
        simulator.initialize(
            latitude=35.0,
            longitude=-120.0,
            altitude_msl=10000.0,
            heading=90.0,
            airspeed=200.0
        )
    return simulator


def require_permission(tool_name: str, ctx: Context) -> None:
    """
    Check if the current role has permission to use a tool.
    Raises ValueError if permission is denied.
    """
    # Extract role from context
    # Note: In actual MCP usage, role would come from client metadata
    # For now, we'll check if it's in the context
    role = get_role_from_context(ctx.request_context.meta if hasattr(ctx, 'request_context') else None)

    if not check_permission(role, tool_name):
        raise ValueError(format_permission_error(role, tool_name))


# ============================================================================
# CONTROL TOOLS (Pilot/Co-pilot only)
# ============================================================================

@mcp.tool()
def set_throttle(engine: int, throttle: float, ctx: Context) -> str:
    """
    Set engine throttle position.

    Args:
        engine: Engine number (0-3 for C-130)
        throttle: Throttle position (0.0 to 1.0)

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("set_throttle", ctx)
    sim = get_simulator()
    sim.set_throttle(throttle, engine=engine)
    return f"Engine {engine} throttle set to {throttle*100:.0f}%"


@mcp.tool()
def set_elevator(position: float, ctx: Context) -> str:
    """
    Set elevator position (pitch control).

    Args:
        position: Elevator position (-1.0 to 1.0, negative = nose down)

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("set_elevator", ctx)
    sim = get_simulator()
    sim.set_elevator(position)
    return f"Elevator set to {position:.2f}"


@mcp.tool()
def set_aileron(position: float, ctx: Context) -> str:
    """
    Set aileron position (roll control).

    Args:
        position: Aileron position (-1.0 to 1.0, negative = left roll)

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("set_aileron", ctx)
    sim = get_simulator()
    sim.set_aileron(position)
    return f"Aileron set to {position:.2f}"


@mcp.tool()
def set_rudder(position: float, ctx: Context) -> str:
    """
    Set rudder position (yaw control).

    Args:
        position: Rudder position (-1.0 to 1.0, negative = left yaw)

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("set_rudder", ctx)
    sim = get_simulator()
    sim.set_rudder(position)
    return f"Rudder set to {position:.2f}"


@mcp.tool()
def set_flaps(position: float, ctx: Context) -> str:
    """
    Set flap position.

    Args:
        position: Flap position (0.0 to 1.0)

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("set_flaps", ctx)
    sim = get_simulator()
    sim.set_flaps(position)
    return f"Flaps set to {position*100:.0f}%"


@mcp.tool()
def set_wind(wind_north_kts: float, wind_east_kts: float, ctx: Context) -> str:
    """
    Set wind conditions.

    Args:
        wind_north_kts: Wind from north in knots (positive = from north)
        wind_east_kts: Wind from east in knots (positive = from east)

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("set_wind", ctx)
    from .telemetry import knots_to_fps
    sim = get_simulator()
    sim.set_wind(knots_to_fps(wind_north_kts), knots_to_fps(wind_east_kts))
    return f"Wind set to {wind_north_kts:.1f} kts from north, {wind_east_kts:.1f} kts from east"


@mcp.tool()
def advance_simulation(seconds: float, ctx: Context) -> str:
    """
    Advance the simulation by a specified time.

    Args:
        seconds: Number of seconds to advance

    Returns:
        Status message with new simulation time

    Requires: pilot or copilot role
    """
    require_permission("advance_simulation", ctx)
    sim = get_simulator()

    # Advance in small steps
    steps = int(seconds / sim.dt)
    for _ in range(steps):
        sim.advance()

    telemetry = sim.get_complete_telemetry()
    return f"Simulation advanced {seconds:.1f} seconds to t={telemetry.timestamp:.1f}s"


@mcp.tool()
def reset_simulation(
    aircraft_model: str = "C130",
    latitude: float = 35.0,
    longitude: float = -120.0,
    altitude_msl: float = 10000.0,
    heading: float = 90.0,
    airspeed: float = 200.0,
    ctx: Context = None
) -> str:
    """
    Reset the simulation with a new aircraft and initial conditions.

    Args:
        aircraft_model: Aircraft model name (default: C130)
        latitude: Initial latitude in degrees
        longitude: Initial longitude in degrees
        altitude_msl: Initial altitude MSL in feet
        heading: Initial heading in degrees (0-360)
        airspeed: Initial airspeed in knots

    Returns:
        Status message

    Requires: pilot or copilot role
    """
    require_permission("reset_simulation", ctx)
    global simulator

    simulator = FlightSimulator(aircraft_model=aircraft_model, dt=0.01)
    simulator.initialize(latitude, longitude, altitude_msl, heading, airspeed)

    return f"Simulation reset with {aircraft_model} at {latitude:.2f}°N, {longitude:.2f}°W, {altitude_msl:.0f} ft MSL"


# ============================================================================
# MONITORING TOOLS (All roles)
# ============================================================================

@mcp.tool()
def get_position(ctx: Context) -> dict:
    """
    Get current aircraft position.

    Returns:
        Dictionary with latitude, longitude, altitude MSL, altitude AGL

    Available to: all roles
    """
    sim = get_simulator()
    telemetry = sim.get_complete_telemetry()
    pos = telemetry.position

    return {
        "latitude": pos.latitude,
        "longitude": pos.longitude,
        "altitude_msl_ft": pos.altitude_msl,
        "altitude_agl_ft": pos.altitude_agl
    }


@mcp.tool()
def get_attitude(ctx: Context) -> dict:
    """
    Get current aircraft attitude.

    Returns:
        Dictionary with pitch, roll, heading in degrees

    Available to: all roles
    """
    sim = get_simulator()
    telemetry = sim.get_complete_telemetry()
    att = telemetry.attitude

    return {
        "pitch_deg": att.pitch,
        "roll_deg": att.roll,
        "heading_deg": att.heading
    }


@mcp.tool()
def get_airspeed(ctx: Context) -> dict:
    """
    Get current airspeed information.

    Returns:
        Dictionary with indicated, true, and ground speed in knots

    Available to: all roles
    """
    sim = get_simulator()
    telemetry = sim.get_complete_telemetry()
    spd = telemetry.airspeed

    return {
        "indicated_kts": spd.indicated,
        "true_kts": spd.true_airspeed,
        "ground_kts": spd.ground_speed,
        "vertical_speed_fpm": spd.vertical_speed
    }


@mcp.tool()
def get_telemetry(ctx: Context) -> dict:
    """
    Get complete aircraft telemetry.

    Returns:
        Complete telemetry data including position, attitude, airspeed, engines, fuel, etc.

    Available to: all roles
    """
    sim = get_simulator()
    telemetry = sim.get_complete_telemetry()

    # Convert to dictionary for JSON serialization
    return {
        "timestamp": telemetry.timestamp,
        "position": {
            "latitude": telemetry.position.latitude,
            "longitude": telemetry.position.longitude,
            "altitude_msl_ft": telemetry.position.altitude_msl,
            "altitude_agl_ft": telemetry.position.altitude_agl
        },
        "attitude": {
            "pitch_deg": telemetry.attitude.pitch,
            "roll_deg": telemetry.attitude.roll,
            "heading_deg": telemetry.attitude.heading
        },
        "airspeed": {
            "indicated_kts": telemetry.airspeed.indicated,
            "true_kts": telemetry.airspeed.true_airspeed,
            "ground_kts": telemetry.airspeed.ground_speed,
            "vertical_speed_fpm": telemetry.airspeed.vertical_speed
        },
        "engines": [
            {
                "engine_number": eng.engine_number,
                "running": eng.running,
                "rpm": eng.rpm,
                "throttle": eng.throttle
            }
            for eng in telemetry.engines
        ],
        "fuel": {
            "total_lbs": telemetry.fuel.total_fuel,
            "percentage": telemetry.fuel.fuel_percentage
        },
        "configuration": {
            "flaps": telemetry.configuration.flaps,
            "gear": telemetry.configuration.gear,
            "speedbrake": telemetry.configuration.speedbrake
        },
        "environment": {
            "wind_speed_kts": telemetry.environment.wind_speed,
            "wind_direction_deg": telemetry.environment.wind_direction,
            "temperature_c": telemetry.environment.temperature
        }
    }


@mcp.tool()
def get_engines(ctx: Context) -> dict:
    """
    Get engine status for all engines.

    Returns:
        Dictionary with engine data for each engine

    Available to: all roles
    """
    sim = get_simulator()
    telemetry = sim.get_complete_telemetry()

    return {
        "engines": [
            {
                "engine_number": eng.engine_number,
                "running": eng.running,
                "rpm": eng.rpm,
                "throttle": eng.throttle
            }
            for eng in telemetry.engines
        ]
    }


@mcp.tool()
def get_fuel(ctx: Context) -> dict:
    """
    Get fuel status.

    Returns:
        Dictionary with total fuel and percentage

    Available to: all roles
    """
    sim = get_simulator()
    telemetry = sim.get_complete_telemetry()

    return {
        "total_fuel_lbs": telemetry.fuel.total_fuel,
        "fuel_percentage": telemetry.fuel.fuel_percentage
    }


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main entry point for the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()

