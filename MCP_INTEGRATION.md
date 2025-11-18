# Flight Simulator MCP Server - Integration Guide

## Overview

The Flight Simulator MCP Server provides a **Model Context Protocol** interface to a high-fidelity JSBSim flight simulator. This enables AI agents to control and monitor aircraft in realistic multi-agent aviation simulations.

### Key Features

✅ **High-Fidelity Physics** - NASA/DoD quality flight dynamics via JSBSim  
✅ **Role-Based Access Control** - Pilots command, crew monitors  
✅ **Multi-Agent Ready** - Multiple AI agents can share one simulator  
✅ **50+ Aircraft Models** - C-130, F-16, 737, Cessna 172, and more  
✅ **Complete Telemetry** - Position, attitude, airspeed, engines, fuel, environment  
✅ **MCP Standard** - Works with Claude Desktop, MCP clients, and custom integrations

---

## Quick Start

### 1. Installation

```bash
# Clone or navigate to the project
cd aircraft-sim-mcp

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Start the MCP Server

**Method A: Direct Execution (stdio transport)**
```bash
cd src
python -m flight_simulator_mcp.server
```

**Method B: Using MCP Inspector (recommended for development)**
```bash
uv run mcp dev src/flight_simulator_mcp/server.py
```

**Method C: Install in Claude Desktop**
```bash
uv run mcp install src/flight_simulator_mcp/server.py --name "Flight Simulator"
```

### 3. Connect and Use

Once running, MCP clients can connect and call tools:

```python
# Example: Pilot sets throttle
await client.call_tool("set_throttle", {"engine": 0, "throttle": 0.75})

# Example: Flight engineer monitors engines
engines = await client.call_tool("get_engines", {})

# Example: Get complete telemetry
telemetry = await client.call_tool("get_telemetry", {})
```

---

## Available MCP Tools

### Control Tools (Pilot/Co-pilot Only)

| Tool | Description | Parameters |
|------|-------------|------------|
| `set_throttle` | Set engine throttle | `engine` (int), `throttle` (0.0-1.0) |
| `set_elevator` | Pitch control | `position` (-1.0 to 1.0) |
| `set_aileron` | Roll control | `position` (-1.0 to 1.0) |
| `set_rudder` | Yaw control | `position` (-1.0 to 1.0) |
| `set_flaps` | Flap position | `position` (0.0-1.0) |
| `set_wind` | Wind conditions | `wind_north_kts`, `wind_east_kts` |
| `advance_simulation` | Advance time | `seconds` (float) |
| `reset_simulation` | Reset aircraft | `aircraft_model`, `latitude`, `longitude`, etc. |

### Monitoring Tools (All Roles)

| Tool | Description | Returns |
|------|-------------|---------|
| `get_position` | Current position | lat, lon, altitude MSL/AGL |
| `get_attitude` | Current attitude | pitch, roll, heading |
| `get_airspeed` | Speed information | indicated, true, ground speed |
| `get_telemetry` | Complete state | Full aircraft telemetry |
| `get_engines` | Engine status | All engines RPM, throttle, running |
| `get_fuel` | Fuel status | Total fuel, percentage |

---

## Role-Based Access Control

The server enforces permissions based on agent roles:

### Roles and Permissions

| Role | Control Tools | Monitoring Tools | Calculations |
|------|---------------|------------------|--------------|
| **Pilot** | ✅ Full | ✅ Full | ✅ Full |
| **Co-pilot** | ✅ Full | ✅ Full | ✅ Full |
| **Flight Engineer** | ❌ None | ✅ Full | ✅ Full |
| **Loadmaster** | ❌ None | ✅ Full | ✅ Full |
| **Navigator** | ❌ None | ✅ Full | ✅ Full |
| **System** | ✅ Full | ✅ Full | ✅ Full |

### Specifying Roles

Roles are passed via MCP request metadata:

```python
# In MCP client code
context = {
    "meta": {
        "role": "pilot"  # or "flight_engineer", "loadmaster", etc.
    }
}
```

If no role is specified, the server defaults to `flight_engineer` (most restrictive).

---

## Multi-Agent Usage Example

### Scenario: Airdrop Mission

```python
# PILOT initializes mission
await pilot_client.call_tool("reset_simulation", {
    "aircraft_model": "C130",
    "altitude_msl": 10000,
    "heading": 90
})

# PILOT sets cruise power
for engine in range(4):
    await pilot_client.call_tool("set_throttle", {
        "engine": engine,
        "throttle": 0.75
    })

# FLIGHT ENGINEER monitors systems
engines = await engineer_client.call_tool("get_engines", {})
fuel = await engineer_client.call_tool("get_fuel", {})

# NAVIGATOR checks position
position = await navigator_client.call_tool("get_position", {})

# PILOT advances to drop zone
await pilot_client.call_tool("advance_simulation", {"seconds": 60})

# LOADMASTER monitors approach
telemetry = await loadmaster_client.call_tool("get_telemetry", {})
altitude_agl = telemetry["position"]["altitude_agl_ft"]

# CO-PILOT compensates for wind
await copilot_client.call_tool("set_wind", {
    "wind_north_kts": 0,
    "wind_east_kts": -20
})
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Clients (AI Agents)                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Pilot   │  │ Co-pilot │  │ Engineer │  │Loadmaster│   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
└───────┼─────────────┼─────────────┼─────────────┼──────────┘
        │             │             │             │
        └─────────────┴─────────────┴─────────────┘
                      │ MCP Protocol
        ┌─────────────┴─────────────────────────────────────┐
        │         Flight Simulator MCP Server               │
        │  ┌─────────────────────────────────────────────┐  │
        │  │      Access Control Layer (RBAC)            │  │
        │  └─────────────────┬───────────────────────────┘  │
        │  ┌─────────────────┴───────────────────────────┐  │
        │  │      Tool Routing & Handlers                │  │
        │  └─────────────────┬───────────────────────────┘  │
        │  ┌─────────────────┴───────────────────────────┐  │
        │  │      Simulator Abstraction Layer            │  │
        │  └─────────────────┬───────────────────────────┘  │
        └────────────────────┼────────────────────────────────┘
                             │
        ┌────────────────────┴────────────────────────────────┐
        │         JSBSim Flight Dynamics Engine               │
        │              (NASA/DoD Quality)                     │
        └─────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Try the demos**:
   ```bash
   python examples/mcp_server_demo.py
   python examples/multi_agent_scenario.py
   ```

2. **Start the MCP server** and connect with Claude Desktop or custom MCP client

3. **Build multi-agent scenarios** with crew coordination

4. **Extend with custom tools** for your specific use cases

---

## Documentation

- **Product Description**: `flight-simulator-mcp-product-description.md`
- **Project Plan**: `flight-simulator-mcp-project-plan.md`
- **Capabilities**: `CAPABILITIES.md`
- **API Reference**: See tool docstrings in `src/flight_simulator_mcp/server.py`

---

## Support

For issues, questions, or contributions, see the project repository.

**Built with ❤️ using JSBSim and the Model Context Protocol**

