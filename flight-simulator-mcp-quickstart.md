# JSBSim Flight Simulator MCP Server - Quick Start for Claude Code

## TL;DR - What You're Building

An MCP server that wraps JSBSim (high-fidelity flight simulator) to enable AI agents to fly a C-130 cargo aircraft in multi-agent mission simulations. Pilots command the aircraft, all crew members can monitor it, and the system supports realistic airdrop missions with role-based access control.

## Context: Why This Exists

This is part of a larger **multi-agent aviation crew simulation** system. There's already:
- A multi-agent orchestration framework
- Various crew member agents (Pilot, Co-pilot, Flight Engineer, Loadmaster)
- A mission framework (including an airdrop mission type)
- A signal sensor MCP server (separate, Flight Engineer only)

**This server provides the physics**: It's the actual airplane that everyone interacts with.

## Your Mission

Build a production-ready MCP server following the detailed specs in:
- `flight-simulator-mcp-product-description.md` (WHAT to build)
- `flight-simulator-mcp-project-plan.md` (HOW to build it)

## Key Design Principles

### 1. Information Asymmetry
- **Pilots command**: Only pilot/co-pilot roles can control the aircraft
- **Everyone monitors**: All crew members can see aircraft state
- **Role enforcement**: Server enforces permissions via role metadata in MCP calls

### 2. Realistic Physics
- Use JSBSim for real flight dynamics (not toy physics)
- C-130 Hercules is primary aircraft
- Support realistic flight envelope, stall, performance limits

### 3. Mission-Driven
- Built for cargo airdrop scenarios
- Supports waypoint-based navigation
- Includes mission-specific utilities (drop calculations, upwind positioning)

## Critical Requirements

### Must-Have Tools (Minimum Viable Product)

**Control Tools** (Pilot/Co-pilot only):
- `initialize_aircraft` - Set up sim with aircraft model
- `set_heading` - Change heading (degrees)
- `set_altitude` - Change altitude (feet)
- `set_airspeed` - Change airspeed (knots)
- `set_autopilot_mode` - Configure autopilot
- `engage_autopilot` / `disengage_autopilot`
- `load_flight_plan` - Load waypoint route

**Monitoring Tools** (All crew):
- `get_position` - Lat/lon/alt
- `get_attitude` - Pitch/roll/heading
- `get_airspeed` - IAS/TAS/GS
- `get_telemetry` - Complete aircraft state
- `get_navigation_status` - Route following info
- `get_wind_vector` - Current wind

**Mission Utilities** (All crew):
- `calculate_upwind_position` - Position X km upwind (for signal-based drops)
- `calculate_drop_point` - Where to release cargo to hit target
- `check_drop_safety` - Validate drop conditions

**Simulation Control** (System/Orchestrator):
- `advance_simulation` - Step sim forward
- `set_wind_conditions` - Configure wind
- `get_simulation_time` - Current time

### Role-Based Access Control

```python
# Enforce this permission matrix
ROLES = {
    "pilot": ["set_*", "get_*", "calculate_*", "check_*"],  # Full control
    "copilot": ["set_*", "get_*", "calculate_*", "check_*"],  # Full control
    "flight_engineer": ["get_*", "calculate_*", "check_*"],  # Monitor + calc
    "loadmaster": ["get_*", "calculate_*", "check_*"],  # Monitor + calc
    "navigator": ["get_*", "calculate_*", "check_*"],  # Monitor + calc
    "system": ["*"],  # Orchestrator, no restrictions
}
```

Role comes from MCP call metadata/context. Return permission error if role lacks access.

## Architecture Overview

```
MCP Client (AI Agent)
    ↓ (MCP protocol)
MCP Server (flight-simulator-mcp)
    ├─ Access Control Layer (check role permissions)
    ├─ Tool Routing Layer (dispatch to handlers)
    └─ Simulator Abstraction Layer
        ↓
    JSBSim Engine (Python bindings)
        ↓
    Flight Dynamics (C++ core)
```

## Technology Stack

- **Language**: Python 3.9+
- **Core Dependency**: `jsbsim` (pip install jsbsim)
- **MCP**: `mcp` Python SDK
- **Utilities**: `numpy`, `geopy`, `python-dateutil`
- **Testing**: `pytest`

## Project Structure

```
flight-simulator-mcp/
├── src/flight_simulator_mcp/
│   ├── server.py           # MCP server (entry point)
│   ├── simulator.py        # JSBSim wrapper
│   ├── telemetry.py        # Telemetry data models
│   ├── navigation.py       # Nav calculations
│   ├── mission_utils.py    # Airdrop calculations
│   └── access_control.py   # Permission enforcement
├── tests/
│   └── test_*.py          # Unit and integration tests
├── examples/
│   ├── simple_flight.py
│   └── airdrop_mission.py
└── docs/
    └── API.md
```

