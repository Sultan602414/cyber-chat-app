import socket
import threading
from crypto_utils import generate_rsa_keypair, serialize_public_key, decrypt_rsa, decrypt_aes, encrypt_aes

HOST = '127.0.0.1'
PORT = 65432

class ClientHandler:
    def __init__(self, conn, addr, server):
        self.conn = conn
        self.addr = addr
        self.server = server
        self.aes_key = None
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        try:
            # 1. Handshake: Send Public Key
            print(f"[Server] Client {self.addr} connected. Sending Public Key...")
            self.conn.sendall(serialize_public_key(self.server.public_key))

            # 2. Handshake: Receive Encrypted AES Key
            print(f"[Server] Waiting for AES Session Key from {self.addr}...")
            encrypted_aes_key = self.conn.recv(256)
            self.aes_key = decrypt_rsa(self.server.private_key, encrypted_aes_key)
            print(f"[Server] AES Key established with {self.addr}.")

            # 3. Message Loop
            while True:
                data = self.conn.recv(4096)
                if not data:
                    break
                
                # Decrypt incoming message
                try:
                    decrypted_msg_bytes = decrypt_aes(self.aes_key, data)
                    decrypted_msg = decrypted_msg_bytes.decode()
                    print(f"[{self.addr}]: {decrypted_msg}")
                    
                    # Broadcast to other clients
                    self.server.broadcast(decrypted_msg, self)
                except Exception as e:
                    print(f"[{self.addr}] Error/Decryption Failed: {e}")
                    # If decryption fails, it might be a malformed packet or disconnect
                    break
        except Exception as e:
            print(f"[Server] Client {self.addr} disconnected: {e}")
        finally:
            self.server.remove_client(self)
            self.conn.close()
    
    def send_message(self, msg_str):
        if self.aes_key:
            try:
                encrypted_msg = encrypt_aes(self.aes_key, msg_str.encode())
                self.conn.sendall(encrypted_msg)
            except Exception as e:
                print(f"Error sending to {self.addr}: {e}")

class ChatServer:
    def __init__(self):
        print("[Server] Generating RSA Keypair...")
        self.private_key, self.public_key = generate_rsa_keypair()
        self.clients = []
        self.lock = threading.Lock()
    
    def start(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        print(f"[Server] Multi-Client Chat Server listening on {HOST}:{PORT}")
        
        while True:
            conn, addr = server_socket.accept()
            with self.lock:
                client = ClientHandler(conn, addr, self)
                self.clients.append(client)

    def broadcast(self, message, sender):
        """Relays a message to all other clients."""
        with self.lock:
            for client in self.clients:
                if client != sender:
                    # Re-encrypt for the specific client (send message without port prefix)
                    client.send_message(message)

    def remove_client(self, client):
        with self.lock:
            if client in self.clients:
                self.clients.remove(client)
                print(f"[Server] Client {client.addr} removed.")

if __name__ == '__main__':
    server = ChatServer()
    server.start()
