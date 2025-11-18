"""
Role-Based Access Control for Flight Simulator MCP Server.

Implements permission checking for different crew roles:
- Pilot/Co-pilot: Full control authority
- Flight Engineer: Monitoring and calculations only
- Loadmaster: Monitoring and mission calculations
- Navigator: Monitoring and navigation calculations
- System: Full access (orchestrator role)
"""

from typing import List, Optional


# Permission matrix defining what each role can do
ROLE_PERMISSIONS = {
    "pilot": [
        # Control tools (full authority)
        "set_throttle",
        "set_elevator",
        "set_aileron",
        "set_rudder",
        "set_flaps",
        "set_gear",
        "set_brakes",
        "set_wind",
        "advance_simulation",
        "reset_simulation",
        # Monitoring tools
        "get_*",  # All get_ tools
        # Calculation tools
        "calculate_*",  # All calculate_ tools
    ],
    "copilot": [
        # Same as pilot - full control authority
        "set_throttle",
        "set_elevator",
        "set_aileron",
        "set_rudder",
        "set_flaps",
        "set_gear",
        "set_brakes",
        "set_wind",
        "advance_simulation",
        "reset_simulation",
        "get_*",
        "calculate_*",
    ],
    "flight_engineer": [
        # Monitoring only - no control authority
        "get_*",
        "calculate_*",
    ],
    "loadmaster": [
        # Monitoring and mission calculations
        "get_*",
        "calculate_*",
    ],
    "navigator": [
        # Monitoring and navigation calculations
        "get_*",
        "calculate_*",
    ],
    "system": [
        # Orchestrator role - full access to everything
        "*",
    ],
}


def check_permission(role: str, tool_name: str) -> bool:
    """
    Check if a role has permission to use a specific tool.
    
    Args:
        role: The role of the agent (pilot, copilot, flight_engineer, etc.)
        tool_name: The name of the tool being called
        
    Returns:
        True if the role has permission, False otherwise
        
    Examples:
        >>> check_permission("pilot", "set_throttle")
        True
        >>> check_permission("flight_engineer", "set_throttle")
        False
        >>> check_permission("flight_engineer", "get_telemetry")
        True
        >>> check_permission("system", "anything")
        True
    """
    # Default to flight_engineer if role not specified (most restrictive)
    if not role:
        role = "flight_engineer"
    
    # Normalize role to lowercase
    role = role.lower()
    
    # Get allowed tools for this role
    allowed_tools = ROLE_PERMISSIONS.get(role, [])
    
    # Check for full access (system role)
    if "*" in allowed_tools:
        return True
    
    # Check exact match
    if tool_name in allowed_tools:
        return True
    
    # Check wildcard patterns (e.g., "get_*", "calculate_*")
    for pattern in allowed_tools:
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            if tool_name.startswith(prefix):
                return True
    
    return False


def get_role_from_context(context: Optional[dict] = None) -> str:
    """
    Extract agent role from MCP call context/metadata.
    
    Args:
        context: MCP request context containing metadata
        
    Returns:
        Role string (defaults to "flight_engineer" if not found)
        
    Note:
        In MCP, role information can come from:
        - Request metadata
        - Client initialization parameters
        - Custom headers
        
        This implementation looks for role in common locations.
    """
    if not context:
        return "flight_engineer"
    
    # Try to extract role from various possible locations
    # MCP clients may pass role in different ways
    
    # Check direct role field
    if "role" in context:
        return str(context["role"])
    
    # Check metadata
    if "meta" in context and isinstance(context["meta"], dict):
        if "role" in context["meta"]:
            return str(context["meta"]["role"])
    
    # Check _meta field (MCP convention)
    if "_meta" in context and isinstance(context["_meta"], dict):
        if "role" in context["_meta"]:
            return str(context["_meta"]["role"])
    
    # Default to most restrictive role
    return "flight_engineer"


def get_allowed_tools(role: str) -> List[str]:
    """
    Get list of all tools allowed for a specific role.
    
    Args:
        role: The role to check
        
    Returns:
        List of allowed tool names (may include wildcards)
    """
    role = role.lower()
    return ROLE_PERMISSIONS.get(role, [])


def format_permission_error(role: str, tool_name: str) -> str:
    """
    Format a user-friendly permission denied error message.
    
    Args:
        role: The role that was denied
        tool_name: The tool that was attempted
        
    Returns:
        Formatted error message
    """
    return (
        f"Permission denied: Role '{role}' is not authorized to use tool '{tool_name}'. "
        f"This tool requires pilot or co-pilot authority."
    )

