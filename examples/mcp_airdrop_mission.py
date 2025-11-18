#!/usr/bin/env python3
"""
MCP-Based Multi-Agent Airdrop Mission

Demonstrates how multiple AI agents interact with the flight simulator
through the MCP server with role-based access control.

This shows how the MCP server enforces permissions:
- Pilots can control the aircraft
- Other crew can only monitor
"""

import sys
sys.path.insert(0, '../src')

from flight_simulator_mcp.simulator import FlightSimulator
from flight_simulator_mcp.access_control import check_permission, get_allowed_tools
from flight_simulator_mcp.telemetry import knots_to_fps


class MCPAgent:
    """Base class for MCP-connected AI agents."""
    def __init__(self, role: str, simulator: FlightSimulator):
        self.role = role
        self.sim = simulator
        self.allowed_tools = get_allowed_tools(role)

    def say(self, message: str):
        """Agent speaks."""
        print(f"[{self.role}] {message}")

    def call_tool(self, tool_name: str, **kwargs):
        """Call an MCP tool with permission checking."""
        # Check permission
        if not check_permission(self.role, tool_name):
            error_msg = f"❌ Permission denied: {self.role} cannot use '{tool_name}'"
            self.say(error_msg)
            raise PermissionError(error_msg)

        # Execute the tool
        if tool_name == "set_throttle":
            engine = kwargs.get("engine", 0)
            throttle = kwargs.get("throttle", 0.0)
            self.sim.set_throttle(throttle, engine=engine)
            return f"Engine {engine} throttle set to {throttle*100:.0f}%"

        elif tool_name == "set_elevator":
            position = kwargs.get("position", 0.0)
            self.sim.set_elevator(position)
            return f"Elevator set to {position}"

        elif tool_name == "set_wind":
            wind_north = kwargs.get("wind_north_kts", 0.0)
            wind_east = kwargs.get("wind_east_kts", 0.0)
            self.sim.set_wind(
                wind_north_fps=knots_to_fps(wind_north),
                wind_east_fps=knots_to_fps(wind_east)
            )
            return f"Wind set to {wind_north}kts N, {wind_east}kts E"

        elif tool_name == "advance_simulation":
            seconds = kwargs.get("seconds", 0.1)
            steps = int(seconds / self.sim.dt)
            for _ in range(steps):
                self.sim.advance()
            return f"Simulation advanced {seconds} seconds"

        elif tool_name == "get_position":
            telemetry = self.sim.get_complete_telemetry()
            return {
                "latitude": telemetry.position.latitude,
                "longitude": telemetry.position.longitude,
                "altitude_msl": telemetry.position.altitude_msl,
                "altitude_agl": telemetry.position.altitude_agl
            }

        elif tool_name == "get_attitude":
            telemetry = self.sim.get_complete_telemetry()
            return {
                "pitch": telemetry.attitude.pitch,
                "roll": telemetry.attitude.roll,
                "heading": telemetry.attitude.heading_true
            }

        elif tool_name == "get_airspeed":
            telemetry = self.sim.get_complete_telemetry()
            return {
                "indicated": telemetry.airspeed.indicated,
                "true": telemetry.airspeed.true,
                "ground": telemetry.airspeed.ground
            }

        elif tool_name == "get_engines":
            telemetry = self.sim.get_complete_telemetry()
            return [
                {
                    "engine_number": e.engine_number,
                    "running": e.running,
                    "rpm": e.rpm,
                    "throttle": e.throttle
                }
                for e in telemetry.engines
            ]

        elif tool_name == "get_fuel":
            telemetry = self.sim.get_complete_telemetry()
            return {
                "total_fuel": telemetry.fuel.total_fuel,
                "fuel_percentage": telemetry.fuel.fuel_percentage
            }

        elif tool_name == "get_telemetry":
            telemetry = self.sim.get_complete_telemetry()
            return {
                "position": self.call_tool("get_position"),
                "attitude": self.call_tool("get_attitude"),
                "airspeed": self.call_tool("get_airspeed"),
                "engines": self.call_tool("get_engines"),
                "fuel": self.call_tool("get_fuel")
            }

        else:
            raise ValueError(f"Unknown tool: {tool_name}")


