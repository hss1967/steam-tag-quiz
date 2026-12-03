import json
import os
import re
import time
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept-Language": "ko-KR,ko;q=0.9",
}
COOKIES = {
    "birthtime": "568022401",
    "lastagecheckage": "1-January-1988",
    "wants_mature_content": "1",
    "Steam_Language": "koreana",
}


def get_top_appids(limit=50):
    """스팀 실시간 동접자 상위 게임 AppID 추출"""
    url = "https://api.steampowered.com/ISteamChartsService/GetMostPlayedGames/v1/"
    res = requests.get(url, timeout=15)
    res.raise_for_status()
    ranks = res.json().get("response", {}).get("ranks", [])
    return [item["appid"] for item in ranks[:limit]]


def get_korean_tags(appid):
    """스팀 상점 페이지에서 한국어 유저 인기 태그 추출"""
    url = f"https://store.steampowered.com/app/{appid}/?l=koreana"
    res = requests.get(url, headers=HEADERS, cookies=COOKIES, timeout=15)
    if res.status_code != 200:
        return []

    soup = BeautifulSoup(res.text, "html.parser")
    tags = [
        re.sub(r"\s+", " ", a.get_text(strip=True))
        for a in soup.select("a.app_tag")
    ]
    return tags[:10]


def get_app_details(appid):
    """스팀 공식 상점 API로 메타데이터 추출"""
    url = f"https://store.steampowered.com/api/appdetails?appids={appid}&l=koreana&cc=KR"
    res = requests.get(url, headers=HEADERS, timeout=15)
    if res.status_code != 200:
        return None

    data = res.json().get(str(appid), {})
    if not data.get("success"):
        return None

    info = data["data"]
    if info.get("type") != "game":
        return None

    return {
        "appid": appid,
        "name": info.get("name", ""),
        "header_image": info.get("header_image", ""),
        "developers": info.get("developers", []),
        "release_date": info.get("release_date", {}).get("date", ""),
        "short_description": info.get("short_description", ""),
    }


def main():
    appids = get_top_appids(limit=50)
    games = []

    for appid in appids:
        try:
            details = get_app_details(appid)
            if not details:
                continue

            tags = get_korean_tags(appid)
            if len(tags) < 4:
                continue

            details["tags"] = tags
            games.append(details)
            print(f"[OK] {details['name']} ({len(tags)} tags)")
        except Exception as e:
            print(f"[SKIP] appid={appid}: {e}")

        time.sleep(1.5)

    os.makedirs("data", exist_ok=True)
    output = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(games),
        "games": games,
    }
    with open("data/games.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()