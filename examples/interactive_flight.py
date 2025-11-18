#!/usr/bin/env python3
"""
Interactive Flight Simulator - Control the C-130 via MCP Server

This script provides an interactive command-line interface to control
the aircraft through the MCP server with role-based access control.
"""

import sys
sys.path.insert(0, '../src')

from flight_simulator_mcp.simulator import FlightSimulator
from flight_simulator_mcp.access_control import get_allowed_tools


class InteractiveMCPSession:
    """Interactive MCP session for controlling the flight simulator."""
    
    def __init__(self, role="pilot"):
        self.role = role
        self.sim = FlightSimulator(aircraft_model="C130", dt=0.01)
        self.allowed_tools = get_allowed_tools(role)
        
        # Initialize aircraft
        print(f"\n🛩️  Initializing C-130 Hercules...")
        self.sim.initialize(
            latitude=35.0,
            longitude=-120.0,
            altitude_msl=10000.0,
            heading=90.0,
            airspeed=200.0
        )
        print(f"✅ Aircraft initialized at 35.0°N, 120.0°W, 10,000 ft MSL")
        print(f"   Heading: 090° (East), Airspeed: 200 kts\n")
        
    def show_status(self):
        """Show current aircraft status."""
        telemetry = self.sim.get_complete_telemetry()
        
        print("\n" + "="*60)
        print("  AIRCRAFT STATUS")
        print("="*60)
        print(f"Position:  {telemetry.position.latitude:.4f}°N, {telemetry.position.longitude:.4f}°W")
        print(f"Altitude:  {telemetry.position.altitude_msl:.0f} ft MSL ({telemetry.position.altitude_agl:.0f} ft AGL)")
        print(f"Heading:   {telemetry.attitude.heading_true:.0f}°")
        print(f"Pitch:     {telemetry.attitude.pitch:.1f}°")
        print(f"Roll:      {telemetry.attitude.roll:.1f}°")
        print(f"Airspeed:  {telemetry.airspeed.indicated:.0f} kts IAS ({telemetry.airspeed.true:.0f} kts TAS)")
        print(f"Fuel:      {telemetry.fuel.fuel_percentage:.1f}% ({telemetry.fuel.total_fuel:.0f} lbs)")
        print(f"Flaps:     {telemetry.configuration.flaps_position:.0f}°")
        print(f"Gear:      {telemetry.configuration.gear_position.upper()}")
        print("="*60 + "\n")
    
    def show_help(self):
        """Show available commands."""
        print("\n" + "="*60)
        print(f"  INTERACTIVE FLIGHT CONTROLS (Role: {self.role.upper()})")
        print("="*60)
        print("\nFlight Controls:")
        print("  throttle <0-1>     - Set throttle (0=idle, 1=full)")
        print("  pitch <-1 to 1>    - Set elevator (-1=nose down, 1=nose up)")
        print("  roll <-1 to 1>     - Set aileron (-1=left, 1=right)")
        print("  yaw <-1 to 1>      - Set rudder (-1=left, 1=right)")
        print("  flaps <0-1>        - Set flaps (0=up, 1=full)")
        print("  wind <north> <east> - Set wind (knots)")
        
        print("\nSimulation:")
        print("  step <seconds>     - Advance simulation")
        print("  reset              - Reset aircraft to initial state")
        
        print("\nInformation:")
        print("  status             - Show aircraft status")
        print("  position           - Show position")
        print("  engines            - Show engine status")
        print("  fuel               - Show fuel status")
        
        print("\nOther:")
        print("  help               - Show this help")
        print("  quit               - Exit")
        print("="*60 + "\n")
    
    def run(self):
        """Run the interactive session."""
        print("\n" + "="*60)
        print("  🛩️  INTERACTIVE FLIGHT SIMULATOR")
        print("  MCP Server with Role-Based Access Control")
        print("="*60)
        print(f"\nYour role: {self.role.upper()}")
        print(f"Allowed tools: {len(self.allowed_tools)}")
        print("\nType 'help' for commands, 'quit' to exit\n")
        
        self.show_status()
        
        while True:
            try:
                cmd = input(f"[{self.role}]> ").strip().lower()
                
                if not cmd:
                    continue
                
                parts = cmd.split()
                command = parts[0]
                
                if command == "quit" or command == "exit":
                    print("\n✈️  Safe travels!\n")
                    break
                
                elif command == "help":
                    self.show_help()
                
                elif command == "status":
                    self.show_status()
                
                elif command == "position":
                    telemetry = self.sim.get_complete_telemetry()
                    print(f"\nPosition: {telemetry.position.latitude:.4f}°N, {telemetry.position.longitude:.4f}°W")
                    print(f"Altitude: {telemetry.position.altitude_msl:.0f} ft MSL\n")
                
                elif command == "engines":
                    telemetry = self.sim.get_complete_telemetry()
                    print("\nEngine Status:")
                    for engine in telemetry.engines:
                        status = "🟢 RUNNING" if engine.running else "🔴 STOPPED"
                        print(f"  Engine {engine.engine_number}: {status} | RPM: {engine.rpm:.0f} | Throttle: {engine.throttle*100:.0f}%")
                    print()
                
                elif command == "fuel":
                    telemetry = self.sim.get_complete_telemetry()
                    print(f"\nFuel: {telemetry.fuel.total_fuel:.0f} lbs ({telemetry.fuel.fuel_percentage:.1f}%)\n")
                
                elif command == "throttle" and len(parts) == 2:
                    if "set_throttle" not in self.allowed_tools:
                        print(f"❌ Permission denied: {self.role} cannot control throttle\n")
                    else:
                        value = float(parts[1])
                        for i in range(4):
                            self.sim.set_throttle(value, engine=i)
                        print(f"✅ Throttle set to {value*100:.0f}%\n")
                
                elif command == "pitch" and len(parts) == 2:
                    if "set_elevator" not in self.allowed_tools:
                        print(f"❌ Permission denied: {self.role} cannot control elevator\n")
                    else:
                        value = float(parts[1])
                        self.sim.set_elevator(value)
                        print(f"✅ Elevator set to {value:.2f}\n")
                
                elif command == "step" and len(parts) == 2:
                    if "advance_simulation" not in self.allowed_tools:
                        print(f"❌ Permission denied: {self.role} cannot advance simulation\n")
                    else:
                        seconds = float(parts[1])
                        # Advance in small steps using the default dt
                        steps = int(seconds / self.sim.dt)
                        for _ in range(steps):
                            self.sim.advance()
                        print(f"✅ Advanced {seconds} seconds\n")
                        self.show_status()
                
                else:
                    print(f"❌ Unknown command or invalid syntax: {cmd}")
                    print("   Type 'help' for available commands\n")
            
            except KeyboardInterrupt:
                print("\n\n✈️  Safe travels!\n")
                break
            except Exception as e:
                print(f"❌ Error: {e}\n")


if __name__ == "__main__":
    import sys
    
    # Allow role selection
    role = "pilot"
    if len(sys.argv) > 1:
        role = sys.argv[1].lower()
    
    session = InteractiveMCPSession(role=role)
    session.run()

