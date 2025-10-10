import json
import re
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Any, Optional

import requests
from model.notarized_certificate import NotarizedCertificate


@dataclass
class Platform:
    network: "Network"
    signer: "PermitteeSigner"

    def notarize(self, representations: "PermitteeRepresentations", signature: bytes) -> "NotarizedCertificate":
        if not self.network or not self.signer:
            raise ValueError("Network and signer are required")
        if representations is None:
            raise ValueError("representations is required")
        if not signature:
            raise ValueError("signature is required")
        target_url = self._join_url(self.network.api_url_base, "certificates")
        print("\n target url: ", target_url)
        request_body = {
            "claim": "0x" + representations.get_claim().hex(),
            "signature": "0x" + signature.hex(),
            "permitteeSerial": self.signer.permittee_id,
        }
        try:
            resp = requests.post(
                target_url,
                json=request_body,
                headers={"Content-Type": "application/json"},
                timeout=30,
            )
            resp.raise_for_status()
            response_text = resp.text
            try:
                response_json = resp.json()
            except json.JSONDecodeError:
                response_json = None
        except requests.RequestException as e:
            raise RuntimeError(f"HTTP error: {e}")
        status_ok = False
        if isinstance(response_json, dict):
            status_val = self._find_in_obj(response_json, "status")
            status_ok = (status_val == 200)
        if not status_ok and "\"status\":200" in response_text:
            status_ok = True
        if not status_ok:
            raise RuntimeError("Server error: invalid status in response")
        tx_hash = self._find_in_obj(response_json, "txHash") if isinstance(response_json, dict) else None
        timestamp = self._find_in_obj(response_json, "timestamp") if isinstance(response_json, dict) else None
        genobank_signature = self._find_in_obj(response_json, "genobankSignature") if isinstance(response_json, dict) else None
        if not tx_hash:
            tx_hash = self._regex_extract(response_text, r"\"txHash\":\w*\"(0x[a-fA-F0-9]{64})\"",
                                          "Server error b (txHash missing)")
        if not timestamp:
            timestamp = self._regex_extract(response_text, r"\"timestamp\":\w*\"([0-9TZ.\-:]+)\"",
                                            "Server error c (timestamp missing)")
        if not genobank_signature:
            genobank_signature = self._regex_extract(response_text, r"\"genobankSignature\":\w*\"(0x[a-fA-F0-9]{130})\"",
                                                     "Server error d (genobankSignature missing)")
        notarized_time = self._parse_timestamp(timestamp)
        notarized_sig_bytes = self._hex_to_bytes(genobank_signature)
        tx_hash_bytes = self._hex_to_bytes(tx_hash)
        return NotarizedCertificate(
            permittee_representations=representations,
            permittee_signature=signature,
            notarized_time=notarized_time,
            notarized_signature=notarized_sig_bytes,
            tx_hash=tx_hash_bytes,
        )

    @staticmethod
    def _join_url(base: str, path: str) -> str:
        base = base or ""
        if not base.endswith("/"):
            base += "/"
        return base + path.lstrip("/")

    @staticmethod
    def _find_in_obj(obj: Any, key: str) -> Optional[Any]:
        if isinstance(obj, dict):
            if key in obj:
                return obj[key]
            for v in obj.values():
                found = Platform._find_in_obj(v, key)
                if found is not None:
                    return found
        elif isinstance(obj, list):
            for item in obj:
                found = Platform._find_in_obj(item, key)
                if found is not None:
                    return found
        return None

    @staticmethod
    def _regex_extract(text: str, pattern: str, err_msg: str) -> str:
        m = re.search(pattern, text)
        if not m:
            raise RuntimeError(err_msg)
        return m.group(1)

    @staticmethod
    def _hex_to_bytes(value: str) -> bytes:
        if value is None:
            raise ValueError("hex value is None")
        v = value.strip()
        if v.startswith(("0x", "0X")):
            v = v[2:]
        if len(v) % 2 == 1:
            v = "0" + v
        return bytes.fromhex(v)

    @staticmethod
    def _parse_timestamp(ts: str) -> datetime:
        ts = (ts or "").strip()
        if not ts:
            raise ValueError("timestamp is empty")
        if ts.isdigit():
            return datetime.fromtimestamp(int(ts) / 1000, tz=timezone.utc)
        iso = ts.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
