# NOTE: we need to delete f=thi file it was udes for testing only


from model.network import Network
from model.permittee_representations import PermitteeRepresentations
from cryptography.permittee_signer import PermitteeSigner
from network.platform import Platform
from datetime import datetime, timezone

def select_network (network_str):
    if network_str == "--local":
        return Network.LOCAL.value
    elif network_str == "--test":
        return Network.TEST.value
    elif network_str == "--production":
        return Network.PRODUCTION.value
    else:
        raise ValueError("You must specify --local, --test or --production network")
    
def generate_certificate(
        network_str,
        mnemonic,
        university_code,
        certificate_metadata
    ):
    selected_network = select_network(network_str)
    signer = PermitteeSigner(mnemonic, university_code)
    representations = PermitteeRepresentations(
        network = selected_network,
        university_code=signer.permittee_id,
        student_code = certificate_metadata["student_code"],
        id_document_hash = certificate_metadata["id_document_hash"],
        degree_program = certificate_metadata["degree_program"],
        emission_time = datetime.fromtimestamp(certificate_metadata["emission_time"] / 1000, tz=timezone.utc),
        graduation_date = datetime.fromtimestamp(certificate_metadata["graduation_date"] / 1000, tz=timezone.utc),
        diploma_number = certificate_metadata["diploma_number"],
        academic_degree = certificate_metadata["academic_degree"],
        digital_diploma_hash = certificate_metadata["digital_diploma_hash"],
        rectors_signature = certificate_metadata["rectors_signature"],
        deans_signature = certificate_metadata["deans_signature"],
        general_secretary_signature = certificate_metadata["general_secretary_signature"]
    )
    signature = signer.sign(representations)
    platform = Platform(selected_network, signer)
    certificate = platform.notarize(representations, signature)
    return certificate.to_url()

if __name__ == "__main__":
    network = '--local'
    mnemonic = 'wrong outside clever wagon father insane boy junk punch duck drift cupboard'
    university_code = 41

    certificate_metadata = {
        "student_code":"2025CIVIL12345",
        "id_document_hash":"a8f93b27c4e19d7f63d0e9a1b58a7c45d91c2f8b3a7d98e2c5f61a8e92b7c4d9",
        "degree_program":"Ingeniería Civil",
        "emission_time":1758736800000,
        "graduation_date":1558137600000,
        "diploma_number":"UNI-2025-000345",
        "academic_degree":"Titulado",
        "digital_diploma_hash":"7f8c9d2a6b5e4f3d8c1a0b9e7f6d5c4a3b2e1d0c9a8f7e6d5c4b3a2f1e0d9c8",
        "rectors_signature":"https://ipfs.genobank.app/ipfs/QmZtzee5TKEpX4ovJjqVd6XMCou782M4HUZreGG4MFx59J",
        "deans_signature":"https://ipfs.genobank.app/ipfs/QmXvjbmj3b7aGeqpK6dUMPxkEhJFKadgLLjiUDUMGzmdLk",
        "general_secretary_signature":"https://ipfs.genobank.app/ipfs/QmYPitb8tMHc8xCE2JmVCSKRL2YbDP59AbdW4vpN1HVZCu"
    }

    certificate_url = generate_certificate(
        network,
        mnemonic,
        university_code,
        certificate_metadata
    )
    print(certificate_url)


   

