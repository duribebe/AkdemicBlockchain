from enum import Enum
from dataclasses import dataclass
from urllib.parse import urlparse
from dotenv import load_dotenv
import os

@dataclass(frozen=True)
class NetworkConfig:
    namespace_prefix: str
    certificate_url_base: str
    api_url_base: str
    geno_bank_io_address: str

    def __post_init__(self):
        try:
            urlparse(self.certificate_url_base)
            urlparse(self.api_url_base)
        except Exception:
            raise ValueError("URI base error")
        
class Network(Enum):
    load_dotenv()
    LOCAL = NetworkConfig(
        namespace_prefix="io.genobank.test",
        certificate_url_base=os.getenv('CERTIFICATE_VERIFIER_URL_BASE'),
        api_url_base="https://api-test.genobank.io/",
        geno_bank_io_address="0x795faFFc58648e435E3bD3196C4F75F8EFc4b306"
    )
    TEST = NetworkConfig(
        namespace_prefix="io.genobank.test",
        certificate_url_base=os.getenv('CERTIFICATE_VERIFIER_URL_BASE'),
        api_url_base="https://api-test.genobank.io/",
        geno_bank_io_address="0x795faFFc58648e435E3bD3196C4F75F8EFc4b306"
    )
    PRODUCTION = NetworkConfig(
        namespace_prefix="io.genobank",
        certificate_url_base=os.getenv('CERTIFICATE_VERIFIER_URL_BASE'),
        api_url_base="https://api.genobank.io/",
        geno_bank_io_address="0x633F5500A87C3DbB9c15f4D41eD5A33DacaF4184"
    )
