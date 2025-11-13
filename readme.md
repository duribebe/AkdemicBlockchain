# Certificate API - Blockchain-Notarized Certificate Generator

API for generating and managing blockchain-notarized certificates with smart contract integration.

## Requirements

### System Requirements
- **Python**: 3.12.11
- **OS**: Ubuntu (fresh installation)
- **Base packages**: The following Ubuntu packages are required before installing Python dependencies:

```bash
sudo apt update
sudo apt install -y python3-pip python3-dev build-essential libssl-dev libffi-dev python3-setuptools python3-wheel
```

### Python Dependencies
All Python dependencies are listed in `requirements.txt` at the project root.

## Installation

### Step 1: Install Python Dependencies

```bash
pip3 install -r requirements.txt
```

### Step 2: Environment Configuration

Create a `.env` file in the project root with the following variables:

```dotenv
# Server Configuration
PORT=8000                                    # API server port

# Network Environment
NETWORK= --local                                # Options: --local, --test, --production
                                            # Each requires corresponding API, frontend, and smart contract environments

# Namespace Configuration
NAMESPACE=io.genobank.test                  # Namespace identifier for the application

# Certificate Verification
CERTIFICATE_VERIFIER_URL_BASE=https://yourdomain.com/certificate/verify-academic-transcript.html#
                                            # Base URL for certificate verification page

# Database Configuration
MONGO_DB_HOST=mongodb://127.0.0.1:27017/your_connection_string
                                            # MongoDB connection string
DB_NAME=enchufate-db                        # Database name

# Blockchain Configuration
EXECUTOR_WALLET_PK=0xYOUR_PRIVATE_KEY      # Private key of the wallet that deployed the Emitter smart contract
                                            # CRITICAL: Must be the owner/deployer of the Emitter contract

WEB3_PROVIDER=https://your-web3-provider.com
                                            # Web3 provider URL (e.g., Infura, Alchemy)

EMITTER_SM_ADDRESS=0xCONTRACT_ADDRESS      # Deployed Emitter smart contract address
EMITTER_SM_JSON_PATH=./sm/jsoni/certificateEmitter.json
                                            # Path to the Emitter contract ABI JSON file

# Authentication
MESSAGE=Sign this message to authenticate   # Custom message for signature authentication

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:5500       # Comma-separated list of allowed origins
```

#### Environment Variables Explanation

- **PORT**: Puerto en el que la API escuchará las peticiones
- **NETWORK**: Define el entorno de ejecución (LOCAL para desarrollo, TEST para pruebas, PRODUCTION para producción)
- **NAMESPACE**: Identificador único del namespace de la aplicación
- **CERTIFICATE_VERIFIER_URL_BASE**: URL base donde se redirigirá para verificar certificados
- **MONGO_DB_HOST**: String de conexión a la base de datos MongoDB
- **DB_NAME**: Nombre de la base de datos a utilizar
- **EXECUTOR_WALLET_PK**: Clave privada de la wallet que ejecutará las transacciones. **Debe ser la misma wallet que desplegó el contrato Emitter**
- **WEB3_PROVIDER**: URL del proveedor Web3 (Infura, Alchemy, u otro)
- **EMITTER_SM_ADDRESS**: Dirección del contrato inteligente Emitter desplegado en la blockchain
- **EMITTER_SM_JSON_PATH**: Ruta al archivo JSON con el ABI del contrato
- **MESSAGE**: Mensaje personalizado que se utilizará para las firmas de autenticación
- **ALLOWED_ORIGINS**: Orígenes permitidos para CORS (separados por comas)

## Running the API

Once installed and configured, start the API with:

```bash
python3 start.py
```

## Architecture

The API follows a three-layer architecture:

### 1. **Handlers**
Entry points that expose API endpoints to external clients. Main handlers:
- `certificates_handler`: Certificate creation and management
- `permittee_handler`: Permittee (authorized signer) management