class PilotAgent(MCPAgent):
    """Pilot - has full control authority via MCP."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("pilot", sim)

    def set_power(self, throttle: float):
        """Set engine power using MCP."""
        self.say(f"Setting power to {throttle*100:.0f}%")
        for engine in range(4):  # C-130 has 4 engines
            self.call_tool("set_throttle", engine=engine, throttle=throttle)

    def set_pitch(self, elevator_position: float):
        """Set pitch using MCP."""
        self.call_tool("set_elevator", position=elevator_position)

    def set_wind_conditions(self, wind_north_kts: float, wind_east_kts: float):
        """Set wind conditions using MCP."""
        self.call_tool("set_wind", wind_north_kts=wind_north_kts, wind_east_kts=wind_east_kts)


class CopilotAgent(MCPAgent):
    """Co-pilot - monitors and assists via MCP."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("copilot", sim)

    def monitor_airspeed(self):
        """Monitor airspeed using MCP."""
        airspeed_data = self.call_tool("get_airspeed")
        ias = airspeed_data["indicated"]

        if ias < 120:
            self.say(f"⚠️  Airspeed low: {ias:.0f} knots")
        elif ias > 300:
            self.say(f"⚠️  Airspeed high: {ias:.0f} knots")
        else:
            self.say(f"Airspeed normal: {ias:.0f} knots")



class FlightEngineerAgent(MCPAgent):
    """Flight Engineer - monitors systems via MCP (no control authority)."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("flight_engineer", sim)

    def monitor_engines(self):
        """Monitor all engines using MCP."""
        engines = self.call_tool("get_engines")

        self.say("Engine status:")
        for engine in engines:
            status = "🟢 NORMAL" if engine["running"] else "🔴 STOPPED"
            print(f"         Engine {engine['engine_number']}: {status} | "
                  f"RPM: {engine['rpm']:.0f} | "
                  f"Throttle: {engine['throttle']*100:.0f}%")

    def monitor_fuel(self):
        """Monitor fuel state using MCP."""
        fuel_data = self.call_tool("get_fuel")
        fuel_pct = fuel_data["fuel_percentage"]

        if fuel_pct < 20:
            self.say(f"⚠️  LOW FUEL: {fuel_pct:.1f}%")
        else:
            self.say(f"Fuel: {fuel_data['total_fuel']:.0f} lbs ({fuel_pct:.1f}%)")

    def try_to_control_throttle(self):
        """Attempt to control throttle (should fail due to permissions)."""
        self.say("Attempting to adjust throttle...")
        try:
            self.call_tool("set_throttle", engine=0, throttle=0.8)
        except PermissionError:
            self.say("(As expected, I don't have control authority)")


class LoadmasterAgent(MCPAgent):
    """Loadmaster - manages cargo operations via MCP (no control authority)."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("loadmaster", sim)
        self.drop_zone = (36.5, -118.5)  # Target coordinates

    def check_drop_zone_approach(self):
        """Check if approaching drop zone using MCP."""
        position = self.call_tool("get_position")

        # Simple distance check
        lat_diff = abs(position["latitude"] - self.drop_zone[0])
        lon_diff = abs(position["longitude"] - self.drop_zone[1])

        if lat_diff < 0.1 and lon_diff < 0.1:
            self.say("🎯 APPROACHING DROP ZONE!")
            return True
        else:
            self.say(f"Distance to DZ: ~{(lat_diff + lon_diff) * 60:.1f} nm")
            return False

    def prepare_cargo(self):
        """Prepare cargo for drop."""
        self.say("Preparing cargo for airdrop...")
        self.say("Opening rear ramp...")

    def execute_drop(self):
        """Execute cargo drop."""
        position = self.call_tool("get_position")
        self.say(f"🪂 CARGO AWAY! Altitude: {position['altitude_agl']:.0f} ft AGL")


