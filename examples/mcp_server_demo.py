#!/usr/bin/env python3
"""
MCP Server Demo

Demonstrates how to use the Flight Simulator MCP server with different roles.
This shows how AI agents with different roles can interact with the simulator.
"""

import sys
sys.path.insert(0, '../src')

# Note: This is a demonstration of how the MCP server would be used.
# In actual usage, MCP clients would connect via stdio or HTTP transport.

from flight_simulator_mcp.access_control import check_permission, ROLE_PERMISSIONS


def demo_permissions():
    """Demonstrate the permission system."""
    print("="*70)
    print("  FLIGHT SIMULATOR MCP SERVER - PERMISSION DEMO")
    print("="*70)
    print()
    
    # Test different roles
    roles = ["pilot", "copilot", "flight_engineer", "loadmaster", "system"]
    tools = [
        "set_throttle",
        "set_elevator",
        "get_telemetry",
        "get_position",
        "advance_simulation"
    ]
    
    print("Permission Matrix:")
    print("-" * 70)
    print(f"{'Role':<20} | {'Tool':<25} | {'Allowed':<10}")
    print("-" * 70)
    
    for role in roles:
        for tool in tools:
            allowed = check_permission(role, tool)
            status = "✅ YES" if allowed else "❌ NO"
            print(f"{role:<20} | {tool:<25} | {status:<10}")
        print("-" * 70)
    
    print()
    print("Role Capabilities Summary:")
    print("-" * 70)
    for role in roles:
        permissions = ROLE_PERMISSIONS.get(role, [])
        print(f"\n{role.upper()}:")
        for perm in permissions:
            print(f"  • {perm}")
    print()


def demo_mcp_tools():
    """Demonstrate the available MCP tools."""
    print("="*70)
    print("  AVAILABLE MCP TOOLS")
    print("="*70)
    print()
    
    print("CONTROL TOOLS (Pilot/Co-pilot only):")
    print("-" * 70)
    control_tools = [
        ("set_throttle", "Set engine throttle position (0.0-1.0)"),
        ("set_elevator", "Set elevator position for pitch control (-1.0 to 1.0)"),
        ("set_aileron", "Set aileron position for roll control (-1.0 to 1.0)"),
        ("set_rudder", "Set rudder position for yaw control (-1.0 to 1.0)"),
        ("set_flaps", "Set flap position (0.0-1.0)"),
        ("set_wind", "Set wind conditions (north/east components in knots)"),
        ("advance_simulation", "Advance simulation by specified seconds"),
        ("reset_simulation", "Reset simulation with new aircraft/conditions"),
    ]
    
    for tool, desc in control_tools:
        print(f"  {tool:<25} - {desc}")
    
    print()
    print("MONITORING TOOLS (All roles):")
    print("-" * 70)
    monitoring_tools = [
        ("get_position", "Get current lat/lon/altitude"),
        ("get_attitude", "Get current pitch/roll/heading"),
        ("get_airspeed", "Get indicated/true/ground speed"),
        ("get_telemetry", "Get complete aircraft state"),
        ("get_engines", "Get engine status for all engines"),
        ("get_fuel", "Get fuel status"),
    ]
    
    for tool, desc in monitoring_tools:
        print(f"  {tool:<25} - {desc}")
    
    print()


def demo_usage_scenario():
    """Demonstrate a typical usage scenario."""
    print("="*70)
    print("  TYPICAL USAGE SCENARIO")
    print("="*70)
    print()
    
    print("Scenario: Multi-agent airdrop mission")
    print("-" * 70)
    print()
    
    print("1. PILOT initializes the mission:")
    print("   → reset_simulation(aircraft_model='C130', altitude_msl=10000)")
    print("   → set_throttle(engine=0, throttle=0.75)")
    print("   → set_throttle(engine=1, throttle=0.75)")
    print("   → set_throttle(engine=2, throttle=0.75)")
    print("   → set_throttle(engine=3, throttle=0.75)")
    print()
    
    print("2. FLIGHT ENGINEER monitors systems:")
    print("   → get_engines() - Check all 4 engines")
    print("   → get_fuel() - Monitor fuel state")
    print("   → get_telemetry() - Full system status")
    print()
    
    print("3. NAVIGATOR checks position:")
    print("   → get_position() - Current lat/lon/alt")
    print("   → get_attitude() - Current heading")
    print()
    
    print("4. PILOT advances to drop zone:")
    print("   → advance_simulation(seconds=60)")
    print("   → set_elevator(position=-0.1) - Begin descent")
    print()
    
    print("5. LOADMASTER monitors approach:")
    print("   → get_position() - Check altitude AGL")
    print("   → get_airspeed() - Verify drop speed")
    print()
    
    print("6. CO-PILOT compensates for wind:")
    print("   → set_wind(wind_north_kts=0, wind_east_kts=-20)")
    print("   → set_aileron(position=0.05) - Slight correction")
    print()
    
    print("✅ Mission demonstrates role-based access control:")
    print("   • Pilots command the aircraft")
    print("   • Crew members monitor different aspects")
    print("   • Each role has appropriate permissions")
    print()


def demo_server_startup():
    """Show how to start the MCP server."""
    print("="*70)
    print("  STARTING THE MCP SERVER")
    print("="*70)
    print()
    
    print("Method 1: Direct execution (stdio transport)")
    print("-" * 70)
    print("$ python -m flight_simulator_mcp.server")
    print()
    print("This starts the server using stdio transport, suitable for:")
    print("  • Claude Desktop integration")
    print("  • Local MCP clients")
    print("  • Development and testing")
    print()
    
    print("Method 2: Using MCP CLI (recommended)")
    print("-" * 70)
    print("$ uv run mcp dev src/flight_simulator_mcp/server.py")
    print()
    print("This starts the server with the MCP Inspector for:")
    print("  • Interactive testing")
    print("  • Tool exploration")
    print("  • Debugging")
    print()
    
    print("Method 3: Install in Claude Desktop")
    print("-" * 70)
    print("$ uv run mcp install src/flight_simulator_mcp/server.py \\")
    print("    --name 'Flight Simulator'")
    print()
    print("This installs the server in Claude Desktop configuration.")
    print()


def main():
    """Run all demonstrations."""
    demo_permissions()
    print("\n")
    demo_mcp_tools()
    print("\n")
    demo_usage_scenario()
    print("\n")
    demo_server_startup()
    
    print("="*70)
    print("  NEXT STEPS")
    print("="*70)
    print()
    print("1. Start the MCP server:")
    print("   $ cd src && python -m flight_simulator_mcp.server")
    print()
    print("2. Connect with an MCP client (e.g., Claude Desktop)")
    print()
    print("3. Try calling tools with different roles:")
    print("   • As pilot: set_throttle, set_elevator, etc.")
    print("   • As flight_engineer: get_telemetry, get_engines, etc.")
    print()
    print("4. Build multi-agent scenarios with crew coordination!")
    print()


if __name__ == "__main__":
    main()

