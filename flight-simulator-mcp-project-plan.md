# JSBSim Flight Simulator MCP Server - Project Plan

## Project Overview

**Project Name**: JSBSim Flight Simulator MCP Server  
**Project Duration**: 4-6 weeks  
**Team Size**: 1 developer (Claude Code) + 1 technical reviewer  
**Methodology**: Iterative development with continuous testing

## Project Objectives

1. Develop a production-ready MCP server wrapping JSBSim flight dynamics engine
2. Implement role-based access control for multi-agent aviation simulations
3. Provide comprehensive telemetry access for all crew members
4. Enable pilot agents to command large transport aircraft
5. Support mission-specific calculations (airdrop, navigation, wind calculations)

## Development Phases

### Phase 0: Environment Setup and Prerequisites (Week 1, Days 1-2)

#### Tasks

**0.1 Development Environment Setup**
- [ ] Create Python virtual environment (Python 3.9+)
- [ ] Install JSBSim: `pip install jsbsim`
- [ ] Install MCP SDK: `pip install mcp`
- [ ] Install dependencies: `numpy`, `geopy`, `python-dateutil`
- [ ] Verify JSBSim installation with test script

**0.2 JSBSim Aircraft Model Acquisition**
- [ ] Download JSBSim aircraft models repository
- [ ] Identify C-130 model files (`.xml` configuration files)
- [ ] Test loading C-130 model in JSBSim
- [ ] Document aircraft model file paths and structure

**0.3 Project Structure Creation**
```
flight-simulator-mcp/
├── README.md
├── pyproject.toml
├── requirements.txt
├── setup.py
├── src/
│   └── flight_simulator_mcp/
│       ├── __init__.py
│       ├── server.py              # Main MCP server
│       ├── simulator.py           # JSBSim wrapper
│       ├── telemetry.py           # Telemetry formatting
│       ├── navigation.py          # Navigation calculations
│       ├── mission_utils.py       # Mission-specific utilities
│       ├── access_control.py      # Role-based permissions
│       └── aircraft_models.py     # Aircraft model loader
├── tests/
│   ├── test_simulator.py
│   ├── test_telemetry.py
│   ├── test_navigation.py
│   └── test_server.py
├── examples/
│   ├── simple_flight.py
│   ├── airdrop_mission.py
│   └── multi_agent_example.py
├── aircraft_data/
│   └── (JSBSim aircraft models)
└── docs/
    ├── API.md
    ├── INTEGRATION.md
    └── TROUBLESHOOTING.md
```

**0.4 Documentation Framework**
- [ ] Create README with project overview
- [ ] Initialize API documentation structure
- [ ] Set up changelog

**Deliverables**:
- Working Python environment with JSBSim installed
- Project directory structure created
- C-130 aircraft model verified and accessible

---

### Phase 1: JSBSim Core Integration (Week 1, Days 3-5)

#### Tasks

**1.1 JSBSim Wrapper Class** (`simulator.py`)

Create a Python class that wraps JSBSim and provides clean interface:

```python
class FlightSimulator:
    def __init__(self, aircraft_model: str, dt: float = 0.01)
    def initialize_at_position(self, lat, lon, alt, heading)
    def set_throttle(self, value: float)  # 0-1
    def set_elevator(self, value: float)  # -1 to 1
    def set_aileron(self, value: float)   # -1 to 1
    def set_rudder(self, value: float)    # -1 to 1
    def advance(self, dt: float)
    def get_property(self, property_path: str)
    def set_property(self, property_path: str, value)
```

**Implementation Checklist**:
- [ ] Initialize JSBSim FDM object
- [ ] Load aircraft model from XML
- [ ] Set initial conditions (lat, lon, alt, heading, airspeed)
- [ ] Implement simulation stepping (`advance` method)
- [ ] Implement property tree access (get/set)
- [ ] Add error handling for invalid properties
- [ ] Create comprehensive property mapping dictionary

**Key JSBSim Properties to Map**:
```python
PROPERTY_MAP = {
    # Position
    'latitude': 'position/lat-geod-deg',
    'longitude': 'position/long-gc-deg',
    'altitude_msl': 'position/h-sl-ft',
    'altitude_agl': 'position/h-agl-ft',
    
    # Attitude
    'pitch': 'attitude/pitch-rad',
    'roll': 'attitude/roll-rad',
    'heading': 'attitude/psi-deg',
    
    # Velocities
    'airspeed_indicated': 'velocities/vc-kts',
    'airspeed_true': 'velocities/vtrue-kts',
    'groundspeed': 'velocities/vg-kts',
    
    # Controls
    'throttle': 'fcs/throttle-cmd-norm',
    'elevator': 'fcs/elevator-cmd-norm',
    # ... (complete mapping)
}
```

