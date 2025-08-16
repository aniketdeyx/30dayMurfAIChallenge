#!/usr/bin/env python3
"""
WebSocket activity generator for screenshots.
This script connects and sends various messages to generate server activity.
"""
import asyncio
import websockets
import json
import time
from datetime import datetime

async def screenshot_demo():
    """Generate WebSocket activity for screenshots."""
    uri = "ws://127.0.0.1:8000/ws"
    
    print("🎬 Starting WebSocket Screenshot Demo")
    print(f"🔗 Connecting to: {uri}")
    print("=" * 60)
    
    try:
        async with websockets.connect(uri) as websocket:
            print(f"✅ Connected at: {datetime.now().strftime('%H:%M:%S')}")
            
            # Demo messages for screenshots
            demo_messages = [
                {
                    "type": "ping", 
                    "data": "📸 Screenshot Demo - Ping Test"
                },
                {
                    "type": "echo", 
                    "data": "🔄 Echo demonstration for real-time communication"
                },
                {
                    "type": "broadcast", 
                    "data": "📡 Broadcasting to all clients - Multi-user ready!"
                },
                {
                    "type": "ping", 
                    "data": "🚀 MurfAI WebSocket is working perfectly!"
                },
                {
                    "type": "echo", 
                    "data": "🎯 Production-ready WebSocket implementation"
                }
            ]
            
            # Send messages with delays for screenshot timing
            for i, message in enumerate(demo_messages, 1):
                print(f"\n📤 Sending message {i}/5:")
                print(f"   {json.dumps(message, indent=2)}")
                
                await websocket.send(json.dumps(message))
                
                # Wait for response
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=2.0)
                    print(f"📥 Received:")
                    print(f"   {json.dumps(json.loads(response), indent=2)}")
                except asyncio.TimeoutError:
                    print("   ⏰ No response received (timeout)")
                
                # Delay between messages for screenshot timing
                print(f"   ⏳ Waiting 3 seconds for next message...")
                await asyncio.sleep(3)
            
            print(f"\n🎉 Demo completed! Connection active for 10 more seconds...")
            print("📸 Perfect time to take screenshots of the active connection!")
            
            # Keep connection alive for screenshots
            await asyncio.sleep(10)
            
    except websockets.exceptions.ConnectionClosed as e:
        print(f"❌ Connection closed: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🎬 WebSocket Screenshot Demo Generator")
    print("🎯 This script helps generate activity for taking screenshots")
    print("📸 Use Postman/WebSocket client while this is running")
    print()
    
    asyncio.run(screenshot_demo())
