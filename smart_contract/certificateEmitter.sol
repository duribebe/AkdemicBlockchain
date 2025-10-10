// SPDX-License-Identifier: MIT
pragma solidity 0.8.20;

contract CertificateEmitter {
    
    enum Status { ACTIVE, REVOKED }
    
    struct Certificate {
        address permittee;
        Status status;
        uint256 issuedAt;
    }
    
    mapping(bytes32 => Certificate) public certificates;
    mapping(address => bool) public permittees;
    mapping(bytes32 => bool) public usedNonces;
    address public owner;
    
    event Proof(bytes32 indexed id, address indexed permittee, string proof, Status status);
    event PermitteeAdded(address indexed permittee);
    event PermitteeRevoked(address indexed permittee);
    
    modifier onlyOwner() { 
        require(msg.sender == owner, "Not owner"); 
        _; 
    }
    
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
        require(permittees[_permittee], "Not permittee");
        require(_permittee != owner, "Cannot revoke owner");
        permittees[_permittee] = false;
        emit PermitteeRevoked(_permittee);
    }
    
    function emitProofFor(
        address _permittee,
        string calldata _proof,
        uint256 _nonce,
        bytes calldata _signature
    ) external onlyOwner returns (bytes32) {
        _validateMetaTx(_permittee, _hashData(_proof), _nonce, _signature);
        return _createCertificate(_permittee, _proof);
    }
    
    function revokeFor(
        address _permittee,
        bytes32 _id,
        uint256 _nonce,
        bytes calldata _signature
    ) external onlyOwner {
        _validateMetaTx(_permittee, _id, _nonce, _signature);
        _revokeCertificate(_permittee, _id, false);
    }
    
    function ownerRevoke(bytes32 _id) external onlyOwner {
        Certificate storage cert = certificates[_id];
        require(cert.issuedAt > 0, "Certificate not found");
        require(cert.status == Status.ACTIVE, "Already revoked");
        
        cert.status = Status.REVOKED;
        emit Proof(_id, cert.permittee, "", Status.REVOKED);
    }
    
    function emitProof(string calldata _proof) external returns (bytes32) {
        require(permittees[msg.sender], "Not permittee");
        return _createCertificate(msg.sender, _proof);
    }
    
    function revoke(bytes32 _id) external {
        require(permittees[msg.sender], "Not permittee");
        _revokeCertificate(msg.sender, _id, false);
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
    
    function _validateMetaTx(
        address _permittee,
        bytes32 _dataHash,
        uint256 _nonce,
        bytes calldata _signature
    ) private {
        require(permittees[_permittee], "Not permittee");
        
        bytes32 nonceHash = keccak256(abi.encodePacked(_nonce));
        require(!usedNonces[nonceHash], "Nonce used");
        
        bytes32 messageHash = keccak256(abi.encodePacked(address(this), _dataHash, _nonce));
        bytes32 ethSignedHash = keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", messageHash));
        
        require(_recover(ethSignedHash, _signature) == _permittee, "Invalid signature");
        
        usedNonces[nonceHash] = true;
    }
    
    function _createCertificate(address _permittee, string calldata _proof) private returns (bytes32) {
        require(bytes(_proof).length > 0, "Empty proof");
        
        bytes32 id = keccak256(abi.encodePacked(_proof, _permittee, block.timestamp));
        require(certificates[id].issuedAt == 0, "Certificate exists");
        
        certificates[id] = Certificate({
            permittee: _permittee,
            status: Status.ACTIVE,
            issuedAt: block.timestamp
        });
        
        emit Proof(id, _permittee, _proof, Status.ACTIVE);
        return id;
    }
    
    function _revokeCertificate(address _permittee, bytes32 _id, bool _isOwner) private {
        Certificate storage cert = certificates[_id];
        require(cert.issuedAt > 0, "Certificate not found");
        require(cert.status == Status.ACTIVE, "Already revoked");
        
        if (!_isOwner) {
            require(cert.permittee == _permittee, "Not your certificate");
        }
        
        cert.status = Status.REVOKED;
        emit Proof(_id, _permittee, "", Status.REVOKED);
    }
    
    function _hashData(string calldata _data) private pure returns (bytes32) {
        return keccak256(abi.encodePacked(_data));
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