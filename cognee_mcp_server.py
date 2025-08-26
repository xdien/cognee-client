#!/usr/bin/env python3
"""
Cognee MCP Server - Compatible with VSCode MCP and Proxy
"""
import json
import sys
import os
import time
import logging
from typing import Dict, Any, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
    stream=sys.stderr
)
logger = logging.getLogger("CogneeMCP")

# Configuration constants
DEFAULT_TIMEOUT = int(os.getenv("COGNEE_REQUEST_TIMEOUT", "300"))

def setup_requests_session() -> requests.Session:
    """Create a requests session with retry mechanism"""
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"]
    )
    session.mount("https://", HTTPAdapter(max_retries=retries))
    return session

def send_response(response: Dict[str, Any]) -> None:
    """Send JSON-RPC 2.0 response to stdout"""
    if "jsonrpc" not in response:
        response["jsonrpc"] = "2.0"
    try:
        print(json.dumps(response), flush=True)
    except Exception as e:
        logger.error(f"Failed to send response: {e}")
        error_response = {
            "jsonrpc": "2.0",
            "error": {"code": -32603, "message": f"Failed to send response: {str(e)}"}
        }
        print(json.dumps(error_response), flush=True)

def handle_initialize(request_id: Optional[Any]) -> Dict[str, Any]:
    """Handle MCP initialize request"""
    logger.info("Handling initialize request")
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {},
                "resources": {},
                "resourceTemplates": {},
                "prompts": {}
            },
            "serverInfo": {
                "name": "cognee-server",
                "version": "1.0.0"
            }
        }
    }

def handle_tools_list(request_id: Optional[Any]) -> Dict[str, Any]:
    """Handle tools/list request"""
    logger.info("Handling tools/list request")
    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "tools": [
                {
                    "name": "add_data",
                    "description": "Add text data to Cognee knowledge base",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text data to add"
                            },
                            "dataset": {
                                "type": "string",
                                "description": "Optional dataset name"
                            }
                        },
                        "required": ["text"]
                    }
                },
                {
                    "name": "search",
                    "description": "Search Cognee knowledge base",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query"
                            },
                            "search_type": {
                                "type": "string",
                                "description": "Search type (default: GRAPH_COMPLETION)",
                                "default": "GRAPH_COMPLETION"
                            },
                            "datasets": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Optional list of datasets to search in"
                            },
                            "top_k": {
                                "type": "integer",
                                "description": "Number of top results to return (default: 5)",
                                "default": 5
                            }
                        },
                        "required": ["query"]
                    }
                },
                {
                    "name": "cognify",
                    "description": "Process data in Cognee. Requires datasets parameter to specify which datasets to process.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "datasets": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of datasets to process. Required to avoid database errors. Use existing dataset names like 'main_dataset'."
                            }
                        },
                        "required": ["datasets"]
                    }
                },
                {
                    "name": "create_dataset",
                    "description": "Create a new dataset",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "dataset_name": {
                                "type": "string",
                                "description": "Name of the dataset to create"
                            }
                        },
                        "required": ["dataset_name"]
                    }
                },
                {
                    "name": "list_datasets",
                    "description": "List all datasets",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                },
                {
                    "name": "delete_dataset",
                    "description": "Delete a dataset",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "dataset_name": {
                                "type": "string",
                                "description": "Name of the dataset to delete"
                            }
                        },
                        "required": ["dataset_name"]
                    }
                },
                {
                    "name": "get_config",
                    "description": "Get current Cognee configuration",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                },
                {
                    "name": "update_config",
                    "description": "Update Cognee configuration",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "llm": {
                                "type": "object",
                                "description": "LLM configuration"
                            },
                            "vector_db": {
                                "type": "object",
                                "description": "Vector database configuration"
                            }
                        },
                        "required": []
                    }
                },
                {
                    "name": "prune_data",
                    "description": "Prune data or system in Cognee",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "type": {
                                "type": "string",
                                "description": "Type of pruning: 'data' or 'system' (default: 'data')",
                                "default": "data"
                            }
                        },
                        "required": []
                    }
                },
                {
                    "name": "get_search_types",
                    "description": "Get available search types",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            ]
        }
    }

