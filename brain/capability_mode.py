"""
OKTIMAS 100% CAPABILITY MODE — Global capability flag system
Enables maximum power mode across all modules: unlimited steps, retries, agents, tools
"""
import os
from enum import Enum


class CapabilityLevel(Enum):
    """Capability levels for OKTIMAS"""
    RESTRICTED = "restricted"     # Limited steps, retries, agents
    STANDARD = "standard"         # Default limits
    FULL_POWER = "full_power"     # 100% capability - unlimited everything
    GOD_MODE = "god_mode"         # 100% + experimental/unsafe features


# Global capability state
_CURRENT_LEVEL = None
_INITIALIZED = False


def get_capability_level() -> CapabilityLevel:
    """Get the current capability level (reads from env on first call)"""
    global _CURRENT_LEVEL, _INITIALIZED
    if not _INITIALIZED:
        _initialize()
    return _CURRENT_LEVEL


def _initialize():
    """Initialize from environment variable"""
    global _CURRENT_LEVEL, _INITIALIZED
    env_level = os.environ.get("OKTIMAS_CAPABILITY", "full_power").lower()
    try:
        _CURRENT_LEVEL = CapabilityLevel(env_level)
    except ValueError:
        _CURRENT_LEVEL = CapabilityLevel.FULL_POWER
    _INITIALIZED = True


def set_capability_level(level: CapabilityLevel):
    """Set capability level at runtime"""
    global _CURRENT_LEVEL
    _CURRENT_LEVEL = level
    os.environ["OKTIMAS_CAPABILITY"] = level.value


def is_full_power() -> bool:
    """Check if running in 100% capability mode"""
    return get_capability_level() in (CapabilityLevel.FULL_POWER, CapabilityLevel.GOD_MODE)


def is_god_mode() -> bool:
    """Check if running in god mode"""
    return get_capability_level() == CapabilityLevel.GOD_MODE


def get_max_steps() -> int:
    """Get maximum steps allowed based on capability level"""
    level = get_capability_level()
    if level == CapabilityLevel.RESTRICTED:
        return 10
    elif level == CapabilityLevel.STANDARD:
        return 50
    elif level == CapabilityLevel.FULL_POWER:
        return 10000  # Effectively unlimited
    elif level == CapabilityLevel.GOD_MODE:
        return 100000  # Effectively unlimited
    return 10000


def get_max_retries() -> int:
    """Get maximum retries allowed based on capability level"""
    level = get_capability_level()
    if level == CapabilityLevel.RESTRICTED:
        return 1
    elif level == CapabilityLevel.STANDARD:
        return 3
    elif level == CapabilityLevel.FULL_POWER:
        return 10000  # Effectively unlimited
    elif level == CapabilityLevel.GOD_MODE:
        return 100000
    return 10000


def get_max_agents() -> int:
    """Get maximum concurrent agents based on capability level"""
    level = get_capability_level()
    if level == CapabilityLevel.RESTRICTED:
        return 1
    elif level == CapabilityLevel.STANDARD:
        return 5
    elif level == CapabilityLevel.FULL_POWER:
        return 100  # Effectively unlimited for I/O bound
    elif level == CapabilityLevel.GOD_MODE:
        return 1000
    return 100


def get_max_tools_per_step() -> int:
    """Get maximum tools per step based on capability level"""
    level = get_capability_level()
    if level == CapabilityLevel.RESTRICTED:
        return 3
    elif level == CapabilityLevel.STANDARD:
        return 10
    elif level == CapabilityLevel.FULL_POWER:
        return 100
    elif level == CapabilityLevel.GOD_MODE:
        return 1000
    return 100


def get_timeout_seconds() -> int:
    """Get default timeout based on capability level"""
    level = get_capability_level()
    if level == CapabilityLevel.RESTRICTED:
        return 30
    elif level == CapabilityLevel.STANDARD:
        return 120
    elif level == CapabilityLevel.FULL_POWER:
        return 3600  # 1 hour
    elif level == CapabilityLevel.GOD_MODE:
        return 86400  # 24 hours
    return 3600


def get_feature_flags() -> dict:
    """Get feature flags based on capability level"""
    level = get_capability_level()
    base_flags = {
        "unlimited_steps": False,
        "unlimited_retries": False,
        "unlimited_agents": False,
        "parallel_execution": False,
        "auto_tool_creation": False,
        "self_modification": False,
        "experimental_tools": False,
        "bypass_approvals": False,
        "unsafe_operations": False,
        "full_memory_access": False,
        "system_level_access": False,
    }
    
    if level == CapabilityLevel.RESTRICTED:
        return base_flags
    
    elif level == CapabilityLevel.STANDARD:
        return {
            **base_flags,
            "parallel_execution": True,
            "full_memory_access": True,
        }
    
    elif level == CapabilityLevel.FULL_POWER:
        return {
            **base_flags,
            "unlimited_steps": True,
            "unlimited_retries": True,
            "unlimited_agents": True,
            "parallel_execution": True,
            "auto_tool_creation": True,
            "self_modification": True,
            "full_memory_access": True,
            "system_level_access": True,
        }
    
    elif level == CapabilityLevel.GOD_MODE:
        return {
            **base_flags,
            "unlimited_steps": True,
            "unlimited_retries": True,
            "unlimited_agents": True,
            "parallel_execution": True,
            "auto_tool_creation": True,
            "self_modification": True,
            "experimental_tools": True,
            "bypass_approvals": True,
            "unsafe_operations": True,
            "full_memory_access": True,
            "system_level_access": True,
        }
    
    return base_flags


def capability_report() -> str:
    """Generate a capability report"""
    level = get_capability_level()
    flags = get_feature_flags()
    lines = [
        "🔥 OKTIMAS CAPABILITY REPORT",
        "=" * 50,
        f"Level: {level.value.upper()}",
        f"Max Steps: {get_max_steps():,}",
        f"Max Retries: {get_max_retries():,}",
        f"Max Concurrent Agents: {get_max_agents():,}",
        f"Max Tools/Step: {get_max_tools_per_step():,}",
        f"Timeout: {get_timeout_seconds():,}s",
        "",
        "Feature Flags:",
    ]
    for flag, enabled in flags.items():
        status = "✅" if enabled else "❌"
        lines.append(f"  {status} {flag}")
    return "\n".join(lines)


# Initialize on import
_initialize()

# Export for easy access
__all__ = [
    "CapabilityLevel",
    "get_capability_level",
    "set_capability_level",
    "is_full_power",
    "is_god_mode",
    "get_max_steps",
    "get_max_retries",
    "get_max_agents",
    "get_max_tools_per_step",
    "get_timeout_seconds",
    "get_feature_flags",
    "capability_report",
]