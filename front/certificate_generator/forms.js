const wallet = new Wallet();
const message = "I want to proceed."



async function importWallet() {
    const fileInput = document.getElementById('id-keystore-file');
    const passwordInput = document.getElementById('id-password');
    
    const file = fileInput.files[0];
    if (!file) {
        alert('Select a file');
        return;
    }
    
    const password = passwordInput.value;
    if (!password) {
        alert('Enter password');
        return;
    }
    
    try {
        const encrypted = await file.text();
        const walletData = await wallet.decryptWallet(encrypted, password);
        wallet.importWallet(walletData.private_key)
        document.getElementById("id-wallet-address").innerHTML = wallet.account.address
        document.getElementById("id-certificate-generator-workspace").style.display = "block";
    } catch (error) {
        alert('Wrong password or file');
        console.error(error);
    }
}


async function importFromMnemonicWallet() {
    const mnemonicInput = document.getElementById('id-mnemonic');
    const mnemonic = mnemonicInput.value;
    if (!mnemonic) {
        alert('Enter mnemonic');
        return;
    }
    try {
        wallet.importWallet(mnemonic)
        document.getElementById("id-wallet-address").innerHTML = wallet.account.address
        document.getElementById("id-certificate-generator-workspace").style.display = "block";
    } catch (error) {
        alert('Wrong password or file');
        console.error(error);
    }
}





async function generateCertificateHandler(){
    const certificateMetadata = JSON.parse(document.getElementById("id-certificate-metadata-textarea").value)
    const network = selectNetwork(window.NETWORK)
    const emissionTimeMs = certificateMetadata?.emission_time
    const graduationDateMs = certificateMetadata?.graduation_date
    const representationsObject = {
        university_code: certificateMetadata?.university_code,
        student_code: certificateMetadata?.student_code,
        id_document_hash: certificateMetadata?.id_document_hash,
        degree_program: certificateMetadata?.degree_program,
        emission_time: new Date(emissionTimeMs), 
        graduation_date: new Date(graduationDateMs), 
        diploma_number: certificateMetadata?.diploma_number,
        academic_degree: certificateMetadata?.academic_degree,
        digital_diploma_hash: certificateMetadata?.digital_diploma_hash,
        rectors_signature: certificateMetadata?.rectors_signature,
        deans_signature: certificateMetadata?.deans_signature,
        general_secretary_signature: certificateMetadata?.general_secretary_signature
    }

    // const representations = new PermitteeRepresentations(representationsObject);
    const representations = new PermitteeRepresentations({
        ...representationsObject,
        network: network
    });


    const permitteeSignature = await wallet.signRepresentationsRaw(representations)
    const metaTx = await getMetaTx(wallet.bytesToHex(permitteeSignature), representations.getFullSerialization())
    console.log("platform signature", metaTx?.platform_signature)
    const metaTxSignature = await wallet.signMetaTransaction(
        metaTx?.emmitter,
        metaTx?.platform_signature,
        metaTx?.nonce
    )
    console.log("metatx signature", metaTxSignature,"\n")
    await createCertificate(
        wallet.bytesToHex(permitteeSignature),
        metaTx?.platform_signature,
        representations.getFullSerialization(),
        metaTxSignature,
        representationsObject,
        metaTx?.notarized_time_ms
    )

}


function selectNetwork(networkStr) {
    if (networkStr === "--local") {
        return Network.LOCAL;
    } else if (networkStr === "--test") {
        return Network.TEST;
    } else if (networkStr === "--production") {
        return Network.PRODUCTION;
    } else {
        throw new Error("You must specify --local, --test or --production network");
    }
}