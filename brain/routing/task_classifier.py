"""
Task Classifier — Fast, cheap model that labels each request by task type,
difficulty, required context length, modality, and privacy sensitivity.
"""
from enum import Enum
from typing import Dict, Any


class TaskType(Enum):
    CODING = "coding"
    WRITING = "writing"
    ANALYSIS = "analysis"
    MATH = "math"
    REASONING = "reasoning"
    VISION = "vision"
    VOICE = "voice"
    QUICK_CHAT = "quick_chat"
    RESEARCH = "research"
    SUMMARIZATION = "summarization"
    TRANSLATION = "translation"
    CLASSIFICATION = "classification"
    ENTITY_EXTRACTION = "entity_extraction"
    CLASSIFIED = "classified"


class TaskPriority(Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class TaskClassifier:
    """Classifies incoming requests for optimal model routing."""
    
    # Keywords mapped to task types
    KEYWORD_MAP = {
        "coding": ["code", "program", "function", "class", "import", "debug", "script"],
        "math": ["calculate", "compute", "math", "formula", "equation", "solve"],
        "reasoning": ["reason", "logic", "analyze", "infer", "deduce", "imply"],
        "writing": ["write", "essay", "article", "story", "email", "report", "compose"],
        "analysis": ["analyze", "examine", "review", "evaluate", "assess", "compare"],
        "vision": ["image", "picture", "photo", "describe", "what is this", "ocr"],
        "voice": ["speech", "transcribe", "audio", "voice", "translate spoken"],
        "quick_chat": ["hello", "how are you", "small talk", "chat", "conversation"],
        "research": ["research", "find information", "search", "lookup", "knowledge"],
        "summarization": ["summarize", "summary", "brief", "condense", "abstract"],
        "translation": ["translate", "language", "english to urdu", "urdu to english"],
        "classification": ["classify", "categorize", "sort", "group"],
        "entity_extraction": ["extract", "identify", "find entities", "named entities"],
    }
    
    # Modality detection
    MODALITY_KEYWORDS = {
        "vision": ["image", "picture", "photo", "screenshot", "describe visual"],
        "voice": ["speech", "audio", "transcribe", "voice recording"],
    }
    
    def classify(self, prompt: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Classify a request and return task type, priority, and features."""
        q_lower = prompt.lower()
        
        # Detect task type
        task_type = TaskType.QUICK_CHAT  # default
        best_score = 0
        for ttype, keywords in self.KEYWORD_MAP.items():
            score = sum(1 for kw in keywords if kw in q_lower)
            if score > best_score:
                best_score = score
                task_type = ttype
        
        # Detect modality
        modality = "text"
        for mod, mods in self.MODALITY_KEYWORDS.items():
            if any(m in q_lower for m in mods):
                modality = mod
                break
        
        # Detect privacy sensitivity
        is_private = any(kw in q_lower for kw in ["password", "api key", "credit card", 
                                                      "social security", "personal data"])
        sensitivity = "high" if is_private else "low"
        
        # Detect priority
        priority = TaskPriority.NORMAL
        if any(kw in q_lower for kw in ["urgent", "asap", "immediately"]):
            priority = TaskPriority.URGENT
        elif any(kw in q_lower for kw in ["important", "critical"]):
            priority = TaskPriority.HIGH
        
        # Estimate context length needed
        context_length = len(prompt.split())
        if any(kw in q_lower for kw in ["long", "document", "full", "entire"]):
            context_length = max(context_length, 8000)
        
        return {
            "task_type": task_type,
            "priority": priority,
            "modality": modality,
            "sensitivity": sensitivity,
            "context_length": context_length,
            "original_prompt": prompt,
        }