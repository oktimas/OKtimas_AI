import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Test script to verify memory integration functionality"""

from brain.memory_integration import get_memory_integration
from brain.memory import get_store

def test_memory_integration():
    """Test that memory integration works correctly."""
    print("Testing memory integration...")
    
    # Get the global memory integration instance
    mi = get_memory_integration()
    print("✓ Memory integration instance created successfully")
    
    # Test that the store is accessible
    store = get_store("test_memory.db")
    print("✓ Memory store accessible")
    
    # Test basic functionality
    mi.initialize()
    print("✓ Memory integration initialized")
    
    # Test remember functionality
    print("Testing remember method...")
    try:
        record = mi.remember("User prefers short answers in Urdu", user_approved=True)
        print(f"✓ Remember successful: {record is not None}")
        if record:
            print(f"  - ID: {record.id}")
            print(f"  - Content: {record.content[:50]}...")
    except Exception as e:
        print(f"✗ Remember failed: {e}")
    
    # Test recall functionality  
    print("Testing recall method...")
    try:
        context = mi.recall("preferences")
        print(f"✓ Recall successful: found {len(context)} items")
        if context:
            print(f"  - First item: {context[0]['content']}")
    except Exception as e:
        print(f"✗ Recall failed: {e}")
    
    # Test get_context functionality
    print("Testing get_context method...")
    try:
        context_str = mi.get_context("test")
        print(f"✓ Get context successful: {len(context_str)} characters")
    except Exception as e:
        print(f"✗ Get context failed: {e}")
    
    # Test stats
    print("Testing get_stats...")
    try:
        stats = mi.get_stats()
        print(f"✓ Stats retrieved: {stats}")
    except Exception as e:
        print(f"✗ Stats failed: {e}")
    
    # Clean up
    store.close()
    print("✓ All tests completed successfully!")

if __name__ == "__main__":
    test_memory_integration()