**1.2 Telemetry System** (`telemetry.py`)

Create structured telemetry data models:

```python
@dataclass
class PositionData:
    latitude: float
    longitude: float
    altitude_msl: float
    altitude_agl: float
    
@dataclass
class AttitudeData:
    pitch: float  # degrees
    roll: float   # degrees
    heading_true: float
    heading_magnetic: float
    
@dataclass
class AirspeedData:
    indicated: float
    true: float
    ground: float
    
@dataclass
class CompleteTelemetry:
    position: PositionData
    attitude: AttitudeData
    airspeed: AirspeedData
    engines: List[EngineData]
    fuel: FuelData
    configuration: ConfigurationData
    environment: EnvironmentData
    timestamp: float
```

**Implementation Checklist**:
- [ ] Define all telemetry data classes
- [ ] Implement `get_telemetry()` that queries JSBSim and builds data structures
- [ ] Add unit conversion utilities (rad↔deg, m/s↔kts, etc.)
- [ ] Implement telemetry caching (avoid redundant JSBSim queries)
- [ ] Add telemetry validation (detect NaN, unrealistic values)

**1.3 Basic Flight Control** (`simulator.py` additions)

Implement high-level flight control commands:

```python
def set_heading(self, target_heading: float)
def set_altitude(self, target_altitude: float)
def set_airspeed(self, target_airspeed: float)
```

**Implementation Approach**:
- Use simple PID controllers for each axis
- Translate high-level commands to control surface deflections
- Implement rate limiting (realistic control input rates)
- Add safety checks (prevent stalls, overspeed)

**Implementation Checklist**:
- [ ] Implement heading hold controller (aileron + rudder coordination)
- [ ] Implement altitude hold controller (elevator control)
- [ ] Implement airspeed hold controller (throttle control)
- [ ] Add controller tuning parameters
- [ ] Test controller stability in various conditions

**1.4 Unit Tests**

**Implementation Checklist**:
- [ ] Test simulator initialization
- [ ] Test property access (get/set)
- [ ] Test simulation stepping (verify time progression)
- [ ] Test telemetry data retrieval
- [ ] Test basic flight controls
- [ ] Test error handling for invalid inputs

**Deliverables**:
- `FlightSimulator` class fully functional
- Telemetry system working and tested
- Basic flight controls operational
- Unit tests passing (>80% coverage)

---

### Phase 2: Navigation and Mission Utilities (Week 2)

#### Tasks

**2.1 Navigation Calculations** (`navigation.py`)

Implement geographic and navigation math:

```python
def calculate_bearing(lat1, lon1, lat2, lon2) -> float
def calculate_distance(lat1, lon1, lat2, lon2) -> float  # nautical miles
def calculate_destination_point(lat, lon, bearing, distance) -> Tuple[float, float]
def calculate_cross_track_error(lat, lon, route_start, route_end) -> float
def calculate_course_to_steer(current_pos, target_pos, wind_speed, wind_dir) -> float
```

**Implementation Checklist**:
- [ ] Use `geopy` for great circle calculations
- [ ] Implement haversine formula for distance
- [ ] Implement forward/reverse azimuth calculations
- [ ] Add wind correction for course calculations
- [ ] Handle edge cases (poles, dateline crossings)
- [ ] Unit tests for all navigation functions

**2.2 Flight Plan Management** (`simulator.py` additions)

```python
class Waypoint:
    name: str
    latitude: float
    longitude: float
    altitude: float
    speed: float  # optional

class FlightPlan:
    waypoints: List[Waypoint]
    current_waypoint_index: int
    
    def add_waypoint(self, waypoint: Waypoint)
    def get_next_waypoint(self) -> Waypoint
    def get_distance_to_next(self, current_pos) -> float
    def get_bearing_to_next(self, current_pos) -> float
    def advance_to_next_waypoint(self)
```

