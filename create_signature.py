from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3

mnemonic = "12 words"
contract_address = "<Contract address>"
proof = "text proof"
nonce = 0 #Obtained from contract

seed_bytes = Bip39SeedGenerator(mnemonic).Generate()
bip44_mst = Bip44.FromSeed(seed_bytes, Bip44Coins.ETHEREUM)
bip44_acc = bip44_mst.Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT).AddressIndex(0)
account = Account.from_key(bip44_acc.PrivateKey().Raw().ToHex())

print("Permittee Address:", account.address)

data_hash = Web3.keccak(text=proof)

message_hash = Web3.solidity_keccak(
    ['address', 'bytes32', 'uint256'],
    [contract_address, data_hash, nonce]
)

eth_message = encode_defunct(message_hash)
signed = account.sign_message(eth_message)

signature = signed.signature.hex()

print("\n=== Copy these values to emitProofFor ===")
print(f"_permittee: {account.address}")
print(f"_proof: {proof}")
print(f"_nonce: {nonce}")
print(f"_signature: 0x{signature}")