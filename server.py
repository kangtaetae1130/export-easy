"""
EXPORT EASY (소상공인의 AI 수출가이드 챗봇) - Python Backend Server
Dependency-free: runs on standard Python 3.8+ (http.server)
"""

import json
import os
import sys
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime

# .env 환경 변수 파일 로드
def _load_env():
    env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_file):
        try:
            from dotenv import load_dotenv
            load_dotenv(env_file)
        except ImportError:
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        os.environ.setdefault(k.strip(), v.strip().strip("'\""))

_load_env()

PORT = int(os.environ.get("PORT", 8000))
HOST = os.environ.get("HOST", "0.0.0.0")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(PUBLIC_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

COMMUNITY_FILE = os.path.join(DATA_DIR, "community.json")
USERS_FILE = os.path.join(DATA_DIR, "users.json")

# Initialize default community posts if not exists
DEFAULT_POSTS = [
    {
        "id": "post-1",
        "category": "수출신고후기",
        "badge": "공지/초보필독",
        "country": "전체",
        "title": "관세청 유니패스 전자상거래 간이수출신고 1분 만에 면장 발급받고 부가세 영세율 챙기세요!",
        "author": "수출꿈나무사장님",
        "authorRole": "수출 2년차 셀러",
        "date": "2026-10-25",
        "likes": 142,
        "commentsCount": 18,
        "keyTip": "FOB 400만원 이하는 관세청 유니패스 간이수출신고로 12개 항목만 넣으면 즉시 면장 발급! 부가세 10% 영세율 환급 필수입니다.",
        "content": "안녕하세요, 수출 2년차 꿀팁 나눕니다. 처음에 우체국이나 특송사로 그냥 목록통관 배송만 하다가 부가세 10% 영세율 환급을 못 받았던 뼈아픈 실수가 있었습니다.\n\n소상공인 사장님들 꼭 기억하세요!\nFOB 금액 400만원 이하 건은 관세청 유니패스(UNI-PASS)에서 '전자상거래 간이수출신고'를 이용하시면 됩니다.\n\n기존 일반 수출신고 항목이 57개나 되어 관세사 없이는 어려웠지만, 간이수출신고는 **12개 항목(출하예정일, 수취인, HS CODE, 금액, 중량 등)**만 넣으면 몇 초 만에 수출신고필증(수출면장)이 나옵니다.\n\n수출면장이 있어야:\n1. 분기별 부가세 신고 시 해외 매출로 잡혀 '영세율(매출세액 0%)' 적용받고 매입세액 전액 환급!\n2. 중기부, KOTRA 수출바우처 신청 시 공식 '수출실적 증빙'으로 가점 획득!\n\n수수료도 0원(무료)이니 반드시 유니패스에서 사업자 통관고유부호 만들고 시작하세요!"
    },
    {
        "id": "post-2",
        "category": "꿀팁/노하우",
        "badge": "미국 / 화장품",
        "country": "미국 (USA)",
        "title": "아마존 첫 입점 후 MoCRA 완료 & K-선크림으로 3개월 만에 월매출 1,500만원 돌파 후기",
        "author": "글로우케이대표",
        "authorRole": "K-뷰티 스타트업",
        "date": "2026-10-21",
        "likes": 98,
        "commentsCount": 24,
        "keyTip": "미국 FDA MoCRA 시설등록 무료 완료 + $800 면세한도(Section 321) 적극 활용",
        "content": "소규모로 자체 제작한 유기자차 선크림으로 미국 아마존에 도전했던 후기 남깁니다.\n처음에 미국 FDA 화장품 규제(MoCRA) 때문에 겁을 많이 먹었는데, KOTRA 해외시장뉴스와 미국 대행사들 통화해보니 시설등록(FEI) 및 제품 리스팅(SPL)을 2달에 걸쳐 마쳤습니다.\n\n처음엔 소량으로 테스트할 때 미국 소액면세(De Minimis) $800 규정 덕분에 미국 관세 없이 K-Packet과 특송으로 빠르게 보낼 수 있었어요. 미국 틱톡에서 한국 자외선차단제 백탁없고 가볍다는 입소문 타면서 첫 달 300만원, 3달차에 1,500만원 찍었습니다!\n초보 사장님들도 처음부터 수백개 컨테이너 보내지 마시고 소액면세로 소량 테스트 먼저 해보세요."
    },
    {
        "id": "post-3",
        "category": "실패/주의사례",
        "badge": "주의 / 통관주의",
        "country": "일본 (Japan)",
        "title": "[주의] 일본 큐텐에서 가죽 신발/니트 의류 보냈다가 10,000엔 미만인데도 관세 폭탄 맞은 썰",
        "author": "동대문슈즈마스터",
        "authorRole": "수제화 패션셀러",
        "date": "2026-10-18",
        "likes": 125,
        "commentsCount": 31,
        "keyTip": "일본은 가죽 신발, 가죽 제품, 일부 니트류가 소액면세(10,000엔) 제외 품목에 해당하여 관세가 부과됩니다!",
        "content": "사장님들 중에 일본으로 패션/잡화 판매하시는 분들 꼭 참고하세요!\n일본은 소액 면세 한도가 과세가격 10,000엔(약 16,666엔 물품대금)으로 알려져 있어서 당연히 면세될 줄 알았습니다. 5,000엔짜리 가죽 로퍼 2켤레를 EMS로 보냈는데...\n일본 세관에서 가죽 신발은 관세율이 무려 30% 또는 켤레당 4,300엔 중 높은 금액이 부과되는 품목이라 고객에게 관세 8,600엔이 청구되어 수취 거부되고 반송비까지 제가 물었습니다 ㅠㅠ\n\n일본 수출 시:\n1. 가죽 신발 및 가죽 의류\n2. 가죽제 가방 및 장갑\n3. 일부 편물/니트 의류\n는 소액면세 대상에서 제외되니 사전에 세관 규정 반드시 확인하세요!"
    },
    {
        "id": "post-4",
        "category": "물류/배송후기",
        "badge": "해외물류 꿀팁",
        "country": "전체",
        "title": "소상공인 2kg 이하 해외배송은 무조건 우체국 K-Packet 계약하세요 (FedEx/EMS 비교 분석)",
        "author": "핸드메이드랩",
        "authorRole": "수공예 액세서리 1인기업",
        "date": "2026-10-12",
        "likes": 89,
        "commentsCount": 15,
        "keyTip": "2kg 이하 경량 화물은 우체국 K-Packet 계약 시 배송비 건당 5,000~8,000원대로 대폭 절감",
        "content": "귀걸이, 포토카드, 비쥬 단품, 화장품 1~2개 파시는 소규모 셀러분들께 꿀팁 드립니다.\n\n처음에 잘 몰라서 우체국 창구 가서 EMS 보냈더니 기본 25,000원부터 시작해서 배송비 때문에 남는 게 없었습니다.\n우체국 계약 택배 중 'K-Packet'이라는 소형 포장물 전용 계약이 있습니다.\n- 조건: 월 일정 건수(최근엔 월 10~20건 이상 또는 신규 사업자 완화)\n- 요금: 미국 기준 200g~500g 화물이 약 7,000원~12,000원대!\n- 추적(Tracking): 우체국 EMS 행방조회 시스템과 미국 USPS 연동되어 풀 트래킹 지원\n\nEMS 대비 절반 이하 가격으로 마진이 확 살아납니다. 가까운 총괄우체국 기업영업과에 전화해서 계약하세요!"
    }
]

def load_community_posts():
    if os.path.exists(COMMUNITY_FILE):
        try:
            with open(COMMUNITY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return DEFAULT_POSTS
    with open(COMMUNITY_FILE, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_POSTS, f, ensure_ascii=False, indent=2)
    return DEFAULT_POSTS

def save_community_posts(posts):
    with open(COMMUNITY_FILE, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)


# Trend dataset for the countries
COUNTRY_TRENDS = {
    "US": {
        "name": "미국 (USA)",
        "currency": "USD",
        "deMinimis": "$800 USD (Section 321)",
        "hotItems": [
            {
                "id": "us-1",
                "title": "K-Sunscreen (한국 유기자차 선크림)",
                "growth": "+216%",
                "hsCode": "3304.99",
                "category": "K-뷰티",
                "tag": "급상승",
                "desc": "백탁 없이 수분크림처럼 가볍게 발리는 텍스처로 틱톡 인플루언서 바이럴 급증. MoCRA 규정 준수 필수.",
                "targetAudience": "Z세대, 스킨케어 관심층",
                "marginTip": "원가 3,500원선 제조 시 미국 현지 18~22달러 판매 가능하여 마진율 45% 이상 기대."
            },
            {
                "id": "us-2",
                "title": "PDRN / 마이크로니들 앰플",
                "growth": "+155%",
                "hsCode": "3304.99",
                "category": "K-뷰티",
                "tag": "인기폭발",
                "desc": "피부과 홈에스테틱 트렌드 확산으로 고효능 스피큘/스피큘러 앰플 수요 폭증.",
                "targetAudience": "3040 안티에이징 관심층",
                "marginTip": "고기능성 세럼군으로 $28~$35 프리미엄 가격대 형성."
            },
            {
                "id": "us-3",
                "title": "비건/글루텐프리 K-분식 스낵",
                "growth": "+138%",
                "hsCode": "1902.50",
                "category": "K-푸드",
                "tag": "스테디",
                "desc": "비건 식단을 지향하는 Z세대를 위한 상온 보관 간편 퓨전 스낵(약과, 쌀떡볶이, 김부각).",
                "targetAudience": "비건, 아시안 스낵 선호 2030",
                "marginTip": "부피 대비 무게가 가벼워 K-Packet 발송 시 물류비 절감 탁월."
            },
            {
                "id": "us-4",
                "title": "귀여운 플러시 백참 / 아크릴 키링",
                "growth": "+186%",
                "hsCode": "3926.90",
                "category": "K-굿즈",
                "tag": "급상승",
                "desc": "가방 꾸미기(Bag Charm Decorating) 유행에 맞춘 감성 디자인 캐릭터 인형 및 아크릴 키링.",
                "targetAudience": "1020 젠지세대 여포터",
                "marginTip": "개당 중량 50g 이하로 소포 우편 최적화 품목."
            },
            {
                "id": "us-5",
                "title": "클렌징 오일 & 밤 (모공케어)",
                "growth": "+95%",
                "hsCode": "3304.99",
                "category": "K-뷰티",
                "tag": "스테디",
                "desc": "더블 클렌징(Double Cleansing) 문화가 미국 현지 표준 세안법으로 정착.",
                "targetAudience": "뷰티 메이크업 사용자 전반",
                "marginTip": "대용량 밤 형태는 누액 방지 포장이 핵심."
            },
            {
                "id": "us-6",
                "title": "전통 자개 / 문양 세라믹 텀블러 소품",
                "growth": "+85%",
                "hsCode": "6912.00",
                "category": "라이프스타일",
                "tag": "신규유망",
                "desc": "명사(Etsy) 및 인디마켓 편집샵에서 독특한 한국 전통 미학 제품 프리미엄 판매.",
                "targetAudience": "선물용, 홈카페 인테리어 매니아",
                "marginTip": "파손 방지 완충 에어캡 포장 시 부피무게 주의."
            }
        ],
        "platforms": [
            {"platform": "Amazon US", "strategy": "FBA 입고 전 FBM 소액테스트, FDA MoCRA 시설등록 필수"},
            {"platform": "TikTok Shop US", "strategy": "현지 크리에이터 샘플 시딩 및 쇼퍼블 비디오 바이럴 공략"}
        ],
        "nichePicks": [
            "민감성 분체 맞춤형 토너 패드 (초보 진입 용이)",
            "포토카드 바인더 & 탑로더 데코 키트 (마진율 50% 이상)",
            "저당 튜브형 고추장/쌈장 소스 (FDA 식품시설 등록 필수)"
        ]
    },
    "JP": {
        "name": "일본 (Japan)",
        "currency": "JPY",
        "deMinimis": "10,000엔 (약 $90 USD, 가죽/신발류 제외)",
        "hotItems": [
            {
                "id": "jp-1",
                "title": "CICA / 티트리 진정 스킨패드",
                "growth": "+174%",
                "hsCode": "3304.99",
                "category": "K-뷰티",
                "tag": "급상승",
                "desc": "일본 큐텐 메가와리 베스트셀러 진정 패드. 일본 후생노동성 성분 규제 적합 품목.",
                "targetAudience": "1030 민감성 트러블 피부층",
                "marginTip": "큐텐 메가와리 쿠폰 할인 감안하여 가격 구조 설계 필요."
            },
            {
                "id": "jp-2",
                "title": "오버핏 스트릿 K-패션 후드티/팬츠",
                "growth": "+142%",
                "hsCode": "6109.10",
                "category": "K-패션",
                "tag": "인기폭발",
                "desc": "동대문 디자이너 브랜드의 와이드 팬츠, 유니섹스 그래픽 티셔츠.",
                "targetAudience": "하라주쿠/시부야 1020 패션층",
                "marginTip": "일본 관세율 10~12% 고려 및 섬유 혼용률 일본어 라벨링 부착 권장."
            },
            {
                "id": "jp-3",
                "title": "동결건조 딸기 초콜릿 & 허니버터 아몬드",
                "growth": "+115%",
                "hsCode": "1806.90",
                "category": "K-푸드",
                "tag": "스테디",
                "desc": "돈키호테 인기 한국 과자 라인업, 선물용 패키지 인기.",
                "targetAudience": "패밀리, 선물용 수요",
                "marginTip": "유통기한 6개월 이상 필수 확보."
            }
        ],
        "platforms": [
            {"platform": "Qoo10 Japan", "strategy": "메가와리(분기별 대규모 할인전) 타겟 랭킹 진입"},
            {"platform": "Rakuten", "strategy": "상세페이지 일본어 현지화 및 리뷰 이벤트 중심 운영"}
        ],
        "nichePicks": [
            "네일 젤 스트립 & 아트 스티커 (우편 배송 가능)",
            "K-아이돌 포토카드 홀더 & 키링 (팬덤 직구)",
            "저칼로리 곤약 젤리 음료"
        ]
    },
    "SG": {
        "name": "싱가포르 (Singapore)",
        "currency": "SGD",
        "deMinimis": "SGD 400 이하 관세 면제 (단, GST 9% 부과)",
        "hotItems": [
            {
                "id": "sg-1",
                "title": "쿨링 선쿠션 & 미스트 (열대기후 특화)",
                "growth": "+190%",
                "hsCode": "3304.99",
                "category": "K-뷰티",
                "tag": "급상승",
                "desc": "동남아 고온다습 기후에 맞춘 유분 컨트롤 피지 조절 쿠션.",
                "targetAudience": "2040 직장인 및 야외활동층",
                "marginTip": "Shopee 싱가포르 SLS 물류 활용 시 저렴한 현지 배송 가능."
            },
            {
                "id": "sg-2",
                "title": "간편 한식 밀키트 & 파우치 죽",
                "growth": "+130%",
                "hsCode": "2104.10",
                "category": "K-푸드",
                "tag": "인기폭발",
                "desc": "할랄(Halal) 인증 또는 논포크(Non-Pork) 식재료 기반 한식 간편식.",
                "targetAudience": "싱가포르 맞벌이 부부 및 한류 팬",
                "marginTip": "레토르트 상온 보관 제품 선정 필수."
            }
        ],
        "platforms": [
            {"platform": "Shopee SG", "strategy": "Shopee Logistics Service(SLS) 국내 김포 물류센터 입고 연계"},
            {"platform": "Lazada SG", "strategy": "공식 플래그십 스토어 LazMall 인증 등록"}
        ],
        "nichePicks": [
            "미니 텀블러 에코백 홀더",
            "아동용 한글 학습 자석 교구",
            "한국산 앰플 마스크팩 번들 세트"
        ]
    },
    "EU": {
        "name": "유럽연합 (EU - 독일/프랑스 등)",
        "currency": "EUR",
        "deMinimis": "소액면세 폐지(모든 물품 VAT 19~23% 과세, 150유로 이하 관세 0%)",
        "hotItems": [
            {
                "id": "eu-1",
                "title": "클린뷰티 유기농 토너 & 세럼 (CPNP 인증)",
                "growth": "+145%",
                "hsCode": "3304.99",
                "category": "K-뷰티",
                "tag": "급상승",
                "desc": "유럽 화장품 규정(CPNP)을 통과한 비건/친환경 비자극 스킨케어.",
                "targetAudience": "에코 뷰티 선호 유럽 소비자",
                "marginTip": "CPNP 대행 비용이 발생하므로 다품종 소량보다 핵심 1~2개 집중."
            },
            {
                "id": "eu-2",
                "title": "전통 누비 자켓 & 친환경 린넨 패션",
                "growth": "+112%",
                "hsCode": "6202.40",
                "category": "K-패션",
                "tag": "유망",
                "desc": "한복의 현대적 재해석 모던 한복 셔츠와 자수 디테일 소품.",
                "targetAudience": "문화 예술 및 유니크 패션 선호층",
                "marginTip": "한-EU FTA 원산지증명서 구비 시 관세 0% 특혜 적용."
            }
        ],
        "platforms": [
            {"platform": "Amazon DE / FR", "strategy": "IOSS 번호 연동 및 부가세 사전 납부(DDP) 필수 세팅"},
            {"platform": "Zalando / Etsy EU", "strategy": "독일어/불어 로컬라이징 및 친환경 패키징 강조"}
        ],
        "nichePicks": [
            "한글 레터링 디자인 문구/스티커",
            "친환경 옥수수 전분 수세미/욕실용품",
            "전통 한지 다이어리 & 캘리그라피 세트"
        ]
    }
}


# Intelligent Trade Domain Knowledge Base for AI Consultant
TRADE_KNOWLEDGE = {
    "mocra": """**[미국 FDA 화장품 규제 MoCRA 핵심 가이드]**

2023년 말부터 본격 시행된 미국의 '화장품 규제 현대화법(MoCRA)'은 미국에 화장품을 수출하는 모든 기업에 적용됩니다.

1. **소규모 사업자(Small Business) 면제 혜택 확인**:
   - 지난 3년간 미국 내 연평균 총매출이 **100만 달러(약 13억원) 미만**인 소상공인은 제조시설 등록(Facility Registration)과 제품 리스팅(Product Listing) 의무가 원칙적으로 **면제**됩니다.
   - 단, 눈 주위 사용 제품, 주사형, 점막 접촉 제품은 매출과 무관하게 필수 등록 대상입니다.

2. **반드시 지켜야 할 필수 사항**:
   - **안전성 입증 자료(Safety Substantiation)**: 제품이 안전함을 증명하는 성분 분석 및 테스트 성적서 보관.
   - **라벨링 요건**: 제품 용기/단상자에 부작용 보고를 위한 **미국 내 연락처(미국 주소, 전화번호 또는 전자 연락처)** 기재 의무.
   - **유해 사례 보고(Adverse Event Reporting)**: 중대한 부작용 발생 시 15영업일 이내 FDA에 보고.

3. **초보 셀러 권장 실행 순서**:
   - 코스맥스/콜마 등 국내 유수 제조사에서 생산한 제품은 대부분 원료 안전성 자료를 제공합니다.
   - 소액 특송($800 이하 De Minimis)으로 마켓 반응을 먼저 테스트한 뒤, 본격 FBA 대량 입고 시 미국 규제 대행사(에이전트)를 통해 FDA 포털(Cosmetics Direct)에 등록하세요.""",

    "simple_export": """**[관세청 전자상거래 간이수출신고 (FOB 400만원 이하) 완전 정복]**

소상공인이 가장 간편하게 합법적 수출자가 되고 **부가세 10% 영세율 환급**을 받는 핵심 제도입니다.

1. **간이수출신고 vs 일반수출신고 비교**:
   - **일반수출신고**: 총 57개 항목 기재 (품목분류 10단위, 송하인, 수하인, 포장개수, 결제조건 등 복잡하여 관세사 수수료 건당 1~2만원 소요).
   - **간이수출신고**: FOB 금액 400만원 이하 전자상거래 물품 대상, **단 12개 기본 항목만 입력**하면 즉시 면장(수출신고필증) 발급! 수수료 **0원(무료)**.

2. **왜 반드시 해야 할까요? (세무 혜택)**:
   - **부가세 영세율 적용**: 해외 판매는 부가세가 0%입니다. 물건을 만들거나 사올 때 지불한 매입 부가세(10%)를 국세청에서 **전액 현금 환급**받습니다.
   - **수출실적 인정**: 정식 수출면장이 나오므로 은행 무역금융, 중소벤처기업부/KOTRA 수출바우처 정부지원사업 가점 획득 가능.

3. **신청 방법 (초보 3단계)**:
   - 1단계: 관세청 유니패스(unipass.customs.go.kr) 회원가입 및 사업자 통관고유부호 무료 발급.
   - 2단계: 유니패스 [통관신고] -> [수출신고] -> [전자상거래 간이수출신고] 선택.
   - 3단계: 품목명, HS CODE(6자리), 수량, 금액, 운송장번호 입력 후 전송 -> 수 분 내 수리 완료 및 수출신고필증 출력.""",

    "hs_code": """**[내 상품에 딱 맞는 HS CODE 찾는 가장 빠르고 정확한 방법]**

HS CODE(Harmonized System Code)는 전 세계 공통 상품분류 코드로, 앞 6자리는 국제 공통이며 한국은 10단위(HSK)를 씁니다. 관세율과 수출입 요건을 결정하는 주민등록번호 같은 것입니다.

1. **1단계: 관세청 유니패스 품목분류 검색 (무료)**:
   - 유니패스 상단 메뉴 [정보조회] -> [품목분류] -> [품목정보] 검색창에 내 상품 핵심 키워드(예: '마스크팩', '원피스', '텀블러')를 입력합니다.
   - 과거 다른 업체들이 신고하여 통관 수리된 실제 10단위 세번 사례를 확인합니다.

2. **2단계: 관세법령정보포털(CLIP) 활용**:
   - clip.customs.go.kr 에서 품목분류 결정사례를 확인하여 나와 유사한 제품의 법적 분류 근거를 조회합니다.

3. **3단계: 불확실할 땐 '품목분류 사전심사' 제도 활용**:
   - 상품의 성분이나 구조가 애매하여 관세율 차이가 큰 경우, 관세평가분류원에 정식으로 '품목분류 사전심사'를 신청하면 법적 효력이 있는 공인 HS CODE를 무료/저렴하게 확정받을 수 있습니다.

**대표 초보 인기 품목 HS CODE 6단위**:
- 스킨케어 화장품류: **3304.99** (기초세럼, 크림, 팩 등)
- 면 티셔츠: **6109.10**
- 라면/즉석면: **1902.30**
- 플라스틱/아크릴 키링: **3926.90**
- 도자기 머그컵: **6912.00**""",

    "tax_minimis": """**[주요 수출 대상국 소액 면세(De Minimis) 및 세금 총정리]**

소상공인 B2C 역직구의 가장 강력한 무기는 해외 국가들의 '소액 면세 한도'입니다.

1. **미국 (USA)**:
   - **면세 한도: $800 USD (Section 321 규정)**
   - 수취인 1인당 1일 과세가격 $800 이하 시 관세 및 부가세 100% 면제!
   - 단, FDA 규제 대상 의약품, 특정 주류/담배 등은 제외.

2. **일본 (Japan)**:
   - **면세 한도: 과세가격 10,000엔 (물품가액 약 16,666엔 / 약 $110 USD)**
   - 일반 잡화는 소비세(10%) 및 관세 면제.
   - **주의**: 가죽 신발, 가죽 핸드백, 니트/편물 의류는 1만엔 미만이라도 면세 제외(관세 부과)!

3. **유럽연합 (EU)**:
   - **소액 면세 폐지**: 2021년 7월부터 모든 수입품에 부가세(VAT 19~23%) 무조건 과세.
   - 단, 150유로 이하 물품은 관세(Customs Duty)는 0% 면제.
   - 플랫폼(이베이, 아마존 등)에서 IOSS(Import One-Stop Shop) 번호를 발급받아 세금을 사전 징수해야 구매자 거부 방지.

4. **호주 (Australia)**:
   - 면세 한도: AUD $1,000 이하 관세 면제 (단, 플랫폼 연매출 75,000 AUD 초과 시 GST 10% 징수).

5. **싱가포르 (Singapore)**:
   - 면세 한도: SGD $400 이하 관세 면제 (단, 2023년부터 저가 수입품도 GST 9% 부과)."""
}


def generate_ai_response(user_message, gemini_api_key=None):
    """Generate trade consultant response using real Gemini API if key is present, else domain knowledge engine."""
    clean_msg = user_message.strip()
    msg_lower = clean_msg.lower()

    # If user provided a Gemini API Key, try calling Gemini 1.5 Flash / 2.0 Flash
    if gemini_api_key and len(gemini_api_key) > 15:
        try:
            import urllib.request
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_api_key}"
            system_prompt = (
                "너는 대한민국 소상공인의 해외 수출을 돕는 최고의 1:1 AI 무역 컨설턴트 '수출닥터(ExportDoctor)'야. "
                "친절하고 명확하며 실무적인 어조로 답변해줘. 초보 소상공인 입장에서 꼭 알아야 할 HS CODE, 인코텀즈, 관세/소액면세, "
                "배송비 절감(K-Packet 등), 서류(상업송장, 간이수출신고, 영세율 부가세 환급) 팁을 구체적으로 설명해줘. "
                "답변 끝에는 '본 안내는 일반적인 무역 가이드라인이며, 최종 세액 및 세법 확정은 관세청 유니패스(UNI-PASS) 및 공인 관세사를 통해 확인하시기 바랍니다.'라는 면책 공지를 꼭 넣어줘."
            )
            req_data = {
                "contents": [
                    {
                        "role": "user",
                        "parts": [{"text": f"{system_prompt}\n\n사용자 질문: {clean_msg}"}]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 1000
                }
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(req_data).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=12) as res:
                res_body = json.loads(res.read().decode("utf-8"))
                reply = res_body["candidates"][0]["content"]["parts"][0]["text"]
                return reply
        except Exception as e:
            # Fall back to high quality rule-based domain engine
            print(f"[Gemini API Call failed, falling back to local engine: {e}]", file=sys.stderr)

    # High quality domain-specific rule engine
    if any(k in msg_lower for k in ["mocra", "fda", "미국 화장품", "화장품 미국", "미국에 화장품"]):
        return TRADE_KNOWLEDGE["mocra"]

    if any(k in msg_lower for k in ["간이수출", "400만원", "영세율", "수출면장", "수출신고필증", "유니패스 간이"]):
        return TRADE_KNOWLEDGE["simple_export"]

    if any(k in msg_lower for k in ["hs code", "hscode", "hs코드", "품목분류", "세번", "코드 찾는"]):
        return TRADE_KNOWLEDGE["hs_code"]

    if any(k in msg_lower for k in ["면세", "관세", "deminimis", "de minimis", "세금", "소액면세", "800달러", "10000엔"]):
        return TRADE_KNOWLEDGE["tax_minimis"]

    if any(k in msg_lower for k in ["k-packet", "kpacket", "케이패킷", "배송비", "물류비", "ems", "특송"]):
        return """**[소상공인 해외 배송비 파격 절감 꿀팁: K-Packet 활용법]**

소상공인이 해외 역직구(아마존, 쇼피, 큐텐, 자사몰)에서 마진을 지키는 핵심은 **배송비 통제**입니다.

1. **우체국 K-Packet (케이패킷)**:
   - 무게 2kg 이하의 소형 포장물 전용 국제 e-커머스 배송 서비스.
   - EMS 대비 **50~60% 이상 저렴**합니다 (미국 기준 500g 화물 발송 시 EMS는 약 3만원대, K-Packet은 1만원대 초반).
   - 등기 번호가 발급되어 수취인 배달 완료까지 전 구간 온라인 트래킹 가능.

2. **무게 산정 방식 주의 (실중량 vs 부피무게)**:
   - 우체국 EMS/K-Packet: 통상 실중량 기준이 원칙이나 부피가 클 경우 부피중량(가로x세로x높이 / 6000)이 적용될 수 있습니다.
   - DHL / FedEx / UPS 등 상업 특송: 분모가 5,000이므로 부피가 큰 경량 화물(쿠션, 인형, 의류)은 요금 폭탄을 맞을 수 있으니 **최대한 콤팩트하게 압축 포장**하는 것이 핵심입니다.

3. **추천 실행 단계**:
   - 2kg 이하 단품 주문: **우체국 K-Packet 계약**
   - 2~30kg 긴급/고가 주문: **우체국 EMS 또는 상업특송 B2B 제휴 할인**
   - 30kg 이상 대량 아마존 FBA 입고: **항공/해상 포워딩 콘솔(LCL)**

* 본 안내는 일반적인 무역 가이드라인이며, 최종 배송 요율 및 규격은 우체국 및 해당 물류사를 통해 확인하시기 바랍니다."""

    # Default versatile answer
    return f"""**[수출닥터(ExportDoctor)의 맞춤 조언]**

문의하신 **"{clean_msg}"** 에 대해 초보 소상공인 관점에서 핵심 답변을 드립니다.

1. **초기 진입 단계 리스크 관리**:
   - 해외 진출 초기에는 한 번에 대량 재고를 수출하기보다, **소액면세(De Minimis, 예: 미국 $800, 호주 $1,000)** 한도를 활용한 소량 B2C 배송으로 현지 반응을 테스트하는 것이 가장 안전합니다.
   
2. **필수 3대 서류 준비**:
   - **사업자 통관고유부호** (관세청 유니패스에서 3분 만에 무료 발급)
   - **영문 상업송장(Commercial Invoice)**: 인코텀즈(FOB 또는 DDP), 수량, 단가, 원산지(Made in Korea) 기재
   - **포장명세서(Packing List)**: 박스 규격, 순중량, 총중량 표기

3. **마진 및 세무 필수 체크**:
   - 배송비 계산 시 실중량뿐만 아니라 **부피무게(Volume Weight)**를 반드시 사전 계산하여 청구 중량을 예측하세요.
   - 물품 발송 전 관세청 유니패스에서 **간이수출신고(FOB 400만원 이하)**를 진행하시면 **국세청 부가세 10% 영세율 환급**을 받아 실질 마진을 크게 높일 수 있습니다.

추가로 구체적인 상품 종류(예: 화장품, 식품, 의류 등)나 진출 희망 국가를 말씀해 주시면 더욱 정밀한 규제 요건과 예상 관세율을 알려드리겠습니다!

* 본 안내는 일반적인 무역 가이드라인이며, 최종 세액 및 세법 확정은 관세청 유니패스(UNI-PASS) 및 공인 관세사를 통해 확인하시기 바랍니다."""


class ExportEasyHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_GET(self):
        url_parts = urllib.parse.urlparse(self.path)
        path = url_parts.path

        if path == "/api/trends":
            self.send_json_response(200, COUNTRY_TRENDS)
            return

        elif path == "/api/config":
            try:
                from supabase_client import get_supabase
                backend_connected = get_supabase() is not None
            except Exception:
                backend_connected = False

            self.send_json_response(200, {
                "supabaseUrl": os.environ.get("VITE_SUPABASE_URL", ""),
                "supabaseAnonKey": os.environ.get("VITE_SUPABASE_ANON_KEY", ""),
                "backendConnected": backend_connected
            })
            return

        elif path == "/api/community":
            try:
                from supabase_client import fetch_community_posts_from_supabase
                sb_posts = fetch_community_posts_from_supabase()
                if sb_posts is not None and len(sb_posts) > 0:
                    self.send_json_response(200, {"posts": sb_posts, "source": "supabase"})
                    return
            except Exception as e:
                print(f"[Community GET Supabase Fallback] {e}")

            posts = load_community_posts()
            self.send_json_response(200, {"posts": posts, "source": "local"})
            return

        elif path == "/api/checklist":
            query_params = urllib.parse.parse_qs(url_parts.query)
            user_id = query_params.get("userId", ["길가영 사장님"])[0]
            try:
                from supabase_client import get_user_checklist_progress
                progress = get_user_checklist_progress(user_id)
                if progress is not None:
                    self.send_json_response(200, {"progress": progress, "source": "supabase"})
                    return
            except Exception:
                pass
            self.send_json_response(200, {"progress": {}, "source": "local"})
            return

        elif path == "/api/status":
            self.send_json_response(200, {
                "service": "EXPORT EASY API Server",
                "status": "online",
                "version": "1.0.0",
                "timestamp": datetime.now().isoformat()
            })
            return

        elif path == "/api/overseas-auth":
            query_params = urllib.parse.parse_qs(url_parts.query)
            keyword = query_params.get("keyword", [""])[0]
            country = query_params.get("country", [""])[0]

            from overseas_auth import fetch_overseas_auth_info
            result = fetch_overseas_auth_info(keyword=keyword, country_code=country)
            self.send_json_response(200, result)
            return

        super().do_GET()

    def do_POST(self):
        url_parts = urllib.parse.urlparse(self.path)
        path = url_parts.path
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length) if content_length > 0 else b"{}"

        try:
            data = json.loads(body.decode("utf-8"))
        except Exception:
            data = {}

        if path == "/api/chat":
            message = data.get("message", "")
            api_key = data.get("geminiApiKey", None)
            user_plan = data.get("plan", "FREE")
            chat_count = data.get("chatCount", 0)

            # Check Free limit (Slide 10: 월 3회 질문까지 무료, 4회부터 BASIC 결제 필요)
            if user_plan == "FREE" and chat_count >= 3:
                self.send_json_response(403, {
                    "error": "LIMIT_EXCEEDED",
                    "message": "이번 달 무료 질문 3회를 모두 사용하셨습니다. 계속해서 무제한 전문 상담을 받으시려면 BASIC 요금제로 업그레이드해 주세요!",
                    "requiresUpgrade": True
                })
                return

            reply = generate_ai_response(message, api_key)
            remaining = max(0, 2 - chat_count) if user_plan == "FREE" else 999

            # 3) AI 상담 기록 Supabase 테이블(ai_consult_logs) 로깅 시도
            try:
                from supabase_client import log_ai_consultation_to_supabase
                log_ai_consultation_to_supabase(
                    user_id=data.get("userName", "길가영 사장님"),
                    user_plan=user_plan,
                    question=message,
                    answer=reply,
                    remaining_chats=remaining
                )
            except Exception as e:
                print(f"[Supabase AI Consult Log] {e}")

            self.send_json_response(200, {
                "reply": reply,
                "timestamp": datetime.now().strftime("%H:%M"),
                "remainingChats": remaining
            })
            return

        elif path == "/api/community/post":
            # 1) Supabase 테이블(community_posts) 저장 시도
            sb_post = None
            try:
                from supabase_client import insert_community_post_to_supabase
                sb_post = insert_community_post_to_supabase(data)
            except Exception as e:
                print(f"[Supabase Post Insert] {e}")

            # 로컬 백업 동기화
            posts = load_community_posts()
            if sb_post:
                new_post = sb_post
            else:
                new_id = f"post-{len(posts) + 1}-{int(datetime.now().timestamp())}"
                new_post = {
                    "id": new_id,
                    "category": data.get("category", "꿀팁/노하우"),
                    "badge": data.get("badge", "초보셀러"),
                    "country": data.get("country", "전체"),
                    "title": data.get("title", "제목 없음"),
                    "author": data.get("author", "사장님"),
                    "authorRole": data.get("authorRole", "소상공인 셀러"),
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "likes": 1,
                    "commentsCount": 0,
                    "keyTip": data.get("keyTip", ""),
                    "content": data.get("content", "")
                }
                posts.insert(0, new_post)
                save_community_posts(posts)

            self.send_json_response(201, {"success": True, "post": new_post, "source": "supabase" if sb_post else "local"})
            return

        elif path == "/api/community/like":
            post_id = data.get("postId")
            # 1) Supabase 테이블(community_posts) 좋아요 증분 시도
            try:
                from supabase_client import increment_community_post_like_in_supabase
                sb_likes = increment_community_post_like_in_supabase(post_id)
                if sb_likes is not None:
                    self.send_json_response(200, {"success": True, "likes": sb_likes, "source": "supabase"})
                    return
            except Exception as e:
                print(f"[Supabase Like] {e}")

            posts = load_community_posts()
            updated_post = None
            for p in posts:
                if str(p["id"]) == str(post_id):
                    p["likes"] = p.get("likes", 0) + 1
                    updated_post = p
                    break
            if updated_post:
                save_community_posts(posts)
                self.send_json_response(200, {"success": True, "likes": updated_post["likes"], "source": "local"})
            else:
                self.send_json_response(404, {"error": "Post not found"})
            return

        elif path == "/api/checklist":
            user_id = data.get("userId", "길가영 사장님")
            doc_id = data.get("docId")
            is_completed = bool(data.get("isCompleted", False))
            doc_name = data.get("docName", "")
            try:
                from supabase_client import upsert_user_checklist_item
                upsert_user_checklist_item(user_id, doc_id, is_completed, doc_name)
            except Exception as e:
                print(f"[Supabase Checklist Upsert] {e}")
            self.send_json_response(200, {"success": True})
            return

        elif path == "/api/calculate/shipping":
            # Shipping cost calculation
            length = float(data.get("length", 20))
            width = float(data.get("width", 15))
            height = float(data.get("height", 10))
            gross_weight = float(data.get("grossWeight", 1.0))
            country = data.get("country", "US")

            # CBM = (L * W * H) / 1,000,000
            cbm = (length * width * height) / 1000000.0
            vol_weight_post = (length * width * height) / 6000.0
            vol_weight_express = (length * width * height) / 5000.0
            chargeable_weight = max(gross_weight, vol_weight_post)

            # Calculation models based on Korean Post / Express rates
            rates = {
                "kpacket": {
                    "name": "우체국 K-Packet (소상공인 2kg 이하 초저가)",
                    "days": "7~14 영업일",
                    "available": gross_weight <= 2.0,
                    "cost": int(6500 + chargeable_weight * 7000),
                    "tag": "초보 셀러 강력 추천",
                    "badge": "최저가"
                },
                "ems": {
                    "name": "우체국 EMS (일반특송)",
                    "days": "3~5 영업일",
                    "available": True,
                    "cost": int(26000 + chargeable_weight * 8500),
                    "tag": "안정적인 국가 우편망",
                    "badge": "표준"
                },
                "express": {
                    "name": "상업 특송 (DHL / FedEx / UPS)",
                    "days": "1~3 영업일",
                    "available": True,
                    "cost": int(38000 + max(gross_weight, vol_weight_express) * 16000),
                    "tag": "가장 빠르고 분실보상 완벽",
                    "badge": "초고속"
                },
                "air_forwarding": {
                    "name": "항공 포워딩 (대량 30~100kg 이상)",
                    "days": "3~5 영업일",
                    "available": True,
                    "cost": int(120000 + chargeable_weight * 5000) if chargeable_weight >= 10 else 180000,
                    "tag": "FBA 대량 입고 시 유리",
                    "badge": "대량화물"
                },
                "sea_lcl": {
                    "name": "해상 콘솔 LCL (초대형/중량화물)",
                    "days": "14~30 영업일",
                    "available": True,
                    "cost": int(150000 + cbm * 180000),
                    "tag": "급하지 않은 대형 화물 최저 운임",
                    "badge": "해상최저가"
                }
            }

            self.send_json_response(200, {
                "cbm": round(cbm, 4),
                "volWeightPost": round(vol_weight_post, 2),
                "volWeightExpress": round(vol_weight_express, 2),
                "chargeableWeight": round(chargeable_weight, 2),
                "plans": rates
            })
            return

        elif path == "/api/calculate/tariff":
            country = data.get("country", "US")
            price_usd = float(data.get("priceUsd", 100))
            shipping_usd = float(data.get("shippingUsd", 20))
            insurance_usd = float(data.get("insuranceUsd", 0))
            cif_usd = price_usd + shipping_usd + insurance_usd
            exchange_rate = float(data.get("exchangeRate", 1380))
            cif_krw = cif_usd * exchange_rate
            category_tariff_rate = float(data.get("tariffRate", 0.0))
            vat_rate = float(data.get("vatRate", 0.0))

            # Country De Minimis Rules
            is_exempt = False
            exempt_reason = ""

            if country == "US":
                if cif_usd <= 800:
                    is_exempt = True
                    exempt_reason = "미국 소액 면세 (Section 321) 규정 적용: $800 이하 관세 및 세금 전액 면제"
            elif country == "JP":
                if cif_usd <= 90:
                    is_exempt = True
                    exempt_reason = "일본 소액 면세 규정 적용: 과세가격 10,000엔 미만 면세 (단, 가죽/신발류 제외)"
            elif country == "AU":
                if cif_usd <= 650: # ~1,000 AUD
                    is_exempt = True
                    exempt_reason = "호주 소액 면세 규정 적용: 1,000 AUD 미만 관세 면제"
            elif country == "EU":
                is_exempt = False # EU has no VAT de minimis since 2021
                exempt_reason = "유럽연합(EU) 소액 면세 폐지: 모든 수입품에 부가세(VAT 약 19%) 부과. 150유로 이하는 관세(Duty)만 0%."

            if is_exempt:
                duty_usd = 0.0
                vat_usd = 0.0
            else:
                duty_usd = cif_usd * (category_tariff_rate / 100.0)
                vat_usd = (cif_usd + duty_usd) * (vat_rate / 100.0)

            total_tax_usd = duty_usd + vat_usd
            total_tax_krw = total_tax_usd * exchange_rate

            self.send_json_response(200, {
                "cifUsd": round(cif_usd, 2),
                "cifKrw": int(cif_krw),
                "isExempt": is_exempt,
                "exemptReason": exempt_reason,
                "dutyUsd": round(duty_usd, 2),
                "vatUsd": round(vat_usd, 2),
                "totalTaxUsd": round(total_tax_usd, 2),
                "totalTaxKrw": int(total_tax_krw)
            })
            return

        self.send_json_response(404, {"error": "Not Found"})

    def send_json_response(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def run_server():
    server_address = (HOST, PORT)
    httpd = ThreadingHTTPServer(server_address, ExportEasyHandler)
    print(f"===============================================================")
    print(f"  EXPORT EASY - 소상공인의 AI 수출가이드 챗봇 서버 가동")
    print(f"  웹 브라우저 접속 주소: http://localhost:{PORT}")
    print(f"===============================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n서버를 종료합니다.")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