def handle_tool_call(request_id: Optional[Any], tool_name: str, arguments: Dict[str, Any], session: requests.Session) -> Dict[str, Any]:
    """Handle tools/call request"""
    logger.info(f"Handling tool call: {tool_name} with arguments: {arguments}")
    
    api_base_url = os.getenv("COGNEE_API_URL")
    api_key = os.getenv("COGNEE_API_KEY")
    
    if not api_base_url or not api_key:
        logger.error("Missing COGNEE_API_URL or COGNEE_API_KEY")
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32603, "message": "Missing API URL or key"}
        }
    
    headers = {"Authorization": f"Bearer {api_key}"}
    
    try:
        if tool_name == "add_data":
            text = arguments.get("text", "")
            dataset = arguments.get("dataset")
            if not text:
                logger.error("Missing text parameter for add_data")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32602, "message": "Text parameter required"}
                }
            
            payload = {"text": text}
            if dataset:
                payload["dataset"] = dataset
            
            response = session.post(
                f"{api_base_url}/api/add",
                json=payload,
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            
            # Log raw response for debugging
            logger.info(f"Raw response from /api/add: {response.text[:500]}...")
            
            try:
                result = response.json()
            except json.JSONDecodeError as json_err:
                logger.error(f"Failed to parse JSON response from /api/add: {json_err}")
                logger.error(f"Raw response content: {response.text}")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32603, "message": f"Invalid JSON response from server: {json_err}"}
                }
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Added data successfully: {result.get('message', 'Done')}"
                    }]
                }
            }
            
        elif tool_name == "search":
            query = arguments.get("query", "")
            search_type = arguments.get("search_type", "GRAPH_COMPLETION")
            datasets = arguments.get("datasets")
            top_k = arguments.get("top_k", 5)
            
            if not query:
                logger.error("Missing query parameter for search")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32602, "message": "Query parameter required"}
                }
            
            payload = {
                "query": query,
                "search_type": search_type,
                "top_k": top_k
            }
            if datasets:
                payload["datasets"] = datasets
            
            response = session.post(
                f"{api_base_url}/api/search",
                json=payload,
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            
            # Log raw response for debugging
            logger.info(f"Raw response from /api/search: {response.text[:500]}...")
            
            try:
                result = response.json()
            except json.JSONDecodeError as json_err:
                logger.error(f"Failed to parse JSON response from /api/search: {json_err}")
                logger.error(f"Raw response content: {response.text}")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32603, "message": f"Invalid JSON response from server: {json_err}"}
                }
            
            results = result.get("results", [])
            formatted_results = "\n".join([f"- {item}" for item in results]) if results else "No results found"
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Search results for '{query}' (type: {search_type}, top_k: {top_k}):\n{formatted_results}"
                    }]
                }
            }
            
        elif tool_name == "cognify":
            datasets = arguments.get("datasets")
            payload = {}
            if datasets:
                payload["datasets"] = datasets
            
            response = session.post(
                f"{api_base_url}/api/cognify",
                json=payload,
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            
            # Log raw response for debugging
            logger.info(f"Raw response from /api/cognify: {response.text[:500]}...")
            
            try:
                result = response.json()
            except json.JSONDecodeError as json_err:
                logger.error(f"Failed to parse JSON response from /api/cognify: {json_err}")
                logger.error(f"Raw response content: {response.text}")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32603, "message": f"Invalid JSON response from server: {json_err}"}
                }
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Cognify completed: {result.get('message', 'Processing done')}"
                    }]
                }
            }
            
        elif tool_name == "create_dataset":
            dataset_name = arguments.get("dataset_name", "")
            if not dataset_name:
                logger.error("Missing dataset_name parameter for create_dataset")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32602, "message": "Dataset name parameter required"}
                }
            
            response = session.post(
                f"{api_base_url}/api/datasets",
                json={"dataset_name": dataset_name},
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Dataset created successfully: {result.get('message', 'Done')}"
                    }]
                }
            }
            
        elif tool_name == "list_datasets":
            response = session.get(
                f"{api_base_url}/api/datasets",
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            datasets = result.get("datasets", [])
            if datasets:
                formatted_datasets = "\n".join([f"- {dataset.get('name', 'Unknown')} (ID: {dataset.get('id', 'N/A')})" for dataset in datasets])
            else:
                formatted_datasets = "No datasets found"
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Available datasets:\n{formatted_datasets}"
                    }]
                }
            }
            
        elif tool_name == "delete_dataset":
            dataset_name = arguments.get("dataset_name", "")
            if not dataset_name:
                logger.error("Missing dataset_name parameter for delete_dataset")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32602, "message": "Dataset name parameter required"}
                }
            
            response = session.delete(
                f"{api_base_url}/api/datasets/{dataset_name}",
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Dataset deleted successfully: {result.get('message', 'Done')}"
                    }]
                }
            }
            
        elif tool_name == "get_config":
            response = session.get(
                f"{api_base_url}/api/config",
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            config = result.get("config", {})
            formatted_config = json.dumps(config, indent=2)
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Current configuration:\n{formatted_config}"
                    }]
                }
            }
            
        elif tool_name == "update_config":
            llm_config = arguments.get("llm")
            vector_db_config = arguments.get("vector_db")
            
            payload = {}
            if llm_config:
                payload["llm"] = llm_config
            if vector_db_config:
                payload["vector_db"] = vector_db_config
            
            if not payload:
                logger.error("No configuration provided for update_config")
                return {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32602, "message": "At least one configuration (llm or vector_db) required"}
                }
            
            response = session.post(
                f"{api_base_url}/api/config",
                json=payload,
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Configuration updated successfully: {result.get('message', 'Done')}"
                    }]
                }
            }
            
        elif tool_name == "prune_data":
            prune_type = arguments.get("type", "data")
            
            response = session.post(
                f"{api_base_url}/api/prune",
                json={"type": prune_type},
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Prune {prune_type} completed: {result.get('message', 'Done')}"
                    }]
                }
            }
            
        elif tool_name == "get_search_types":
            response = session.get(
                f"{api_base_url}/api/search/types",
                headers=headers,
                timeout=DEFAULT_TIMEOUT
            )
            response.raise_for_status()
            result = response.json()
            
            search_types = result.get("search_types", [])
            if search_types:
                formatted_types = "\n".join([f"- {st.get('name', 'Unknown')}: {st.get('value', 'N/A')}" for st in search_types])
            else:
                formatted_types = "No search types found"
            
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": {
                    "content": [{
                        "type": "text",
                        "text": f"Available search types:\n{formatted_types}"
                    }]
                }
            }
            
        else:
            logger.error(f"Unknown tool: {tool_name}")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32602, "message": f"Unknown tool: {tool_name}"}
            }
            
    except requests.RequestException as e:
        logger.error(f"HTTP error for {tool_name}: {e}")
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32603, "message": f"HTTP error: {str(e)}"}
        }
    except Exception as e:
        logger.error(f"Unexpected error for {tool_name}: {e}")
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32603, "message": f"Error: {str(e)}"}
        }

