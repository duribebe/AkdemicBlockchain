from eth_utils import to_checksum_address
from bip32 import BIP32
from mnemonic import Mnemonic
from eth_keys import keys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import os
import json
import base64

class Wallet:
    def create_wallet(self):
        mnemo = Mnemonic("english")
        mnemonic_phrase = mnemo.generate(strength=256)
        seed = mnemo.to_seed(mnemonic_phrase)
        bip32 = BIP32.from_seed(seed)
        derived_key = bip32.get_privkey_from_path("m/44'/60'/0'/0/0")
        private_key = keys.PrivateKey(derived_key)
        public_key = private_key.public_key
        address = to_checksum_address(public_key.to_address())
        
        return {
            "address": address,
            "private_key": private_key.to_hex(),
            "mnemonic": mnemonic_phrase
        }
    
    def encrypt_wallet(self, wallet_data, password):
        salt = os.urandom(16)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = kdf.derive(password.encode())
        
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)
        plaintext = json.dumps(wallet_data).encode()
        ciphertext = aesgcm.encrypt(nonce, plaintext, None)
        
        return base64.b64encode(salt + nonce + ciphertext).decode()