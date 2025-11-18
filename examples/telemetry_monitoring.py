#!/usr/bin/env python3
"""
Telemetry Monitoring Example

Demonstrates real-time telemetry monitoring and data logging
during a simulated flight.
"""

import sys
import json
from datetime import datetime
sys.path.insert(0, '../src')

from flight_simulator_mcp.simulator import FlightSimulator


def telemetry_to_dict(telemetry):
    """Convert telemetry object to dictionary for logging."""
    return {
        'timestamp': telemetry.timestamp,
        'position': {
            'latitude': telemetry.position.latitude,
            'longitude': telemetry.position.longitude,
            'altitude_msl': telemetry.position.altitude_msl,
            'altitude_agl': telemetry.position.altitude_agl,
        },
        'attitude': {
            'pitch': telemetry.attitude.pitch,
            'roll': telemetry.attitude.roll,
            'heading': telemetry.attitude.heading_true,
        },
        'airspeed': {
            'indicated': telemetry.airspeed.indicated,
            'true': telemetry.airspeed.true,
            'ground': telemetry.airspeed.ground,
        },
        'engines': [
            {
                'number': e.engine_number,
                'throttle': e.throttle,
                'rpm': e.rpm,
                'fuel_flow': e.fuel_flow,
                'running': e.running,
            }
            for e in telemetry.engines
        ],
        'fuel': {
            'total': telemetry.fuel.total_fuel,
            'percentage': telemetry.fuel.fuel_percentage,
        },
        'environment': {
            'wind_speed': telemetry.environment.wind_speed,
            'wind_direction': telemetry.environment.wind_direction,
            'temperature': telemetry.environment.temperature,
        }
    }


def monitor_flight(duration_seconds=30, log_interval=1.0):
    """
    Monitor a flight and log telemetry data.
    
    Args:
        duration_seconds: How long to simulate (seconds)
        log_interval: How often to log telemetry (seconds)
    """
    print(f"\n{'='*70}")
    print(f"  TELEMETRY MONITORING - {duration_seconds}s Flight")
    print(f"{'='*70}\n")
    
    # Initialize aircraft
    sim = FlightSimulator(aircraft_model="c172p", dt=0.01)
    sim.initialize(
        latitude=37.7749,  # San Francisco
        longitude=-122.4194,
        altitude_msl=3000.0,
        heading=180.0,
        airspeed=110.0
    )
    
    # Set cruise power
    sim.set_throttle(0.7)
    
    # Data log
    telemetry_log = []
    
    # Simulation loop
    steps_per_log = int(log_interval / sim.dt)
    total_steps = int(duration_seconds / sim.dt)
    
    print(f"📊 Logging telemetry every {log_interval}s for {duration_seconds}s")
    print(f"   Total simulation steps: {total_steps}")
    print(f"   Time step: {sim.dt}s\n")
    
    for step in range(total_steps):
        # Advance simulation
        sim.advance()
        
        # Log telemetry at intervals
        if step % steps_per_log == 0:
            telemetry = sim.get_complete_telemetry()
            telemetry_log.append(telemetry_to_dict(telemetry))
            
            # Print summary
            print(f"⏱️  T+{telemetry.timestamp:6.1f}s | "
                  f"Alt: {telemetry.position.altitude_msl:6.0f} ft | "
                  f"IAS: {telemetry.airspeed.indicated:5.1f} kts | "
                  f"Hdg: {telemetry.attitude.heading_true:5.1f}° | "
                  f"Fuel: {telemetry.fuel.fuel_percentage:4.1f}%")
    
    # Save log to file
    log_filename = f"flight_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(log_filename, 'w') as f:
        json.dump(telemetry_log, f, indent=2)
    
    print(f"\n✅ Flight complete!")
    print(f"📁 Telemetry log saved to: {log_filename}")
    print(f"📊 Logged {len(telemetry_log)} telemetry snapshots")
    
    # Summary statistics
    final_telemetry = sim.get_complete_telemetry()
    initial_telemetry = telemetry_log[0]
    
    print(f"\n{'='*70}")
    print("  FLIGHT SUMMARY")
    print(f"{'='*70}")
    print(f"Duration: {final_telemetry['timestamp']:.1f}s")
    print(f"Distance traveled: ~{final_telemetry['airspeed']['ground'] * duration_seconds / 3600:.2f} nm")
    print(f"Fuel consumed: {initial_telemetry['fuel']['total'] - final_telemetry['fuel']['total']:.1f} lbs")
    print(f"Average airspeed: {sum(t['airspeed']['indicated'] for t in telemetry_log) / len(telemetry_log):.1f} kts")
    
    return telemetry_log


def compare_aircraft_performance():
    """Compare performance between different aircraft."""
    print(f"\n{'='*70}")
    print("  AIRCRAFT PERFORMANCE COMPARISON")
    print(f"{'='*70}\n")
    
    aircraft_models = ["c172p", "C130"]
    results = {}
    
    for model in aircraft_models:
        print(f"\n🛩️  Testing {model}...")
        
        sim = FlightSimulator(aircraft_model=model, dt=0.01)
        sim.initialize(
            latitude=40.0,
            longitude=-100.0,
            altitude_msl=5000.0,
            heading=0.0,
            airspeed=150.0 if model == "C130" else 100.0
        )
        
        # Full throttle on all engines
        if model == "C130":
            for i in range(4):
                sim.set_throttle(1.0, engine=i)
        else:
            sim.set_throttle(1.0)
        
        # Run for 10 seconds
        for _ in range(1000):
            sim.advance()
        
        telemetry = sim.get_complete_telemetry()
        
        results[model] = {
            'engines': len(telemetry.engines),
            'final_airspeed': telemetry.airspeed.true,
            'altitude_change': telemetry.position.altitude_msl - 5000.0,
            'total_power': sum(e.throttle * e.rpm for e in telemetry.engines),
        }
        
        print(f"   Engines: {results[model]['engines']}")
        print(f"   Final airspeed: {results[model]['final_airspeed']:.1f} kts")
        print(f"   Altitude change: {results[model]['altitude_change']:+.0f} ft")
    
    print(f"\n{'='*70}")
    print("  COMPARISON COMPLETE")
    print(f"{'='*70}\n")
    
    return results


if __name__ == "__main__":
    print("\n" + "📊 "*20)
    print("  TELEMETRY MONITORING EXAMPLES")
    print("📊 "*20)
    
    # Example 1: Monitor a 30-second flight
    telemetry_log = monitor_flight(duration_seconds=30, log_interval=2.0)
    
    input("\n\nPress Enter to continue to performance comparison...")
    
    # Example 2: Compare aircraft
    performance = compare_aircraft_performance()
    
    print("\n✅ All examples complete!")

