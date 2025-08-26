#!/usr/bin/env python3
"""
Test script for Cognee MCP Server
"""
import json
import subprocess
import sys
import time
import os

def test_mcp_server():
    """Test the MCP server with various requests"""
    
    # Set environment variables for testing
    env = os.environ.copy()
    env['COGNEE_API_URL'] = 'https://ai.canthotouring.com/mcp/cognee'
    env['COGNEE_API_KEY'] = 'test-key'
    
    # Start the server process
    server_process = subprocess.Popen(
        [sys.executable, 'cognee_mcp_server.py'],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env
    )
    
    def send_request(request):
        """Send a request to the server and get response"""
        request_json = json.dumps(request) + '\n'
        server_process.stdin.write(request_json)
        server_process.stdin.flush()
        
        # Read response
        response_line = server_process.stdout.readline()
        if response_line:
            return json.loads(response_line.strip())
        return None
    
    try:
        # Test 1: Initialize
        print("Testing initialize...")
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        response = send_request(init_request)
        print(f"Initialize response: {json.dumps(response, indent=2)}")
        
        # Test 2: Initialized notification
        print("\nTesting initialized notification...")
        initialized_notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized"
        }
        
        send_request(initialized_notification)
        print("Initialized notification sent (no response expected)")
        
        # Test 3: Tools list
        print("\nTesting tools/list...")
        tools_request = {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list"
        }
        
        response = send_request(tools_request)
        print(f"Tools list response: {json.dumps(response, indent=2)}")
        
        # Test 4: Resources list
        print("\nTesting resources/list...")
        resources_request = {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "resources/list"
        }
        
        response = send_request(resources_request)
        print(f"Resources list response: {json.dumps(response, indent=2)}")
        
        # Test 5: Resource templates list
        print("\nTesting resources/templates/list...")
        templates_request = {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "resources/templates/list"
        }
        
        response = send_request(templates_request)
        print(f"Resource templates list response: {json.dumps(response, indent=2)}")
        
        # Test 6: Prompts list
        print("\nTesting prompts/list...")
        prompts_request = {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "prompts/list"
        }
        
        response = send_request(prompts_request)
        print(f"Prompts list response: {json.dumps(response, indent=2)}")
        
        print("\nAll tests completed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
    finally:
        # Clean up
        server_process.terminate()
        server_process.wait()

if __name__ == "__main__":
    test_mcp_server()