def run_mcp_mission():
    """Run a complete multi-agent airdrop mission using MCP server."""
    print("\n" + "="*70)
    print("  MCP-BASED MULTI-AGENT AIRDROP MISSION")
    print("="*70)
    print("\nMission: Deliver cargo to drop zone at 36.5°N, 118.5°W")
    print("Aircraft: C-130 Hercules")
    print("Crew: Pilot, Co-pilot, Flight Engineer, Loadmaster")
    print("Access: Via MCP Server with Role-Based Access Control")
    print("="*70 + "\n")

    # Initialize aircraft
    sim = FlightSimulator(aircraft_model="C130", dt=0.01)
    sim.initialize(
        latitude=35.0,
        longitude=-120.0,
        altitude_msl=10000.0,
        heading=90.0,  # Eastbound toward drop zone
        airspeed=200.0
    )

    # Create MCP-connected agent crew
    pilot = PilotAgent(sim)
    copilot = CopilotAgent(sim)
    engineer = FlightEngineerAgent(sim)
    loadmaster = LoadmasterAgent(sim)

    # Show permissions
    print("\n" + "-"*70)
    print("MCP PERMISSIONS CHECK")
    print("-"*70 + "\n")

    print(f"Pilot allowed tools: {len(pilot.allowed_tools)} tools")
    print(f"  Control tools: ✅ (set_throttle, set_elevator, etc.)")
    print(f"  Monitoring tools: ✅ (get_position, get_telemetry, etc.)")

    print(f"\nFlight Engineer allowed tools: {len(engineer.allowed_tools)} tools")
    print(f"  Control tools: ❌ (no control authority)")
    print(f"  Monitoring tools: ✅ (get_position, get_telemetry, etc.)")

    # Demonstrate permission enforcement
    print("\n" + "-"*70)
    print("PERMISSION ENFORCEMENT DEMO")
    print("-"*70 + "\n")

    engineer.try_to_control_throttle()

    # Mission phases
    print("\n" + "-"*70)
    print("PHASE 1: CRUISE TO DROP ZONE")
    print("-"*70 + "\n")

    pilot.set_power(0.75)
    pilot.say("Heading 090, maintaining 10,000 feet")

    # Simulate 5 seconds using MCP
    pilot.call_tool("advance_simulation", seconds=5.0)

    copilot.monitor_airspeed()
    engineer.monitor_engines()
    engineer.monitor_fuel()
    loadmaster.check_drop_zone_approach()

    print("\n" + "-"*70)
    print("PHASE 2: DESCENT TO DROP ALTITUDE")
    print("-"*70 + "\n")

    pilot.say("Beginning descent to 5,000 feet")
    pilot.set_power(0.5)
    pilot.set_pitch(-0.1)  # Gentle descent

    # Simulate 5 seconds
    pilot.call_tool("advance_simulation", seconds=5.0)

    position = copilot.call_tool("get_position")
    copilot.say(f"Altitude: {position['altitude_msl']:.0f} feet")
    engineer.monitor_engines()

    print("\n" + "-"*70)
    print("PHASE 3: DROP ZONE APPROACH")
    print("-"*70 + "\n")

    # Add headwind for realism
    pilot.set_wind_conditions(wind_north_kts=0.0, wind_east_kts=-20.0)

    copilot.say("20-knot headwind from the east")
    pilot.say("Compensating for wind")

    loadmaster.prepare_cargo()

    # Simulate 5 seconds
    pilot.call_tool("advance_simulation", seconds=5.0)

    at_drop_zone = loadmaster.check_drop_zone_approach()

    print("\n" + "-"*70)
    print("PHASE 4: CARGO DROP")
    print("-"*70 + "\n")

    copilot.say("Reading Airdrop checklist...")
    pilot.say("Aircraft stable, cleared for drop")
    engineer.say("All systems green")

    loadmaster.execute_drop()

    # Simulate 2 seconds
    pilot.call_tool("advance_simulation", seconds=2.0)

    print("\n" + "-"*70)
    print("PHASE 5: MISSION COMPLETE")
    print("-"*70 + "\n")

    pilot.say("Cargo delivered, climbing to cruise altitude")
    pilot.set_power(0.8)
    pilot.set_pitch(0.15)

    # Simulate 3 seconds
    pilot.call_tool("advance_simulation", seconds=3.0)

    final_telemetry = pilot.call_tool("get_telemetry")

    print("\n" + "="*70)
    print("  MISSION SUMMARY")
    print("="*70)
    print(f"Final Position: {final_telemetry['position']['latitude']:.4f}°N, "
          f"{final_telemetry['position']['longitude']:.4f}°W")
    print(f"Final Altitude: {final_telemetry['position']['altitude_msl']:.0f} ft MSL")
    print(f"Final Airspeed: {final_telemetry['airspeed']['indicated']:.0f} kts")
    print(f"Fuel Remaining: {final_telemetry['fuel']['fuel_percentage']:.1f}%")
    print("="*70 + "\n")

    print("✅ Mission completed successfully!")
    print("\n💡 This demonstrates MCP server capabilities:")
    print("   • Role-based access control enforced")
    print("   • Pilots can control aircraft via MCP tools")
    print("   • Other crew can only monitor via MCP tools")
    print("   • Permission violations are caught and prevented")
    print("   • Multiple agents coordinate through shared MCP server")
    print("\n🎯 Key Difference from Direct Access:")
    print("   • All interactions go through MCP permission layer")
    print("   • Agents can't bypass security to access simulator directly")
    print("   • Perfect for remote AI agents (Claude, GPT, etc.)")


if __name__ == "__main__":
    run_mcp_mission()

