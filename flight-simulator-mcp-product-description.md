# JSBSim Flight Simulator MCP Server - Product Description

## Executive Summary

The JSBSim Flight Simulator MCP Server is a Model Context Protocol (MCP) server that wraps the JSBSim high-fidelity flight dynamics engine, enabling AI agents in multi-agent simulations to command and monitor large transport aircraft during realistic flight operations. This server provides the foundational flight physics layer for crew coordination simulations, particularly for cargo aircraft missions involving coordinated actions between pilots, flight engineers, loadmasters, and other crew members.

## Product Vision

Enable realistic multi-agent aviation crew simulations where AI agents interact with a physics-accurate flight model, making this system suitable for training scenario development, mission planning validation, and crew coordination research.

## Target Users

- **Primary**: AI/ML researchers developing multi-agent coordination systems
- **Secondary**: Defense organizations simulating aviation crew operations
- **Tertiary**: Aviation training organizations exploring AI-augmented simulation

## Core Value Proposition

1. **Physics-Based Realism**: Uses NASA/DoD-quality JSBSim flight dynamics engine
2. **Multi-Agent Ready**: Designed for asymmetric information sharing (some agents command, all agents observe)
3. **Mission-Focused**: Optimized for cargo/transport aircraft operations including airdrops, route following, and coordinated maneuvers
4. **MCP Native**: Seamlessly integrates with Claude and other MCP-compatible AI systems

## Key Features

### 1. Flight Control (Pilot-in-Command Only)

The Pilot-in-Command (PIC) or designated pilot has exclusive access to aircraft control commands:

- **set_heading**: Change aircraft heading (degrees, 0-360)
- **set_altitude**: Change target altitude (feet MSL)
- **set_airspeed**: Change target airspeed (knots)
- **set_autopilot_mode**: Configure autopilot behavior (heading hold, altitude hold, nav follow, etc.)
- **set_throttle**: Direct throttle control (0-100%)
- **set_flaps**: Flap configuration (degrees or detents)
- **set_landing_gear**: Gear up/down
- **engage_autopilot**: Enable/disable autopilot system

### 2. Flight Monitoring (All Crew Members)

All crew members have read access to comprehensive aircraft telemetry:

- **get_position**: Current latitude, longitude, altitude MSL, altitude AGL
- **get_attitude**: Pitch, roll, heading (true and magnetic)
- **get_airspeed**: Indicated, true, and ground speed
- **get_telemetry**: Complete aircraft state including:
  - Position and velocity vectors
  - Attitude and angular rates
  - Engine parameters (N1, N2, EGT, fuel flow per engine)
  - Fuel quantity and center of gravity
  - Control surface positions
  - Environmental conditions (wind, temperature, pressure)
  - Autopilot status and modes
  - Aircraft configuration (gear, flaps, weight)

- **get_navigation_status**: Route following information:
  - Current waypoint
  - Distance/bearing to next waypoint
  - Cross-track error
  - Estimated time to waypoint

- **get_wind_vector**: Current wind speed and direction at aircraft altitude

### 3. Simulation Control (System/Orchestrator)

Control functions for managing simulation execution:

- **initialize_aircraft**: Load aircraft model and set initial conditions
- **set_initial_position**: Place aircraft at specific lat/lon/alt/heading
- **load_flight_plan**: Load waypoint-based route
- **advance_simulation**: Step simulation forward by specified time interval
- **get_simulation_time**: Current simulation time
- **set_wind_conditions**: Configure winds aloft (can vary by altitude)
- **set_turbulence**: Configure atmospheric turbulence intensity
- **get_aircraft_limits**: Query aircraft performance envelope

### 4. Mission-Specific Features

- **calculate_drop_point**: Calculate where to drop payload given current position, altitude, wind, and desired ground impact point
- **get_distance_to_coordinates**: Calculate distance/bearing from current position to target coordinates
- **calculate_upwind_position**: Given current position and wind, calculate position X km upwind
- **check_drop_safety**: Validate if current conditions are safe for airdrop (airspeed, altitude, configuration)

## Technical Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    MCP Server Layer                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │         MCP Protocol Handler                           │ │
│  │  - Tool registration and discovery                     │ │
│  │  - Request/response formatting                         │ │
│  │  - Role-based access control                           │ │
│  └────────────────────────────────────────────────────────┘ │
│                           ↕                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │      Flight Simulator Abstraction Layer               │ │
│  │  - Command translation                                 │ │
│  │  - Telemetry formatting                                │ │
│  │  - Navigation calculations                             │ │
│  │  - Mission-specific utilities                          │ │
│  └────────────────────────────────────────────────────────┘ │
│                           ↕                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │           JSBSim Engine Interface                      │ │
│  │  - Python bindings (jsbsim package)                    │ │
│  │  - Property tree access                                │ │
│  │  - Simulation stepping                                 │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                           ↕
        ┌──────────────────────────────────────────┐
        │         JSBSim Core Engine               │
        │  - 6-DOF equations of motion             │
        │  - Aerodynamics models                   │
        │  - Propulsion system simulation          │
        │  - Flight control system                 │
        │  - Atmosphere and wind models            │
        └──────────────────────────────────────────┘
