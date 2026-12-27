import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Simple test to verify memory integration basic functionality"""

from brain.memory_integration import get_memory_integration

# Test basic import and instance creation
print("Testing basic memory integration...")

try:
    # Get the global instance
    mi = get_memory_integration()
    print("✓ Memory integration instance created successfully")
    
    # Check that it has the expected methods
    methods_to_check = ['initialize', 'remember', 'recall', 'get_context', 'correct', 'forget', 'get_stats', 'export']
    for method in methods_to_check:
        if hasattr(mi, method):
            print(f"✓ {method} method exists")
        else:
            print(f"✗ {method} method missing")
            
    print("✓ Basic memory integration verification complete!")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()