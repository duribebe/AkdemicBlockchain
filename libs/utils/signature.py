from eth_account.messages import encode_defunct
from web3.auto import w3

class Signature:
    def recover_signer(self, signature, message):
        if isinstance(signature, dict):
            ordered = [signature[str(i)] for i in range(len(signature))]
            signature = bytes(ordered)
        elif isinstance(signature, list):
            signature = bytes(signature)

        eth_message = encode_defunct(text=message)

        recovered_wallet = w3.eth.account.recover_message(
            eth_message,
            signature=signature
        )
        return recovered_wallet