**Implementation Checklist**:
- [ ] Implement waypoint data structure
- [ ] Implement flight plan loading from dict/JSON
- [ ] Add waypoint sequencing logic
- [ ] Implement waypoint capture logic (when to advance)
- [ ] Add navigation status reporting
- [ ] Test with multi-waypoint routes

**2.3 Autopilot System** (`simulator.py` additions)

```python
class Autopilot:
    mode: str  # "off", "heading", "altitude", "nav", "approach"
    target_heading: float
    target_altitude: float
    target_airspeed: float
    
    def engage(self, mode: str)
    def disengage(self)
    def update(self, dt: float)  # Called each sim step
```

**Implementation Checklist**:
- [ ] Implement autopilot modes (heading, altitude, nav)
- [ ] Integrate with flight control PID controllers
- [ ] Implement mode transitions
- [ ] Add autopilot status reporting
- [ ] Test autopilot in various scenarios

**2.4 Mission-Specific Utilities** (`mission_utils.py`)

```python
def calculate_drop_point(
    aircraft_lat: float,
    aircraft_lon: float,
    aircraft_alt: float,
    aircraft_groundspeed: float,
    target_lat: float,
    target_lon: float,
    wind_speed: float,
    wind_direction: float
) -> Dict[str, Any]:
    """Calculate where to release payload to hit target."""
    # Returns: release point, time to release, ballistic trajectory info
    
def calculate_upwind_position(
    current_lat: float,
    current_lon: float,
    distance_km: float,
    wind_direction: float
) -> Tuple[float, float]:
    """Calculate position X km upwind from current location."""
    
def check_drop_safety(
    altitude_agl: float,
    airspeed: float,
    flaps_position: float,
    gear_position: str
) -> Dict[str, Any]:
    """Check if aircraft configuration is safe for airdrop."""
    # Returns: safe (bool), warnings (list), required_changes (list)
```

**Implementation Checklist**:
- [ ] Implement ballistic trajectory calculations for cargo drops
- [ ] Implement wind-based position calculations
- [ ] Add safety check logic (altitude, airspeed, config)
- [ ] Test calculations against known scenarios
- [ ] Document assumptions and limitations

**Deliverables**:
- Navigation system fully functional
- Flight plan system working
- Autopilot basic modes operational
- Mission utilities tested and documented

---

### Phase 3: MCP Server Implementation (Week 3)

#### Tasks

**3.1 MCP Server Structure** (`server.py`)

Set up MCP server framework:

```python
from mcp.server import Server
from mcp.types import Tool, TextContent

app = Server("flight-simulator")

# Global simulator instance
simulator: Optional[FlightSimulator] = None

@app.list_tools()
async def list_tools() -> list[Tool]:
    """Return list of available tools."""
    return [
        Tool(
            name="set_heading",
            description="Set aircraft target heading (Pilot only)",
            inputSchema={...}
        ),
        # ... all other tools
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool execution."""
    # Route to appropriate handler
```

**Implementation Checklist**:
- [ ] Set up MCP server boilerplate
- [ ] Implement tool registration
- [ ] Implement tool routing
- [ ] Add global simulator state management
- [ ] Add error handling and logging

**3.2 Role-Based Access Control** (`access_control.py`)

```python
ROLE_PERMISSIONS = {
    "pilot": ["set_heading", "set_altitude", "set_airspeed", "set_autopilot", ...],
    "copilot": ["set_heading", "set_altitude", "set_airspeed", "set_autopilot", ...],
    "flight_engineer": ["get_position", "get_telemetry", "get_wind_vector", ...],
    "loadmaster": ["get_position", "get_telemetry", ...],
    "navigator": ["get_position", "get_telemetry", "get_navigation_status", ...],
}

def check_permission(role: str, tool_name: str) -> bool:
    """Check if role has permission to use tool."""
    
def extract_role_from_context(context: dict) -> str:
    """Extract agent role from MCP call context."""
```

**Implementation Checklist**:
- [ ] Define complete permission matrix
- [ ] Implement permission checking function
- [ ] Add role extraction from MCP metadata
- [ ] Implement permission denied responses
- [ ] Add bypass for system/orchestrator role
- [ ] Test permission enforcement

**3.3 Control Tools Implementation**

Implement all pilot control tools:

```python
@app.call_tool()
async def set_heading(arguments: dict) -> list[TextContent]:
    heading = arguments["heading"]
    # Permission check
    # Validate input
    # Call simulator.set_heading(heading)
    # Return status
```

