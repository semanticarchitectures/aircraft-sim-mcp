#!/usr/bin/env python3
"""
Basic Flight Demonstration

Shows how to use the FlightSimulator to:
1. Initialize an aircraft
2. Control throttle and flight controls
3. Monitor telemetry
4. Simulate a simple flight scenario
"""

import sys
import time
sys.path.insert(0, '../src')

from flight_simulator_mcp.simulator import FlightSimulator
from flight_simulator_mcp.telemetry import fps_to_knots, knots_to_fps


def print_telemetry(sim: FlightSimulator, label: str = ""):
    """Print current aircraft telemetry."""
    telemetry = sim.get_complete_telemetry()
    
    print(f"\n{'='*60}")
    if label:
        print(f"  {label}")
        print(f"{'='*60}")
    
    print(f"⏱️  Time: {telemetry.timestamp:.1f}s")
    print(f"\n📍 Position:")
    print(f"   Lat/Lon: {telemetry.position.latitude:.4f}°, {telemetry.position.longitude:.4f}°")
    print(f"   Altitude: {telemetry.position.altitude_msl:.0f} ft MSL ({telemetry.position.altitude_agl:.0f} ft AGL)")
    
    print(f"\n✈️  Attitude:")
    print(f"   Heading: {telemetry.attitude.heading_true:.1f}°")
    print(f"   Pitch: {telemetry.attitude.pitch:.1f}°")
    print(f"   Roll: {telemetry.attitude.roll:.1f}°")
    
    print(f"\n🌬️  Airspeed:")
    print(f"   Indicated: {telemetry.airspeed.indicated:.1f} kts")
    print(f"   True: {telemetry.airspeed.true:.1f} kts")
    print(f"   Ground: {telemetry.airspeed.ground:.1f} kts")
    
    print(f"\n🔧 Engines:")
    for engine in telemetry.engines:
        status = "🟢 Running" if engine.running else "🔴 Stopped"
        print(f"   Engine {engine.engine_number}: {status}")
        print(f"      Throttle: {engine.throttle*100:.0f}%")
        print(f"      RPM: {engine.rpm:.0f}")
        print(f"      Fuel Flow: {engine.fuel_flow:.1f} lbs/hr")
    
    print(f"\n⛽ Fuel:")
    print(f"   Total: {telemetry.fuel.total_fuel:.1f} lbs ({telemetry.fuel.fuel_percentage:.1f}%)")
    
    print(f"\n🌡️  Environment:")
    print(f"   Wind: {telemetry.environment.wind_speed:.1f} kts from {telemetry.environment.wind_direction:.0f}°")
    print(f"   Temperature: {telemetry.environment.temperature:.1f}°C")
    print(f"   Pressure: {telemetry.environment.pressure:.2f} inHg")


def demo_cessna_takeoff():
    """Demonstrate a Cessna 172 takeoff sequence."""
    print("\n" + "="*60)
    print("  CESSNA 172 TAKEOFF DEMONSTRATION")
    print("="*60)
    
    # Initialize Cessna 172 on the ground at Boston Logan
    sim = FlightSimulator(aircraft_model="c172p", dt=0.01)
    sim.initialize(
        latitude=42.3656,
        longitude=-71.0096,
        altitude_msl=20.0,  # Ground level at Boston
        heading=90.0,  # Runway 9
        airspeed=0.0  # Stationary
    )
    
    print_telemetry(sim, "Initial State - On the Ground")
    
    # Engine startup and taxi
    print("\n🔧 Starting engine and taxiing...")
    sim.set_throttle(0.3)  # 30% throttle for taxi
    
    # Simulate 5 seconds of taxi
    for _ in range(500):  # 5 seconds at 0.01s timestep
        sim.advance()
    
    print_telemetry(sim, "After 5s Taxi")
    
    # Takeoff roll
    print("\n🛫 Full throttle for takeoff!")
    sim.set_throttle(1.0)  # Full throttle
    
    # Simulate takeoff roll (about 10 seconds)
    for i in range(1000):
        sim.advance()
        
        # Check airspeed every second
        if i % 100 == 0:
            airspeed = sim.get_airspeed()
            print(f"   Takeoff roll: {airspeed.indicated:.1f} kts")
            
            # Rotate at 55 knots
            if airspeed.indicated > 55 and i > 500:
                print("   🎯 Rotation speed! Pulling back on yoke...")
                sim.set_elevator(0.2)  # Gentle pitch up
                break
    
    # Climb
    print("\n⬆️  Climbing...")
    for _ in range(500):  # 5 more seconds
        sim.advance()
    
    print_telemetry(sim, "After Takeoff - Climbing")
    
    return sim


def demo_c130_cruise():
    """Demonstrate C-130 in cruise flight."""
    print("\n" + "="*60)
    print("  C-130 HERCULES CRUISE FLIGHT DEMONSTRATION")
    print("="*60)
    
    # Initialize C-130 in cruise
    sim = FlightSimulator(aircraft_model="C130", dt=0.01)
    sim.initialize(
        latitude=35.0,
        longitude=-120.0,
        altitude_msl=15000.0,  # 15,000 ft
        heading=270.0,  # Westbound
        airspeed=250.0  # 250 knots cruise
    )
    
    print_telemetry(sim, "C-130 in Cruise")
    
    # Set cruise power (all 4 engines)
    print("\n🔧 Setting cruise power on all engines...")
    for engine in range(4):
        sim.set_throttle(0.75, engine=engine)
    
    # Add some wind
    print("🌬️  Adding 30-knot headwind...")
    # Wind from west (270°) = wind_east component
    wind_speed_fps = knots_to_fps(30.0)
    sim.set_wind(wind_north_fps=0.0, wind_east_fps=wind_speed_fps)
    
    # Simulate 10 seconds of flight
    for _ in range(1000):
        sim.advance()
    
    print_telemetry(sim, "After 10s in Cruise with Headwind")
    
    # Bank turn
    print("\n🔄 Executing 30° bank turn to heading 180°...")
    sim.set_aileron(0.3)  # Right bank
    sim.set_rudder(0.1)   # Coordinated turn
    
    for _ in range(500):
        sim.advance()
    
    # Level out
    sim.set_aileron(0.0)
    sim.set_rudder(0.0)
    
    print_telemetry(sim, "After Turn")
    
    return sim


if __name__ == "__main__":
    print("\n" + "🛩️ "*20)
    print("  FLIGHT SIMULATOR DEMONSTRATION")
    print("🛩️ "*20)
    
    # Demo 1: Cessna takeoff
    cessna_sim = demo_cessna_takeoff()
    
    input("\n\nPress Enter to continue to C-130 demo...")
    
    # Demo 2: C-130 cruise
    c130_sim = demo_c130_cruise()
    
    print("\n" + "="*60)
    print("  DEMONSTRATION COMPLETE")
    print("="*60)
    print("\n✅ Both simulations completed successfully!")
    print("\nThe simulator is ready for:")
    print("  • Multi-agent mission simulations")
    print("  • Autopilot development")
    print("  • Navigation and waypoint following")
    print("  • Airdrop mission planning")
    print("  • MCP server integration")

