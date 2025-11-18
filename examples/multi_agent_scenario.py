#!/usr/bin/env python3
"""
Multi-Agent Mission Scenario

Demonstrates how multiple AI agents (Pilot, Co-pilot, Flight Engineer, Loadmaster)
would interact with the flight simulator during a cargo airdrop mission.

This shows the CURRENT capabilities - no MCP server needed yet.
"""

import sys
sys.path.insert(0, '../src')

from flight_simulator_mcp.simulator import FlightSimulator
from flight_simulator_mcp.telemetry import knots_to_fps


class Agent:
    """Base class for AI agents."""
    def __init__(self, role: str):
        self.role = role
    
    def say(self, message: str):
        """Agent speaks."""
        print(f"[{self.role}] {message}")


class PilotAgent(Agent):
    """Pilot - has full control authority."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("PILOT")
        self.sim = sim
    
    def set_heading(self, heading: float):
        """Command heading change."""
        self.say(f"Setting heading to {heading}°")
        # In real implementation, would use autopilot
        # For now, just acknowledge
    
    def set_altitude(self, altitude: float):
        """Command altitude change."""
        self.say(f"Climbing to {altitude} feet")
    
    def set_power(self, throttle: float):
        """Set engine power."""
        self.say(f"Setting power to {throttle*100:.0f}%")
        for engine in range(4):  # C-130 has 4 engines
            self.sim.set_throttle(throttle, engine=engine)


class CopilotAgent(Agent):
    """Co-pilot - monitors and assists."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("CO-PILOT")
        self.sim = sim
    
    def monitor_airspeed(self):
        """Monitor airspeed and call out issues."""
        telemetry = self.sim.get_complete_telemetry()
        ias = telemetry.airspeed.indicated
        
        if ias < 120:
            self.say(f"⚠️  Airspeed low: {ias:.0f} knots")
        elif ias > 300:
            self.say(f"⚠️  Airspeed high: {ias:.0f} knots")
        else:
            self.say(f"Airspeed normal: {ias:.0f} knots")
    
    def read_checklist(self, checklist_name: str):
        """Read checklist items."""
        self.say(f"Reading {checklist_name} checklist...")


