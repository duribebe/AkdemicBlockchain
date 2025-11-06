from config import Config
from web3 import HTTPProvider, Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account.messages import encode_defunct
from eth_account import Account
from faker import Faker
import random
from datetime import datetime, timedelta
import json

fake = Faker('es_ES')

class TestSM:
    
    def __init__(self, config_obj):
        self.config = config_obj
        self.web3 = Web3(HTTPProvider(self.config.WEB3_PROVIDER))
        self.web3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        self.executor_account = self.web3.eth.account.from_key(
            self.config.EXECUTOR_PK
        )
        sm_jsoni = self.load_sm(self.config.EMITTER_SM_JSON_PATH)
        self.contract = self.web3.eth.contract(
            address=self.config.EMITTER_SM_ADDRESS,
            abi=sm_jsoni["abi"],
        )

    def load_sm(self, path):
        jsoninterface = {}
        try:
            with open(path) as inFile:
                jsoninterface = json.load(inFile)
        except Exception as e:
            print(f"ERROR: Could not load file {path}: {e}")
        return jsoninterface
    
    def create_permittee(self, quantity, private_key=None, mnemonic=None, **fixed_values):
        if not private_key and not mnemonic:
            Account.enable_unaudited_hdwallet_features()
        perms = []
        for i in range(quantity):
            if private_key:
                if isinstance(private_key, list):
                    pk = private_key[i] if i < len(private_key) else private_key[-1]
                else:
                    pk = private_key
                account = Account.from_key(pk)
                mnem = None
            elif mnemonic:
                if isinstance(mnemonic, list):
                    mnem = mnemonic[i] if i < len(mnemonic) else mnemonic[-1]
                else:
                    mnem = mnemonic
                account = Account.from_mnemonic(mnem)
            else:
                account, mnem = Account.create_with_mnemonic()
            perm = {
                "address": account.address,
                "private_key": account.key.hex(),
                "mnemonic": mnem,
                "name": fake.name(),
                "email": fake.email(),
                "institution": fake.company(),
                "role": random.choice(["Rector", "Decano", "Secretario General", "Coordinador"]),
                "department": fake.job(),
                "phone": fake.phone_number(),
                "city": fake.city(),
                "country": fake.country(),
            }
            for key, value in fixed_values.items():
                if isinstance(value, list):
                    perm[key] = value[i] if i < len(value) else value[-1]
                else:
                    perm[key] = value
            if not private_key and not mnemonic:
                nonce = self.web3.eth.get_transaction_count(self.executor_account.address)
                tx = self.contract.functions.addPermittee(account.address).build_transaction({
                    'from': self.executor_account.address,
                    'nonce': nonce,
                    'gas': 200000,
                    'gasPrice': self.web3.eth.gas_price
                })
                signed_tx = self.web3.eth.account.sign_transaction(tx, self.config.EXECUTOR_PK)
                tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
                receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
                perm['tx_hash'] = receipt['transactionHash'].hex()
                perm['tx_status'] = receipt['status']
            else:
                perm['tx_hash'] = None
                perm['tx_status'] = None
            
            perms.append(perm)
            
        return perms

    def generate_certificates_metadata(self, quantity, institution_code, **fixed_values):
        certs = []
        degrees = ["Ingeniería Informática", "Ingeniería Civil", "Ingeniería Industrial", 
                   "Medicina", "Derecho", "Arquitectura", "Administración", "Contabilidad"]
        academic_degrees = ["Bachiller", "Titulado", "Magister", "Doctor"]
        
        for i in range(quantity):
            current_year = datetime.now().year
            graduation_year = random.randint(current_year - 5, current_year)
            
            cert = {
                "student_code": f"{graduation_year}{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{fake.random_int(100000, 999999)}",
                "university_code": institution_code,
                "id_document_hash": fake.sha256(),
                "degree_program": random.choice(degrees),
                "emission_time": int(datetime.now().timestamp() * 1000),
                "graduation_date": int(datetime(graduation_year, random.randint(1, 12), random.randint(1, 28)).timestamp() * 1000),
                "diploma_number": f"{institution_code}-{graduation_year}-{fake.random_int(100000, 999999)}",
                "academic_degree": random.choice(academic_degrees),
                "digital_diploma_hash": fake.sha256(),
                "rectors_signature": f"https://ipfs.genobank.app/ipfs/{fake.sha256()[:46]}",
                "deans_signature": f"https://ipfs.genobank.app/ipfs/{fake.sha256()[:46]}",
                "general_secretary_signature": f"https://ipfs.genobank.app/ipfs/{fake.sha256()[:46]}"
            }
            
            for key, value in fixed_values.items():
                if isinstance(value, list):
                    cert[key] = value[i] if i < len(value) else value[-1]
                else:
                    cert[key] = value
            
            certs.append(cert)
        return certs

    def emit_proof(self, proof_json):
        proof_str = json.dumps(proof_json, separators=(',', ':'))
        nonce = self.web3.eth.get_transaction_count(self.executor_account.address)
        tx = self.contract.functions.emitProof(proof_str).build_transaction({
            'from': self.executor_account.address,
            'nonce': nonce,
            'gas': 300000,
            'gasPrice': self.web3.eth.gas_price
        })
        signed_tx = self.web3.eth.account.sign_transaction(tx, self.config.EXECUTOR_PK)
        tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
        return self.web3.eth.wait_for_transaction_receipt(tx_hash)

    def emit_proof_batch(self, proofs_list):
        proofs_str = [json.dumps(p, separators=(',', ':')) for p in proofs_list]
        nonce = self.web3.eth.get_transaction_count(self.executor_account.address)
        tx = self.contract.functions.emitProofBatch(proofs_str).build_transaction({
            'from': self.executor_account.address,
            'nonce': nonce,
            'gas': 3000000,
            'gasPrice': self.web3.eth.gas_price
        })
        signed_tx = self.web3.eth.account.sign_transaction(tx, self.config.EXECUTOR_PK)
        tx_hash = self.web3.eth.send_raw_transaction(signed_tx.raw_transaction)
        return self.web3.eth.wait_for_transaction_receipt(tx_hash)

    def get_nonce(self, address):
        return self.contract.functions.getNonce(address).call()

    def is_permittee(self, address):
        return self.contract.functions.isPermittee(address).call()

    def is_active(self, cert_id):
        return self.contract.functions.isActive(cert_id).call()

    def get_certificate(self, cert_id):
        return self.contract.functions.getCertificate(cert_id).call()


if __name__ == "__main__":
    test = TestSM(Config)
    
    permittees = test.create_permittee(1, private_key='1ab8d248a6ed9029504c9a28a74c7f20cb0d7c06daa51ae8e78ccb2bab18c195')
    print(f"\nCreated {len(permittees)} permittees:")
    for p in permittees:
        print(f"\n  Name: {p['name']} ({p['role']})")
        print(f"  Address: {p['address']}")
        print(f"  Private Key: {p['private_key']}")
        print(f"  Mnemonic: {p['mnemonic']}")
        print(f"  TX Hash: {p['tx_hash']}")
        print(f"  TX Status: {'Success' if p['tx_status'] == 1 else 'Failed'}")