**Tools to Implement**:
- [ ] `initialize_aircraft` - Load aircraft model, set initial conditions
- [ ] `set_heading` - Change heading (0-360 degrees)
- [ ] `set_altitude` - Change altitude (feet MSL)
- [ ] `set_airspeed` - Change airspeed (knots)
- [ ] `set_autopilot_mode` - Configure autopilot
- [ ] `engage_autopilot` - Enable autopilot
- [ ] `disengage_autopilot` - Disable autopilot
- [ ] `set_flaps` - Set flap position
- [ ] `set_landing_gear` - Raise/lower gear
- [ ] `set_throttle` - Direct throttle control
- [ ] `load_flight_plan` - Load waypoint route

**Implementation Checklist** (for each tool):
- [ ] Define input schema with validation
- [ ] Implement permission check
- [ ] Validate input parameters
- [ ] Call appropriate simulator method
- [ ] Format response message
- [ ] Add error handling
- [ ] Write unit test

**3.4 Monitoring Tools Implementation**

Implement all crew monitoring tools:

**Tools to Implement**:
- [ ] `get_position` - Current lat/lon/alt
- [ ] `get_attitude` - Current pitch/roll/heading
- [ ] `get_airspeed` - Current airspeeds
- [ ] `get_telemetry` - Complete aircraft state
- [ ] `get_navigation_status` - Route following info
- [ ] `get_wind_vector` - Current wind
- [ ] `get_aircraft_limits` - Performance envelope
- [ ] `get_simulation_time` - Current sim time

**Implementation Checklist** (for each tool):
- [ ] Define output schema
- [ ] Query simulator for data
- [ ] Format data as JSON
- [ ] Add caching where appropriate
- [ ] Write unit test

**3.5 Mission Utility Tools Implementation**

**Tools to Implement**:
- [ ] `calculate_drop_point` - Compute payload release point
- [ ] `calculate_upwind_position` - Position X km upwind
- [ ] `get_distance_to_coordinates` - Distance/bearing to target
- [ ] `check_drop_safety` - Validate airdrop safety

**3.6 Simulation Control Tools**

**Tools to Implement**:
- [ ] `advance_simulation` - Step simulation forward
- [ ] `set_wind_conditions` - Configure wind
- [ ] `set_turbulence` - Set turbulence level
- [ ] `reset_simulation` - Reset to initial conditions

**Deliverables**:
- Complete MCP server with all tools implemented
- Role-based access control enforced
- All tools tested individually
- API documentation complete

---

### Phase 4: Testing and Integration (Week 4)

#### Tasks

**4.1 Unit Test Suite Completion**

**Test Coverage Goals**: >85% code coverage

**Test Files**:
- [ ] `test_simulator.py` - JSBSim wrapper tests
- [ ] `test_telemetry.py` - Telemetry formatting tests
- [ ] `test_navigation.py` - Navigation calculation tests
- [ ] `test_mission_utils.py` - Mission utility tests
- [ ] `test_access_control.py` - Permission system tests
- [ ] `test_server.py` - MCP server integration tests

**4.2 Integration Test Scenarios**

Create end-to-end test scenarios:

**Scenario 1: Simple Flight**
```python
# Initialize aircraft at position
# Set heading to 090
# Set altitude to 5000 ft
# Set airspeed to 180 kts
# Advance simulation 300 seconds
# Verify aircraft at expected position
```

**Scenario 2: Waypoint Navigation**
```python
# Load flight plan with 3 waypoints
# Engage autopilot in NAV mode
# Advance simulation
# Verify waypoint capture and sequence progression
```

**Scenario 3: Airdrop Mission**
```python
# Initialize with flight engineer role
# Get current position
# Calculate upwind position (10 km)
# Switch to pilot role
# Command heading change to upwind position
# Monitor approach to drop point
# Verify drop safety at target
```

**Scenario 4: Multi-Agent Access**
```python
# Simulate multiple agents with different roles
# Verify pilots can command
# Verify flight engineer can only monitor
# Verify permission denials work correctly
```

**Implementation Checklist**:
- [ ] Write integration test scripts
- [ ] Set up test fixtures (aircraft models, flight plans)
- [ ] Implement test assertions
- [ ] Run tests and fix failures
- [ ] Document test scenarios

