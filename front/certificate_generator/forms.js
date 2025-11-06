const permitteeSigner = new Wallet();
const message = "I want to proceed."

let certificatesMockList

const quantity = 1500
const fixedData = {
    "university_code": "institution_code_sample_009",
};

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
        const walletData = await permitteeSigner.decryptWallet(encrypted, password);
        permitteeSigner.importWallet(walletData.private_key)
        document.getElementById("id-wallet-address").innerHTML = permitteeSigner.account.address
        document.getElementById("id-certificate-generator-workspace").style.display = "block";
        certificatesMockList = window.generateFixtureMetadata(quantity, fixedData);
        document.getElementById('id-certificate-metadata-textarea').value= quantity
        console.log(certificatesMockList)
    } catch (error) {
        alert('Wrong password or file');
        console.error(error);
    }
}


async function generateCertificateHandler() {
    const start = performance.now();
    const batchSize = 300; 
    const totalCertificates = certificatesMockList.length;
    const totalBatches = Math.ceil(totalCertificates / batchSize);
    
    console.log(`Procesando ${totalCertificates} certificados en ${totalBatches} lotes de ${batchSize}`);
    
    const allCertificateUrls = [];
    const startTotal = performance.now();
    
    for (let i = 0; i < totalCertificates; i += batchSize) {
        const batchNumber = Math.floor(i / batchSize) + 1;
        const batch = certificatesMockList.slice(i, i + batchSize);
        
        console.log(`\nProcesando lote ${batchNumber}/${totalBatches} (${batch.length} certificados)...`);
        
        try {
            const certificateUrlList = await generateCertificateBatch(batch);
            allCertificateUrls.push(...certificateUrlList);
            
            console.log(`Lote ${batchNumber} completado. Total procesado: ${allCertificateUrls.length}/${totalCertificates}`);
        } catch (error) {
            console.error(`Error en lote ${batchNumber}:`, error);
        }
    }
    
    const endTotal = performance.now();
    const totalTime = ((endTotal - startTotal) / 1000).toFixed(2);
    const avgTimePerCert = totalCertificates > 0 ? ((endTotal - startTotal) / totalCertificates).toFixed(2) : 0;
    
    console.log(`\nProceso completado!`);
    console.log(`Total certificados: ${allCertificateUrls.length}`);
    console.log(`Tiempo total: ${totalTime} segundos`);
    console.log(`Tiempo promedio por certificado: ${avgTimePerCert} ms`);
    
    displayResults(allCertificateUrls);
    const end = performance.now(); 
    console.log(`La ejecución tardó ${end - start} milisegundos.`);
    return allCertificateUrls;
}

function displayResults(certificateUrlList) {
    const resultDiv = document.getElementById("id-url-result");
    
    if (certificateUrlList.length === 0) {
        resultDiv.innerHTML = '<p>No se generaron certificados</p>';
        return;
    }
    
    const displayLimit = 10;
    let html = `<h3>${certificateUrlList.length} certificados generados</h3>`;
    
    if (certificateUrlList.length <= displayLimit) {
        html += '<ul>';
        certificateUrlList.forEach((url, index) => {
            html += `<li><a href="${url}" target="_blank">Certificado ${index + 1}</a></li>`;
        });
        html += '</ul>';
    } else {
        html += `<p>Mostrando los primeros ${displayLimit} de ${certificateUrlList.length}:</p>`;
        html += '<ul>';
        certificateUrlList.slice(0, displayLimit).forEach((url, index) => {
            html += `<li><a href="${url}" target="_blank">Certificado ${index + 1}</a></li>`;
        });
        html += '</ul>';
        html += `<p>... y ${certificateUrlList.length - displayLimit} más</p>`;
        html += '<button onclick="downloadAllUrls()">Descargar todos los URLs</button>';
    }
    
    resultDiv.innerHTML = html;
}

function downloadAllUrls() {
    const resultDiv = document.getElementById("id-url-result");
    const links = Array.from(resultDiv.querySelectorAll('a')).map(a => a.href);
    
    const blob = new Blob([links.join('\n')], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'certificate-urls.txt';
    a.click();
    URL.revokeObjectURL(url);
}

async function generateCertificateBatch(certificatesList) {
    const start = performance.now();
    const representationsList = await getPermitteeRepresentationsList(certificatesList);
    const permitteeSignature = await permitteeSigner.signMessage(message);
    const permitteeSignatureList = representationsList.map(representation => {
        return representation.signature;
    });
    const metaTx = await getMetaTx(permitteeSigner.account.address, permitteeSignatureList);
    const metaTxSignature = await permitteeSigner.signMetaTransaction(
        metaTx?.emmitter,
        message,
        metaTx?.nonce
    );

    const response = await createCertificateBatch(
        permitteeSigner.bytesToHex(permitteeSignature),
        metaTxSignature,
        message,
        representationsList,
        metaTx?.nonce
    );

    const end = performance.now();
    console.log(`Lote procesado en ${((end - start) / 1000).toFixed(2)} segundos`);
    
    return response?.data?.certificate_list || [];
}

async function getPermitteeRepresentationsList(metadataList) {
    const network = selectNetwork(window.NETWORK);
    const promisesList = metadataList.map(async metadataObject => {
        const representationsObject = {
            ...metadataObject,
            emission_time: new Date(metadataObject.emission_time),
            graduation_date: new Date(metadataObject.graduation_date)
        };
        
        const representations = new PermitteeRepresentations({
            ...representationsObject,
            network: network
        });
        const permitteeSignature = await permitteeSigner.signRepresentationsRaw(representations);
        representations.setSignature(permitteeSigner.bytesToHex(permitteeSignature));
        return representations;
    });
    const representationsList = await Promise.all(promisesList);
    return representationsList;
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