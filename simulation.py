import socket
import threading
import time
from crypto_utils import generate_rsa_keypair, serialize_public_key, load_public_key, generate_aes_key, encrypt_rsa, decrypt_rsa, encrypt_aes, decrypt_aes

HOST = '127.0.0.1'
PORT = 65434  # Use a distinct port for simulation

def run_server():
    print(f" [Server] Starting on {HOST}:{PORT}...")
    try:
        # Generate RSA Keys
        private_key, public_key = generate_rsa_keypair()
        print(" [Server] RSA Keypair Generated.")

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((HOST, PORT))
        server_socket.listen(1)
        
        print(" [Server] Waiting for connection...")
        conn, addr = server_socket.accept()
        print(f" [Server] Connected by {addr}")

        # Send Public Key
        print(" [Server] Sending RSA Public Key...")
        conn.sendall(serialize_public_key(public_key))

        # Receive AES Key
        print(" [Server] Waiting for encrypted AES key...")
        encrypted_keys = conn.recv(256)
        aes_key = decrypt_rsa(private_key, encrypted_keys)
        print(f" [Server] AES Key received and decrypted: {aes_key.hex()[:10]}... (truncated)")

        # Chat Loop Simulation
        while True:
            data = conn.recv(4096)
            if not data:
                break
            
            # Decrypt
            text = decrypt_aes(aes_key, data)
            print(f" [Server] Received encrypted message. Decrypted: '{text.decode()}'")
            
            # Auto-reply
            reply = f"Echo: {text.decode()}"
            print(f" [Server] Sending reply: '{reply}'")
            enc_reply = encrypt_aes(aes_key, reply.encode())
            conn.sendall(enc_reply)

    except Exception as e:
        print(f" [Server] Error: {e}")
    finally:
        server_socket.close()

def run_client():
    # Wait for server to start
    time.sleep(1) 
    print("\n [Client] Connecting to server...")
    
    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((HOST, PORT))

        # Receive Public Key
        pem_key = client_socket.recv(4096)
        server_pub_key = load_public_key(pem_key)
        print(" [Client] Received Server's RSA Public Key.")

        # Generate and Send AES Key
        aes_key = generate_aes_key()
        print(f" [Client] Generated AES Key: {aes_key.hex()[:10]}... (truncated)")
        
        enc_key = encrypt_rsa(server_pub_key, aes_key)
        print(" [Client] Encrypted AES key with RSA and sending...")
        client_socket.sendall(enc_key)

        # Exchange Messages
        messages = ["Hello Secure World!", "Is this encrypted?", "Bye!"]
        
        for msg in messages:
            print(f" [Client] Sending: '{msg}'")
            enc_msg = encrypt_aes(aes_key, msg.encode())
            client_socket.sendall(enc_msg)
            
            # Receive Reply
            response = client_socket.recv(4096)
            dec_response = decrypt_aes(aes_key, response)
            print(f" [Client] Received reply: '{dec_response.decode()}'")
            time.sleep(0.5)

    except Exception as e:
        print(f" [Client] Error: {e}")
    finally:
        client_socket.close()

if __name__ == "__main__":
    SERVER_THREAD = threading.Thread(target=run_server)
    SERVER_THREAD.start()
    
    run_client()