## Quick Implementation Guide

### Phase 1: Get JSBSim Working (Days 1-3)
1. Install JSBSim: `pip install jsbsim`
2. Create `simulator.py` with `FlightSimulator` class
3. Wrap JSBSim initialization, property access, stepping
4. Test: Initialize C-130, step simulation, read properties

### Phase 2: Add Navigation (Days 4-5)
1. Implement geographic calculations in `navigation.py`
2. Add flight plan support (waypoints)
3. Build simple autopilot (heading/altitude/airspeed hold)
4. Test: Follow a 3-waypoint route

### Phase 3: Build MCP Server (Days 6-8)
1. Set up MCP server boilerplate in `server.py`
2. Register all tools (see list above)
3. Implement role-based access control
4. Wire up tool handlers to simulator methods
5. Test: Call each tool via MCP

### Phase 4: Mission Utilities (Days 9-10)
1. Implement `calculate_upwind_position` (critical for signal drops)
2. Implement `calculate_drop_point` (ballistic trajectory)
3. Implement safety checks
4. Test: Verify calculations match expectations

### Phase 5: Test & Document (Days 11-15)
1. Write unit tests (>85% coverage target)
2. Write integration tests (multi-agent scenarios)
3. Write API documentation
4. Create example scripts

## The Signal Drop Use Case (Why This Matters)

Here's the scenario you're enabling:

1. **Flight Engineer** detects special signal via separate `signal-sensor-mcp` server
2. **Flight Engineer** uses YOUR `get_wind_vector()` tool to get wind direction
3. **Flight Engineer** uses YOUR `calculate_upwind_position(current_pos, 10km, wind_direction)` to find drop point
4. **Flight Engineer** tells Co-pilot: "Drop next pallet at coordinates X, Y"
5. **Co-pilot** uses YOUR `get_position()` to monitor aircraft location
6. **Co-pilot** tells Pilot: "Turn to heading 270, descend to 5000 ft"
7. **Pilot** uses YOUR `set_heading(270)` and `set_altitude(5000)` to execute
8. **Co-pilot** monitors with YOUR `get_position()` until at drop point
9. **Co-pilot** tells Loadmaster: "Release pallet now"
10. Loadmaster releases pallet (separate system)
11. Aircraft returns to original route

**Your job**: Make sure the aircraft flies realistically through all this!

## Key JSBSim Concepts

### Property Tree
JSBSim uses a hierarchical property tree:
```python
fdm.get_property('position/lat-geod-deg')  # Read latitude
fdm.set_property('fcs/throttle-cmd-norm[0]', 0.8)  # Set engine 0 throttle
```

### Simulation Loop
```python
fdm = jsbsim.FGFDMExec()
fdm.load_model('c130')
fdm.set_property('ic/lat-geod-deg', 42.0)
# ... set other initial conditions

while running:
    fdm.run()  # Advances one time step (default dt)
    # Read properties for telemetry
```

### Control Inputs
- Direct: Set control surface positions (`fcs/elevator-cmd-norm`)
- Autopilot: Set target values, let autopilot calculate surface deflections

## Common Pitfalls to Avoid

1. **Units**: JSBSim uses mixed units (degrees, radians, feet, m/s). Be consistent!
2. **Coordinate systems**: Right-hand body axis (x=fwd, y=right, z=down)
3. **Time stepping**: Keep dt small enough (0.01-0.1 sec) for stability
4. **Property names**: Case-sensitive, use exact names from JSBSim docs
5. **Initial conditions**: Must set all 6-DOF state (position, velocity, attitude)
6. **Autopilot tuning**: PID gains matter - start conservative

## Testing Strategy

### Unit Tests
- Test each module independently
- Mock JSBSim for speed where appropriate
- Target >85% coverage

### Integration Tests
Write these scenarios:
1. **Simple flight**: Initialize, set heading/alt/speed, verify position changes
2. **Waypoint nav**: Load 3-waypoint route, verify auto-sequencing
3. **Airdrop**: Calculate drop point, command aircraft, verify arrival
4. **Multi-agent**: Verify permission enforcement (pilot can command, engineer cannot)

## Performance Targets

- Query latency: <100ms (p99)
- Command latency: <200ms (p99)
- Simulation rate: Real-time minimum, faster-than-real-time capable
- Support 10+ concurrent agent queries

## Resources

