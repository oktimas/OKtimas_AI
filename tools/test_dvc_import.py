#!/usr/bin/env python
"""DVC Import Verification Script

Verifies that the DVC layer import functionality works correctly.
"""

import sys
sys.path.insert(0, '.')

from brain import dvc_layer as dvc

def test_dvc_check():
    """Test DVC check command."""
    result = dvc.handle_dvc_command('dvc check')
    assert 'DVC LAYER' in result, f"DVC check failed: {result}"
    print('✅ DVC check: PASSED')

def test_dvc_status():
    """Test DVC status command."""
    result = dvc.handle_dvc_command('dvc status')
    print('ℹ️ DVC status:', result[:100] if result else 'No output')

def test_dvc_import():
    """Test DVC import functionality."""
    result = dvc.handle_dvc_command('dvc import')
    print('ℹ️ DVC import:', result[:100] if result else 'No output')

if __name__ == '__main__':
    print('=== DVC Import Verification ===')
    test_dvc_check()
    test_dvc_status()
    test_dvc_import()
    print('=== All tests completed ===')