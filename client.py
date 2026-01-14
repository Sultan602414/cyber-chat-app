import socket
import threading
import sys
from crypto_utils import load_public_key, generate_aes_key, encrypt_rsa, encrypt_aes, decrypt_aes

HOST = '127.0.0.1'
PORT = 65432

def receive_messages(sock, aes_key):
    """Listens for incoming messages and decrypts them."""
    while True:
        try:
            data = sock.recv(4096)
            if not data:
                break
            # Decrypt message
            try:
                decrypted_msg = decrypt_aes(aes_key, data)
                print(f"\n[Server]: {decrypted_msg.decode()}")
            except Exception as e:
                print(f"\n[Error] Decryption failed: {e}")
        except ConnectionResetError:
            break

def client_program():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((HOST, PORT))
    except ConnectionRefusedError:
        print("[Client] Could not connect to server.")
        return

    # 1. Handshake: Receive Public Key
    print("[Client] Connected. Receiving Public Key...")
    pem_public_key = client_socket.recv(4096)
    server_public_key = load_public_key(pem_public_key)

    # 2. Handshake: Generate and Send Encrypted AES Key
    print("[Client] Generating AES Session Key...")
    aes_key = generate_aes_key()
    
    print("[Client] Encrypting and sending AES Key...")
    encrypted_aes_key = encrypt_rsa(server_public_key, aes_key)
    client_socket.sendall(encrypted_aes_key)

    print("[Client] Secure Connection Established.")

    # 3. Start Chat
    threading.Thread(target=receive_messages, args=(client_socket, aes_key), daemon=True).start()

    print("[Client] You can now type messages. Press Ctrl+C to exit.")
    try:
        while True:
            msg = input()
            if msg.lower() == 'exit':
                break
            encrypted_msg = encrypt_aes(aes_key, msg.encode())
            client_socket.sendall(encrypted_msg)
    except KeyboardInterrupt:
        print("\n[Client] Disconnecting.")
    finally:
        client_socket.close()

if __name__ == '__main__':
    client_program()