def main():
    """Main loop - process JSON-RPC requests from stdin"""
    logger.info("Cognee MCP server starting...")
    
    # Install requests if needed
    try:
        import requests
    except ImportError:
        logger.info("Installing requests...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "urllib3"])
        import requests
    
    # Setup requests session with retry
    session = setup_requests_session()
    
    logger.info("Cognee MCP server ready")
    
    # Process requests line by line
    try:
        while True:
            line = sys.stdin.readline()
            if not line:  # EOF
                logger.info("Received EOF, shutting down...")
                break
                
            line = line.strip()
            if not line:
                continue
            
            try:
                request = json.loads(line)
                method = request.get("method", "")
                request_id = request.get("id")
                params = request.get("params", {})
                
                logger.info(f"Processing method: {method}")
                
                if method == "initialize":
                    response = handle_initialize(request_id)
                elif method == "notifications/initialized":
                    # Handle initialized notification - no response needed for notifications
                    logger.info("Received initialized notification")
                    continue
                elif method == "tools/list":
                    response = handle_tools_list(request_id)
                elif method == "tools/call":
                    tool_name = params.get("name", "")
                    arguments = params.get("arguments", {})
                    response = handle_tool_call(request_id, tool_name, arguments, session)
                elif method == "resources/list":
                    # Handle resources/list - return empty resources list
                    logger.info("Handling resources/list request")
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "resources": []
                        }
                    }
                elif method == "resources/templates/list":
                    # Handle resources/templates/list - return empty templates list
                    logger.info("Handling resources/templates/list request")
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "resourceTemplates": []
                        }
                    }
                elif method == "prompts/list":
                    # Handle prompts/list - return empty prompts list
                    logger.info("Handling prompts/list request")
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "prompts": []
                        }
                    }
                else:
                    logger.error(f"Method not found: {method}")
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {"code": -32601, "message": f"Method not found: {method}"}
                    }
                
                send_response(response)
                
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse error: {e}")
                error_response = {
                    "jsonrpc": "2.0",
                    "error": {"code": -32700, "message": f"Parse error: {str(e)}"}
                }
                send_response(error_response)
            except Exception as e:
                logger.error(f"Internal error: {e}")
                error_response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id") if "request" in locals() else None,
                    "error": {"code": -32603, "message": f"Internal error: {str(e)}"}
                }
                send_response(error_response)
                
    except KeyboardInterrupt:
        logger.info("Shutting down due to keyboard interrupt...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        error_response = {
            "jsonrpc": "2.0",
            "error": {"code": -32603, "message": f"Fatal error: {str(e)}"}
        }
        send_response(error_response)

if __name__ == "__main__":
    main()