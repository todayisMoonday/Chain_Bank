# backend/app/blockchain/fabric_client.py
import subprocess
import json
from datetime import datetime
import os

# ===========================
# 기본 설정 (Windows 기준)
# ===========================
NETWORK_DIR = r"C:\Users\dmlwn\hyperledger-fabric\fabric-samples\test-network"
CHANNEL_NAME = "mychannel"
CHAINCODE_NAME = "merklecc"

ORDERER_CA = os.path.join(NETWORK_DIR, "organizations", "ordererOrganizations", 
                          "example.com", "orderers", "orderer.example.com", 
                          "msp", "tlscacerts", "tlsca.example.com-cert.pem")

ORG1_PEER_TLS = os.path.join(NETWORK_DIR, "organizations", "peerOrganizations", 
                             "org1.example.com", "peers", "peer0.org1.example.com", 
                             "tls", "ca.crt")

ORG2_PEER_TLS = os.path.join(NETWORK_DIR, "organizations", "peerOrganizations", 
                             "org2.example.com", "peers", "peer0.org2.example.com", 
                             "tls", "ca.crt")

# ===========================
# 환경 변수 설정 함수
# ===========================
def _env_vars():
    env = os.environ.copy()
    env["PATH"] = os.path.join(NETWORK_DIR, "..", "bin") + ";" + env["PATH"]
    env["FABRIC_CFG_PATH"] = os.path.join(NETWORK_DIR, "..", "config")
    env["CORE_PEER_LOCALMSPID"] = "Org1MSP"
    env["CORE_PEER_MSPCONFIGPATH"] = os.path.join(
        NETWORK_DIR, "organizations", "peerOrganizations", "org1.example.com", 
        "users", "Admin@org1.example.com", "msp"
    )
    env["CORE_PEER_ADDRESS"] = "localhost:7051"
    env["CORE_PEER_TLS_ENABLED"] = "true"
    env["CORE_PEER_TLS_ROOTCERT_FILE"] = ORG1_PEER_TLS
    return env

# ===========================
# 머클 루트 제출
# ===========================
def submit_root(user_id: str, merkle_root: str):
    timestamp = datetime.utcnow().isoformat() + "Z"
    payload = {
        "function": "SubmitRoot",
        "Args": [str(user_id), merkle_root, timestamp]
    }

    cmd = [
        "peer", "chaincode", "invoke",
        "-o", "localhost:7050",
        "--ordererTLSHostnameOverride", "orderer.example.com",
        "--tls",
        "--cafile", ORDERER_CA,
        "-C", CHANNEL_NAME,
        "-n", CHAINCODE_NAME,
        "--peerAddresses", "localhost:7051",
        "--tlsRootCertFiles", ORG1_PEER_TLS,
        "--peerAddresses", "localhost:9051",
        "--tlsRootCertFiles", ORG2_PEER_TLS,
        "-c", json.dumps(payload),
        "--waitForEvent"
    ]

    result = subprocess.run(cmd, env=_env_vars(), cwd=NETWORK_DIR, capture_output=True, text=True)
    return {
        "success": result.returncode == 0,
        "returncode": result.returncode,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
    }

# ===========================
# 사용자 머클 루트 조회
# ===========================
def get_roots(user_id: str):
    payload = {
        "function": "GetRoots",
        "Args": [str(user_id)]
    }

    cmd = [
        "peer", "chaincode", "query",
        "-C", CHANNEL_NAME,
        "-n", CHAINCODE_NAME,
        "-c", json.dumps(payload)
    ]

    result = subprocess.run(cmd, env=_env_vars(), cwd=NETWORK_DIR, capture_output=True, text=True)
    return {
        "success": result.returncode == 0,
        "returncode": result.returncode,
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
    }
