// SPDX-License-Identifier: MIT
pragma solidity 0.8.30;

contract CertificateEmitter {
    
    enum Status { ACTIVE, REVOKED }
    
    struct Certificate {
        address permittee;
        Status status;
        uint256 issuedAt;
    }

    struct ProofCert{
        bytes32 id;
        bytes proof;
    }
    
    mapping(bytes32 => Certificate) public certificates;
    mapping(address => bool) public permittees;
    mapping(address => uint256) public nonces;
    address public immutable owner;
    
    event Proof(bytes32 indexed id, address indexed permittee, bytes proof, Status status);
    event ProofList(bytes32[] ids);
    event PermitteeAdded(address indexed permittee);
    event PermitteeRevoked(address indexed permittee);
    
    modifier onlyOwner() { require(msg.sender == owner, "Not owner"); _; }
    
    constructor() {
        owner = msg.sender;
        permittees[msg.sender] = true;
    }
    
    function addPermittee(address _permittee) external onlyOwner {
        require(_permittee != address(0), "Invalid address");
        require(!permittees[_permittee], "Already permittee");
        permittees[_permittee] = true;
        emit PermitteeAdded(_permittee);
    }
    
    function revokePermittee(address _permittee) external onlyOwner {
        require(permittees[_permittee] && _permittee != owner, "Cannot revoke");
        permittees[_permittee] = false;
        emit PermitteeRevoked(_permittee);
    }
    
    function emitProofFor(
        address _permittee,
        bytes calldata _proof,
        uint256 _nonce,
        bytes calldata _signature
    ) external onlyOwner returns (bytes32) {
        _validateMetaTx(_permittee, _hashData(_proof), _nonce, _signature);
        return _createCertificate(_permittee, _proof, 0);
    }

    function emitProofForBatch(
        address _permittee,
        bytes[] calldata _proofs,
        uint256 _nonce,
        string calldata _signature_proof,
        bytes calldata _signature
    ) external onlyOwner returns (bytes32[] memory) {
        bytes32[] memory ids = new bytes32[](_proofs.length);
        _validateMetaTx(_permittee, _hashData(_signature_proof), _nonce, _signature);
        for (uint256 i = 0; i < _proofs.length;) {
            ids[i] = _createCertificate(_permittee, _proofs[i], i); 
            unchecked { ++i; }
        }
        emit ProofList(ids);
        return ids;
    }

    function revokeFor(
        address _permittee,
        bytes32 _id,
        uint256 _nonce,
        bytes calldata _signature
    ) external onlyOwner {
        _validateMetaTx(_permittee, _id, _nonce, _signature);
        _revokeCertificate(_permittee, _id);
    }
    
    function emitProof(bytes calldata _proof) external returns (bytes32) {
        require(permittees[msg.sender], "Not permittee");
        return _createCertificate(msg.sender, _proof, 0);
    }
    
    function revoke(bytes32 _id) external {
        require(permittees[msg.sender], "Not permittee");
        _revokeCertificate(msg.sender, _id);
    }
    
    function isActive(bytes32 _id) external view returns (bool) {
        return certificates[_id].status == Status.ACTIVE;
    }
    
    function isPermittee(address _addr) external view returns (bool) {
        return permittees[_addr];
    }
    
    function getCertificate(bytes32 _id) external view returns (
        address permittee,
        Status status,
        uint256 issuedAt
    ) {
        Certificate memory cert = certificates[_id];
        return (cert.permittee, cert.status, cert.issuedAt);
    }
    
    function getNonce(address _permittee) external view returns (uint256) {
        return nonces[_permittee];
    }
    
    function _validateMetaTx(
        address _permittee,
        bytes32 _dataHash,
        uint256 _nonce,
        bytes calldata _signature
    ) private {
        require(permittees[_permittee], "Not permittee");
        require(_nonce == nonces[_permittee], "Invalid nonce");
        bytes32 messageHash = keccak256(abi.encodePacked(address(this), _dataHash, _nonce));
        bytes32 ethSignedHash = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", messageHash));
        require(_recover(ethSignedHash, _signature) == _permittee, "Invalid signature");
        nonces[_permittee]++;
    }
    
    function _createCertificate(
        address _permittee, 
        bytes calldata _proof,
        uint256 _batchIndex
    ) private returns (bytes32) {
        require(bytes(_proof).length > 0, "Empty proof");
        bytes32 id = keccak256(abi.encode(_proof, _permittee, block.timestamp, _batchIndex));
        require(certificates[id].issuedAt == 0, "Certificate exists");
        certificates[id] = Certificate({
            permittee: _permittee,
            status: Status.ACTIVE,
            issuedAt: block.timestamp
        });
        return id;
    }
    
    function _revokeCertificate(address _permittee, bytes32 _id) private {
        Certificate storage cert = certificates[_id];
        require(cert.issuedAt > 0, "Certificate not found");
        require(cert.permittee == _permittee, "Not your certificate");
        require(cert.status == Status.ACTIVE, "Already revoked");
        cert.status = Status.REVOKED;
    }
    
    function _hashData(string calldata data) internal pure returns (bytes32) {
        return keccak256(bytes(data));
    }

    function _hashData(bytes calldata data) internal pure returns (bytes32) {
        return keccak256(data);
    }

    function _recover(bytes32 _ethSignedHash, bytes memory _signature) private pure returns (address) {
        require(_signature.length == 65, "Invalid signature length");
        bytes32 r;
        bytes32 s;
        uint8 v;
        assembly {
            r := mload(add(_signature, 32))
            s := mload(add(_signature, 64))
            v := byte(0, mload(add(_signature, 96)))
        }
        if (v < 27) v += 27;
        require(v == 27 || v == 28, "Invalid v value");
        return ecrecover(_ethSignedHash, v, r, s);
    }
}