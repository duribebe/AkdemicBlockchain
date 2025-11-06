import re
from dataclasses import dataclass
from datetime import datetime, timezone
from eth_account.messages import defunct_hash_message


@dataclass
class PermitteeRepresentations:
    network: object
    university_code: int
    student_code: str
    id_document_hash: str
    degree_program: str
    emission_time: datetime
    graduation_date: datetime
    diploma_number: int
    academic_degree: str
    digital_diploma_hash: str
    rectors_signature: str
    deans_signature: str
    general_secretary_signature: str
    signature: str

    version_code: str = "V1"
    namespace_suffix: str = ".certificates.v1.permittee-certification"

    def __post_init__(self):
        if self.network is None:
            raise ValueError("Network is required")
        if not re.fullmatch(r"[A-Z0-9-]+", self.student_code):
            raise ValueError("Student code does not use required format")
        min_time = datetime(2000, 1, 1, tzinfo=timezone.utc)
        if self.emission_time < min_time:
            raise ValueError("Issue date is too early (before year 2000)")

    @classmethod
    def from_dict(cls, data: dict, network: object):
        def to_datetime(val):
            if isinstance(val, (int, float)):
                return datetime.fromtimestamp(val / 1000, tz=timezone.utc)
            if isinstance(val, str):
                try:
                    return datetime.fromisoformat(val.replace("Z", "+00:00"))
                except Exception:
                    pass
            if isinstance(val, datetime):
                return val
            raise ValueError(f"Invalid datetime format: {val}")

        return cls(
            network=network,
            university_code=data["university_code"],
            student_code=data["student_code"],
            id_document_hash=data["id_document_hash"],
            degree_program=data["degree_program"],
            emission_time=to_datetime(data["emission_time"]),
            graduation_date=to_datetime(data["graduation_date"]),
            diploma_number=data["diploma_number"],
            academic_degree=data["academic_degree"],
            digital_diploma_hash=data["digital_diploma_hash"],
            rectors_signature=data["rectors_signature"],
            deans_signature=data["deans_signature"],
            general_secretary_signature=data["general_secretary_signature"],
            signature=data["signature"],
        )

    def get_full_serialization(self) -> str:
        iso_emission_date = self.emission_time.isoformat(timespec="milliseconds").replace("+00:00", "Z")
        iso_graduation_date = self.graduation_date.isoformat(timespec="milliseconds").replace("+00:00", "Z")
        return "|".join([
            self.network.namespace_prefix + self.namespace_suffix,
            str(self.university_code),
            self.student_code,
            self.id_document_hash,
            self.degree_program,
            iso_emission_date,
            iso_graduation_date,
            str(self.diploma_number),
            self.academic_degree,
            self.digital_diploma_hash,
            self.rectors_signature,
            self.deans_signature,
            self.general_secretary_signature
        ])

    def get_tight_serialization(self) -> str:
        return "|".join([
            str(self.university_code),
            self.student_code,
            self.id_document_hash,
            self.degree_program,
            str(int(self.emission_time.timestamp() * 1000)),
            str(int(self.graduation_date.timestamp() * 1000)),
            str(self.diploma_number),
            self.academic_degree,
            self.digital_diploma_hash,
            self.rectors_signature,
            self.deans_signature,
            self.general_secretary_signature
        ])

    def get_claim(self) -> bytes:
        message_str = self.get_full_serialization()
        message_bytes = message_str.encode("utf-8")
        return defunct_hash_message(message_bytes)
