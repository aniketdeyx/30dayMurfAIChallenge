#!/usr/bin/env python3
"""
WebSocket test client for MurfAI Voice Agent.
"""
import asyncio
import websockets
import json
from datetime import datetime

async def test_websocket():
    """Test the WebSocket connection with various message types."""
    uri = "ws://127.0.0.1:8000/ws"
    
    try:
        async with websockets.connect(uri) as websocket:
            print(f"🔗 Connected to WebSocket server at {uri}")
            print(f"⏰ Connection established at: {datetime.now().strftime('%H:%M:%S')}")
            print("-" * 50)
            
            # Test 1: Send a ping message
            print("📡 Test 1: Sending ping message...")
            ping_msg = {"type": "ping", "data": "Hello server!"}
            await websocket.send(json.dumps(ping_msg))
            response = await websocket.recv()
            print(f"📥 Received: {response}")
            print()
            
            # Test 2: Send an echo message
            print("📡 Test 2: Sending echo message...")
            echo_msg = {"type": "echo", "data": "This message should be echoed back"}
            await websocket.send(json.dumps(echo_msg))
            response = await websocket.recv()
            print(f"📥 Received: {response}")
            print()
            
            # Test 3: Send a broadcast message
            print("📡 Test 3: Sending broadcast message...")
            broadcast_msg = {"type": "broadcast", "data": "This is a broadcast message to all clients"}
            await websocket.send(json.dumps(broadcast_msg))
            response = await websocket.recv()
            print(f"📥 Received: {response}")
            print()
            
            # Test 4: Send an unknown message type
            print("📡 Test 4: Sending unknown message type...")
            unknown_msg = {"type": "unknown", "data": "This should trigger an error response"}
            await websocket.send(json.dumps(unknown_msg))
            response = await websocket.recv()
            print(f"📥 Received: {response}")
            print()
            
            # Test 5: Send invalid JSON
            print("📡 Test 5: Sending invalid JSON...")
            await websocket.send("invalid json")
            response = await websocket.recv()
            print(f"📥 Received: {response}")
            print()
            
            print("✅ All WebSocket tests completed successfully!")
            print("-" * 50)
            
    except websockets.exceptions.ConnectionClosed as e:
        print(f"❌ Connection closed: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Starting WebSocket test client...")
    print("🎯 Testing MurfAI Voice Agent WebSocket endpoint")
    print("=" * 50)
    
    asyncio.run(test_websocket())
