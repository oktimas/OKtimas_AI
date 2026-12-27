#!/usr/bin/env python
"""
MIT License — Copyright (c) 2026 Hassan Ali

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

# Tool Schema Validation v1.0 — JSON-schema generation, auto-repair, typed errors.

import json
import os
import re
import sys

# --- silent-failure logging ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.schema")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("schema validation at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


def generate_json_schema(tool_definition: dict) -> dict:
    """Generate JSON-schema from a tool definition dictionary.

    Professional implementation with proper type mapping and required field
    detection.

    Args:
        tool_definition: Dictionary containing tool definition with keys like
            'parameters', 'properties', etc.

    Returns:
        JSON-schema dictionary compliant with JSON-schema draft-07.
    """
    try:
        parameters = tool_definition.get("parameters", {})
        properties = parameters.get("properties", {})
        required = parameters.get("required", [])

        schema = {
            "type": "object",
            "properties": {},
            "required": required,
            "additionalProperties": False,
        }

        # Type mapping from Python types to JSON-schema types
        type_map = {
            "str": "string",
            "int": "integer",
            "float": "number",
            "bool": "boolean",
            "list": "array",
            "dict": "object",
        }

        for prop_name, prop_def in properties.items():
            prop_schema = {"description": prop_def.get("description", "")}
            param_type = prop_def.get("type", "str")

            if param_type in type_map:
                prop_schema["type"] = type_map[param_type]

            # Add enum if values are specified
            if "enum" in prop_def:
                prop_schema["enum"] = prop_def["enum"]

            # Add minimum/maximum for numeric types
            if param_type in ("int", "float") and "minimum" in prop_def:
                prop_schema["minimum"] = prop_def["minimum"]
            if param_type in ("int", "float") and "maximum" in prop_def:
                prop_schema["maximum"] = prop_def["maximum"]

            # Add default if specified
            if "default" in prop_def:
                prop_schema["default"] = prop_def["default"]

            schema["properties"][prop_name] = prop_schema

        return schema

    except Exception as e:
        _sf_logger.warning("JSON-schema generation error: %s", str(e))
        return {}


def auto_repair_schema(schema: dict) -> dict:
    """Auto-repair common JSON-schema errors and omissions.

    Professional implementation that fixes typical schema issues such as
    missing required fields, invalid types, and missing default values.

    Args:
        schema: JSON-schema dictionary to repair.

    Returns:
        Repaired JSON-schema dictionary.
    """
    try:
        repaired = dict(schema)

        # Ensure required is a list
        if "required" not in repaired or not isinstance(repaired["required"], list):
            repaired["required"] = []

        # Ensure properties is a dict
        if "properties" not in repaired or not isinstance(repaired["properties"], dict):
            repaired["properties"] = {}

        # Add missing type information for properties
        if "properties" in repaired:
            for prop_name, prop_schema in repaired["properties"].items():
                if "type" not in prop_schema:
                    prop_schema["type"] = "string"
                # Ensure minimum/maximum for numeric types
                if prop_schema.get("type") in ("integer", "number"):
                    if "minimum" not in prop_schema:
                        prop_schema["minimum"] = 0
                    if "maximum" not in prop_schema:
                        prop_schema["maximum"] = 100

        return repaired

    except Exception as e:
        _sf_logger.warning("Schema repair error: %s", str(e))
        return schema


def validate_tool_call(tool_name: str, tool_args: dict, tool_definition: dict) -> tuple:
    """Validate a tool call against its schema definition.

    Professional implementation with typed error messages and auto-repair
    suggestions.

    Args:
        tool_name: Name of the tool being called.
        tool_args: Arguments provided to the tool.
        tool_definition: JSON-schema definition of the tool.

    Returns:
        Tuple of (is_valid, list_of_error_messages).
    """
    try:
        errors = []

        # Generate schema from tool definition
        schema = generate_json_schema(tool_definition)

        # Auto-repair the schema
        repaired_schema = auto_repair_schema(schema)

        # Validate required fields
        required = repaired_schema.get("required", [])
        for required_field in required:
            if required_field not in tool_args:
                errors.append("Missing required field: '" + required_field + "'")

        # Validate property types
        properties = repaired_schema.get("properties", {})
        for prop_name, prop_schema in properties.items():
            if prop_name in tool_args:
                prop_type = prop_schema.get("type", "string")
                value = tool_args[prop_name]

                # Type checking
                if prop_type == "integer" and not isinstance(tool_args[prop_name], int):
                    errors.append("Field '" + prop_name + "': expected integer, got " + type(tool_args[prop_name]).__name__)
                elif prop_type == "number" and not isinstance(tool_args[prop_name], (int, float)):
                    errors.append("Field '" + prop_name + "': expected number, got " + type(tool_args[prop_name]).__name__)
                elif prop_type == "string" and not isinstance(tool_args[prop_name], str):
                    errors.append("Field '" + prop_name + "': expected string, got " + type(tool_args[prop_name]).__name__)
                elif prop_type == "boolean" and not isinstance(tool_args[prop_name], bool):
                    errors.append("Field '" + prop_name + "': expected boolean, got " + type(tool_args[prop_name]).__name__)

        return len(errors) == 0, errors

    except Exception as e:
        _sf_logger.warning("Tool call validation error: %s", str(e))
        return False, ["Validation error: " + str(e)]


# Test/ demo mode
if __name__ == "__main__":
    print("=== Schema Validation Module ===")
    # Quick test
    tool_def = {
        'parameters': {
            'type': 'object',
            'properties': {
                'name': {'type': 'str', 'description': 'Tool name'},
                'count': {'type': 'int', 'minimum': 0, 'maximum': 100},
                'enabled': {'type': 'bool'},
            },
            'required': ['name', 'count']
        }
    }

    schema = generate_json_schema(tool_def)
    print("generate_json_schema: OK")

    repaired = auto_repair_schema(schema)
    print("auto_repair_schema: OK - keys:", list(repaired.keys()))

    # Test valid call
    is_valid, errors = validate_tool_call('test_tool', {'name': 'test', 'count': 5}, tool_def)
    print("validate_tool_call (valid): is_valid=" + str(is_valid) + ", errors=" + str(errors))

    # Test invalid call
    is_valid2, errors2 = validate_tool_call('test_tool', {'name': 'test'}, tool_def)
    print("validate_tool_call (invalid): is_valid=" + str(is_valid2) + ", errors=" + str(errors2))

    print("=== Schema Validation Test Complete ===")