**4.3 Example Scripts** (`examples/`)

Create example usage scripts:

**Example 1: `simple_flight.py`**
- Initialize aircraft
- Set basic flight parameters
- Advance simulation
- Print telemetry

**Example 2: `airdrop_mission.py`**
- Load C-130 with cargo
- Follow waypoint route
- Execute airdrop sequence
- Return to base

**Example 3: `multi_agent_example.py`**
- Demonstrate role-based access
- Show pilot commanding aircraft
- Show crew monitoring status
- Simulate coordinated actions

**Implementation Checklist**:
- [ ] Write all example scripts
- [ ] Add detailed comments
- [ ] Verify examples work
- [ ] Add to documentation

**4.4 Performance Testing**

**Tests to Run**:
- Query latency test (single tool call)
- Command latency test (control input to response)
- Sustained throughput test (100 queries/sec)
- Multi-agent concurrent access test
- Long-duration stability test (1 hour sim time)

**Performance Targets**:
- Query latency p99: < 100ms
- Command latency p99: < 200ms
- Sustained throughput: > 50 queries/sec
- Zero crashes in 1-hour test

**Implementation Checklist**:
- [ ] Create performance test scripts
- [ ] Run performance benchmarks
- [ ] Profile code for bottlenecks
- [ ] Optimize critical paths
- [ ] Document performance characteristics

**Deliverables**:
- Complete test suite passing
- Integration tests passing
- Example scripts working
- Performance benchmarks documented

---

### Phase 5: Documentation and Polish (Week 5)

#### Tasks

**5.1 API Documentation** (`docs/API.md`)

Complete API reference for all tools:

For each tool, document:
- **Name**: Tool identifier
- **Description**: What it does
- **Required Role**: Who can use it
- **Input Schema**: Parameters and types
- **Output Schema**: Response format
- **Example**: Sample tool call and response
- **Errors**: Possible error conditions

**Tools to Document** (32 tools total):
- All control tools (11)
- All monitoring tools (8)
- All mission utility tools (4)
- All simulation control tools (4)
- All system/admin tools (5)

**5.2 Integration Guide** (`docs/INTEGRATION.md`)

Write comprehensive integration guide:

**Sections**:
1. **Installation**: How to install the server
2. **Configuration**: Server configuration options
3. **Starting the Server**: Command-line usage
4. **Connecting Agents**: How MCP clients connect
5. **Role Assignment**: How to assign agent roles
6. **Flight Initialization**: Setting up a flight
7. **Common Workflows**: Standard usage patterns
8. **Multi-Agent Coordination**: Patterns for crew coordination
9. **Error Handling**: Dealing with errors
10. **Troubleshooting**: Common issues and solutions

**5.3 Troubleshooting Guide** (`docs/TROUBLESHOOTING.md`)

Document common issues:

**Issues to Cover**:
- JSBSim installation failures
- Aircraft model not loading
- Simulation instability
- Permission denied errors
- Autopilot not engaging
- Navigation errors
- Performance issues
- Connection problems

For each issue:
- Symptoms
- Possible causes
- Solutions
- Prevention

**5.4 README Enhancement**

Update main README with:
- Project overview and motivation
- Key features highlighted
- Quick start guide
- Installation instructions
- Basic usage example
- Links to detailed docs
- Contributing guidelines
- License information

**5.5 Code Quality Polish**

**Tasks**:
- [ ] Run linter (pylint, flake8)
- [ ] Format code (black)
- [ ] Type hints completion (mypy check)
- [ ] Docstring completion (all public methods)
- [ ] Remove debug print statements
- [ ] Remove commented-out code
- [ ] Update copyright headers
- [ ] Review and improve variable names

**5.6 Packaging Preparation**

**Tasks**:
- [ ] Finalize `pyproject.toml`
- [ ] Finalize `requirements.txt`
- [ ] Create `setup.py` for pip installation
- [ ] Add `MANIFEST.in` for data files
- [ ] Bundle aircraft model files
- [ ] Create distribution package
- [ ] Test installation from package

**Deliverables**:
- Complete API documentation
- Integration guide
- Troubleshooting guide
- Polished README
- Clean, documented code
- Installable package

---

### Phase 6: Advanced Features (Week 6 - Optional)

#### Tasks

**6.1 Wind Model Enhancements**

