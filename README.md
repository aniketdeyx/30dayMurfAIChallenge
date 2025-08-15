# 🎤 MurfAI Voice Agent
### *The Future of Voice Conversations*

> A sophisticated voi### 🔧 Technical Features
- **Audio Format Support**: WebM audio recording and playback
- **Error Recovery**: Graceful handling of network and API failures
- **Environment Configuration**: Flexible setup with environment variables
- **Health Check Endpoint**: Built-in system monitoring
- **Static File Serving**: Efficient asset delivery
- **Type Safety**: Full type hints and Pydantic validation
- **Structured Logging**: Professional logging with performance tracking
- **Service Architecture**: Clean separation of concerns with dedicated service classes
- **Session Management**: Persistent conversation memory with proper state handling
- **Configuration Validation**: API key validation and environment checking

---

## 🎨 Code Quality & Architecture

### ✨ Recent Refactoring Improvements
- **🏗️ Modular Architecture**: Separated services, schemas, and handlers
- **📝 Type Safety**: Complete Pydantic schemas and type hints
- **🔍 Logging**: Structured logging with colored console output
- **⚙️ Configuration**: Environment-based settings with validation
- **🧪 Testability**: Service layer enables comprehensive unit testing
- **📦 Clean Imports**: Organized package structure with clear dependenciesvoice AI conversational agent that transforms natural speech into intelligent conversations through cutting-edge AI technologies.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green.svg)
![AssemblyAI](https://img.shields.io/badge/AssemblyAI-Speech--to--Text-orange.svg)
![Google Gemini](https://img.shields.io/badge/Google-Gemini--AI-red.svg)
![Murf.ai](https://img.shields.io/badge/Murf.ai-Text--to--Speech-purple.svg)

---

## 🌟 What Makes MurfAI Special?

MurfAI isn't just another chatbot—it's a **premium voice-first AI experience** that feels natural, responsive, and genuinely intelligent. Built with modern web technologies and powered by industry-leading AI services.

### ✨ Key Highlights
- **🎙️ One-Touch Voice Interface**: Simply tap to talk—no complex controls
- **🧠 Contextual Conversations**: Remembers your entire conversation history
- **⚡ Real-time Processing**: Lightning-fast speech-to-speech pipeline
- **🎨 Modern UI/UX**: Glass morphism design with beautiful animations
- **📱 Responsive Design**: Works seamlessly across all devices
- **🔒 Session Management**: Persistent conversations with unique session IDs

---

## 🏗️ Architecture & Technologies

### 🔄 Refactored Architecture
The application follows a **clean, modular architecture** with proper separation of concerns:

- **Service Layer**: Dedicated services for each third-party API integration
- **Schema Validation**: Pydantic models for type safety and validation  
- **Configuration Management**: Environment-based settings with validation
- **Structured Logging**: Professional logging with colored output and file storage
- **Error Handling**: Comprehensive error management and graceful failures
- **Session Management**: In-memory conversation tracking with proper state management

### 🔄 Voice Pipeline Flow
```
🎤 User Speech → 🎯 AssemblyAI → 🤖 Google Gemini → 🔊 Murf.ai → 🎵 Audio Response
```

### 🛠️ Tech Stack

**Backend Infrastructure:**
- **FastAPI** - High-performance async web framework
- **Python 3.8+** - Core runtime environment
- **Uvicorn** - Lightning-fast ASGI server

**AI & ML Services:**
- **AssemblyAI** - Enterprise-grade speech-to-text transcription
- **Google Gemini** - Advanced large language model for natural conversations
- **Murf.ai** - Premium text-to-speech synthesis with natural voices

**Frontend Technologies:**
- **Vanilla JavaScript** - Modern ES6+ for optimal performance
- **CSS3** - Advanced animations, glass morphism, and responsive design
- **HTML5** - Semantic markup with modern web APIs

**Additional Features:**
- **Session Management** - Persistent conversation memory
- **File Upload Handling** - Robust audio processing
- **CORS Support** - Cross-origin resource sharing
- **Error Handling** - Comprehensive error management

---

## 🚀 Features

### 🎯 Core Capabilities
- **Voice-to-Voice Conversations**: Natural speech input and audio responses
- **Intelligent Context Awareness**: AI remembers conversation history
- **Multi-Session Support**: Handle multiple concurrent conversations
- **Real-time Status Updates**: Visual feedback throughout the interaction
- **Modern Web Interface**: Responsive design that works everywhere

### 🎨 User Experience
- **Single-Button Interface**: Minimalist design for maximum usability
- **State-Aware Animations**: Visual feedback for recording, processing, and idle states
- **Conversation History**: Beautiful chat bubbles showing conversation flow
- **Session Controls**: Easy session management and conversation clearing
- **Mobile-First Design**: Optimized for touch interactions

### 🔧 Technical Features
- **Audio Format Support**: WebM audio recording and playback
- **Error Recovery**: Graceful handling of network and API failures
- **Environment Configuration**: Flexible setup with environment variables
- **Health Check Endpoint**: Built-in system monitoring
- **Static File Serving**: Efficient asset delivery

---

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Active internet connection for AI services

### 1. Clone the Repository
```bash
git clone https://github.com/aniketdeyx/30dayMurfAIChallenge.git
cd murfai
```

### 2. Create Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip3 install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file in the root directory with the following variables:

```env
# AssemblyAI Configuration
ASSEMBLYAI_API_KEY=your_assemblyai_api_key_here

# Google Gemini Configuration  
GEMINI_API_KEY=your_google_gemini_api_key_here

# Murf.ai Configuration
MURF_API_KEY=your_murf_api_key_here
```

### 5. API Key Setup Guide

**🔑 AssemblyAI API Key:**
1. Visit [AssemblyAI Console](https://www.assemblyai.com/)
2. Create an account and navigate to your dashboard
3. Copy your API key from the dashboard

**🔑 Google Gemini API Key:**
1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Create a new project or select existing one
3. Enable Gemini API and generate your API key

**🔑 Murf.ai API Key:**
1. Visit [Murf.ai](https://murf.ai/)
2. Sign up for an API account
3. Generate your API key from the developer console

### 6. Launch the Application
```bash
python3 main.py
```

The server will start on `http://127.0.0.1:8000`

---

## 🎮 Usage Guide

### Starting a Conversation
1. **Open your browser** and navigate to `http://127.0.0.1:8000`
2. **Grant microphone permissions** when prompted
3. **Tap the voice button** to start recording
4. **Speak naturally** - the AI will process your speech
5. **Listen to the response** - AI replies with natural voice

### Interface States
- **🔵 Idle (Blue)**: Ready to record - tap to start
- **🔴 Recording (Red)**: Actively listening - speak now
- **🟢 Processing (Teal)**: AI is thinking - please wait

### Session Management
- **New Session**: Create a fresh conversation
- **Clear Session**: Reset current conversation history
- **Session ID**: Unique identifier shown in the interface

---

## 🏛️ Project Structure

```
murfai/
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── README.md                  # Project documentation  
├── ARCHITECTURE.md            # Detailed architecture documentation
├── .env                       # Environment variables (create this)
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
│
├── app/                      # Main application package
│   ├── __init__.py           # Package initialization
│   ├── main.py               # FastAPI app configuration and routes
│   │
│   ├── core/                 # Core application modules
│   │   ├── config.py         # Settings and configuration
│   │   └── logging.py        # Structured logging setup
│   │
│   ├── schemas/              # Pydantic models and validation
│   │   └── __init__.py       # Request/response schemas
│   │
│   ├── services/             # Third-party service integrations
│   │   ├── assemblyai_service.py   # Speech-to-text service
│   │   ├── gemini_service.py       # LLM service  
│   │   ├── murfai_service.py       # Text-to-speech service
│   │   └── session_service.py      # Session management
│   │
│   └── api/                  # API route handlers
│       └── voice_chat.py     # Voice chat endpoint handlers
│
├── static/                   # Frontend assets
│   ├── index.html            # Modern conversational interface
│   ├── style.css             # Glass morphism design with animations
│   └── script.js             # Voice interaction logic
│
├── uploads/                  # Temporary audio file storage
└── logs/                     # Application logs (auto-created)
```

---

## 🔌 API Endpoints

### Core Endpoints

**`POST /agent/chat/{session_id}`**
- Primary voice conversation endpoint
- Accepts audio file uploads
- Returns transcription, AI response, and audio file
- Maintains conversation context per session

**`GET /health`**
- System health check endpoint
- Returns API status and availability

**`GET /`**
- Serves the main application interface
- Static file serving for frontend assets

---

## 🎯 Use Cases

### Personal Applications
- **Voice Assistant**: Personal AI companion for daily queries
- **Language Practice**: Conversational AI for language learning
- **Accessibility**: Voice-first interface for hands-free interaction

### Business Applications
- **Customer Service**: Intelligent voice support systems
- **Training Simulations**: AI-powered conversation practice
- **Voice Interfaces**: Integration into existing applications

### Educational Applications
- **Interactive Learning**: Voice-based educational content
- **Presentation Practice**: AI feedback for public speaking
- **Research Interviews**: Automated conversation analysis

---

## 🚧 Development Roadmap

### Planned Features
- [ ] **Multi-language Support**: Support for multiple languages
- [ ] **Voice Cloning**: Custom voice personalities
- [ ] **Conversation Analytics**: Detailed conversation insights
- [ ] **API Rate Limiting**: Production-ready request management
- [ ] **Database Integration**: Persistent conversation storage
- [ ] **User Authentication**: Secure user management
- [ ] **Real-time Streaming**: Continuous voice conversation
- [ ] **Mobile App**: Native iOS and Android applications

---

## 🤝 Contributing

We welcome contributions from the community! Here's how you can help:

### Ways to Contribute
- 🐛 **Bug Reports**: Found an issue? Let us know!
- 💡 **Feature Requests**: Have an idea? Share it with us!
- 🔧 **Code Contributions**: Submit pull requests
- 📖 **Documentation**: Help improve our docs
- 🎨 **UI/UX Improvements**: Design enhancements welcome

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Submit a pull request with a clear description

---

## 🐛 Troubleshooting

### Common Issues

**🎤 Microphone Access Denied**
- Ensure browser permissions are granted
- Check system privacy settings
- Try refreshing the page and allow permissions

**🔑 API Key Errors**
- Verify all API keys are correctly set in `.env`
- Check API key validity and quotas
- Ensure API services are active

**🌐 Network Issues**
- Check internet connectivity
- Verify firewall settings
- Try different network if issues persist

**🎵 Audio Playback Issues**
- Check browser audio settings
- Ensure speakers/headphones are working
- Try different browser if problems continue

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **AssemblyAI** for providing excellent speech-to-text capabilities
- **Google** for the powerful Gemini language model
- **Murf.ai** for natural-sounding text-to-speech synthesis
- **FastAPI Community** for the incredible web framework
- **Open Source Community** for inspiration and best practices

---

## 📞 Contact

**Developer**: Aniket Dey  
**GitHub**: [@aniketdeyx](https://github.com/aniketdeyx)  
**Project**: [30dayMurfAIChallenge](https://github.com/aniketdeyx/30dayMurfAIChallenge)

---

<div align="center">

**⭐ If you found this project helpful, please give it a star! ⭐**

*Built with ❤️ using cutting-edge AI technologies*

</div>
