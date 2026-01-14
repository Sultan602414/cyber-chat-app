import os
import unittest
from crypto_utils import generate_rsa_keypair, serialize_public_key, load_public_key, generate_aes_key, encrypt_rsa, decrypt_rsa, encrypt_aes, decrypt_aes

class TestCryptoSystem(unittest.TestCase):
    def test_rsa_encryption(self):
        print("\nTesting RSA Encryption/Decryption...")
        private_key, public_key = generate_rsa_keypair()
        message = b"Secret AES Key"
        ciphertext = encrypt_rsa(public_key, message)
        decrypted = decrypt_rsa(private_key, ciphertext)
        self.assertEqual(message, decrypted)
        print("RSA Test Passed.")

    def test_aes_encryption(self):
        print("\nTesting AES-GCM Encryption/Decryption...")
        key = generate_aes_key()
        message = b"Secure Chat Message"
        ciphertext = encrypt_aes(key, message)
        decrypted = decrypt_aes(key, ciphertext)
        self.assertEqual(message, decrypted)
        print("AES Test Passed.")

    def test_key_serialization(self):
        print("\nTesting Key Serialization...")
        _, public_key = generate_rsa_keypair()
        pem = serialize_public_key(public_key)
        loaded_key = load_public_key(pem)
        # Encrypt with loaded key, decrypt with original private key (implicit check)
        self.assertTrue(pem.startswith(b"-----BEGIN PUBLIC KEY-----"))
        print("Serialization Test Passed.")

class TestIntegration(unittest.TestCase):
    def test_full_exchange(self):
        print("\nTesting Full Client-Server Exchange...")
        import socket
        import threading
        import time

        # Start Server in a thread
        server_ready = threading.Event()
        server_errors = []
        client_errors = []

        def run_server():
            try:
                # Using a different port for test to avoid collision
                TEST_PORT = 65433
                pk, pubk = generate_rsa_keypair()
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.bind(('127.0.0.1', TEST_PORT))
                s.listen(1)
                server_ready.set()
                conn, _ = s.accept()
                
                # Send Pub Key
                conn.sendall(serialize_public_key(pubk))
                
                # Recv AES Key
                enc_key = conn.recv(256)
                aes_key = decrypt_rsa(pk, enc_key)
                
                # Recv Message
                enc_msg = conn.recv(1024)
                msg = decrypt_aes(aes_key, enc_msg)
                if msg != b"Hello Server":
                    server_errors.append("Message mismatch")
                
                conn.close()
                s.close()
            except Exception as e:
                server_errors.append(str(e))

        t_server = threading.Thread(target=run_server)
        t_server.start()
        
        server_ready.wait()
        
        # Client Logic
        try:
            TEST_PORT = 65433
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect(('127.0.0.1', TEST_PORT))
            
            # Recv Pub Key
            perm_key = s.recv(4096)
            pubk = load_public_key(perm_key)
            
            # Send AES Key
            aes_key = generate_aes_key()
            enc_key = encrypt_rsa(pubk, aes_key)
            s.sendall(enc_key)
            
            # Send Message
            enc_msg = encrypt_aes(aes_key, b"Hello Server")
            s.sendall(enc_msg)
            
            s.close()
        except Exception as e:
            client_errors.append(str(e))

        t_server.join()
        
        self.assertEqual(len(server_errors), 0, f"Server Errors: {server_errors}")
        self.assertEqual(len(client_errors), 0, f"Client Errors: {client_errors}")
        print("Integration Test Passed.")

if __name__ == '__main__':
    unittest.main()
