"""
JSBSim Flight Simulator MCP Server

A Model Context Protocol server wrapping the JSBSim flight dynamics engine
for multi-agent aviation simulations.
"""

__version__ = "0.1.0"
__author__ = "Flight Simulator MCP Team"

from .simulator import FlightSimulator
from .telemetry import (
    PositionData,
    AttitudeData,
    AirspeedData,
    CompleteTelemetry,
)

__all__ = [
    "FlightSimulator",
    "PositionData",
    "AttitudeData",
    "AirspeedData",
    "CompleteTelemetry",
]

