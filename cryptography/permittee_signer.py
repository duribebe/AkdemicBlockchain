from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3

class PermitteeSigner:
    def __init__(self, twelve_word_passphrase: str, permittee_id: int):
        seed_bytes = Bip39SeedGenerator(twelve_word_passphrase).Generate()
        bip44_mst = Bip44.FromSeed(seed_bytes, Bip44Coins.ETHEREUM)
        bip44_acc = bip44_mst.Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)
        self.account = Account.from_key(bip44_acc.PrivateKey().Raw().ToHex())
        self.permittee_id = permittee_id
        self.signature = None


    def sign(self, representations) -> bytes:
        message_str = representations.get_full_serialization()
        eth_message = encode_defunct(text=message_str)
        signed = Account.sign_message(eth_message, self.account.key)
        r_bytes = signed.r.to_bytes(32, byteorder="big")
        s_bytes = signed.s.to_bytes(32, byteorder="big")
        v_bytes = signed.v.to_bytes(1, byteorder="big")
        return r_bytes + s_bytes + v_bytes

    def sign_meta_transaction(self, contract_address: str, proof: str, nonce: int) -> str:
        data_hash = Web3.keccak(text=proof)
        message_hash = Web3.solidity_keccak(
            ['address', 'bytes32', 'uint256'],
            [Web3.to_checksum_address(contract_address), data_hash, nonce]
        )
        eth_message = encode_defunct(message_hash)
        signed = self.account.sign_message(eth_message)
        return "0x" + signed.signature.hex()