- [ ] Implement winds aloft (varying by altitude)
- [ ] Add wind shear simulation
- [ ] Add turbulence models (light, moderate, severe)
- [ ] Add gust simulation

**6.2 Aircraft Systems Simulation**

- [ ] Engine failures
- [ ] Fuel system modeling
- [ ] Hydraulic system failures
- [ ] Electrical system failures
- [ ] Pressurization system

**6.3 Environment Enhancements**

- [ ] Time of day simulation
- [ ] Weather conditions (clouds, rain, icing)
- [ ] Atmospheric density variations
- [ ] Magnetic variation by location

**6.4 Advanced Autopilot Modes**

- [ ] ILS approach mode
- [ ] VNAV (vertical navigation)
- [ ] Holding pattern mode
- [ ] Autoland capability

**6.5 Telemetry Streaming**

- [ ] WebSocket interface for real-time telemetry
- [ ] Telemetry recording to file
- [ ] Playback mode for recorded flights

**Deliverables** (if implemented):
- Advanced features working and tested
- Documentation updated
- Examples demonstrating new capabilities

---

## Testing Strategy

### Unit Testing
- **Framework**: pytest
- **Coverage Target**: >85%
- **Approach**: Test each module in isolation
- **Mock**: JSBSim for lightweight tests where appropriate

### Integration Testing
- **Approach**: End-to-end scenarios with real JSBSim
- **Scenarios**: 5+ realistic mission scenarios
- **Validation**: Compare results to expected behavior

### Performance Testing
- **Load Testing**: Simulate multiple concurrent agents
- **Latency Testing**: Measure response times
- **Stability Testing**: Long-duration runs
- **Tools**: pytest-benchmark, memory_profiler

### Validation Testing
- **Flight Dynamics**: Compare to published aircraft performance
- **Navigation**: Verify calculations against known solutions
- **Airdrop**: Validate ballistic calculations

---

## Deployment Strategy

### Development Deployment
- Local installation via pip install -e .
- Virtual environment management
- Development mode with debug logging

### Production Deployment
- Package distribution via PyPI (optional)
- Docker container with all dependencies
- Kubernetes deployment (optional, for scale)

### Supported Platforms
- Linux (Ubuntu 20.04+, Debian 11+)
- macOS (10.15+)
- Windows (10+) - secondary priority

---

## Risk Management

### Technical Risks

**Risk: JSBSim Python bindings instability**
- **Mitigation**: Extensive testing, error handling, fallback to subprocess calls
- **Owner**: Developer

**Risk: Performance degradation with multiple agents**
- **Mitigation**: Implement caching, rate limiting, profiling
- **Owner**: Developer

**Risk: Simulation instability**
- **Mitigation**: Command validation, rate limiting, extensive testing
- **Owner**: Developer

### Schedule Risks

**Risk: Underestimating navigation math complexity**
- **Mitigation**: Use proven libraries (geopy), allocate buffer time
- **Owner**: Project Manager

**Risk: MCP integration issues**
- **Mitigation**: Study existing MCP servers, start with simple examples
- **Owner**: Developer

---

## Success Criteria

### Functional Requirements
- ✅ All 32 MCP tools implemented and working
- ✅ Role-based access control enforced
- ✅ C-130 aircraft model operational
- ✅ Autopilot modes functional
- ✅ Navigation and mission utilities working

### Quality Requirements
- ✅ >85% unit test coverage
- ✅ All integration tests passing
- ✅ No known critical bugs
- ✅ Clean code (linter passing)
- ✅ Complete documentation

### Performance Requirements
- ✅ Query latency p99 < 100ms
- ✅ Sustained throughput > 50 queries/sec
- ✅ 1-hour stability test passing
- ✅ Support 10+ concurrent agents

### Usability Requirements
- ✅ Installation time < 15 minutes
- ✅ Integration time < 4 hours
- ✅ Example scripts all working
- ✅ Clear error messages

---

## Milestones and Timeline

| Milestone | Target Date | Deliverables |
|-----------|-------------|--------------|
| M0: Environment Ready | Week 1, Day 2 | Dev environment, JSBSim working |
| M1: Core Simulator Working | Week 1, Day 5 | JSBSim wrapper, telemetry, basic controls |
| M2: Navigation Complete | Week 2, Day 5 | Nav system, flight plans, autopilot |
| M3: MCP Server Complete | Week 3, Day 5 | All tools implemented, RBAC working |
| M4: Testing Complete | Week 4, Day 5 | All tests passing, examples working |
| M5: Documentation Complete | Week 5, Day 3 | All docs written, code polished |
| M6: Release Ready | Week 5, Day 5 | Package ready for deployment |

