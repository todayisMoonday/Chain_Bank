import hashlib

def sha256(data: str) -> str:
    """입력 문자열을 SHA-256 해시로 변환"""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

def build_merkle_root(hash_list: list[str]) -> str:
    """리스트 기반 머클 트리 루트 해시 계산"""
    if not hash_list:
        return ""

    # 복사본 생성 (원본 훼손 방지)
    hashes = hash_list.copy()

    # 홀수 개면 마지막 해시를 복제
    while len(hashes) > 1:
        new_level = []
        for i in range(0, len(hashes), 2):
            left = hashes[i]
            right = hashes[i + 1] if i + 1 < len(hashes) else left
            new_hash = sha256(left + right)
            new_level.append(new_hash)
        hashes = new_level

    return hashes[0]  # 루트 해시 반환