class FlightEngineerAgent(Agent):
    """Flight Engineer - monitors systems."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("FLIGHT ENGINEER")
        self.sim = sim
    
    def monitor_engines(self):
        """Monitor all engines."""
        telemetry = self.sim.get_complete_telemetry()
        
        self.say("Engine status:")
        for engine in telemetry.engines:
            status = "🟢 NORMAL" if engine.running else "🔴 STOPPED"
            print(f"         Engine {engine.engine_number}: {status} | "
                  f"RPM: {engine.rpm:.0f} | "
                  f"Throttle: {engine.throttle*100:.0f}%")
    
    def monitor_fuel(self):
        """Monitor fuel state."""
        telemetry = self.sim.get_complete_telemetry()
        fuel_pct = telemetry.fuel.fuel_percentage
        
        if fuel_pct < 20:
            self.say(f"⚠️  LOW FUEL: {fuel_pct:.1f}%")
        else:
            self.say(f"Fuel: {telemetry.fuel.total_fuel:.0f} lbs ({fuel_pct:.1f}%)")


class LoadmasterAgent(Agent):
    """Loadmaster - manages cargo operations."""
    def __init__(self, sim: FlightSimulator):
        super().__init__("LOADMASTER")
        self.sim = sim
        self.drop_zone = (36.5, -118.5)  # Target coordinates
    
    def check_drop_zone_approach(self):
        """Check if approaching drop zone."""
        telemetry = self.sim.get_complete_telemetry()
        
        # Simple distance check (would use haversine in real implementation)
        lat_diff = abs(telemetry.position.latitude - self.drop_zone[0])
        lon_diff = abs(telemetry.position.longitude - self.drop_zone[1])
        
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
        telemetry = self.sim.get_complete_telemetry()
        self.say(f"🪂 CARGO AWAY! Altitude: {telemetry.position.altitude_agl:.0f} ft AGL")


def run_mission():
    """Run a complete multi-agent airdrop mission."""
    print("\n" + "="*70)
    print("  MULTI-AGENT AIRDROP MISSION SIMULATION")
    print("="*70)
    print("\nMission: Deliver cargo to drop zone at 36.5°N, 118.5°W")
    print("Aircraft: C-130 Hercules")
    print("Crew: Pilot, Co-pilot, Flight Engineer, Loadmaster")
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
    
    # Create agent crew
    pilot = PilotAgent(sim)
    copilot = CopilotAgent(sim)
    engineer = FlightEngineerAgent(sim)
    loadmaster = LoadmasterAgent(sim)
    
    # Mission phases
    print("\n" + "-"*70)
    print("PHASE 1: CRUISE TO DROP ZONE")
    print("-"*70 + "\n")
    
    pilot.set_power(0.75)
    pilot.set_heading(90.0)
    
    # Simulate 5 seconds
    for _ in range(500):
        sim.advance()
    
    copilot.monitor_airspeed()
    engineer.monitor_engines()
    engineer.monitor_fuel()
    loadmaster.check_drop_zone_approach()
    
    print("\n" + "-"*70)
    print("PHASE 2: DESCENT TO DROP ALTITUDE")
    print("-"*70 + "\n")
    
    pilot.say("Beginning descent to 5,000 feet")
    pilot.set_power(0.5)
    sim.set_elevator(-0.1)  # Gentle descent
    
    # Simulate 5 seconds
    for _ in range(500):
        sim.advance()
    
    telemetry = sim.get_complete_telemetry()
    copilot.say(f"Altitude: {telemetry.position.altitude_msl:.0f} feet")
    engineer.monitor_engines()
    
    print("\n" + "-"*70)
    print("PHASE 3: DROP ZONE APPROACH")
    print("-"*70 + "\n")
    
    # Add headwind for realism
    wind_speed_fps = knots_to_fps(20.0)
    sim.set_wind(wind_north_fps=0.0, wind_east_fps=-wind_speed_fps)
    
    copilot.say("20-knot headwind from the east")
    pilot.say("Compensating for wind")
    
    loadmaster.prepare_cargo()
    
    # Simulate 5 seconds
    for _ in range(500):
        sim.advance()
    
    at_drop_zone = loadmaster.check_drop_zone_approach()
    
    print("\n" + "-"*70)
    print("PHASE 4: CARGO DROP")
    print("-"*70 + "\n")
    
    copilot.read_checklist("Airdrop")
    pilot.say("Aircraft stable, cleared for drop")
    engineer.say("All systems green")
    
    loadmaster.execute_drop()
    
    # Simulate 2 seconds
    for _ in range(200):
        sim.advance()
    
    print("\n" + "-"*70)
    print("PHASE 5: MISSION COMPLETE")
    print("-"*70 + "\n")
    
    pilot.say("Cargo delivered, climbing to cruise altitude")
    pilot.set_power(0.8)
    sim.set_elevator(0.15)
    
    # Simulate 3 seconds
    for _ in range(300):
        sim.advance()
    
    final_telemetry = sim.get_complete_telemetry()
    
    print("\n" + "="*70)
    print("  MISSION SUMMARY")
    print("="*70)
    print(f"Final Position: {final_telemetry.position.latitude:.4f}°N, "
          f"{final_telemetry.position.longitude:.4f}°W")
    print(f"Final Altitude: {final_telemetry.position.altitude_msl:.0f} ft MSL")
    print(f"Final Airspeed: {final_telemetry.airspeed.indicated:.0f} kts")
    print(f"Fuel Remaining: {final_telemetry.fuel.fuel_percentage:.1f}%")
    print(f"Mission Time: {final_telemetry.timestamp:.1f} seconds")
    print("="*70 + "\n")
    
    print("✅ Mission completed successfully!")
    print("\n💡 This demonstrates how multiple AI agents can:")
    print("   • Share access to the same simulator")
    print("   • Monitor different aspects of the flight")
    print("   • Coordinate actions during complex missions")
    print("   • Execute role-specific tasks")
    print("\n🚀 Next: Add MCP server for remote agent access!")


if __name__ == "__main__":
    run_mission()

