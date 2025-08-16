# WebSocket Implementation Documentation

## Overview
This document describes the WebSocket implementation for the MurfAI Voice Agent, enabling real-time bidirectional communication between clients and the server.

## Architecture

### WebSocket Service (`app/services/websocket_service.py`)
The WebSocket implementation consists of two main components:

#### 1. ConnectionManager
- **Purpose**: Manages WebSocket connections lifecycle
- **Features**:
  - Connection tracking and management
  - Active connections registry
  - Connection cleanup
  - Broadcast messaging to all clients

#### 2. WebSocketService
- **Purpose**: Handles WebSocket message processing
- **Features**:
  - Message parsing and validation
  - Message type routing
  - Error handling and logging
  - Response generation

## WebSocket Endpoint

### Endpoint: `/ws`
- **Protocol**: WebSocket
- **URL**: `ws://127.0.0.1:8000/ws`
- **Handler**: `websocket_handler.handle_connection`

### Message Format
All WebSocket messages should be JSON formatted:
```json
{
  "type": "message_type",
  "data": "message_content"
}
```

## Supported Message Types

### 1. Ping (`ping`)
- **Purpose**: Test connection and server responsiveness
- **Request Format**:
  ```json
  {
    "type": "ping",
    "data": "any_string"
  }
  ```
- **Response Format**:
  ```json
  {
    "type": "pong",
    "data": "any_string",
    "timestamp": "2024-01-16T16:15:30.123456"
  }
  ```

### 2. Echo (`echo`)
- **Purpose**: Echo message back to sender
- **Request Format**:
  ```json
  {
    "type": "echo",
    "data": "message_to_echo"
  }
  ```
- **Response Format**:
  ```json
  {
    "type": "echo_response",
    "data": "message_to_echo",
    "timestamp": "2024-01-16T16:15:30.123456"
  }
  ```

### 3. Broadcast (`broadcast`)
- **Purpose**: Send message to all connected clients
- **Request Format**:
  ```json
  {
    "type": "broadcast",
    "data": "message_to_broadcast"
  }
  ```
- **Response Format**:
  ```json
  {
    "type": "broadcast_sent",
    "message": "Message broadcasted to X clients",
    "timestamp": "2024-01-16T16:15:30.123456"
  }
  ```

### 4. Error Handling
- **Invalid JSON**: Returns error message for malformed JSON
- **Unknown Message Type**: Returns error for unsupported message types
- **Connection Errors**: Proper cleanup and logging

## Testing

### 1. HTML Test Client
Use the provided `websocket_test.html` for interactive testing:
- Open in browser: `file:///path/to/websocket_test.html`
- Features:
  - Connect/Disconnect controls
  - Message sending interface
  - Real-time message display
  - Pre-defined test buttons

### 2. Python Test Client
Use `websocket_test_client.py` for automated testing:
```bash
python3 websocket_test_client.py
```

### 3. Manual Testing with `websocat`
```bash
# Install websocat
brew install websocat

# Connect to WebSocket
websocat ws://127.0.0.1:8000/ws

# Send test messages
{"type": "ping", "data": "test"}
{"type": "echo", "data": "hello"}
{"type": "broadcast", "data": "broadcast message"}
```

## Implementation Details

### Connection Lifecycle
1. **Connection**: Client connects to `/ws` endpoint
2. **Registration**: Connection added to active connections
3. **Message Processing**: Messages processed based on type
4. **Cleanup**: Connection removed when client disconnects

### Error Handling
- JSON parsing errors are caught and handled gracefully
- Unknown message types return appropriate error responses
- Connection errors are logged with full context
- Automatic connection cleanup prevents memory leaks

### Logging
All WebSocket operations are logged with structured logging:
- Connection events (connect/disconnect)
- Message processing
- Error conditions
- Performance metrics

## Future Enhancements

### Voice Streaming Support
- Real-time audio data transmission
- Voice-to-voice streaming pipeline
- Audio buffer management

### Authentication
- JWT token validation
- User session management
- Connection authorization

### Rate Limiting
- Message rate limiting per connection
- Connection throttling
- Abuse prevention

### Advanced Features
- Room/channel support
- Private messaging
- File sharing capabilities
- Connection persistence

## Configuration

WebSocket configuration can be modified in `app/core/config.py`:
- Connection timeout settings
- Maximum connections limit
- Buffer sizes
- Logging levels

## Security Considerations

- Input validation for all messages
- JSON size limits
- Connection rate limiting
- CORS policy enforcement
- SSL/TLS support for production

## Performance Monitoring

- Connection count tracking
- Message throughput metrics
- Error rate monitoring
- Memory usage tracking

## Troubleshooting

### Common Issues
1. **Connection Refused**: Ensure server is running on correct port
2. **JSON Parsing Error**: Verify message format
3. **Connection Drops**: Check network stability and server logs
4. **High Memory Usage**: Monitor connection cleanup

### Debug Mode
Enable debug logging in configuration for detailed troubleshooting.
