import os
from typing import Optional, Callable, Dict, Any
from web3 import Web3
from dataclasses import dataclass


@dataclass
class TransactionResult:
    transaction_hash: bytes
    transaction_hash_hex: str
    block_number: int
    block_hash: str
    gas_used: int
    effective_gas_price: int
    status: int
    contract_address: Optional[str]
    from_address: str
    to_address: str
    events: Optional[Dict[str, Any]]
    raw_receipt: Dict[str, Any]


class Web3TransactionExecutor:
    
    def __init__(self, web3: Web3, executor_account):
        self.web3 = web3
        self.executor_account = executor_account
    
    def execute_transaction(
        self,
        contract_function: Callable,
        event_processor: Optional[Callable] = None
    ) -> TransactionResult:
        transaction_nonce = self.web3.eth.get_transaction_count(
            self.executor_account.address
        )
        
        transaction = contract_function.build_transaction({
            "from": self.executor_account.address,
            "nonce": transaction_nonce,
            "gas": 0,
            "gasPrice": self.web3.eth.gas_price
        })
        
        transaction["gas"] = self.web3.eth.estimate_gas(transaction)
        
        signed_transaction = self.web3.eth.account.sign_transaction(
            transaction,
            private_key=os.getenv("EXECUTOR_WALLET_PK")
        )
        
        transaction_hash = self.web3.eth.send_raw_transaction(
            signed_transaction.raw_transaction
        )
        
        receipt = self.web3.eth.wait_for_transaction_receipt(transaction_hash)
        
        tx_hash_hex = "0x" + transaction_hash.hex() if isinstance(transaction_hash, bytes) else transaction_hash
        
        events = None
        if event_processor:
            processed_events = event_processor(receipt)
            if processed_events:
                events = processed_events[0]["args"]
        
        return TransactionResult(
            transaction_hash=transaction_hash,
            transaction_hash_hex=tx_hash_hex,
            block_number=receipt.get("blockNumber"),
            block_hash="0x" + receipt.get("blockHash").hex() if isinstance(receipt.get("blockHash"), bytes) else receipt.get("blockHash"),
            gas_used=receipt.get("gasUsed"),
            effective_gas_price=receipt.get("effectiveGasPrice"),
            status=receipt.get("status"),
            contract_address=receipt.get("contractAddress"),
            from_address=receipt.get("from"),
            to_address=receipt.get("to"),
            events=events,
            raw_receipt=dict(receipt)
        )