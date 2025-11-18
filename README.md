# JSBSim Flight Simulator MCP Server

A Model Context Protocol (MCP) server that wraps the JSBSim high-fidelity flight dynamics engine, enabling AI agents to command and monitor large transport aircraft during realistic flight operations.

## Overview

This MCP server provides the foundational flight physics layer for multi-agent aviation crew simulations, particularly for cargo aircraft missions involving coordinated actions between pilots, flight engineers, loadmasters, and other crew members.

## Key Features

- **Physics-Based Realism**: Uses NASA/DoD-quality JSBSim flight dynamics engine
- **Multi-Agent Ready**: Role-based access control for asymmetric information sharing
- **Mission-Focused**: Optimized for cargo/transport aircraft operations including airdrops
- **MCP Native**: Seamlessly integrates with Claude and other MCP-compatible AI systems

## Quick Start

### Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### Running the MCP Server

**Method 1: Direct Execution (stdio transport)**
```bash
cd src
python -m flight_simulator_mcp.server
```

**Method 2: Using MCP Inspector (recommended for development)**
```bash
uv run mcp dev src/flight_simulator_mcp/server.py
```

**Method 3: Install in Claude Desktop**
```bash
uv run mcp install src/flight_simulator_mcp/server.py --name "Flight Simulator"
```

### Basic Usage

```python
from flight_simulator_mcp.simulator import FlightSimulator

# Create simulator with C-130 Hercules
sim = FlightSimulator(aircraft_model="C130", dt=0.01)

# Initialize at cruise altitude
sim.initialize(
    latitude=35.0,
    longitude=-120.0,
    altitude_msl=10000.0,
    heading=90.0,
    airspeed=200.0
)

# Set throttle for all 4 engines
for engine in range(4):
    sim.set_throttle(0.75, engine=engine)

# Advance simulation
for _ in range(100):
    sim.advance()

# Get telemetry
telemetry = sim.get_complete_telemetry()
print(f"Position: {telemetry.position.latitude}°N, {telemetry.position.longitude}°W")
print(f"Altitude: {telemetry.position.altitude_msl:.0f} ft MSL")
print(f"Airspeed: {telemetry.airspeed.indicated:.0f} kts")
```

## Architecture

```
MCP Client (AI Agent)
    ↓ (MCP protocol)
MCP Server (flight-simulator-mcp)
    ├─ Access Control Layer (role-based permissions)
    ├─ Tool Routing Layer (dispatch to handlers)
    └─ Simulator Abstraction Layer
        ↓
    JSBSim Engine (Python bindings)
        ↓
    Flight Dynamics (C++ core)
```

## Available MCP Tools

### Control Tools (Pilot/Co-pilot only)
- `set_throttle` - Set engine throttle position (0.0-1.0)
- `set_elevator` - Set elevator position for pitch control (-1.0 to 1.0)
- `set_aileron` - Set aileron position for roll control (-1.0 to 1.0)
- `set_rudder` - Set rudder position for yaw control (-1.0 to 1.0)
- `set_flaps` - Set flap position (0.0-1.0)
- `set_wind` - Set wind conditions (north/east components in knots)
- `advance_simulation` - Advance simulation by specified seconds
- `reset_simulation` - Reset simulation with new aircraft/conditions

### Monitoring Tools (All crew members)
- `get_position` - Current latitude, longitude, altitude MSL/AGL
- `get_attitude` - Pitch, roll, heading in degrees
- `get_airspeed` - Indicated, true, and ground speed in knots
- `get_telemetry` - Complete aircraft state (position, attitude, engines, fuel, etc.)
- `get_engines` - Engine status for all engines (RPM, throttle, running)
- `get_fuel` - Fuel status (total fuel, percentage)

## Role-Based Access Control

The MCP server enforces permissions based on agent roles:

| Role | Control Tools | Monitoring Tools |
|------|---------------|------------------|
| **Pilot** | ✅ Full | ✅ Full |
| **Co-pilot** | ✅ Full | ✅ Full |
| **Flight Engineer** | ❌ None | ✅ Full |
| **Loadmaster** | ❌ None | ✅ Full |
| **Navigator** | ❌ None | ✅ Full |
| **System** | ✅ Full | ✅ Full |

## Examples

See the `examples/` directory for demonstrations:

- **`basic_flight_demo.py`** - Simple flight demonstrations with Cessna 172 and C-130
- **`multi_agent_scenario.py`** - Complete multi-agent airdrop mission
- **`telemetry_monitoring.py`** - Real-time telemetry monitoring and logging
- **`mcp_server_demo.py`** - MCP server capabilities and usage guide

## Documentation

- **[MCP Integration Guide](MCP_INTEGRATION.md)** - Complete guide to using the MCP server
- **[Capabilities Overview](CAPABILITIES.md)** - Current features and capabilities
- **[Product Description](flight-simulator-mcp-product-description.md)** - Product requirements
- **[Project Plan](flight-simulator-mcp-project-plan.md)** - Development roadmap
- **[Progress Tracking](PROGRESS.md)** - Implementation status

## Testing

Run the test suite:

```bash
source venv/bin/activate
PYTHONPATH=src pytest tests/ -v --cov=src/flight_simulator_mcp
```

Current test coverage: **93%** for core simulator, **68%** for access control

## Development Status

✅ **Phase 0 Complete** - Environment setup and JSBSim integration
✅ **Phase 1 Complete** - Core simulator wrapper with telemetry
✅ **Phase 3 Complete** - MCP server with role-based access control
🚧 **Phase 2 In Progress** - Navigation utilities and mission calculations

## License

MIT License

## Contributing

Contributions welcome! Please see our contributing guidelines.

