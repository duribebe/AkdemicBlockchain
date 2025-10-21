from eth_utils import to_checksum_address
from bip32 import BIP32
from mnemonic import Mnemonic
from eth_keys import keys

def create_wallet():
    mnemonic = Mnemonic("english").generate()
    seed = Mnemonic.to_seed(mnemonic)
    bip32 = BIP32.from_seed(seed)
    derived_key = bip32.get_privkey_from_path("m/44'/60'/0'/0/0")
    private_key = keys.PrivateKey(derived_key)
    public_key = private_key.public_key
    address = to_checksum_address(public_key.to_address())
    return {
        "address": address,
        "private_key": private_key,
        "mnemonic": mnemonic
    }


if __name__ == "__main__":
    print("Generating...")
    generated_wallet =create_wallet()
    print("generated wallet", generated_wallet)