import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""
OKtimas Remember Features, Mission & Role

Simple module to remember and recall agent identity.
"""

from brain.memory_integration import get_memory_integration


def remember_agent_identity():
    """Remember OKtimas's features, mission, and role."""
    mi = get_memory_integration()
    mi.initialize()
    
    # Remember mission
    mi.remember(
        content="OKtimas is an advanced AI agent system designed to be the most powerful and user-controlled AI agent. Provides comprehensive AI capabilities across multiple domains including file operations, web navigation, code execution, trading, Quran knowledge, crypto tracking, voice interaction (Urdu/English), file creation, security tools, multi-PC control, agent swarms, voice stream engine, and long-term memory of user preferences.",
        memory_type="preference",
        scope="global",
        user_approved=True,
        importance=1.0
    )
    
    # Remember role
    mi.remember(
        content="OKtimas serves as an AI assistant with computer use capabilities, web browsing, code execution, trading assistance, Quran and Islamic knowledge, crypto price tracking, voice interaction in Urdu/English, file creation (DOCX/PPTX/XLSX), security tools, multi-PC remote control, agent swarm coordination, voice stream engine with interrupt, and long-term memory system with user control.",
        memory_type="preference",
        scope="global",
        user_approved=True,
        importance=1.0
    )
    
    # Remember key features
    key_features = [
        "File operations (create, read, list, edit files)",
        "Web navigation and search",
        "Code execution with AST-safe math parser",
        "Trading and financial analysis with technical indicators",
        "Quran knowledge and Ayah retrieval",
        "Crypto price tracking (bitcoin, ethereum, etc.)",
        "Voice interaction in Urdu and English",
        "System information and monitoring (CPU, RAM, battery)",
        "Translation (Urdu/English)",
        "Namaz times and Islamic calendar",
        "Screenshot capture",
        "Speech synthesis (TTS)",
        "Dice rolling and random numbers",
        "Weather information",
        "Agent swarm coordination",
        "Multi-PC remote control",
        "Night shift mode",
        "Autonomous employee mode",
        "Dashboard with monitoring",
        "Smart intent recognition",
        "Typo tolerance",
        "Hifz mode",
        "Daily monitor",
        "Auto-learner",
        "Computer use shortcuts",
        "Digital twin capabilities",
        "Self-improving system",
        "Self-debugging",
        "Self-evolution capabilities"
    ]
    
    for feature in key_features:
        mi.remember(
            content=feature,
            memory_type="preference",
            scope="global",
            user_approved=True,
            importance=0.7
        )
    
    # Remember procedural memories
    mi.remember(
        content="Calculate 2+2*10 = 22",
        memory_type="procedural",
        scope="global",
        user_approved=True,
        importance=0.9
    )
    
    mi.remember(
        content="Date: Monday, 26 October 2026",
        memory_type="procedural",
        scope="global",
        user_approved=True,
        importance=0.85
    )
    
    # Remember language preference
    mi.remember(
        content="User prefers Roman Urdu and English mixing",
        memory_type="preference",
        scope="global",
        user_approved=True,
        importance=0.95
    )
    
    mi.remember(
        content="Support Urdu and English languages",
        memory_type="preference",
        scope="global",
        user_approved=True,
        importance=0.95
    )
    
    print("✅ Agent identity, mission, and features remembered successfully!")
    print(f"   - Mission stored in memory")
    print(f"   - Role stored in memory")
    print(f"   - {len(key_features)} key features stored in memory")
    print(f"   - Procedural memories (math, date) stored")


def recall_agent_identity():
    """Recall OKtimas's identity from memory."""
    mi = get_memory_integration()
    mi.initialize()
    
    print("\n=== OKtimas IDENTITY ===\n")
    
    context = mi.get_context("OKtimas mission")
    if context.strip():
        print("MISSION: " + context[:400] + "...\n")
    
    context = mi.get_context("OKtimas role")
    if context.strip():
        print("ROLE: " + context[:400] + "...\n")
    
    context = mi.get_context("OKtimas features")
    if context.strip():
        print("KEY FEATURES: " + context[:500] + "...\n")
    
    context = mi.get_context("Calculate 2+2*10")
    if context.strip():
        print("MATH: " + context + "\n")
    
    context = mi.get_context("Date: Monday")
    if context.strip():
        print("DATE: " + context + "\n")
    
    print("=== END IDENTITY ===\n")