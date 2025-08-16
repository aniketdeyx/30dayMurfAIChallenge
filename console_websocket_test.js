// WebSocket Test Script for Browser Console
// Copy and paste this into your browser's developer console

console.log('🚀 Starting WebSocket Test...');

// Connect to WebSocket
const socket = new WebSocket('ws://127.0.0.1:8000/ws');

socket.onopen = function(event) {
    console.log('✅ Connected to WebSocket server');
    
    // Test 1: Send Ping
    setTimeout(() => {
        const pingMsg = {type: 'ping', data: 'Hello from console!'};
        socket.send(JSON.stringify(pingMsg));
        console.log('📤 Sent ping:', pingMsg);
    }, 1000);
    
    // Test 2: Send Echo
    setTimeout(() => {
        const echoMsg = {type: 'echo', data: 'This should echo back'};
        socket.send(JSON.stringify(echoMsg));
        console.log('📤 Sent echo:', echoMsg);
    }, 2000);
    
    // Test 3: Send Broadcast
    setTimeout(() => {
        const broadcastMsg = {type: 'broadcast', data: 'Broadcasting to all clients'};
        socket.send(JSON.stringify(broadcastMsg));
        console.log('📤 Sent broadcast:', broadcastMsg);
    }, 3000);
};

socket.onmessage = function(event) {
    const response = JSON.parse(event.data);
    console.log('📥 Received:', response);
};

socket.onclose = function(event) {
    console.log('❌ WebSocket connection closed');
};

socket.onerror = function(error) {
    console.error('⚠️ WebSocket error:', error);
};

// Store socket globally for manual testing
window.testSocket = socket;

console.log('💡 You can manually send messages using:');
console.log('window.testSocket.send(JSON.stringify({type: "ping", data: "test"}))');
