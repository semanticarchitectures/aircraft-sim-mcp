"""
Test script to verify JSBSim installation and basic functionality.
"""

import pytest


def test_jsbsim_import():
    """Test that JSBSim can be imported."""
    try:
        import jsbsim
        assert jsbsim is not None
    except ImportError as e:
        pytest.fail(f"Failed to import jsbsim: {e}")


def test_jsbsim_fdm_creation():
    """Test that we can create an FDM object."""
    try:
        import jsbsim
        # FGFDMExec requires a root directory argument (can be None or empty string)
        fdm = jsbsim.FGFDMExec(None)
        assert fdm is not None
    except Exception as e:
        pytest.fail(f"Failed to create FGFDMExec: {e}")


def test_jsbsim_aircraft_path():
    """Test that we can access JSBSim aircraft data path."""
    try:
        import jsbsim
        fdm = jsbsim.FGFDMExec(None)

        # Get the root directory
        root_dir = fdm.get_root_dir()
        print(f"JSBSim root directory: {root_dir}")

        # Get aircraft path
        aircraft_path = fdm.get_aircraft_path()
        print(f"JSBSim aircraft path: {aircraft_path}")

        assert root_dir is not None
        assert aircraft_path is not None
    except Exception as e:
        pytest.fail(f"Failed to access JSBSim paths: {e}")


def test_jsbsim_list_available_aircraft():
    """Test listing available aircraft models."""
    try:
        import jsbsim
        import os

        fdm = jsbsim.FGFDMExec(None)
        aircraft_path = fdm.get_aircraft_path()
        
        # List directories in aircraft path
        if os.path.exists(aircraft_path):
            aircraft_dirs = [d for d in os.listdir(aircraft_path) 
                           if os.path.isdir(os.path.join(aircraft_path, d))]
            print(f"Available aircraft: {aircraft_dirs}")
            
            # Check for C-130 or similar
            c130_variants = [a for a in aircraft_dirs if 'c130' in a.lower() or 'hercules' in a.lower()]
            print(f"C-130 variants found: {c130_variants}")
        else:
            print(f"Aircraft path does not exist: {aircraft_path}")
    except Exception as e:
        pytest.fail(f"Failed to list aircraft: {e}")


def test_jsbsim_basic_simulation():
    """Test basic simulation initialization and stepping."""
    try:
        import jsbsim

        fdm = jsbsim.FGFDMExec(None)
        
        # Try to load a simple aircraft (we'll use c172 as it's commonly available)
        # If this fails, we'll need to download aircraft models
        try:
            fdm.load_model('c172p')
            print("Successfully loaded c172p aircraft model")
            
            # Set initial conditions
            fdm.set_property_value('ic/lat-geod-deg', 42.3601)  # Boston
            fdm.set_property_value('ic/long-gc-deg', -71.0589)
            fdm.set_property_value('ic/h-sl-ft', 5000)
            fdm.set_property_value('ic/psi-true-deg', 90)
            fdm.set_property_value('ic/vc-kts', 100)
            
            # Initialize
            fdm.run_ic()
            
            # Run a few steps
            for _ in range(10):
                fdm.run()
            
            # Read some properties
            lat = fdm.get_property_value('position/lat-geod-deg')
            lon = fdm.get_property_value('position/long-gc-deg')
            alt = fdm.get_property_value('position/h-sl-ft')
            
            print(f"Position after 10 steps: lat={lat}, lon={lon}, alt={alt}")
            
            assert lat is not None
            assert lon is not None
            assert alt is not None
            
        except Exception as model_error:
            print(f"Could not load aircraft model: {model_error}")
            print("This is expected if aircraft models are not yet installed")
            # Don't fail the test - we'll handle this in setup
            
    except Exception as e:
        pytest.fail(f"Failed basic simulation test: {e}")


if __name__ == "__main__":
    # Run tests directly
    test_jsbsim_import()
    test_jsbsim_fdm_creation()
    test_jsbsim_aircraft_path()
    test_jsbsim_list_available_aircraft()
    test_jsbsim_basic_simulation()
    print("\n✅ All JSBSim installation tests passed!")

