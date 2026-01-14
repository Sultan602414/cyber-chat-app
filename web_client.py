from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, disconnect
import socket
import threading
import eventlet
import binascii
from crypto_utils import load_public_key, generate_aes_key, encrypt_rsa, encrypt_aes, decrypt_aes

eventlet.monkey_patch()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, async_mode='eventlet')

HOST = '127.0.0.1'
PORT = 65432

# Session storage: sid -> {socket, aes_key, thread}
CLIENT_SESSIONS = {}

def log(sid, msg):
    """Helper to emit debug logs to a specific session."""
    print(f"[{sid}] {msg}")
    socketio.emit('debug_log', {'msg': msg}, room=sid)

def listen_to_server(sid, sock):
    """Background listener for a specific session's TCP socket."""
    while True:
        try:
            data = sock.recv(4096)
            if not data:
                break
            
            # Retrieve session state (in case it changed or for key access)
            session = CLIENT_SESSIONS.get(sid)
            if not session or not session['aes_key']:
                continue

            aes_key = session['aes_key']
            
            # Decrypt
            try:
                log(sid, f"[RX] Received {len(data)} bytes of ciphertext.")
                log(sid, f"[RX] Ciphertext (Hex): {data.hex()[:32]}...")
                
                decrypted_msg_bytes = decrypt_aes(aes_key, data)
                decrypted_msg = decrypted_msg_bytes.decode()
                
                log(sid, f"[RX] AES Decryption Successful.")
                log(sid, f"[RX] Plaintext: '{decrypted_msg}'")
                
                socketio.emit('message', {'msg': decrypted_msg, 'type': 'received'}, room=sid)
            except Exception as e:
                log(sid, f"[Error] Decryption Failed: {e}")
        except Exception:
            break
    
    # Cleanup on loop exit
    if sid in CLIENT_SESSIONS:
        log(sid, "[System] Disconnected from TCP Server.")
        CLIENT_SESSIONS.pop(sid, None)
    socketio.emit('status', {'status': 'Disconnected'}, room=sid)

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print(f"Client connected: {request.sid}")

@socketio.on('disconnect')
def handle_disconnect():
    sid = request.sid
    print(f"Client disconnected: {sid}")
    if sid in CLIENT_SESSIONS:
        try:
            CLIENT_SESSIONS[sid]['socket'].close()
        except:
            pass
        del CLIENT_SESSIONS[sid]

@socketio.on('connect_server')
def handle_connect_server(data):
    sid = request.sid
    
    if sid in CLIENT_SESSIONS:
        emit('status', {'status': 'Already Connected'}, room=sid)
        return

    manual_key_hex = data.get('manual_key', '').strip()

    try:
        log(sid, "[Handshake] Connecting to TCP Server...")
        tcp_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        tcp_client.connect((HOST, PORT))
        
        # 1. Handshake: Recv Public Key
        pem_key = tcp_client.recv(4096)
        log(sid, f"[Handshake] Received RSA Public Key ({len(pem_key)} bytes).")
        server_pub_key = load_public_key(pem_key)
        
        # 2. Handshake: Generate or Use Manual AES Key
        aes_key = None
        if manual_key_hex:
            try:
                aes_key = binascii.unhexlify(manual_key_hex)
                if len(aes_key) not in [16, 24, 32]:
                    raise ValueError("Key must be 16, 24, or 32 bytes.")
                log(sid, f"[Handshake] Using MANUAL AES Key: {aes_key.hex()}")
            except Exception as e:
                emit('status', {'status': f'Invalid Key: {e}'})
                tcp_client.close()
                return
        else:
            aes_key = generate_aes_key()
            log(sid, f"[Handshake] Generated AES Session Key: {aes_key.hex()}")

        # Encrypt Key with RSA
        log(sid, "[Handshake] Encrypting AES Key with RSA Public Key...")
        enc_key = encrypt_rsa(server_pub_key, aes_key)
        log(sid, f"[Handshake] Sending Encrypted Key Bundle ({len(enc_key)} bytes)...")
        tcp_client.sendall(enc_key)
        
        # Store Session
        CLIENT_SESSIONS[sid] = {
            'socket': tcp_client,
            'aes_key': aes_key
        }

        emit('status', {'status': 'Connected Securely'}, room=sid)
        emit('session_conf', {'aes_key': aes_key.hex()}, room=sid)
        log(sid, "[Handshake] Secure Connection Established.")
        
        # Start listener thread
        eventlet.spawn(listen_to_server, sid, tcp_client)
        
    except Exception as e:
        emit('status', {'status': f'Connection Failed: {e}'}, room=sid)
        log(sid, f"[Error] Connection Failed: {e}")

@socketio.on('send_message')
def handle_send_message(data):
    sid = request.sid
    msg = data['msg']
    
    session = CLIENT_SESSIONS.get(sid)
    if session:
        try:
            log(sid, f"[TX] Encrypting message: '{msg}'")
            enc_msg = encrypt_aes(session['aes_key'], msg.encode())
            
            log(sid, f"[TX] Ciphertext (Hex): {enc_msg.hex()[:32]}...")
            log(sid, f"[TX] Sending {len(enc_msg)} bytes...")
            
            session['socket'].sendall(enc_msg)
            emit('message', {'msg': msg, 'type': 'sent'}, room=sid)
        except Exception as e:
            emit('status', {'status': f'Send Error: {e}'}, room=sid)
            log(sid, f"[Error] Send Failed: {e}")
    else:
        emit('status', {'status': 'Not Connected to Server'}, room=sid)

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)
