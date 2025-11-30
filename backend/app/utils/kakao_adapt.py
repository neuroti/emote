# backend/app/utils/kakao_adapt.py
def kakao_to_candidate(doc: dict) -> dict:
    """location_agent 가 요구하는 dict 구조로 매핑"""
    return {
        "place_id": doc["id"],
        "place_name": doc["place_name"],
        "location": (float(doc["y"]), float(doc["x"])),   # (lat, lng)
        "distance": int(doc["distance"]),                 # m
        "raw": doc                                        # 원본 보존
    }