```

### Aircraft Models

Primary focus on large transport aircraft:
- **C-130 Hercules**: Four-engine turboprop tactical transport
- **C-17 Globemaster III**: Four-engine jet strategic transport
- (Both available in JSBSim's aircraft library)

### Data Flow

1. **Command Path**: Agent → MCP Server → JSBSim Engine → Aircraft State Update
2. **Query Path**: Agent → MCP Server → JSBSim Engine → Telemetry Response
3. **Simulation Loop**: External orchestrator calls `advance_simulation` at regular intervals

### Role-Based Access Control

The MCP server implements role-based tool access:

```python
ROLE_PERMISSIONS = {
    "pilot": ["set_heading", "set_altitude", "set_airspeed", ...],  # Full control
    "copilot": ["set_heading", "set_altitude", ...],  # Full control
    "flight_engineer": ["get_*"],  # Monitor only
    "loadmaster": ["get_*"],  # Monitor only
    "navigator": ["get_*"],  # Monitor only
}
```

Access is controlled via metadata in MCP tool calls (agent identifies their role).

## Technical Requirements

### Dependencies

- **Python**: 3.9+
- **JSBSim**: Python bindings (`pip install jsbsim`)
- **MCP SDK**: Model Context Protocol Python implementation
- **NumPy**: Numerical calculations
- **Geopy**: Geographic calculations (distance, bearing)

### Performance Requirements

- Simulation update rate: 10-60 Hz (configurable)
- Telemetry query latency: < 10ms
- Command execution latency: < 50ms
- Support for real-time and faster-than-real-time execution

### Data Accuracy

- Position accuracy: ±1 meter
- Attitude accuracy: ±0.1 degrees
- Airspeed accuracy: ±1 knot
- Wind calculations: Use actual winds aloft data when available

## Use Cases

### Primary Use Case: Multi-Agent Airdrop Mission

**Scenario**: C-130 aircraft with crew performing cargo airdrop over designated drop zones.

**Agents**:
- Pilot (commands aircraft)
- Co-pilot (assists with navigation, coordinates drops)
- Flight Engineer (monitors systems, has exclusive signal sensor access)
- Loadmaster (executes cargo releases on command)

**Mission Flow**:
1. Aircraft follows waypoint-based route
2. Flight Engineer detects special signal via separate MCP server
3. Flight Engineer calculates "10km upwind" position using wind data
4. Flight Engineer instructs Co-pilot with new drop coordinates
5. Co-pilot commands Pilot to divert to drop position
6. Pilot executes heading/altitude changes via MCP flight simulator
7. Co-pilot monitors position telemetry
8. At drop point, Co-pilot instructs Loadmaster to release pallet
9. Aircraft returns to original route

**Information Asymmetry**: 
- Flight Engineer knows *why* diverting (signal detection) but doesn't share this
- Other crew follow instructions without knowing underlying reason
- All crew can see aircraft state, but only Pilot can command it

### Secondary Use Case: Route Following and Navigation

Aircraft autonomously follows pre-programmed flight plan:
- Load waypoint list
- Enable autopilot in nav-follow mode
- Monitor progress via `get_navigation_status`
- Handle deviations and course corrections

### Tertiary Use Case: Emergency Procedures Simulation

Simulate aircraft emergencies and crew response:
- Engine failures (simulate via parameter manipulation)
- Weather diversions (change wind/turbulence mid-flight)
- Fuel management scenarios
- Emergency landing procedures

## Success Criteria

1. **Integration Success**: MCP server successfully integrates with existing multi-agent framework
2. **Realism**: Flight behavior matches real aircraft performance within 10% margin
3. **Stability**: Simulation runs for multi-hour missions without crashes or drift
4. **Usability**: Non-aviation-expert AI agents can successfully command aircraft to follow routes
5. **Performance**: Supports 10+ agents querying telemetry simultaneously

## Future Enhancements (Out of Scope for MVP)

- 3D visualization output
- Integration with real METAR/TAF weather data
- Support for helicopter models
- Formation flight with multiple aircraft
- Air traffic control agent integration
- Terrain collision detection and avoidance
- IFR approach procedures
- Multiplayer networked simulation

## Constraints and Assumptions

### Constraints
- No graphical output required (headless simulation)
- Single aircraft per MCP server instance
- Simplified crew station model (no cockpit switch simulation)
- No external systems integration (ATC, ground stations, etc.)

### Assumptions
- External orchestrator manages simulation time stepping
- Agents use natural language to interpret telemetry (no custom UI)
- Wind conditions are relatively stable (no severe turbulence modeling required for MVP)
- Earth assumed flat for distance calculations < 500 km
- Magnetic variation is constant for mission area

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| JSBSim installation issues | Medium | High | Provide Docker container with pre-configured environment |
| Aircraft model unavailability | Low | Medium | Bundle required aircraft models with server |
| Performance degradation with multiple agents | Medium | Medium | Implement telemetry caching and rate limiting |
| Simulation instability with aggressive commands | Medium | High | Implement command validation and rate limiting |
| Complex MCP integration | Medium | High | Follow existing MCP server examples, extensive testing |

## Compliance and Standards

- **MCP Protocol**: Full compliance with Model Context Protocol specification
- **Aviation Standards**: Aircraft performance matches published performance data where available
- **Coordinate Systems**: WGS84 for geographic coordinates, standard aviation conventions for attitudes

## Documentation Requirements

- API reference for all MCP tools
- Aircraft model documentation (performance envelopes, limitations)
- Example agent interaction scripts
- Integration guide for multi-agent frameworks
- Troubleshooting guide

## Success Metrics

- Tool call success rate > 99%
- Simulation crash rate < 0.1% per flight hour
- Agent task completion rate > 90% for standard missions
- Developer integration time < 4 hours
- Query response time p99 < 100ms

---

**Document Version**: 1.0  
**Last Updated**: 2025-11-15  
**Status**: Ready for Implementation
