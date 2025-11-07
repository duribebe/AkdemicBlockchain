from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse, urlunparse, quote
from model.permittee_representations import PermitteeRepresentations


@dataclass(frozen=True)
class NotarizedCertificate:
    cert_id:bytes
    permittee_representations: PermitteeRepresentations
    permittee_emisor: str
    permittee_signature: bytes
    notarized_time: datetime
    notarized_signature: bytes
    nonce: int
    tx_hash: bytes

    def __post_init__(self):
        if self.permittee_representations is None:
            raise ValueError("permittee_representations is required")
        if not self.permittee_signature:
            raise ValueError("permittee_signature is required")
        if self.notarized_time is None:
            raise ValueError("notarized_time is required")
        if not self.notarized_signature:
            raise ValueError("notarized_signature is required")
        if not self.tx_hash:
            raise ValueError("tx_hash is required")

    @property
    def network(self):
        return self.permittee_representations.network

    def get_tight_serialization(self) -> str:
        return "|".join([
            self.permittee_representations.get_tight_serialization(),
            "0x" + self.permittee_signature.hex(),
            str(int(self.notarized_time.timestamp() * 1000)),
            "0x" + self.notarized_signature.hex(),
            "0x" + self.tx_hash.hex(),
            "0x" + self.cert_id.hex(),
        ])

    def get_full_serialization(self) -> str:
        iso_time = self.notarized_time.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        return "|".join([
            self.permittee_representations.get_full_serialization(),
            "0x" + self.permittee_signature.hex(),
            iso_time,
            "0x" + self.notarized_signature.hex(),
        ])

    def to_url(self) -> str:
        cert_base = urlparse(self.network.certificate_url_base)
        fragment = quote(self.get_tight_serialization(), safe="") 
        parts = (
            cert_base.scheme,
            cert_base.netloc,
            cert_base.path,
            "",
            "",
            fragment
        )
        return urlunparse(parts)
