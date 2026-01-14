# Hybrid Encryption System - Secure Chat Application

A Python-based secure chat application demonstrating hybrid encryption using RSA-2048 for key exchange and AES-256-GCM for message encryption, with real-time cryptographic visualization.

## 🔐 Features

- **Hybrid Encryption**: RSA-2048 + AES-256-GCM
- **Live Crypto Visualization**: See encryption/decryption in real-time
- **Custom Keys**: Users can provide their own AES encryption keys
- **Dual-Port Design**: Separate sender/receiver instances
- **Educational Mode**: Detailed crypto operation logs
- **Modern UI**: Glassmorphism design with animations
- **Multi-Client Support**: Server handles multiple concurrent connections

## 🚀 Quick Start

### Prerequisites
- Python 3.x
- pip

### Installation

1. Clone the repository:
```bash
git clone https://github.com/Sultan602414/cyber-chat-app.git
cd cyber-chat-app
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

1. **Start the Server**:
```bash
python server.py
```

2. **Start Sender** (in a new terminal):
```bash
python sender.py
```

3. **Start Receiver** (in another terminal):
```bash
python receiver.py
```

4. **Open in Browser**:
   - Sender: http://127.0.0.1:5000
   - Receiver: http://127.0.0.1:5001

## 📖 Usage

1. **Connect Both Clients**: Click "Connect & Establish Secure Channel" on both sender and receiver
2. **Optional**: Enter custom 64-character hex key for manual encryption
3. **Send Messages**: Type and send - watch the encryption/decryption process in real-time!

## 🏗️ Architecture

```
┌─────────┐         ┌─────────┐         ┌─────────┐
│ SENDER  │────────▶│ SERVER  │────────▶│RECEIVER │
│Port 5000│         │Port 65432│         │Port 5001│
└─────────┘         └─────────┘         └─────────┘
```

## 🔧 Technology Stack

- **Backend**: Python, Flask, Flask-SocketIO
- **Cryptography**: cryptography library (RSA-OAEP, AES-GCM)
- **Frontend**: HTML5, CSS3, JavaScript, Socket.IO
- **Networking**: TCP Sockets

## 📁 Project Structure

```
cyber-chat-app/
├── server.py              # Multi-client TCP server
├── sender.py              # Sender web interface (port 5000)
├── receiver.py            # Receiver web interface (port 5001)
├── crypto_utils.py        # RSA/AES cryptographic functions
├── verify_system.py       # Unit tests
├── templates/
│   └── index.html         # Web UI template
├── static/
│   └── style.css          # Modern styling
├── requirements.txt       # Dependencies
├── USAGE_GUIDE.md         # Detailed usage instructions
└── PRESENTATION_SLIDES.md # Presentation content

```

## 🧪 Testing

Run the verification tests:
```bash
python verify_system.py
```

## 🎓 Educational Value

This project demonstrates:
- Hybrid cryptosystem design
- Secure key exchange protocols
- Authenticated encryption (AEAD)
- Socket programming
- Real-time web communication
- Full-stack development

## 🔒 Security Features

✅ RSA-2048 with OAEP padding  
✅ AES-256-GCM (authenticated encryption)  
✅ Random nonce generation  
✅ Per-session encryption keys  
✅ Secure key transport  

## ⚠️ Disclaimer

This is an educational project for demonstrating cryptographic concepts. It is designed for local demonstration and learning purposes, not for production use.

## 📄 License

This project is for educational purposes as part of a Cyber Security course project.

## 👨‍💻 Author

Created as a semester project for Cyber Security course.

## 🙏 Acknowledgments

- Built using the `cryptography` library
- Inspired by modern secure messaging protocols
- Educational demonstration of hybrid encryption systems
