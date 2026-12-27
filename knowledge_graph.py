# Knowledge Graph for OKtimas
# Entity/relation extractor + query API
# Persistent storage: SQLite-based

import os
import json
import sqlite3
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple

import json
import sqlite3
import re
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple

# Type aliases
Entity = Dict[str, Any]
Relation = Dict[str, Any]
QueryResult = Dict[str, Any]

# Knowledge graph storage path
KG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kg_memory.db')

# Entity types we track
ENTITY_TYPES = [
    'concept', 'tool', 'framework', 'model', 'api', 'library',
    'method', 'function', 'parameter', 'constant'
]

# Relation types we track
RELATION_TYPES = [
    'uses', 'depends_on', 'integrates_with', 'imports',
    'extends', 'based_on', 'trains_on', 'references'
]

# Initialize knowledge graph
def init_kg():
    '''Initialize the knowledge graph SQLite database.'''
    conn = sqlite3.connect(KG_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS entities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        entity_type TEXT,
        importance REAL DEFAULT 50,
        created_at TEXT,
        updated_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS relations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_entity_id INTEGER,
        target_entity_id INTEGER,
        relation_type TEXT,
        strength REAL DEFAULT 50,
        created_at TEXT,
        updated_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS entity_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entity_id INTEGER,
        change_type TEXT,
        change_data TEXT,
        changed_at TEXT
    )''')
    conn.commit()
    conn.close()
    return KG_PATH

# Extract entities from text
def extract_entities(text: str) -> List[Entity]:
    '''Extract entities from text using pattern matching and heuristics.'''
    entities = []
    
    # Pattern 1: Capitalized phrases (potential concepts)
    cap_pattern = r'[A-Z][a-zA-Z\s]{3,20}'
    caps = re.findall(cap_pattern, text)
    for cap in caps:
        cap = cap.strip()
        if len(cap) > 3 and len(cap) < 30:
            common_words = {'the', 'and', 'for', 'are', 'but', 'not', 'with',
                           'have', 'that', 'this', 'from', 'they', 'was', 'were',
                           'said', 'each', 'which', 'their', 'they'}
            if cap.lower() not in common_words:
                entities.append({
                    'name': cap,
                    'entity_type': 'concept',
                    'importance': 50,
                    'created_at': datetime.now().isoformat(),
                    'updated_at': datetime.now().isoformat()
                })
    
    # Pattern 2: Known tool/framework names
    known_tools = ['pyomo', 'pandapower', 'dwsim', 'n8n', 'langgraph',
                   'autogen', 'crewAI', 'OpenHands', 'smolagents',
                   'Qcodes', 'statsmodels', 'pingouin', 'lmfit',
                   'Qm', 'GPT', 'GPT-4', 'Claude', 'LLaMA',
                   'scikit-learn', 'tensorflow', 'pytorch', 'keras']
    for tool in known_tools:
        if tool.lower() in text.lower():
            entities.append({
                'name': tool,
                'entity_type': 'tool',
                'importance': 80,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            })
    
    # Remove duplicates
    seen = set()
    unique_entities = []
    for e in entities:
        if e['name'].lower() not in seen:
            seen.add(e['name'].lower())
            unique_entities.append(e)
    
    return unique_entities

# Extract relations from text
def extract_relations(text: str, entities: List[Entity]) -> List[Relation]:
    '''Extract relations between entities from text.'''
    relations = []
    
    if not entities:
        return relations
    
    entity_names = [e['name'].lower() for e in entities]
    
    relation_patterns = [
        (r'\b(\w+)\s+uses\s+(\w+)', 'uses'),
        (r'\b(\w+)\s+depends on\s+(\w+)', 'depends_on'),
        (r'\b(\w+)\s+integrates with\s+(\w+)', 'integrates_with'),
        (r'\b(\w+)\s+imports\s+(\w+)', 'imports'),
        (r'\b(\w+)\s+extends\s+(\w+)', 'extends'),
    ]
    
    for pattern, rel_type in relation_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            source, target = match[0].lower(), match[1].lower()
            for entity in entities:
                if entity['name'].lower() == source:
                    for target_entity in entities:
                        if target_entity['name'].lower() == target and source != target:
                            relations.append({
                                'source_entity_id': None,
                                'target_entity_id': None,
                                'relation_type': rel_type,
                                'strength': 50,
                                'created_at': datetime.now().isoformat(),
                                'updated_at': datetime.now().isoformat()
                            })
    
    return relations

# Add entity to knowledge graph
def add_entity(name: str, entity_type: str = 'concept', importance: float = 50) -> int:
    conn = sqlite3.connect(KG_PATH)
    c = conn.cursor()
    c.execute('SELECT id FROM entities WHERE name = ?', (name,))
    existing = c.fetchone()
    if existing:
        entity_id = existing[0]
        c.execute('UPDATE entities SET importance = ?, updated_at = ? WHERE id = ?',
                  (importance, datetime.now().isoformat(), entity_id))
    else:
        c.execute('INSERT INTO entities (name, entity_type, importance, created_at, updated_at) VALUES (?, ?, ?, ?, ?)',
                  (name, entity_type, importance, datetime.now().isoformat(), datetime.now().isoformat()))
        entity_id = c.lastrowid
    conn.commit()
    conn.close()
    return entity_id

# Add relation to knowledge graph
def add_relation(source: str, target: str, relation_type: str = 'uses', strength: float = 50) -> Optional[int]:
    conn = sqlite3.connect(KG_PATH)
    c = conn.cursor()
    c.execute('SELECT id FROM entities WHERE name = ?', (source,))
    source_id = c.fetchone()
    c.execute('SELECT id FROM entities WHERE name = ?', (target,))
    target_id = c.fetchone()
    if source_id and target_id:
        source_id = source_id[0]
        target_id = target_id[0]
        c.execute('SELECT id FROM relations WHERE source_entity_id = ? AND target_entity_id = ? AND relation_type = ?',
                  (source_id, target_id, relation_type))
        existing = c.fetchone()
        if existing:
            c.execute('UPDATE relations SET strength = ?, updated_at = ? WHERE source_entity_id = ? AND target_entity_id = ? AND relation_type = ?',
                      (strength, datetime.now().isoformat(), source_id, target_id, relation_type))
        else:
            c.execute('INSERT INTO relations (source_entity_id, target_entity_id, relation_type, strength, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)',
                      (source_id, target_id, relation_type, strength, datetime.now().isoformat(), datetime.now().isoformat()))
        relation_id = c.lastrowid
        conn.commit()
        conn.close()
        return relation_id
    conn.close()
    return None

# Query entities
def query_entities(entity_type: Optional[str] = None, min_importance: float = 0) -> List[Dict]:
    conn = sqlite3.connect(KG_PATH)
    c = conn.cursor()
    query = 'SELECT id, name, entity_type, importance, created_at, updated_at FROM entities'
    conditions = []
    params = []
    if entity_type:
        conditions.append('entity_type = ?')
        params.append(entity_type)
    if min_importance > 0:
        conditions.append('importance >= ?')
        params.append(min_importance)
    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)
    c.execute(query + ' ORDER BY importance DESC', params)
    results = []
    for row in c.fetchall():
        results.append({
            'id': row[0],
            'name': row[1],
            'entity_type': row[2],
            'importance': row[3],
            'created_at': row[4],
            'updated_at': row[5]
        })
    conn.close()
    return results

# Query relations
def query_relations(source_entity: Optional[str] = None, target_entity: Optional[str] = None, relation_type: Optional[str] = None) -> List[Dict]:
    conn = sqlite3.connect(KG_PATH)
    c = conn.cursor()
    query = 'SELECT r.id, r.relation_type, r.strength, r.created_at, e1.name as source, e2.name as target FROM relations r JOIN entities e1 ON r.source_entity_id = e1.id JOIN entities e2 ON r.target_entity_id = e2.id'
    conditions = []
    params = []
    if source_entity:
        conditions.append('e1.name = ?')
        params.append(source_entity)
    if target_entity:
        conditions.append('e2.name = ?')
        params.append(target_entity)
    if relation_type:
        conditions.append('r.relation_type = ?')
        params.append(relation_type)
    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)
    query += ' ORDER BY r.strength DESC'
    c.execute(query, params)
    results = []
    for row in c.fetchall():
        results.append({
            'id': row[0],
            'relation_type': row[1],
            'strength': row[2],
            'created_at': row[3],
            'source': row[4],
            'target': row[5]
        })
    conn.close()
    return results

# Memory consolidation integration
def consolidate_from_memory():
    from brain import memory_layer as ml
    entries = ml.mem_list() if hasattr(ml, 'mem_list') else ""
    if not entries or entries == "Koi memory nahi":
        return 0
    all_text = ""
    for line in entries.split("\n"):
        if line.strip().startswith("M-"):
            parts = line.split(": ", 1)
            if len(parts) > 1:
                all_text += " " + parts[1]
    entities = extract_entities(all_text)
    entity_ids = []
    for entity in entities:
        eid = add_entity(entity['name'], entity.get('entity_type', 'concept'), entity.get('importance', 50))
        entity_ids.append(eid)
    return len(entity_ids)

# Initialize KG on import
init_kg()

print('Knowledge Graph module loaded successfully')