### 2. **Services**
Intermediate layer providing business logic and serving as an interface between handlers and DAOs.

### 3. **DAOs (Data Access Objects)**
Lowest layer handling direct database connections and smart contract function calls.

## API Endpoints

### Authentication

Endpoints decorated with `@Auth.require_institution_token` require an institution session token passed via cookie.

### 1. Create Permittee (Owner Only)

**⚠️ Important**: Only the smart contract owner can add or remove permittees. The executor wallet (`EXECUTOR_WALLET_PK`) must be the same wallet that deployed the `emitter.sol` smart contract.

Creates a new permittee in the Emitter contract and stores their relationship with the institution in the database.

**Endpoint**: `POST /permittee/create`

**Headers**:
```
Cookie: DOCXAUTH=<institution_token>
```

**Request Body**:
```json
{
  "permittee_signature": "0xSIGNED_MESSAGE",
  "message": "MESSAGE_THAT_WAS_SIGNED"
}
```

**Description**: Adds a new authorized permittee to the Emitter contract and associates them with the calling institution.

---

### 2. Create Certificate Batch (Permittee Only)

Creates a batch of certificates from the same institution. Maximum ~300 certificates per batch.

#### Step 2.1: Request Meta-Transaction

**Endpoint**: `POST /certificate/get_certificate_meta_tx`

**Headers**:
```
Cookie: DOCXAUTH=<institution_token>
```

**Request Body**:
```json
{
  "permittee_address": "0xPERMITTEE_ADDRESS"
}
```

**Response**: Returns metadata that the permittee signer must sign.

#### Step 2.2: Create Batch

**Endpoint**: `POST /certificate/create_batch`

**Headers**:
```
Cookie: DOCXAUTH=<institution_token>
```

**Request Body**:
```json
{
  "permittee_signature": "0xCUSTOM_SIGNED_MESSAGE",
  "nonce": "NONCE_FROM_META_TX_RESPONSE",
  "meta_tx_signature": "0xSIGNED_META_TX",
  "signature_message": "PROOF_STRING",
  "representations_list": [
    {
      "student_name": "John Doe",
      "certificate_type": "Academic Transcript"
    }
  ]
}
```

**Description**: Creates multiple certificates in a single blockchain transaction using the signed meta-transaction.

---

### 3. Revoke Certificate (Permittee Only)

Revokes an existing certificate.

#### Step 3.1: Request Meta-Transaction

First, obtain a new meta-transaction by calling `get_certificate_meta_tx` (see Step 2.1).

#### Step 3.2: Revoke

**Endpoint**: `POST /certificate/revoke`

**Headers**:
```
Cookie: DOCXAUTH=<institution_token>
```

**Request Body**:
```json
{
  "permittee_address": "0xPERMITTEE_ADDRESS",
  "cert_id": "BLOCKCHAIN_CERTIFICATE_ID",
  "nonce": "NONCE_FROM_META_TX",
  "meta_tx_signature": "0xSIGNED_META_TX"
}
```

**⚠️ Important**: The `cert_id` is **NOT** the database ID, but the blockchain ID generated when the certificate was minted in the smart contract (see `create_batch` for details).

---

## Workflow Summary

1. **Setup**: Institution owner deploys Emitter smart contract and configures API
2. **Add Permittees**: Owner adds authorized permittees via `/permittee/create`
3. **Issue Certificates**: Permittees request meta-tx, sign it, and call `/certificate/create_batch`
4. **Revoke if Needed**: Permittees can revoke certificates via `/certificate/revoke` with a new meta-tx

## Security Notes

- Keep your `EXECUTOR_WALLET_PK` secure and never commit it to version control
- The executor wallet must have sufficient funds to pay for gas fees
- All permittee operations require proper signature authentication
- Institution tokens are required for all protected endpoints

## Support

For issues or questions, please refer to the smart contract documentation and ensure all blockchain configurations are correct.