### JSBSim Documentation
- Main docs: https://jsbsim-team.github.io/jsbsim/
- Property catalog: https://jsbsim-team.github.io/jsbsim-reference-manual/
- Python API: In JSBSim source, `python/` directory

### Aircraft Models
- C-130: Should be in JSBSim aircraft library
- Location: `<jsbsim_data>/aircraft/c130/`
- Config file: `c130.xml`

### MCP Resources
- MCP docs: https://modelcontextprotocol.io/
- Python SDK: https://github.com/anthropics/mcp-python-sdk
- Example servers: Study existing MCP servers for patterns

## Success Metrics

You're done when:
- ✅ All required tools implemented and tested
- ✅ Role-based access control working
- ✅ C-130 can take off, fly, and land (even if crudely)
- ✅ Autopilot can follow waypoint route
- ✅ `calculate_upwind_position()` returns correct coordinates
- ✅ Multi-agent test scenario passes (pilot commands, engineer monitors)
- ✅ API documentation complete
- ✅ Example scripts run without errors

## Next Steps

1. **Read the full specs**: Review the product description and project plan documents
2. **Set up environment**: Install JSBSim, verify it works
3. **Start with simulator.py**: Get JSBSim wrapper working first
4. **Build incrementally**: Don't try to do everything at once
5. **Test continuously**: Write tests as you go

## Questions to Resolve During Development

If you encounter these, document your decision:
1. **Autopilot complexity**: PID controllers vs. simple proportional control?
2. **Aircraft state persistence**: How to handle simulation state between calls?
3. **Error recovery**: What happens if aircraft stalls or crashes?
4. **Time management**: Discrete steps vs. continuous time?

## Definition of Done

A pull request is ready when:
- [ ] Code passes all unit tests
- [ ] Code passes integration tests
- [ ] Code follows Python style guide (black, pylint)
- [ ] All public functions have docstrings
- [ ] API documentation is complete
- [ ] Example scripts work
- [ ] No TODOs or FIXMEs in code
- [ ] Changelog updated

---

**Good luck, Claude Code! You've got comprehensive specs, a clear mission, and an important role in enabling realistic multi-agent aviation simulations. Build something great!**

---

## Appendix: Essential Code Snippets

### JSBSim Initialization Template
```python
import jsbsim

def initialize_c130():
    fdm = jsbsim.FGFDMExec()
    fdm.load_model('c130')
    
    # Initial conditions
    fdm.set_property('ic/lat-geod-deg', 42.3601)  # Boston
    fdm.set_property('ic/long-gc-deg', -71.0589)
    fdm.set_property('ic/h-sl-ft', 5000)
    fdm.set_property('ic/psi-true-deg', 90)  # Heading east
    fdm.set_property('ic/vc-kts', 150)  # Airspeed
    
    fdm.run_ic()  # Apply initial conditions
    return fdm
```

### MCP Tool Registration Template
```python
from mcp.server import Server
from mcp.types import Tool

app = Server("flight-simulator")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="set_heading",
            description="Set aircraft target heading in degrees (0-360)",
            inputSchema={
                "type": "object",
                "properties": {
                    "heading": {
                        "type": "number",
                        "minimum": 0,
                        "maximum": 360,
                        "description": "Target heading in degrees"
                    }
                },
                "required": ["heading"]
            }
        ),
        # ... more tools
    ]
```

### Permission Check Template
```python
def check_permission(role: str, tool_name: str) -> bool:
    if role == "system":
        return True
    
    allowed_tools = ROLE_PERMISSIONS.get(role, [])
    
    # Check exact match
    if tool_name in allowed_tools:
        return True
    
    # Check wildcard patterns
    for pattern in allowed_tools:
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            if tool_name.startswith(prefix):
                return True
    
    return False
```

### Telemetry Query Template
```python
def get_telemetry(fdm: jsbsim.FGFDMExec) -> dict:
    return {
        "position": {
            "latitude": fdm.get_property('position/lat-geod-deg'),
            "longitude": fdm.get_property('position/long-gc-deg'),
            "altitude_msl": fdm.get_property('position/h-sl-ft'),
            "altitude_agl": fdm.get_property('position/h-agl-ft'),
        },
        "attitude": {
            "pitch": fdm.get_property('attitude/pitch-rad') * 57.2958,  # rad to deg
            "roll": fdm.get_property('attitude/roll-rad') * 57.2958,
            "heading": fdm.get_property('attitude/psi-deg'),
        },
        "airspeed": {
            "indicated": fdm.get_property('velocities/vc-kts'),
            "true": fdm.get_property('velocities/vtrue-kts'),
            "ground": fdm.get_property('velocities/vg-kts'),
        },
        # ... more telemetry
    }
```

