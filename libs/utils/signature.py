
from eth_account.messages import encode_defunct
from web3.auto import w3



class Signature:

	def recover_signer(self, signature, message):
		message = encode_defunct(text=message)
		recovered_wallet = w3.eth.account.recover_message(
						message,
						signature=signature
		)
		return recovered_wallet
