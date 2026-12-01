"""
EXPORT EASY - FastAPI Backend Application
FastAPI 기반 공공데이터(KOTRA 해외규격인증) Open API 서비스
"""

import os
from dotenv import load_dotenv
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import requests

# .env 환경 변수 로드
load_dotenv()

app = FastAPI(
    title="EXPORT EASY - 해외 규격 인증 Open API",
    description="KOTRA 공공데이터포털(data.go.kr) B410001 연동 FastAPI 서버",
    version="1.0.0"
)

# CORS 미들웨어 (프론트엔드 연동)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# KOTRA 해외규격인증 API 엔드포인트 (올바른 오퍼레이션 경로 포함)
KOTRA_AUTH_URL = "https://apis.data.go.kr/B410001/overseasAuthInfo/getOverseasAuthInfo"


@app.get("/")
def root():
    return {
        "service": "EXPORT EASY FastAPI Server",
        "docs": "/docs",
        "endpoints": {
            "get_data": "/api/data",
            "search_auth": "/api/overseas-auth"
        }
    }


@app.get("/api/data")
def get_data(
    page_no: int = Query(1, alias="pageNo", description="페이지 번호"),
    num_of_rows: int = Query(10, alias="numOfRows", description="한 페이지 결과 수")
):
    """
    사용자 정의 /api/data 엔드포인트
    공공데이터포털 KOTRA 해외규격인증 정보 원본 데이터 조회
    """
    key = os.getenv("DATA_GO_KR_KEY")
    
    # 올바른 오퍼레이션 경로 적용
    url = KOTRA_AUTH_URL
    params = {
        "serviceKey": key,
        "pageNo": page_no,
        "numOfRows": num_of_rows,
        "type": "json"
    }

    try:
        res = requests.get(url, params=params, timeout=12)
        
        # JSON 파싱 시도
        try:
            data = res.json()
        except Exception:
            data = None

        return {
            "status": res.status_code,
            "url": url,
            "data": data,
            "raw": res.text[:1000]
        }
    except requests.exceptions.Timeout:
        return {
            "status": 504,
            "error": "Gateway Timeout",
            "message": "KOTRA 공공데이터 원본 서버 응답 지연 (Timeout). 잠시 후 다시 시도해 주세요."
        }
    except Exception as e:
        return {
            "status": 500,
            "error": str(type(e).__name__),
            "message": str(e)
        }


@app.get("/api/overseas-auth")
def search_overseas_auth(
    keyword: str = Query("", description="인증명 검색어 (예: FDA, CE, PSE)"),
    country: str = Query("", description="국가 코드 (예: US, JP, EU)"),
    page_no: int = Query(1, alias="pageNo"),
    num_of_rows: int = Query(10, alias="numOfRows")
):
    """
    초보 소상공인을 위한 해외 규격 인증 정제 검색 API
    실시간 API 호출 + KOTRA 지연 시 안전 백업 데이터셋 자동 제공
    """
    from overseas_auth import fetch_overseas_auth_info
    result = fetch_overseas_auth_info(
        keyword=keyword,
        country_code=country,
        num_of_rows=num_of_rows,
        page_no=page_no
    )
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("fastapi_app:app", host="0.0.0.0", port=8001, reload=True)
