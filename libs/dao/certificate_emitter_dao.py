import os
import json
from datetime import datetime, timezone
from web3 import HTTPProvider, Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account.messages import encode_defunct
from eth_utils import keccak
from libs.utils.web3_transaction_executor import Web3TransactionExecutor


class CertificateEmitterDAO:
    def __init__(self):
        self.web3 = Web3(HTTPProvider(os.getenv("WEB3_PROVIDER")))
        self.web3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        self.executor_account = self.web3.eth.account.from_key(
            os.getenv("EXECUTOR_WALLET_PK")
        )
        self.emitter_sm_jsoni = self.load_sm(os.getenv("EMITTER_SM_JSON_PATH"))
        self.emitter_sm = self.web3.eth.contract(
            address=os.getenv("EMITTER_SM_ADDRESS"),
            abi=self.emitter_sm_jsoni["abi"],
        )
        self.tx_executor = Web3TransactionExecutor(self.web3, self.executor_account)

    def load_sm(self, path):
        jsoninterface = {}
        try:
            with open(path) as inFile:
                jsoninterface = json.load(inFile)
        except Exception as e:
            print(f"ERROR: Could not load file {path}: {e}")
        return jsoninterface
    
    def get_last_nonce(self, permittee_address):
        last_nonce = self.emitter_sm.functions.getNonce(permittee_address).call()
        return last_nonce

    def add_permittee(self, permittee):
        return self.tx_executor.execute_transaction(
            self.emitter_sm.functions.addPermittee(permittee),
            self.emitter_sm.events.PermitteeAdded().process_receipt
        )
    

    def revoke_permittee(self, permittee_address):
        return self.tx_executor.execute_transaction(
            self.emitter_sm.functions.revokePermittee(permittee_address),
            self.emitter_sm.events.PermitteeRevoked().process_receipt
        )
    
    def revoke(self, permittee_address, cert_id, nonce, signature):
        return self.tx_executor.execute_transaction(
            self.emitter_sm.functions.revokeFor(
                permittee_address,
                cert_id,
                nonce,
                signature
            ),
            self.emitter_sm.events.Proof().process_receipt
        )
    
    def emit_proof_for(self, permittee_address, proof, signature):
        contract_nonce = self.get_last_nonce(permittee_address)
        return self.tx_executor.execute_transaction(
            self.emitter_sm.functions.emitProofFor(
                permittee_address,
                proof,
                contract_nonce,
                signature
            ),
            self.emitter_sm.events.Proof().process_receipt
        )

    def emit_proof_for_batch(self, permittee_address, proof_list, signature_message, signature):
        contract_nonce = self.get_last_nonce(permittee_address)
        return self.tx_executor.execute_transaction(
            self.emitter_sm.functions.emitProofForBatch(
                permittee_address,
                proof_list,
                contract_nonce,
                signature_message,
                signature
            ),
            self.emitter_sm.events.ProofList().process_receipt
        )


    def generate_platform_signature(self, permittee_signature: str) -> tuple[bytes, datetime]:
        timestamp = datetime.now(timezone.utc)
        timestamp_iso = self.parse_to_iso_string(timestamp)
        data = f"{os.getenv('NAMESPACE')}.certificates.v1.platform-certification|{permittee_signature}|{timestamp_iso}"
        eth_message = encode_defunct(text=data)
        signed = self.executor_account.sign_message(eth_message)
        return (signed.signature, timestamp)
    

    def parse_to_iso_string(self, dt: datetime) -> str:
        base = dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")
        return base[:-3] + "Z"

    
    @staticmethod
    def hex_to_bytes(value: str) -> bytes:
        if value is None:
            raise ValueError("hex value is None")
        v = value.strip()
        if v.startswith(("0x", "0X")):
            v = v[2:]
        if len(v) % 2 == 1:
            v = "0" + v
        return bytes.fromhex(v)