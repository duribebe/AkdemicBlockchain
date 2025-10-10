async function getPermittee(serial) {
  return fetch(`${window.API_BASE}/permittees/${serial}`, {
    method: 'GET',
    headers: {
      "Content-type": "application/json; charset=UTF-8"
    },
  }).then((res) => {
    return res.json();
  }).catch((e) => {
    return { errors: [{message: e }]};
  });
}
async function getPermitteeProfile(serial, tag = '') {
  return fetch(`${window.API_BASE}/profiles/${serial}${tag !== '' ? `?${tag}=true` : ''}`, {
    method: 'GET',
    headers: {
      "Content-type": "application/json; charset=UTF-8"
    },
  }).then((res) => {
    return res.json();
  }).catch((e) => {
    return { errors: [{message: e }]};
  });
}

async function getCertificates(genobankHash) {
  return fetch(`${window.API_BASE}/certificates?filterGenobankHash=${genobankHash}`, {
    method: 'GET',
    headers: {
      "Content-type": "application/json; charset=UTF-8"
    },
  }).then((res) => {
    return res.json();
  }).catch((e) => {
    return { errors: [{message: e }]};
  });
}


async function getStudentProfile(studenCode){
    return fetch(`${window.ENCHUFATE_API}/studentProfile?studentCode=${studenCode}`, {
    method: 'GET',
    headers: {
      "Content-type": "application/json; charset=UTF-8"
    },
    }).then((res) => {
      return res.json();
    }).catch((e) => {
      return { errors: [{message: e }]};
    });
}


async function getInstitutionProfile(institutionCode){
    return fetch(`${window.ENCHUFATE_API}/institution?institutionCode=${institutionCode}`, {
    method: 'GET',
    headers: {
      "Content-type": "application/json; charset=UTF-8"
    },
    }).then((res) => {
      return res.json();
    }).catch((e) => {
      return { errors: [{message: e }]};
    });
}