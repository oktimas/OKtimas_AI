"""MCP TypeScript SDK integration for OKTIMAS.

Model Context Protocol TypeScript SDK for building MCP servers and clients.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/modelcontextprotocol/typescript-sdk
"""

from __future__ import annotations

import logging
import subprocess
import sys
from typing import Any

_logger = logging.getLogger("oktimas.mcp_typescript")

# Check if MCP TypeScript SDK is available (via Node.js)
_MCP_TYPESCRIPT_AVAILABLE = False

try:
    # Check if node and npm are available
    result = subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            _MCP_TYPESCRIPT_AVAILABLE = True
except Exception:
    pass


def is_mcp_typescript_available() -> bool:
    """Check if Node.js/npm is available for MCP TypeScript SDK."""
    if not _MCP_TYPESCRIPT_AVAILABLE:
        _logger.warning("Node.js/npm not available. Install Node.js to use MCP TypeScript SDK.")
    return _MCP_TYPESCRIPT_AVAILABLE


def _check_available() -> bool:
    """Check if Node.js/npm is available for MCP TypeScript SDK."""
    return is_mcp_typescript_available()


def mcp_typescript_memory_add(text: str, namespace: str = "mcp_typescript") -> str:
    """Add text to OKTIMAS memory layer under mcp_typescript namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_add(text, ns=namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def mcp_typescript_memory_search(query: str, namespace: str = "mcp_typescript", k: int = 3) -> list:
    """Search OKTIMAS memory layer for mcp_typescript namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_search(query, ns=namespace, k=k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


def install_mcp_sdk() -> bool:
    """Install the MCP TypeScript SDK via npm.
    
    Returns:
        True if installation succeeded
    """
    if not _check_available():
        return False
    
    try:
        result = subprocess.run(
            ["npm", "install", "@modelcontextprotocol/sdk"],
            capture_output=True,
            text=True,
            timeout=120
        )
        if result.returncode == 0:
            _logger.info("MCP TypeScript SDK installed successfully")
            return True
        else:
            _logger.error(f"Failed to install MCP SDK: {result.stderr}")
            return False
    except Exception as e:
        _logger.error(f"Error installing MCP SDK: {e}")
        return False


def create_mcp_server(name: str, version: str = "1.0.0") -> dict[str, Any]:
    """Create a new MCP server project structure.
    
    Args:
        name: Server name
        version: Server version
    
    Returns:
        Project info dict
    """
    if not _check_available():
        return {"error": "Node.js/npm not available"}
    
    import os
    import json
    
    project_dir = os.path.join(os.getcwd(), f"mcp-server-{name}")
    
    try:
        os.makedirs(project_dir, exist_ok=True)
        
        # Create package.json
        package_json = {
            "name": f"mcp-server-{name}",
            "version": version,
            "description": f"MCP server for {name}",
            "main": "dist/index.js",
            "types": "dist/index.d.ts",
            "scripts": {
                "build": "tsc",
                "start": "node dist/index.js",
                "dev": "tsx watch src/index.ts"
            },
            "dependencies": {
                "@modelcontextprotocol/sdk": "^1.0.0",
                "zod": "^3.22.0"
            },
            "devDependencies": {
                "typescript": "^5.0.0",
                "tsx": "^4.0.0",
                "@types/node": "^20.0.0"
            }
        }
        
        with open(os.path.join(project_dir, "package.json"), "w") as f:
            json.dump(package_json, f, indent=2)
        
        # Create tsconfig.json
        tsconfig = {
            "compilerOptions": {
                "target": "ES2022",
                "module": "NodeNext",
                "moduleResolution": "NodeNext",
                "lib": ["ES2022"],
                "outDir": "./dist",
                "rootDir": "./src",
                "strict": True,
                "esModuleInterop": True,
                "skipLibCheck": True,
                "forceConsistentCasingInFileNames": True,
                "declaration": True,
                "declarationMap": True,
                "sourceMap": True
            },
            "include": ["src/**/*"],
            "exclude": ["node_modules", "dist"]
        }
        
        with open(os.path.join(project_dir, "tsconfig.json"), "w") as f:
            json.dump(tsconfig, f, indent=2)
        
        # Create src directory
        os.makedirs(os.path.join(project_dir, "src"), exist_ok=True)
        
        # Create basic server template
        server_template = '''import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
  ListResourcesRequestSchema,
  ReadResourceRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { z } from "zod";

const server = new Server(
  {
    name: "%s",
    version: "%s",
  },
  {
    capabilities: {
      tools: {},
      resources: {},
    },
  }
);

// Define your tools here
const TOOLS = [
  {
    name: "example_tool",
    description: "An example tool",
    inputSchema: {
      type: "object",
      properties: {
        input: { type: "string", description: "Input parameter" },
      },
      required: ["input"],
    },
  },
];

server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: TOOLS,
}));

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  
  switch (name) {
    case "example_tool":
      return {
        content: [
          {
            type: "text",
            text: `Example tool received: ${args?.input}`,
          },
        ],
      };
    default:
      throw new Error(`Unknown tool: ${name}`);
  }
});

// Define your resources here
server.setRequestHandler(ListResourcesRequestSchema, async () => ({
  resources: [],
}));

server.setRequestHandler(ReadResourceRequestSchema, async (request) => {
  throw new Error("Resource not found");
});

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("%s MCP server running on stdio");
}

main().catch((error) => {
  console.error("Server error:", error);
  process.exit(1);
});
''' % (name, version, name)
        
        with open(os.path.join(project_dir, "src", "index.ts"), "w") as f:
            f.write(server_template)
        
        _logger.info(f"MCP server project created at {project_dir}")
        
        return {
            "name": name,
            "version": version,
            "path": project_dir,
            "status": "created"
        }
    except Exception as e:
        _logger.error(f"Failed to create MCP server: {e}")
        return {"error": str(e)}


def build_mcp_server(project_path: str) -> bool:
    """Build an MCP server project.
    
    Args:
        project_path: Path to the MCP server project
    
    Returns:
        True if build succeeded
    """
    if not _check_available():
        return False
    
    try:
        result = subprocess.run(
            ["npm", "run", "build"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=120
        )
        if result.returncode == 0:
            _logger.info(f"MCP server built successfully at {project_path}")
            return True
        else:
            _logger.error(f"Build failed: {result.stderr}")
            return False
    except Exception as e:
        _logger.error(f"Error building MCP server: {e}")
        return False


def run_mcp_server(project_path: str) -> subprocess.Popen:
    """Run an MCP server.
    
    Args:
        project_path: Path to the built MCP server project
    
    Returns:
        Subprocess handle
    """
    if not _check_available():
        raise RuntimeError("Node.js/npm not available")
    
    return subprocess.Popen(
        ["npm", "run", "start"],
        cwd=project_path,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )


def mcp_typescript_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "MCP TypeScript SDK",
        "repo": "https://github.com/modelcontextprotocol/typescript-sdk",
        "license": "MIT",
        "available": _MCP_TYPESCRIPT_AVAILABLE,
        "capabilities": [
            "install_mcp_sdk",
            "create_mcp_server",
            "build_mcp_server",
            "run_mcp_server",
        ],
        "features": ["mcp_server", "mcp_client", "stdio_transport", "http_transport", "tools", "resources", "prompts"],
        "requirements": ["Node.js >= 18", "npm >= 9"],
    }


__all__ = [
    "install_mcp_sdk",
    "create_mcp_server",
    "build_mcp_server",
    "run_mcp_server",
    "mcp_typescript_get_info",
]

_logger.info("MCP TypeScript SDK integration loaded")