---

## Resource Requirements

### Personnel
- 1 Software Developer (full-time, 5-6 weeks)
- 1 Technical Reviewer (part-time, 2-4 hours/week)
- 1 Aviation SME (consultant, 4 hours total for validation)

### Hardware
- Development workstation (standard specs adequate)
- CI/CD server (optional, for automated testing)

### Software
- Python 3.9+
- JSBSim (open source)
- MCP SDK (open source)
- Supporting libraries (all open source)
- No commercial licenses required

### Documentation Tools
- Markdown editors
- Diagram tools (for architecture diagrams)
- API documentation generator (Sphinx or similar)

---

## Dependencies

### External Dependencies
- JSBSim Python package
- MCP SDK
- NumPy
- Geopy
- Python-dateutil

### Internal Dependencies
- None (standalone project)

### Upstream Dependencies
- JSBSim project (for bug fixes, updates)
- MCP protocol specification

---

## Communication Plan

### Status Updates
- Daily: Progress notes in project log
- Weekly: Summary report to stakeholders
- Milestone: Formal milestone review

### Issue Tracking
- GitHub Issues for bug tracking
- GitHub Projects for task management
- GitHub Discussions for design decisions

### Documentation
- In-code documentation (docstrings)
- Markdown documentation in `/docs`
- GitHub Wiki for additional resources

---

## Maintenance and Support

### Post-Release Support
- Bug fixes: Priority based on severity
- Feature requests: Evaluated and prioritized
- Security updates: Immediate response

### Version Control
- Semantic versioning (MAJOR.MINOR.PATCH)
- Changelog maintained
- Tagged releases in Git

### Upgrade Path
- JSBSim updates monitored
- MCP protocol updates tracked
- Backward compatibility maintained where possible

---

## Appendices

### Appendix A: JSBSim Property Reference

Key JSBSim properties to use:

**Position**:
- `position/lat-geod-deg`
- `position/long-gc-deg`
- `position/h-sl-ft`
- `position/h-agl-ft`

**Attitude**:
- `attitude/pitch-rad`
- `attitude/roll-rad`
- `attitude/psi-deg` (heading)

**Velocities**:
- `velocities/vc-kts` (calibrated airspeed)
- `velocities/vtrue-kts` (true airspeed)
- `velocities/vg-kts` (ground speed)

**Controls**:
- `fcs/throttle-cmd-norm[n]` (engine n throttle, 0-1)
- `fcs/elevator-cmd-norm` (-1 to 1)
- `fcs/aileron-cmd-norm` (-1 to 1)
- `fcs/rudder-cmd-norm` (-1 to 1)

**Environment**:
- `atmosphere/wind-north-fps`
- `atmosphere/wind-east-fps`
- `atmosphere/wind-down-fps`

(See JSBSim documentation for complete property tree)

### Appendix B: C-130 Performance Data

Reference specifications for validation:

- **Max Speed**: 366 kts
- **Cruise Speed**: 292 kts
- **Stall Speed**: 100 kts (flaps down)
- **Service Ceiling**: 28,000 ft
- **Rate of Climb**: 1,830 ft/min
- **Range**: 2,050 nm
- **Engines**: 4x Allison T56 turboprops

### Appendix C: Coordinate System Conventions

- **Latitude**: -90° (South) to +90° (North)
- **Longitude**: -180° (West) to +180° (East)
- **Altitude**: Feet MSL (Mean Sea Level) unless otherwise specified
- **Heading**: 0° = North, 90° = East, 180° = South, 270° = West
- **Wind Direction**: Direction FROM which wind is blowing

### Appendix D: MCP Tool Naming Conventions

- Control actions: `set_*` (e.g., `set_heading`)
- Queries: `get_*` (e.g., `get_position`)
- Calculations: `calculate_*` (e.g., `calculate_drop_point`)
- Validation: `check_*` (e.g., `check_drop_safety`)

---

**Document Version**: 1.0  
**Last Updated**: 2025-11-15  
**Next Review**: At M3 (Week 3, Day 5)  
**Status**: Ready for Implementation

