"""
Tests for MCP Server Integration

Tests the MCP server tools and access control.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from flight_simulator_mcp.access_control import (
    check_permission,
    get_allowed_tools,
    format_permission_error,
    ROLE_PERMISSIONS
)


class TestAccessControl:
    """Test role-based access control."""
    
    def test_pilot_has_full_control(self):
        """Pilot should have access to all control tools."""
        assert check_permission("pilot", "set_throttle")
        assert check_permission("pilot", "set_elevator")
        assert check_permission("pilot", "set_aileron")
        assert check_permission("pilot", "set_rudder")
        assert check_permission("pilot", "advance_simulation")
        assert check_permission("pilot", "reset_simulation")
    
    def test_pilot_has_monitoring_access(self):
        """Pilot should have access to all monitoring tools."""
        assert check_permission("pilot", "get_position")
        assert check_permission("pilot", "get_telemetry")
        assert check_permission("pilot", "get_engines")
        assert check_permission("pilot", "get_fuel")
    
    def test_copilot_same_as_pilot(self):
        """Co-pilot should have same permissions as pilot."""
        pilot_tools = get_allowed_tools("pilot")
        copilot_tools = get_allowed_tools("copilot")
        assert pilot_tools == copilot_tools
    
    def test_flight_engineer_no_control(self):
        """Flight engineer should not have control authority."""
        assert not check_permission("flight_engineer", "set_throttle")
        assert not check_permission("flight_engineer", "set_elevator")
        assert not check_permission("flight_engineer", "advance_simulation")
    
    def test_flight_engineer_has_monitoring(self):
        """Flight engineer should have monitoring access."""
        assert check_permission("flight_engineer", "get_position")
        assert check_permission("flight_engineer", "get_telemetry")
        assert check_permission("flight_engineer", "get_engines")
        assert check_permission("flight_engineer", "get_fuel")
    
    def test_loadmaster_no_control(self):
        """Loadmaster should not have control authority."""
        assert not check_permission("loadmaster", "set_throttle")
        assert not check_permission("loadmaster", "set_elevator")
    
    def test_loadmaster_has_monitoring(self):
        """Loadmaster should have monitoring access."""
        assert check_permission("loadmaster", "get_position")
        assert check_permission("loadmaster", "get_telemetry")
    
    def test_system_has_full_access(self):
        """System role should have access to everything."""
        assert check_permission("system", "set_throttle")
        assert check_permission("system", "get_telemetry")
        assert check_permission("system", "anything_at_all")
        assert check_permission("system", "made_up_tool")
    
    def test_wildcard_patterns(self):
        """Test wildcard pattern matching."""
        # get_* pattern should match all get_ tools
        assert check_permission("flight_engineer", "get_position")
        assert check_permission("flight_engineer", "get_telemetry")
        assert check_permission("flight_engineer", "get_anything")
        
        # But not set_ tools
        assert not check_permission("flight_engineer", "set_throttle")
    
    def test_unknown_role_defaults_restrictive(self):
        """Unknown roles should have no permissions."""
        # Empty role should default to flight_engineer
        assert not check_permission("", "set_throttle")
        assert check_permission("", "get_telemetry")
    
    def test_case_insensitive_roles(self):
        """Roles should be case-insensitive."""
        assert check_permission("PILOT", "set_throttle")
        assert check_permission("Pilot", "set_throttle")
        assert check_permission("pilot", "set_throttle")
    
    def test_permission_error_formatting(self):
        """Test error message formatting."""
        error = format_permission_error("flight_engineer", "set_throttle")
        assert "flight_engineer" in error
        assert "set_throttle" in error
        assert "Permission denied" in error


class TestRolePermissions:
    """Test the ROLE_PERMISSIONS configuration."""
    
    def test_all_roles_defined(self):
        """All expected roles should be defined."""
        expected_roles = ["pilot", "copilot", "flight_engineer", "loadmaster", "navigator", "system"]
        for role in expected_roles:
            assert role in ROLE_PERMISSIONS
    
    def test_pilot_permissions_complete(self):
        """Pilot should have comprehensive permissions."""
        pilot_perms = ROLE_PERMISSIONS["pilot"]
        
        # Should have specific control tools
        assert "set_throttle" in pilot_perms
        assert "set_elevator" in pilot_perms
        assert "set_aileron" in pilot_perms
        assert "set_rudder" in pilot_perms
        
        # Should have wildcard patterns
        assert "get_*" in pilot_perms
        assert "calculate_*" in pilot_perms
    
    def test_flight_engineer_monitoring_only(self):
        """Flight engineer should only have monitoring permissions."""
        fe_perms = ROLE_PERMISSIONS["flight_engineer"]
        
        # Should have wildcard patterns for monitoring
        assert "get_*" in fe_perms
        assert "calculate_*" in fe_perms
        
        # Should NOT have control tools
        assert "set_throttle" not in fe_perms
        assert "set_elevator" not in fe_perms
    
    def test_system_has_wildcard(self):
        """System role should have full wildcard access."""
        system_perms = ROLE_PERMISSIONS["system"]
        assert "*" in system_perms


class TestGetAllowedTools:
    """Test the get_allowed_tools function."""
    
    def test_get_pilot_tools(self):
        """Should return pilot's allowed tools."""
        tools = get_allowed_tools("pilot")
        assert isinstance(tools, list)
        assert len(tools) > 0
        assert "set_throttle" in tools
    
    def test_get_unknown_role_tools(self):
        """Should return empty list for unknown role."""
        tools = get_allowed_tools("unknown_role")
        assert tools == []
    
    def test_case_insensitive(self):
        """Should work with different cases."""
        tools1 = get_allowed_tools("pilot")
        tools2 = get_allowed_tools("PILOT")
        tools3 = get_allowed_tools("Pilot")
        assert tools1 == tools2 == tools3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

