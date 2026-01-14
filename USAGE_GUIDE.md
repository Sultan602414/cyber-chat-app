# Quick Usage Guide - Custom Encryption Keys

## Using Your Own Encryption Key

Both the Sender and Receiver can use their own custom AES encryption keys for maximum security and control.

### How to Use Custom Keys

1. **Generate Your Key** (64 hex characters = 256 bits):
   - Example: `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`
   - Or use: `11111111111111111111111111111111111111111111111111111111111111111`
   - Or random: `3f8a9c2e5d7b1f4a6c8e0d2b9f5a7c3e1d8b4f6a2c9e5d7b3f1a8c6e4d2b0f9a`

2. **Sender Setup** (Port 5000):
   - Open `http://127.0.0.1:5000`
   - Paste your custom key in the input field
   - Click "🔐 Connect & Establish Secure Channel"
   - Your key will be used for all encryption

3. **Receiver Setup** (Port 5001):
   - Open `http://127.0.0.1:5001`
   - Paste a DIFFERENT custom key (or leave blank)
   - Click "🔐 Connect & Establish Secure Channel"
   - Their key will be used for all decryption

### What Happens

- **Sender encrypts** messages with their AES key
- **Server relays** the encrypted message
- **Server re-encrypts** with Receiver's AES key
- **Receiver decrypts** with their AES key

### Security Benefits

✅ **Full Control**: You choose your encryption key
✅ **Transparency**: See the exact key being used in the log
✅ **Educational**: Understand how hybrid encryption works
✅ **Customizable**: Use different keys for different sessions

### Example Keys to Try

**Sender Key**: `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`
**Receiver Key**: `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`

This makes it easy to identify which key encrypted which message in the logs!
