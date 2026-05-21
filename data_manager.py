import json
import os
import requests
from datetime import datetime

# ── Supabase 연결 설정 (환경변수 또는 Streamlit secrets) ─────────────────────
def _get_supabase_config():
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_KEY", "")
    if not url or not key:
        try:
            import streamlit as st
            url = st.secrets.get("SUPABASE_URL", "")
            key = st.secrets.get("SUPABASE_KEY", "")
        except Exception:
            pass
    return url, key

_SUPABASE_URL, _SUPABASE_KEY = _get_supabase_config()

def _headers():
    return {
        "apikey": _SUPABASE_KEY,
        "Authorization": f"Bearer {_SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    }

# ── 주요 종목 리스트 ──────────────────────────────────────────────────────────
STOCK_LIST = [
    # ════════════════════════════════════════════════════════════
    # 국내 KOSPI / KOSDAQ 주요 종목
    # ════════════════════════════════════════════════════════════

    # 반도체 / 디스플레이
    {"name": "삼성전자",           "ticker": "005930", "market": "국내(KRX)"},
    {"name": "SK하이닉스",         "ticker": "000660", "market": "국내(KRX)"},
    {"name": "삼성전기",           "ticker": "009150", "market": "국내(KRX)"},
    {"name": "LG이노텍",           "ticker": "011070", "market": "국내(KRX)"},
    {"name": "LG디스플레이",       "ticker": "034220", "market": "국내(KRX)"},
    {"name": "삼성SDI",            "ticker": "006400", "market": "국내(KRX)"},
    {"name": "한미반도체",         "ticker": "042700", "market": "국내(KRX)"},
    {"name": "DB하이텍",           "ticker": "000990", "market": "국내(KRX)"},
    {"name": "원익IPS",            "ticker": "240810", "market": "국내(KRX)"},
    {"name": "주성엔지니어링",     "ticker": "036930", "market": "국내(KRX)"},
    {"name": "피에스케이",         "ticker": "319660", "market": "국내(KRX)"},
    {"name": "코미코",             "ticker": "183300", "market": "국내(KRX)"},
    {"name": "하나머티리얼즈",     "ticker": "166090", "market": "국내(KRX)"},
    {"name": "티씨케이",           "ticker": "064760", "market": "국내(KRX)"},
    {"name": "동진쎄미켐",         "ticker": "005290", "market": "국내(KRX)"},
    {"name": "솔브레인",           "ticker": "357780", "market": "국내(KRX)"},
    {"name": "리노공업",           "ticker": "058470", "market": "국내(KRX)"},
    {"name": "파크시스템스",       "ticker": "140930", "market": "국내(KRX)"},
    {"name": "이오테크닉스",       "ticker": "039030", "market": "국내(KRX)"},
    {"name": "SK아이이테크놀로지", "ticker": "361610", "market": "국내(KRX)"},

    # IT / 플랫폼 / 게임
    {"name": "카카오",             "ticker": "035720", "market": "국내(KRX)"},
    {"name": "NAVER",              "ticker": "035420", "market": "국내(KRX)"},
    {"name": "카카오뱅크",         "ticker": "323410", "market": "국내(KRX)"},
    {"name": "카카오페이",         "ticker": "377300", "market": "국내(KRX)"},
    {"name": "SK스퀘어",           "ticker": "402340", "market": "국내(KRX)"},
    {"name": "삼성SDS",            "ticker": "018260", "market": "국내(KRX)"},
    {"name": "현대오토에버",       "ticker": "307950", "market": "국내(KRX)"},
    {"name": "포스코DX",           "ticker": "022100", "market": "국내(KRX)"},
    {"name": "NHN",                "ticker": "181710", "market": "국내(KRX)"},
    {"name": "크래프톤",           "ticker": "259960", "market": "국내(KRX)"},
    {"name": "엔씨소프트",         "ticker": "036570", "market": "국내(KRX)"},
    {"name": "넷마블",             "ticker": "251270", "market": "국내(KRX)"},
    {"name": "펄어비스",           "ticker": "263750", "market": "국내(KRX)"},
    {"name": "카카오게임즈",       "ticker": "293490", "market": "국내(KRX)"},
    {"name": "위메이드",           "ticker": "112040", "market": "국내(KRX)"},
    {"name": "컴투스",             "ticker": "078340", "market": "국내(KRX)"},
    {"name": "데브시스터즈",       "ticker": "194480", "market": "국내(KRX)"},
    {"name": "넥슨게임즈",         "ticker": "041140", "market": "국내(KRX)"},
    {"name": "시프트업",           "ticker": "462870", "market": "국내(KRX)"},
    {"name": "더블유게임즈",       "ticker": "192080", "market": "국내(KRX)"},

    # 자동차 / 모빌리티
    {"name": "현대차",             "ticker": "005380", "market": "국내(KRX)"},
    {"name": "기아",               "ticker": "000270", "market": "국내(KRX)"},
    {"name": "현대모비스",         "ticker": "012330", "market": "국내(KRX)"},
    {"name": "현대글로비스",       "ticker": "086280", "market": "국내(KRX)"},
    {"name": "한국타이어앤테크놀로지", "ticker": "161390", "market": "국내(KRX)"},
    {"name": "금호타이어",         "ticker": "073240", "market": "국내(KRX)"},
    {"name": "넥센타이어",         "ticker": "002350", "market": "국내(KRX)"},
    {"name": "현대로템",           "ticker": "064350", "market": "국내(KRX)"},

    # 2차전지 / 배터리 소재
    {"name": "LG에너지솔루션",     "ticker": "373220", "market": "국내(KRX)"},
    {"name": "LG화학",             "ticker": "051910", "market": "국내(KRX)"},
    {"name": "에코프로비엠",       "ticker": "247540", "market": "국내(KRX)"},
    {"name": "에코프로",           "ticker": "086520", "market": "국내(KRX)"},
    {"name": "엘앤에프",           "ticker": "066970", "market": "국내(KRX)"},
    {"name": "포스코퓨처엠",       "ticker": "003670", "market": "국내(KRX)"},
    {"name": "천보",               "ticker": "278280", "market": "국내(KRX)"},
    {"name": "솔루스첨단소재",     "ticker": "336370", "market": "국내(KRX)"},
    {"name": "나노신소재",         "ticker": "121600", "market": "국내(KRX)"},
    {"name": "덕산네오룩스",       "ticker": "213420", "market": "국내(KRX)"},
    {"name": "이녹스첨단소재",     "ticker": "272290", "market": "국내(KRX)"},

    # 철강 / 소재
    {"name": "POSCO홀딩스",        "ticker": "005490", "market": "국내(KRX)"},
    {"name": "POSCO인터내셔널",    "ticker": "047050", "market": "국내(KRX)"},
    {"name": "현대제철",           "ticker": "004020", "market": "국내(KRX)"},
    {"name": "고려아연",           "ticker": "010130", "market": "국내(KRX)"},
    {"name": "영풍",               "ticker": "000670", "market": "국내(KRX)"},
    {"name": "풍산",               "ticker": "103140", "market": "국내(KRX)"},
    {"name": "동국제강",           "ticker": "460860", "market": "국내(KRX)"},

    # 화학 / 에너지
    {"name": "롯데케미칼",         "ticker": "011170", "market": "국내(KRX)"},
    {"name": "SK이노베이션",       "ticker": "096770", "market": "국내(KRX)"},
    {"name": "S-Oil",              "ticker": "010950", "market": "국내(KRX)"},
    {"name": "금호석유화학",       "ticker": "011780", "market": "국내(KRX)"},
    {"name": "SKC",                "ticker": "011790", "market": "국내(KRX)"},
    {"name": "롯데정밀화학",       "ticker": "004000", "market": "국내(KRX)"},
    {"name": "한화솔루션",         "ticker": "009830", "market": "국내(KRX)"},
    {"name": "OCI홀딩스",          "ticker": "010060", "market": "국내(KRX)"},
    {"name": "효성화학",           "ticker": "298000", "market": "국내(KRX)"},
    {"name": "효성티앤씨",         "ticker": "298050", "market": "국내(KRX)"},
    {"name": "코오롱인더",         "ticker": "120110", "market": "국내(KRX)"},

    # 에너지 / 유틸리티
    {"name": "한국전력",           "ticker": "015760", "market": "국내(KRX)"},
    {"name": "두산에너빌리티",     "ticker": "034020", "market": "국내(KRX)"},
    {"name": "씨에스윈드",         "ticker": "112610", "market": "국내(KRX)"},
    {"name": "두산퓨얼셀",         "ticker": "336260", "market": "국내(KRX)"},
    {"name": "한국가스공사",       "ticker": "036460", "market": "국내(KRX)"},
    {"name": "LS일렉트릭",         "ticker": "010120", "market": "국내(KRX)"},
    {"name": "효성중공업",         "ticker": "298040", "market": "국내(KRX)"},
    {"name": "현대일렉트릭",       "ticker": "267260", "market": "국내(KRX)"},

    # 금융 / 보험 / 증권
    {"name": "KB금융",             "ticker": "105560", "market": "국내(KRX)"},
    {"name": "신한지주",           "ticker": "055550", "market": "국내(KRX)"},
    {"name": "하나금융지주",       "ticker": "086790", "market": "국내(KRX)"},
    {"name": "우리금융지주",       "ticker": "316140", "market": "국내(KRX)"},
    {"name": "기업은행",           "ticker": "024110", "market": "국내(KRX)"},
    {"name": "BNK금융지주",        "ticker": "138930", "market": "국내(KRX)"},
    {"name": "DGB금융지주",        "ticker": "139130", "market": "국내(KRX)"},
    {"name": "JB금융지주",         "ticker": "175330", "market": "국내(KRX)"},
    {"name": "삼성생명",           "ticker": "032830", "market": "국내(KRX)"},
    {"name": "삼성화재",           "ticker": "000810", "market": "국내(KRX)"},
    {"name": "현대해상",           "ticker": "001450", "market": "국내(KRX)"},
    {"name": "DB손해보험",         "ticker": "005830", "market": "국내(KRX)"},
    {"name": "메리츠금융지주",     "ticker": "138040", "market": "국내(KRX)"},
    {"name": "미래에셋증권",       "ticker": "006800", "market": "국내(KRX)"},
    {"name": "삼성증권",           "ticker": "016360", "market": "국내(KRX)"},
    {"name": "NH투자증권",         "ticker": "005940", "market": "국내(KRX)"},
    {"name": "키움증권",           "ticker": "039490", "market": "국내(KRX)"},
    {"name": "한국투자금융지주",   "ticker": "071050", "market": "국내(KRX)"},

    # 통신
    {"name": "SK텔레콤",           "ticker": "017670", "market": "국내(KRX)"},
    {"name": "KT",                 "ticker": "030200", "market": "국내(KRX)"},
    {"name": "LG유플러스",         "ticker": "032640", "market": "국내(KRX)"},

    # 방산 / 조선
    {"name": "한화에어로스페이스", "ticker": "012450", "market": "국내(KRX)"},
    {"name": "LIG넥스원",          "ticker": "079550", "market": "국내(KRX)"},
    {"name": "한국항공우주",       "ticker": "047810", "market": "국내(KRX)"},
    {"name": "한화시스템",         "ticker": "272210", "market": "국내(KRX)"},
    {"name": "HD현대",             "ticker": "267250", "market": "국내(KRX)"},
    {"name": "HD현대중공업",       "ticker": "329180", "market": "국내(KRX)"},
    {"name": "한국조선해양",       "ticker": "009540", "market": "국내(KRX)"},
    {"name": "삼성중공업",         "ticker": "010140", "market": "국내(KRX)"},
    {"name": "한화오션",           "ticker": "042660", "market": "국내(KRX)"},
    {"name": "현대미포조선",       "ticker": "010620", "market": "국내(KRX)"},

    # 건설 / 플랜트
    {"name": "현대건설",           "ticker": "000720", "market": "국내(KRX)"},
    {"name": "GS건설",             "ticker": "006360", "market": "국내(KRX)"},
    {"name": "삼성엔지니어링",     "ticker": "028050", "market": "국내(KRX)"},
    {"name": "대우건설",           "ticker": "047040", "market": "국내(KRX)"},
    {"name": "DL이앤씨",           "ticker": "375500", "market": "국내(KRX)"},
    {"name": "삼성물산",           "ticker": "028260", "market": "국내(KRX)"},

    # 바이오 / 제약
    {"name": "삼성바이오로직스",   "ticker": "207940", "market": "국내(KRX)"},
    {"name": "셀트리온",           "ticker": "068270", "market": "국내(KRX)"},
    {"name": "셀트리온제약",       "ticker": "068760", "market": "국내(KRX)"},
    {"name": "한미약품",           "ticker": "128940", "market": "국내(KRX)"},
    {"name": "유한양행",           "ticker": "000100", "market": "국내(KRX)"},
    {"name": "SK바이오팜",         "ticker": "326030", "market": "국내(KRX)"},
    {"name": "종근당",             "ticker": "185750", "market": "국내(KRX)"},
    {"name": "대웅제약",           "ticker": "069620", "market": "국내(KRX)"},
    {"name": "보령",               "ticker": "003850", "market": "국내(KRX)"},
    {"name": "동아에스티",         "ticker": "170900", "market": "국내(KRX)"},
    {"name": "광동제약",           "ticker": "009290", "market": "국내(KRX)"},
    {"name": "녹십자",             "ticker": "006280", "market": "국내(KRX)"},
    {"name": "일동제약",           "ticker": "249420", "market": "국내(KRX)"},
    {"name": "JW중외제약",         "ticker": "001060", "market": "국내(KRX)"},
    {"name": "동아제약",           "ticker": "000640", "market": "국내(KRX)"},
    {"name": "알테오젠",           "ticker": "196170", "market": "국내(KRX)"},
    {"name": "HLB",                "ticker": "028300", "market": "국내(KRX)"},
    {"name": "레고켐바이오",       "ticker": "141080", "market": "국내(KRX)"},
    {"name": "메디톡스",           "ticker": "086900", "market": "국내(KRX)"},
    {"name": "휴젤",               "ticker": "145020", "market": "국내(KRX)"},
    {"name": "클래시스",           "ticker": "214150", "market": "국내(KRX)"},
    {"name": "씨젠",               "ticker": "096530", "market": "국내(KRX)"},
    {"name": "에스티팜",           "ticker": "237690", "market": "국내(KRX)"},

    # 소비재 / 유통 / 음식료
    {"name": "이마트",             "ticker": "139480", "market": "국내(KRX)"},
    {"name": "신세계",             "ticker": "004170", "market": "국내(KRX)"},
    {"name": "현대백화점",         "ticker": "069960", "market": "국내(KRX)"},
    {"name": "롯데쇼핑",           "ticker": "023530", "market": "국내(KRX)"},
    {"name": "BGF리테일",          "ticker": "282330", "market": "국내(KRX)"},
    {"name": "GS리테일",           "ticker": "007070", "market": "국내(KRX)"},
    {"name": "CJ제일제당",         "ticker": "097950", "market": "국내(KRX)"},
    {"name": "농심",               "ticker": "004370", "market": "국내(KRX)"},
    {"name": "오리온",             "ticker": "271560", "market": "국내(KRX)"},
    {"name": "삼양식품",           "ticker": "003230", "market": "국내(KRX)"},
    {"name": "빙그레",             "ticker": "005180", "market": "국내(KRX)"},
    {"name": "롯데웰푸드",         "ticker": "280360", "market": "국내(KRX)"},
    {"name": "오뚜기",             "ticker": "007310", "market": "국내(KRX)"},
    {"name": "하이트진로",         "ticker": "000080", "market": "국내(KRX)"},
    {"name": "롯데칠성음료",       "ticker": "005300", "market": "국내(KRX)"},
    {"name": "동서",               "ticker": "026960", "market": "국내(KRX)"},
    {"name": "KT&G",               "ticker": "033780", "market": "국내(KRX)"},

    # 뷰티 / 패션
    {"name": "아모레퍼시픽",       "ticker": "090430", "market": "국내(KRX)"},
    {"name": "아모레G",            "ticker": "002790", "market": "국내(KRX)"},
    {"name": "LG생활건강",         "ticker": "051900", "market": "국내(KRX)"},
    {"name": "코스맥스",           "ticker": "192820", "market": "국내(KRX)"},
    {"name": "한국콜마",           "ticker": "161890", "market": "국내(KRX)"},

    # 엔터 / 미디어
    {"name": "하이브",             "ticker": "352820", "market": "국내(KRX)"},
    {"name": "SM엔터테인먼트",     "ticker": "041510", "market": "국내(KRX)"},
    {"name": "JYP엔터테인먼트",    "ticker": "035900", "market": "국내(KRX)"},
    {"name": "YG엔터테인먼트",     "ticker": "122870", "market": "국내(KRX)"},
    {"name": "CJ ENM",             "ticker": "035760", "market": "국내(KRX)"},
    {"name": "이노션",             "ticker": "214320", "market": "국내(KRX)"},
    {"name": "제일기획",           "ticker": "030000", "market": "국내(KRX)"},

    # 물류 / 항공 / 여행
    {"name": "CJ대한통운",         "ticker": "000120", "market": "국내(KRX)"},
    {"name": "대한항공",           "ticker": "003490", "market": "국내(KRX)"},
    {"name": "HMM",                "ticker": "011200", "market": "국내(KRX)"},
    {"name": "제주항공",           "ticker": "089590", "market": "국내(KRX)"},
    {"name": "진에어",             "ticker": "272450", "market": "국내(KRX)"},
    {"name": "티웨이항공",         "ticker": "091810", "market": "국내(KRX)"},
    {"name": "하나투어",           "ticker": "039130", "market": "국내(KRX)"},
    {"name": "모두투어",           "ticker": "080160", "market": "국내(KRX)"},

    # 레저 / 호텔 / 카지노
    {"name": "강원랜드",           "ticker": "035250", "market": "국내(KRX)"},
    {"name": "파라다이스",         "ticker": "034230", "market": "국내(KRX)"},
    {"name": "GKL",                "ticker": "114090", "market": "국내(KRX)"},
    {"name": "호텔신라",           "ticker": "008770", "market": "국내(KRX)"},

    # 기계 / 중공업
    {"name": "두산밥캣",           "ticker": "241560", "market": "국내(KRX)"},
    {"name": "두산로보틱스",       "ticker": "454910", "market": "국내(KRX)"},
    {"name": "레인보우로보틱스",   "ticker": "277810", "market": "국내(KRX)"},

    # 대기업 지주 / 기타
    {"name": "LG전자",             "ticker": "066570", "market": "국내(KRX)"},
    {"name": "롯데지주",           "ticker": "004990", "market": "국내(KRX)"},
    {"name": "GS",                 "ticker": "078930", "market": "국내(KRX)"},
    {"name": "한화",               "ticker": "000880", "market": "국내(KRX)"},
    {"name": "LS",                 "ticker": "006260", "market": "국내(KRX)"},
    {"name": "두산",               "ticker": "000150", "market": "국내(KRX)"},
    {"name": "효성",               "ticker": "004800", "market": "국내(KRX)"},
    {"name": "CJ",                 "ticker": "001040", "market": "국내(KRX)"},


    # ════════════════════════════════════════════════════════════
    # 미국 NYSE / NASDAQ 주요 종목
    # ════════════════════════════════════════════════════════════

    # 빅테크
    {"name": "애플",               "ticker": "AAPL",  "market": "미국(NASDAQ)"},
    {"name": "NVIDIA",             "ticker": "NVDA",  "market": "미국(NASDAQ)"},
    {"name": "마이크로소프트",     "ticker": "MSFT",  "market": "미국(NASDAQ)"},
    {"name": "알파벳(구글)",       "ticker": "GOOGL", "market": "미국(NASDAQ)"},
    {"name": "아마존",             "ticker": "AMZN",  "market": "미국(NASDAQ)"},
    {"name": "메타",               "ticker": "META",  "market": "미국(NASDAQ)"},
    {"name": "테슬라",             "ticker": "TSLA",  "market": "미국(NASDAQ)"},
    {"name": "팔란티어",           "ticker": "PLTR",  "market": "미국(NYSE)"},
    {"name": "넷플릭스",           "ticker": "NFLX",  "market": "미국(NASDAQ)"},

    # 반도체
    {"name": "브로드컴",           "ticker": "AVGO",  "market": "미국(NASDAQ)"},
    {"name": "AMD",                "ticker": "AMD",   "market": "미국(NASDAQ)"},
    {"name": "인텔",               "ticker": "INTC",  "market": "미국(NASDAQ)"},
    {"name": "퀄컴",               "ticker": "QCOM",  "market": "미국(NASDAQ)"},
    {"name": "텍사스인스트루먼트", "ticker": "TXN",   "market": "미국(NASDAQ)"},
    {"name": "어플라이드머티리얼", "ticker": "AMAT",  "market": "미국(NASDAQ)"},
    {"name": "램리서치",           "ticker": "LRCX",  "market": "미국(NASDAQ)"},
    {"name": "KLA",                "ticker": "KLAC",  "market": "미국(NASDAQ)"},
    {"name": "ASML",               "ticker": "ASML",  "market": "미국(NASDAQ)"},
    {"name": "마이크론",           "ticker": "MU",    "market": "미국(NASDAQ)"},
    {"name": "마벨테크놀로지",     "ticker": "MRVL",  "market": "미국(NASDAQ)"},
    {"name": "ARM홀딩스",          "ticker": "ARM",   "market": "미국(NASDAQ)"},
    {"name": "ON반도체",           "ticker": "ON",    "market": "미국(NASDAQ)"},
    {"name": "아날로그디바이스",   "ticker": "ADI",   "market": "미국(NASDAQ)"},
    {"name": "마이크로칩테크",     "ticker": "MCHP",  "market": "미국(NASDAQ)"},
    {"name": "모놀리식파워",       "ticker": "MPWR",  "market": "미국(NASDAQ)"},
    {"name": "NXP반도체",          "ticker": "NXPI",  "market": "미국(NASDAQ)"},
    {"name": "엔테그리스",         "ticker": "ENTG",  "market": "미국(NASDAQ)"},
    {"name": "슈퍼마이크로",       "ticker": "SMCI",  "market": "미국(NASDAQ)"},
    {"name": "웨스턴디지털",       "ticker": "WDC",   "market": "미국(NASDAQ)"},
    {"name": "씨게이트",           "ticker": "STX",   "market": "미국(NASDAQ)"},
    {"name": "TSMC",               "ticker": "TSM",   "market": "미국(NYSE)"},

    # 하드웨어 / 네트워크
    {"name": "델테크놀로지스",     "ticker": "DELL",  "market": "미국(NYSE)"},
    {"name": "HP",                 "ticker": "HPQ",   "market": "미국(NYSE)"},
    {"name": "HP엔터프라이즈",     "ticker": "HPE",   "market": "미국(NYSE)"},
    {"name": "시스코",             "ticker": "CSCO",  "market": "미국(NASDAQ)"},
    {"name": "아리스타네트웍스",   "ticker": "ANET",  "market": "미국(NYSE)"},
    {"name": "모토로라솔루션",     "ticker": "MSI",   "market": "미국(NYSE)"},
    {"name": "키사이트",           "ticker": "KEYS",  "market": "미국(NYSE)"},
    {"name": "코그넥스",           "ticker": "CGNX",  "market": "미국(NASDAQ)"},

    # 소프트웨어 / 클라우드
    {"name": "오라클",             "ticker": "ORCL",  "market": "미국(NYSE)"},
    {"name": "세일즈포스",         "ticker": "CRM",   "market": "미국(NYSE)"},
    {"name": "서비스나우",         "ticker": "NOW",   "market": "미국(NYSE)"},
    {"name": "어도비",             "ticker": "ADBE",  "market": "미국(NASDAQ)"},
    {"name": "워크데이",           "ticker": "WDAY",  "market": "미국(NASDAQ)"},
    {"name": "인튜이트",           "ticker": "INTU",  "market": "미국(NASDAQ)"},
    {"name": "오토데스크",         "ticker": "ADSK",  "market": "미국(NASDAQ)"},
    {"name": "케이던스",           "ticker": "CDNS",  "market": "미국(NASDAQ)"},
    {"name": "시놉시스",           "ticker": "SNPS",  "market": "미국(NASDAQ)"},
    {"name": "스노우플레이크",     "ticker": "SNOW",  "market": "미국(NYSE)"},
    {"name": "데이터독",           "ticker": "DDOG",  "market": "미국(NASDAQ)"},
    {"name": "몽고DB",             "ticker": "MDB",   "market": "미국(NASDAQ)"},
    {"name": "엘라스틱",           "ticker": "ESTC",  "market": "미국(NYSE)"},
    {"name": "스플렁크",           "ticker": "SPLK",  "market": "미국(NASDAQ)"},
    {"name": "다이나트레이스",     "ticker": "DT",    "market": "미국(NYSE)"},
    {"name": "깃랩",               "ticker": "GTLB",  "market": "미국(NASDAQ)"},
    {"name": "아틀라시안",         "ticker": "TEAM",  "market": "미국(NASDAQ)"},
    {"name": "베이바시스템스",     "ticker": "VEEV",  "market": "미국(NYSE)"},
    {"name": "프로코어",           "ticker": "PCOR",  "market": "미국(NYSE)"},
    {"name": "가이드와이어",       "ticker": "GWRE",  "market": "미국(NYSE)"},
    {"name": "타일러테크놀로지",   "ticker": "TYL",   "market": "미국(NYSE)"},
    {"name": "허브스팟",           "ticker": "HUBS",  "market": "미국(NYSE)"},
    {"name": "먼데이닷컴",         "ticker": "MNDY",  "market": "미국(NASDAQ)"},
    {"name": "아사나",             "ticker": "ASAN",  "market": "미국(NYSE)"},
    {"name": "줌",                 "ticker": "ZM",    "market": "미국(NASDAQ)"},
    {"name": "트윌리오",           "ticker": "TWLO",  "market": "미국(NYSE)"},
    {"name": "독큐사인",           "ticker": "DOCU",  "market": "미국(NASDAQ)"},
    {"name": "드롭박스",           "ticker": "DBX",   "market": "미국(NASDAQ)"},
    {"name": "박스",               "ticker": "BOX",   "market": "미국(NYSE)"},
    {"name": "링센트럴",           "ticker": "RNG",   "market": "미국(NYSE)"},
    {"name": "페이로시티",         "ticker": "PCTY",  "market": "미국(NASDAQ)"},
    {"name": "페이컴",             "ticker": "PAYC",  "market": "미국(NYSE)"},
    {"name": "스프링클러",         "ticker": "CXM",   "market": "미국(NYSE)"},
    {"name": "왁스",               "ticker": "WIX",   "market": "미국(NASDAQ)"},
    {"name": "고대디",             "ticker": "GDDY",  "market": "미국(NYSE)"},

    # 사이버보안
    {"name": "팔로알토네트웍스",   "ticker": "PANW",  "market": "미국(NASDAQ)"},
    {"name": "크라우드스트라이크", "ticker": "CRWD",  "market": "미국(NASDAQ)"},
    {"name": "포티넷",             "ticker": "FTNT",  "market": "미국(NASDAQ)"},
    {"name": "지스케일러",         "ticker": "ZS",    "market": "미국(NASDAQ)"},
    {"name": "옥타",               "ticker": "OKTA",  "market": "미국(NASDAQ)"},
    {"name": "센티널원",           "ticker": "S",     "market": "미국(NYSE)"},
    {"name": "클라우드플레어",     "ticker": "NET",   "market": "미국(NYSE)"},
    {"name": "아카마이",           "ticker": "AKAM",  "market": "미국(NASDAQ)"},

    # AI / 빅데이터
    {"name": "C3.ai",              "ticker": "AI",    "market": "미국(NYSE)"},
    {"name": "사운드하운드",       "ticker": "SOUN",  "market": "미국(NASDAQ)"},
    {"name": "어피니티",           "ticker": "AFYA",  "market": "미국(NASDAQ)"},

    # 금융
    {"name": "JP모건",             "ticker": "JPM",   "market": "미국(NYSE)"},
    {"name": "뱅크오브아메리카",   "ticker": "BAC",   "market": "미국(NYSE)"},
    {"name": "웰스파고",           "ticker": "WFC",   "market": "미국(NYSE)"},
    {"name": "씨티그룹",           "ticker": "C",     "market": "미국(NYSE)"},
    {"name": "골드만삭스",         "ticker": "GS",    "market": "미국(NYSE)"},
    {"name": "모건스탠리",         "ticker": "MS",    "market": "미국(NYSE)"},
    {"name": "아메리칸익스프레스", "ticker": "AXP",   "market": "미국(NYSE)"},
    {"name": "비자",               "ticker": "V",     "market": "미국(NYSE)"},
    {"name": "마스터카드",         "ticker": "MA",    "market": "미국(NYSE)"},
    {"name": "US뱅코프",           "ticker": "USB",   "market": "미국(NYSE)"},
    {"name": "PNC파이낸셜",        "ticker": "PNC",   "market": "미국(NYSE)"},
    {"name": "트루이스트",         "ticker": "TFC",   "market": "미국(NYSE)"},
    {"name": "찰스슈왑",           "ticker": "SCHW",  "market": "미국(NYSE)"},
    {"name": "블랙록",             "ticker": "BLK",   "market": "미국(NYSE)"},
    {"name": "블랙스톤",           "ticker": "BX",    "market": "미국(NYSE)"},
    {"name": "KKR",                "ticker": "KKR",   "market": "미국(NYSE)"},
    {"name": "아폴로글로벌",       "ticker": "APO",   "market": "미국(NYSE)"},
    {"name": "CME그룹",            "ticker": "CME",   "market": "미국(NASDAQ)"},
    {"name": "나스닥Inc",          "ticker": "NDAQ",  "market": "미국(NASDAQ)"},
    {"name": "인터컨티넨탈익스체인지","ticker": "ICE", "market": "미국(NYSE)"},
    {"name": "페이팔",             "ticker": "PYPL",  "market": "미국(NASDAQ)"},
    {"name": "블록(스퀘어)",       "ticker": "SQ",    "market": "미국(NYSE)"},
    {"name": "어펌",               "ticker": "AFRM",  "market": "미국(NASDAQ)"},
    {"name": "소파이",             "ticker": "SOFI",  "market": "미국(NASDAQ)"},
    {"name": "로빈후드",           "ticker": "HOOD",  "market": "미국(NASDAQ)"},
    {"name": "코인베이스",         "ticker": "COIN",  "market": "미국(NASDAQ)"},
    {"name": "마이크로스트래티지", "ticker": "MSTR",  "market": "미국(NASDAQ)"},
    {"name": "피셔브",             "ticker": "FI",    "market": "미국(NASDAQ)"},
    {"name": "무디스",             "ticker": "MCO",   "market": "미국(NYSE)"},
    {"name": "S&P글로벌",          "ticker": "SPGI",  "market": "미국(NYSE)"},
    {"name": "팩트셋",             "ticker": "FDS",   "market": "미국(NASDAQ)"},
    {"name": "버크셔해서웨이",     "ticker": "BRK.B", "market": "미국(NYSE)"},
    {"name": "T.로프라이스",       "ticker": "TROW",  "market": "미국(NASDAQ)"},
    {"name": "스테이트스트리트",   "ticker": "STT",   "market": "미국(NYSE)"},

    # 헬스케어
    {"name": "존슨앤존슨",         "ticker": "JNJ",   "market": "미국(NYSE)"},
    {"name": "유나이티드헬스",     "ticker": "UNH",   "market": "미국(NYSE)"},
    {"name": "일라이릴리",         "ticker": "LLY",   "market": "미국(NYSE)"},
    {"name": "머크",               "ticker": "MRK",   "market": "미국(NYSE)"},
    {"name": "애브비",             "ticker": "ABBV",  "market": "미국(NYSE)"},
    {"name": "화이자",             "ticker": "PFE",   "market": "미국(NYSE)"},
    {"name": "써모피셔",           "ticker": "TMO",   "market": "미국(NYSE)"},
    {"name": "다나허",             "ticker": "DHR",   "market": "미국(NYSE)"},
    {"name": "애보트",             "ticker": "ABT",   "market": "미국(NYSE)"},
    {"name": "암젠",               "ticker": "AMGN",  "market": "미국(NASDAQ)"},
    {"name": "길리어드",           "ticker": "GILD",  "market": "미국(NASDAQ)"},
    {"name": "리제네론",           "ticker": "REGN",  "market": "미국(NASDAQ)"},
    {"name": "버텍스파마",         "ticker": "VRTX",  "market": "미국(NASDAQ)"},
    {"name": "모더나",             "ticker": "MRNA",  "market": "미국(NASDAQ)"},
    {"name": "바이오엔텍",         "ticker": "BNTX",  "market": "미국(NASDAQ)"},
    {"name": "바이오젠",           "ticker": "BIIB",  "market": "미국(NASDAQ)"},
    {"name": "인튜이티브서지컬",   "ticker": "ISRG",  "market": "미국(NASDAQ)"},
    {"name": "보스턴사이언티픽",   "ticker": "BSX",   "market": "미국(NYSE)"},
    {"name": "스트라이커",         "ticker": "SYK",   "market": "미국(NYSE)"},
    {"name": "메드트로닉",         "ticker": "MDT",   "market": "미국(NYSE)"},
    {"name": "에드워즈라이프사이언스","ticker": "EW", "market": "미국(NYSE)"},
    {"name": "벡튼디킨슨",         "ticker": "BDX",   "market": "미국(NYSE)"},
    {"name": "덱스콤",             "ticker": "DXCM",  "market": "미국(NASDAQ)"},
    {"name": "얼라인테크놀로지",   "ticker": "ALGN",  "market": "미국(NASDAQ)"},
    {"name": "레스메드",           "ticker": "RMD",   "market": "미국(NYSE)"},
    {"name": "짐머바이오멧",       "ticker": "ZBH",   "market": "미국(NYSE)"},
    {"name": "IDEXX",              "ticker": "IDXX",  "market": "미국(NASDAQ)"},
    {"name": "HCA헬스케어",        "ticker": "HCA",   "market": "미국(NYSE)"},
    {"name": "CVS헬스",            "ticker": "CVS",   "market": "미국(NYSE)"},
    {"name": "시그나",             "ticker": "CI",    "market": "미국(NYSE)"},
    {"name": "휴마나",             "ticker": "HUM",   "market": "미국(NYSE)"},
    {"name": "엘레반스헬스",       "ticker": "ELV",   "market": "미국(NYSE)"},
    {"name": "IQVia",              "ticker": "IQV",   "market": "미국(NYSE)"},
    {"name": "래버러토리코프",     "ticker": "LH",    "market": "미국(NYSE)"},
    {"name": "퀘스트다이어그노스틱스","ticker": "DGX","market": "미국(NYSE)"},
    {"name": "에질런트",           "ticker": "A",     "market": "미국(NYSE)"},
    {"name": "워터스",             "ticker": "WAT",   "market": "미국(NYSE)"},
    {"name": "메틀러톨레도",       "ticker": "MTD",   "market": "미국(NYSE)"},

    # 에너지
    {"name": "엑슨모빌",           "ticker": "XOM",   "market": "미국(NYSE)"},
    {"name": "쉐브론",             "ticker": "CVX",   "market": "미국(NYSE)"},
    {"name": "코노코필립스",       "ticker": "COP",   "market": "미국(NYSE)"},
    {"name": "EOG리소시스",        "ticker": "EOG",   "market": "미국(NYSE)"},
    {"name": "슐럼버거",           "ticker": "SLB",   "market": "미국(NYSE)"},
    {"name": "할리버튼",           "ticker": "HAL",   "market": "미국(NYSE)"},
    {"name": "마라톤페트롤리엄",   "ticker": "MPC",   "market": "미국(NYSE)"},
    {"name": "발레로에너지",       "ticker": "VLO",   "market": "미국(NYSE)"},
    {"name": "필립스66",           "ticker": "PSX",   "market": "미국(NYSE)"},
    {"name": "데본에너지",         "ticker": "DVN",   "market": "미국(NYSE)"},
    {"name": "다이아몬드백에너지",  "ticker": "FANG",  "market": "미국(NASDAQ)"},
    {"name": "코테라에너지",       "ticker": "CTRA",  "market": "미국(NASDAQ)"},
    {"name": "APA",                "ticker": "APA",   "market": "미국(NASDAQ)"},
    {"name": "옥시덴탈페트롤리엄", "ticker": "OXY",   "market": "미국(NYSE)"},

    # 유틸리티
    {"name": "넥스트에라에너지",   "ticker": "NEE",   "market": "미국(NYSE)"},
    {"name": "듀크에너지",         "ticker": "DUK",   "market": "미국(NYSE)"},
    {"name": "서던컴퍼니",         "ticker": "SO",    "market": "미국(NYSE)"},
    {"name": "도미니언에너지",     "ticker": "D",     "market": "미국(NYSE)"},
    {"name": "아메리칸일렉트릭파워","ticker": "AEP",  "market": "미국(NASDAQ)"},
    {"name": "엑셀론",             "ticker": "EXC",   "market": "미국(NASDAQ)"},
    {"name": "에디슨인터내셔널",   "ticker": "EIX",   "market": "미국(NYSE)"},
    {"name": "PG&E",               "ticker": "PCG",   "market": "미국(NYSE)"},
    {"name": "콘에디슨",           "ticker": "ED",    "market": "미국(NYSE)"},
    {"name": "엑셀에너지",         "ticker": "XEL",   "market": "미국(NASDAQ)"},

    # 산업재 / 방산
    {"name": "보잉",               "ticker": "BA",    "market": "미국(NYSE)"},
    {"name": "록히드마틴",         "ticker": "LMT",   "market": "미국(NYSE)"},
    {"name": "레이시온",           "ticker": "RTX",   "market": "미국(NYSE)"},
    {"name": "노스롭그루먼",       "ticker": "NOC",   "market": "미국(NYSE)"},
    {"name": "제너럴다이나믹스",   "ticker": "GD",    "market": "미국(NYSE)"},
    {"name": "L3해리스",           "ticker": "LHX",   "market": "미국(NYSE)"},
    {"name": "하니웰",             "ticker": "HON",   "market": "미국(NASDAQ)"},
    {"name": "3M",                 "ticker": "MMM",   "market": "미국(NYSE)"},
    {"name": "캐터필러",           "ticker": "CAT",   "market": "미국(NYSE)"},
    {"name": "디어앤컴퍼니",       "ticker": "DE",    "market": "미국(NYSE)"},
    {"name": "이튼",               "ticker": "ETN",   "market": "미국(NYSE)"},
    {"name": "파커해니핀",         "ticker": "PH",    "market": "미국(NYSE)"},
    {"name": "일리노이툴웍스",     "ticker": "ITW",   "market": "미국(NYSE)"},
    {"name": "에머슨일렉트릭",     "ticker": "EMR",   "market": "미국(NYSE)"},
    {"name": "로크웰오토메이션",   "ticker": "ROK",   "market": "미국(NYSE)"},
    {"name": "로퍼테크놀로지스",   "ticker": "ROP",   "market": "미국(NASDAQ)"},
    {"name": "제너럴일렉트릭",     "ticker": "GE",    "market": "미국(NYSE)"},
    {"name": "포티브",             "ticker": "FTV",   "market": "미국(NYSE)"},
    {"name": "AMETEK",             "ticker": "AME",   "market": "미국(NYSE)"},
    {"name": "그라코",             "ticker": "GGG",   "market": "미국(NYSE)"},
    {"name": "IDEX",               "ticker": "IEX",   "market": "미국(NYSE)"},
    {"name": "부즈앨런해밀턴",     "ticker": "BAH",   "market": "미국(NYSE)"},
    {"name": "사이언스앱케이션",   "ticker": "SAIC",  "market": "미국(NYSE)"},
    {"name": "레이도스",           "ticker": "LDOS",  "market": "미국(NYSE)"},
    {"name": "액센추어",           "ticker": "ACN",   "market": "미국(NYSE)"},
    {"name": "IBM",                "ticker": "IBM",   "market": "미국(NYSE)"},
    {"name": "코그니전트",         "ticker": "CTSH",  "market": "미국(NASDAQ)"},
    {"name": "인포시스",           "ticker": "INFY",  "market": "미국(NYSE)"},
    {"name": "가트너",             "ticker": "IT",    "market": "미국(NYSE)"},

    # 소비재 / 유통
    {"name": "월마트",             "ticker": "WMT",   "market": "미국(NYSE)"},
    {"name": "코스트코",           "ticker": "COST",  "market": "미국(NASDAQ)"},
    {"name": "홈디포",             "ticker": "HD",    "market": "미국(NYSE)"},
    {"name": "로우스",             "ticker": "LOW",   "market": "미국(NYSE)"},
    {"name": "타겟",               "ticker": "TGT",   "market": "미국(NYSE)"},
    {"name": "달러제너럴",         "ticker": "DG",    "market": "미국(NYSE)"},
    {"name": "달러트리",           "ticker": "DLTR",  "market": "미국(NASDAQ)"},
    {"name": "TJX컴퍼니스",        "ticker": "TJX",   "market": "미국(NYSE)"},
    {"name": "로스스토어스",       "ticker": "ROST",  "market": "미국(NASDAQ)"},
    {"name": "벌링턴",             "ticker": "BURL",  "market": "미국(NYSE)"},
    {"name": "파이브빌로우",       "ticker": "FIVE",  "market": "미국(NASDAQ)"},
    {"name": "베스트바이",         "ticker": "BBY",   "market": "미국(NYSE)"},
    {"name": "윌리엄스소노마",     "ticker": "WSM",   "market": "미국(NYSE)"},
    {"name": "RH",                 "ticker": "RH",    "market": "미국(NYSE)"},
    {"name": "오토존",             "ticker": "AZO",   "market": "미국(NYSE)"},
    {"name": "오레일리오토",       "ticker": "ORLY",  "market": "미국(NASDAQ)"},
    {"name": "카맥스",             "ticker": "KMX",   "market": "미국(NYSE)"},
    {"name": "카바나",             "ticker": "CVNA",  "market": "미국(NYSE)"},
    {"name": "웨이페어",           "ticker": "W",     "market": "미국(NYSE)"},
    {"name": "츄이",               "ticker": "CHWY",  "market": "미국(NYSE)"},
    {"name": "인스타카트",         "ticker": "CART",  "market": "미국(NASDAQ)"},
    {"name": "쇼피파이",           "ticker": "SHOP",  "market": "미국(NYSE)"},

    # 음식료 / 필수소비재
    {"name": "코카콜라",           "ticker": "KO",    "market": "미국(NYSE)"},
    {"name": "펩시코",             "ticker": "PEP",   "market": "미국(NASDAQ)"},
    {"name": "프록터앤갬블",       "ticker": "PG",    "market": "미국(NYSE)"},
    {"name": "몬델리즈",           "ticker": "MDLZ",  "market": "미국(NASDAQ)"},
    {"name": "제너럴밀스",         "ticker": "GIS",   "market": "미국(NYSE)"},
    {"name": "허쉬",               "ticker": "HSY",   "market": "미국(NYSE)"},
    {"name": "켈로그",             "ticker": "K",     "market": "미국(NYSE)"},
    {"name": "캠벨수프",           "ticker": "CPB",   "market": "미국(NYSE)"},
    {"name": "호멜푸드",           "ticker": "HRL",   "market": "미국(NYSE)"},
    {"name": "타이슨푸드",         "ticker": "TSN",   "market": "미국(NYSE)"},
    {"name": "크래프트하인즈",     "ticker": "KHC",   "market": "미국(NASDAQ)"},
    {"name": "컨스텔레이션브랜즈", "ticker": "STZ",   "market": "미국(NYSE)"},
    {"name": "몰슨쿠어스",         "ticker": "TAP",   "market": "미국(NYSE)"},
    {"name": "안호이저부시",       "ticker": "BUD",   "market": "미국(NYSE)"},
    {"name": "브라운포먼",         "ticker": "BF.B",  "market": "미국(NYSE)"},
    {"name": "콜게이트팜올리브",   "ticker": "CL",    "market": "미국(NYSE)"},
    {"name": "킴벌리클라크",       "ticker": "KMB",   "market": "미국(NYSE)"},
    {"name": "처치앤드와이트",     "ticker": "CHD",   "market": "미국(NYSE)"},
    {"name": "클로록스",           "ticker": "CLX",   "market": "미국(NYSE)"},

    # 뷰티 / 패션
    {"name": "나이키",             "ticker": "NKE",   "market": "미국(NYSE)"},
    {"name": "에스티로더",         "ticker": "EL",    "market": "미국(NYSE)"},
    {"name": "울타뷰티",           "ticker": "ULTA",  "market": "미국(NASDAQ)"},
    {"name": "PVH",                "ticker": "PVH",   "market": "미국(NYSE)"},
    {"name": "태피스트리",         "ticker": "TPR",   "market": "미국(NYSE)"},
    {"name": "랄프로렌",           "ticker": "RL",    "market": "미국(NYSE)"},
    {"name": "해즈브로",           "ticker": "HAS",   "market": "미국(NASDAQ)"},
    {"name": "마텔",               "ticker": "MAT",   "market": "미국(NASDAQ)"},

    # 레스토랑 / 외식
    {"name": "맥도날드",           "ticker": "MCD",   "market": "미국(NYSE)"},
    {"name": "스타벅스",           "ticker": "SBUX",  "market": "미국(NASDAQ)"},
    {"name": "치폴레",             "ticker": "CMG",   "market": "미국(NYSE)"},
    {"name": "얌브랜즈",           "ticker": "YUM",   "market": "미국(NYSE)"},
    {"name": "다든레스토랑",       "ticker": "DRI",   "market": "미국(NYSE)"},
    {"name": "도미노피자",         "ticker": "DPZ",   "market": "미국(NASDAQ)"},
    {"name": "레스토랑브랜즈",     "ticker": "QSR",   "market": "미국(NYSE)"},
    {"name": "윙스탑",             "ticker": "WING",  "market": "미국(NASDAQ)"},
    {"name": "더치브로스",         "ticker": "BROS",  "market": "미국(NYSE)"},

    # 미디어 / 엔터 / 통신
    {"name": "월트디즈니",         "ticker": "DIS",   "market": "미국(NYSE)"},
    {"name": "워너브라더스",       "ticker": "WBD",   "market": "미국(NASDAQ)"},
    {"name": "파라마운트",         "ticker": "PARA",  "market": "미국(NASDAQ)"},
    {"name": "폭스코퍼레이션",     "ticker": "FOXA",  "market": "미국(NASDAQ)"},
    {"name": "컴캐스트",           "ticker": "CMCSA", "market": "미국(NASDAQ)"},
    {"name": "차터커뮤니케이션스", "ticker": "CHTR",  "market": "미국(NASDAQ)"},
    {"name": "AT&T",               "ticker": "T",     "market": "미국(NYSE)"},
    {"name": "버라이즌",           "ticker": "VZ",    "market": "미국(NYSE)"},
    {"name": "T모바일",            "ticker": "TMUS",  "market": "미국(NASDAQ)"},
    {"name": "스포티파이",         "ticker": "SPOT",  "market": "미국(NYSE)"},
    {"name": "시리우스XM",         "ticker": "SIRI",  "market": "미국(NASDAQ)"},
    {"name": "스냅",               "ticker": "SNAP",  "market": "미국(NYSE)"},
    {"name": "핀터레스트",         "ticker": "PINS",  "market": "미국(NYSE)"},
    {"name": "레딧",               "ticker": "RDDT",  "market": "미국(NYSE)"},
    {"name": "매치그룹",           "ticker": "MTCH",  "market": "미국(NASDAQ)"},
    {"name": "범블",               "ticker": "BMBL",  "market": "미국(NASDAQ)"},
    {"name": "옐프",               "ticker": "YELP",  "market": "미국(NYSE)"},

    # 모빌리티 / 플랫폼
    {"name": "우버",               "ticker": "UBER",  "market": "미국(NYSE)"},
    {"name": "리프트",             "ticker": "LYFT",  "market": "미국(NASDAQ)"},
    {"name": "에어비앤비",         "ticker": "ABNB",  "market": "미국(NASDAQ)"},
    {"name": "부킹홀딩스",         "ticker": "BKNG",  "market": "미국(NASDAQ)"},
    {"name": "익스피디아",         "ticker": "EXPE",  "market": "미국(NASDAQ)"},
    {"name": "도어대시",           "ticker": "DASH",  "market": "미국(NYSE)"},

    # 자동차
    {"name": "포드",               "ticker": "F",     "market": "미국(NYSE)"},
    {"name": "GM",                 "ticker": "GM",    "market": "미국(NYSE)"},
    {"name": "리비안",             "ticker": "RIVN",  "market": "미국(NASDAQ)"},
    {"name": "루시드",             "ticker": "LCID",  "market": "미국(NASDAQ)"},
    {"name": "NIO",                "ticker": "NIO",   "market": "미국(NYSE)"},
    {"name": "샤오펑(XPEV)",       "ticker": "XPEV",  "market": "미국(NYSE)"},
    {"name": "리오토(LI)",         "ticker": "LI",    "market": "미국(NASDAQ)"},
    {"name": "페라리",             "ticker": "RACE",  "market": "미국(NYSE)"},
    {"name": "도요타(ADR)",         "ticker": "TM",    "market": "미국(NYSE)"},
    {"name": "혼다(ADR)",           "ticker": "HMC",   "market": "미국(NYSE)"},

    # 물류 / 운송
    {"name": "페덱스",             "ticker": "FDX",   "market": "미국(NYSE)"},
    {"name": "UPS",                "ticker": "UPS",   "market": "미국(NYSE)"},
    {"name": "유니온퍼시픽",       "ticker": "UNP",   "market": "미국(NYSE)"},
    {"name": "CSX",                "ticker": "CSX",   "market": "미국(NASDAQ)"},
    {"name": "노퍽서던",           "ticker": "NSC",   "market": "미국(NYSE)"},
    {"name": "올드도미니언",       "ticker": "ODFL",  "market": "미국(NASDAQ)"},
    {"name": "XPO로지스틱스",      "ticker": "XPO",   "market": "미국(NYSE)"},
    {"name": "JB헌트",             "ticker": "JBHT",  "market": "미국(NASDAQ)"},
    {"name": "사이아",             "ticker": "SAIA",  "market": "미국(NASDAQ)"},

    # 소재 / 화학
    {"name": "린데",               "ticker": "LIN",   "market": "미국(NASDAQ)"},
    {"name": "에어프로덕츠",       "ticker": "APD",   "market": "미국(NYSE)"},
    {"name": "에코랩",             "ticker": "ECL",   "market": "미국(NYSE)"},
    {"name": "셔윈윌리엄스",       "ticker": "SHW",   "market": "미국(NYSE)"},
    {"name": "PPG인더스트리스",    "ticker": "PPG",   "market": "미국(NYSE)"},
    {"name": "RPM인터내셔널",      "ticker": "RPM",   "market": "미국(NYSE)"},
    {"name": "프리포트맥모란",     "ticker": "FCX",   "market": "미국(NYSE)"},
    {"name": "뉴몬트",             "ticker": "NEM",   "market": "미국(NYSE)"},
    {"name": "배릭골드",           "ticker": "GOLD",  "market": "미국(NYSE)"},
    {"name": "뉴코",               "ticker": "NUE",   "market": "미국(NYSE)"},
    {"name": "스틸다이나믹스",     "ticker": "STLD",  "market": "미국(NASDAQ)"},
    {"name": "라이온델바셀",       "ticker": "LYB",   "market": "미국(NYSE)"},
    {"name": "이스트만케미칼",     "ticker": "EMN",   "market": "미국(NYSE)"},
    {"name": "에이버리데니슨",     "ticker": "AVY",   "market": "미국(NYSE)"},
    {"name": "씰드에어",           "ticker": "SEE",   "market": "미국(NYSE)"},
    {"name": "그래픽패키징",       "ticker": "GPK",   "market": "미국(NYSE)"},
    {"name": "볼코퍼레이션",       "ticker": "BALL",  "market": "미국(NYSE)"},
    {"name": "크라운홀딩스",       "ticker": "CCK",   "market": "미국(NYSE)"},

    # 부동산 (REITs)
    {"name": "아메리칸타워",       "ticker": "AMT",   "market": "미국(NYSE)"},
    {"name": "에퀴닉스",           "ticker": "EQIX",  "market": "미국(NASDAQ)"},
    {"name": "프로로지스",         "ticker": "PLD",   "market": "미국(NYSE)"},
    {"name": "크라운캐슬",         "ticker": "CCI",   "market": "미국(NYSE)"},
    {"name": "디지털리얼티",       "ticker": "DLR",   "market": "미국(NYSE)"},
    {"name": "아이언마운틴",       "ticker": "IRM",   "market": "미국(NYSE)"},
    {"name": "퍼블릭스토리지",     "ticker": "PSA",   "market": "미국(NYSE)"},
    {"name": "사이먼프로퍼티",     "ticker": "SPG",   "market": "미국(NYSE)"},
    {"name": "리얼티인컴",         "ticker": "O",     "market": "미국(NYSE)"},
    {"name": "VICI프로퍼티스",     "ticker": "VICI",  "market": "미국(NYSE)"},
    {"name": "웰타워",             "ticker": "WELL",  "market": "미국(NYSE)"},
    {"name": "벤타스",             "ticker": "VTR",   "market": "미국(NYSE)"},
    {"name": "알렉산드리아리얼에스테이트","ticker": "ARE","market": "미국(NYSE)"},
    {"name": "보스턴프로퍼티스",   "ticker": "BXP",   "market": "미국(NYSE)"},
    {"name": "에퀴티레지덴셜",     "ticker": "EQR",   "market": "미국(NYSE)"},
    {"name": "어밸론베이",         "ticker": "AVB",   "market": "미국(NYSE)"},
    {"name": "CBRE그룹",           "ticker": "CBRE",  "market": "미국(NYSE)"},
]

def get_stock_options(data=None):
    """드롭다운용 옵션 리스트 반환 (기본 50종목 + 사용자 추가 종목)"""
    custom = data.get("custom_stocks", []) if data else []
    custom_opts = [f"⭐ {s['name']} ({s['ticker']})" for s in custom] if custom else []
    preset_opts = [f"{s['name']} ({s['ticker']})" for s in STOCK_LIST]
    return ["🔍 직접 입력"] + custom_opts + preset_opts

def get_stock_by_option(option_str, data=None):
    """선택된 옵션 문자열로 종목 정보 반환"""
    # 커스텀 종목 (⭐ 접두사 제거 후 매칭)
    if option_str.startswith("⭐ ") and data:
        clean = option_str[2:]
        for s in data.get("custom_stocks", []):
            if f"{s['name']} ({s['ticker']})" == clean:
                return s
    # 기본 종목
    for s in STOCK_LIST:
        if f"{s['name']} ({s['ticker']})" == option_str:
            return s
    return None

def add_custom_stock(data, name, ticker, market):
    """직접 입력한 종목을 커스텀 목록에 추가 (중복 방지)"""
    if "custom_stocks" not in data:
        data["custom_stocks"] = []
    name_lower = name.strip().lower()
    for s in data["custom_stocks"]:
        if s["name"].strip().lower() == name_lower:
            return False  # 이미 존재
    data["custom_stocks"].append({
        "name": name.strip(),
        "ticker": ticker.strip().upper() if ticker else "",
        "market": market,
    })
    return True

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "투자_데이터.json")

# ── Supabase 사용 여부 (환경변수 있으면 클라우드, 없으면 로컬 JSON) ───────────
_USE_SUPABASE = bool(_SUPABASE_URL and _SUPABASE_KEY)


def load_data():
    if _USE_SUPABASE:
        try:
            res = requests.get(
                f"{_SUPABASE_URL}/rest/v1/app_data",
                headers=_headers(),
                params={"id": "eq.1", "select": "data"},
                timeout=10,
            )
            rows = res.json()
            if rows:
                data = rows[0]["data"]
                if "custom_stocks" not in data:
                    data["custom_stocks"] = []
                return data
        except Exception:
            pass
    # 로컬 폴백
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "custom_stocks" not in data:
            data["custom_stocks"] = []
        return data
    data = get_initial_data()
    save_data(data)
    return data


def save_data(data):
    if _USE_SUPABASE:
        try:
            requests.post(
                f"{_SUPABASE_URL}/rest/v1/app_data",
                headers={**_headers(), "Prefer": "resolution=merge-duplicates"},
                json={"id": 1, "data": data},
                timeout=10,
            )
            return
        except Exception:
            pass
    # 로컬 폴백
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


def get_initial_data():
    return {
        "teams": [
            {
                "id": 1, "name": "1조", "color": "#E74C3C",
                "members": ["멤버1", "멤버2", "멤버3", "멤버4", "멤버5"],
                "budget": 1_200_000, "total_profit": 0, "activity_expense": 0,
            },
            {
                "id": 2, "name": "2조", "color": "#3498DB",
                "members": ["멤버1", "멤버2", "멤버3", "멤버4", "멤버5"],
                "budget": 1_200_000, "total_profit": 0, "activity_expense": 0,
            },
            {
                "id": 3, "name": "3조", "color": "#2ECC71",
                "members": ["멤버1", "멤버2", "멤버3", "멤버4", "멤버5"],
                "budget": 1_200_000, "total_profit": 0, "activity_expense": 0,
            },
            {
                "id": 4, "name": "4조", "color": "#F39C12",
                "members": ["멤버1", "멤버2", "멤버3", "멤버4", "멤버5"],
                "budget": 1_200_000, "total_profit": 0, "activity_expense": 0,
            },
            {
                "id": 5, "name": "5조", "color": "#9B59B6",
                "members": ["멤버1", "멤버2", "멤버3", "멤버4", "멤버5"],
                "budget": 1_200_000, "total_profit": 0, "activity_expense": 0,
            },
        ],
        "rounds": [],
        "investments": [],
        "round_counter": 0,
        "investment_counter": 0,
        "custom_stocks": [],
    }


# ── helpers ────────────────────────────────────────────────────────────────────

def get_current_round(data):
    for r in data["rounds"]:
        if r["status"] == "open":
            return r
    return None


def get_team(data, team_id):
    return next((t for t in data["teams"] if t["id"] == team_id), None)


def get_team_investments(data, team_id, round_id=None):
    """round_id 지정 시 해당 라운드에 매수한 것만 반환"""
    invs = [i for i in data["investments"] if i["team_id"] == team_id]
    if round_id is not None:
        invs = [i for i in invs if i["round_id"] == round_id]
    return invs


def get_team_holdings(data, team_id):
    """현재 보유 중인 종목 (holding | sell_this_round)"""
    return [
        i for i in data["investments"]
        if i["team_id"] == team_id and i["status"] in ("holding", "sell_this_round")
    ]


def get_round_sell_investments(data, round_id):
    """이번 라운드에 매도 처리될 종목 (sell_round_id == round_id)"""
    return [
        i for i in data["investments"]
        if i.get("sell_round_id") == round_id and i["status"] in ("sell_this_round", "sold")
    ]


def get_round(data, round_id):
    return next((r for r in data["rounds"] if r["id"] == round_id), None)


def get_round_summary(data, round_id):
    """결산된 라운드 기준 — sell_round_id == round_id인 종목들로 집계"""
    sell_invs = [i for i in data["investments"] if i.get("sell_round_id") == round_id]
    summary = {}
    for team in data["teams"]:
        team_invs = [i for i in sell_invs if i["team_id"] == team["id"]]
        total_invested = sum(i["amount"] for i in team_invs)
        total_profit = sum(i.get("profit") or 0 for i in team_invs)
        profit_rate = (total_profit / total_invested * 100) if total_invested > 0 else 0
        summary[team["id"]] = {
            "team": team,
            "total_invested": total_invested,
            "total_profit": total_profit,
            "profit_rate": profit_rate,
            "investments": team_invs,
        }
    return summary


def find_existing_holding(data, team_id, stock_name):
    """같은 종목명으로 현재 보유 중인 레코드 반환 (평균단가 합산용)"""
    return next(
        (i for i in data["investments"]
         if i["team_id"] == team_id
         and i["stock_name"].strip().lower() == stock_name.strip().lower()
         and i["status"] in ("holding", "sell_this_round")),
        None,
    )


def add_investment(data, team_id, round_id, stock_name, market, ticker,
                   buy_price, quantity, status="sell_this_round"):
    """새 투자 추가. 같은 종목 보유 중이면 평균단가로 합산."""
    add_amount = buy_price * quantity
    team = get_team(data, team_id)

    existing = find_existing_holding(data, team_id, stock_name)
    if existing:
        # 평균단가 합산
        new_total_amount = existing["amount"] + add_amount
        new_total_qty = existing["quantity"] + quantity
        avg_price = round(new_total_amount / new_total_qty)

        existing["quantity"] = new_total_qty
        existing["buy_price"] = avg_price
        existing["amount"] = new_total_amount
        # 현재가는 기존 값 유지 (어드민이 업데이트)
        team["budget"] -= add_amount
        return existing, True  # (record, merged=True)

    # 신규 종목
    data["investment_counter"] += 1
    sell_round_id = round_id if status == "sell_this_round" else None
    inv = {
        "id": data["investment_counter"],
        "team_id": team_id,
        "round_id": round_id,
        "sell_round_id": sell_round_id,
        "stock_name": stock_name,
        "market": market,
        "ticker": ticker.upper() if ticker else "",
        "buy_price": buy_price,
        "quantity": quantity,
        "amount": add_amount,
        "current_price": buy_price,
        "sell_price": None,
        "profit": None,
        "profit_rate": None,
        "status": status,
        "settled": False,
        "created_at": datetime.now().isoformat(),
    }
    data["investments"].append(inv)
    team["budget"] -= add_amount
    return inv, False  # (record, merged=False)


def delete_investment(data, inv_id):
    inv = next((i for i in data["investments"] if i["id"] == inv_id), None)
    if inv and not inv["settled"]:
        team = get_team(data, inv["team_id"])
        team["budget"] += inv["amount"]
        data["investments"] = [i for i in data["investments"] if i["id"] != inv_id]
        return True
    return False


def split_holding(data, inv_id, sell_quantity, current_round_id):
    """보유 종목 일부를 이번 라운드 매도로 분리. 전량이면 기존 레코드 상태만 변경."""
    inv = next((i for i in data["investments"] if i["id"] == inv_id), None)
    if not inv or inv["settled"]:
        return False

    if sell_quantity >= inv["quantity"]:
        inv["status"] = "sell_this_round"
        inv["sell_round_id"] = current_round_id
        return True

    # 일부 매도: 기존 레코드 수량 축소 + 매도분 새 레코드 생성
    remaining = inv["quantity"] - sell_quantity
    inv["quantity"] = remaining
    inv["amount"] = inv["buy_price"] * remaining

    data["investment_counter"] += 1
    data["investments"].append({
        "id": data["investment_counter"],
        "team_id": inv["team_id"],
        "round_id": inv["round_id"],
        "sell_round_id": current_round_id,
        "stock_name": inv["stock_name"],
        "market": inv["market"],
        "ticker": inv["ticker"],
        "buy_price": inv["buy_price"],
        "quantity": sell_quantity,
        "amount": inv["buy_price"] * sell_quantity,
        "current_price": inv.get("current_price", inv["buy_price"]),
        "sell_price": None,
        "profit": None,
        "profit_rate": None,
        "status": "sell_this_round",
        "settled": False,
        "created_at": datetime.now().isoformat(),
    })
    return True


def toggle_sell_status(data, inv_id, current_round_id):
    """holding ↔ sell_this_round 토글"""
    inv = next((i for i in data["investments"] if i["id"] == inv_id), None)
    if not inv or inv["settled"]:
        return False
    if inv["status"] == "holding":
        inv["status"] = "sell_this_round"
        inv["sell_round_id"] = current_round_id
    else:
        inv["status"] = "holding"
        inv["sell_round_id"] = None
    return True


def update_sell_price(data, inv_id, sell_price):
    inv = next((i for i in data["investments"] if i["id"] == inv_id), None)
    if inv:
        inv["sell_price"] = sell_price
        inv["current_price"] = sell_price
        inv["profit"] = round((sell_price - inv["buy_price"]) * inv["quantity"])
        inv["profit_rate"] = round((sell_price - inv["buy_price"]) / inv["buy_price"] * 100, 2)
    return inv


def update_current_price(data, inv_id, price):
    """보유 종목 현재가 업데이트 (미실현 손익 계산용)"""
    inv = next((i for i in data["investments"] if i["id"] == inv_id), None)
    if inv:
        inv["current_price"] = price
        inv["profit"] = round((price - inv["buy_price"]) * inv["quantity"])
        inv["profit_rate"] = round((price - inv["buy_price"]) / inv["buy_price"] * 100, 2)
    return inv


def settle_round(data, round_id):
    """sell_this_round 종목만 결산. holding은 그대로 유지."""
    round_obj = get_round(data, round_id)
    if not round_obj or round_obj["status"] != "open":
        return False, "열린 라운드가 아닙니다."

    sell_invs = get_round_sell_investments(data, round_id)
    unsettled = [i for i in sell_invs if i.get("sell_price") is None]
    if unsettled:
        names = ", ".join(i["stock_name"] for i in unsettled)
        return False, f"종가 미입력 종목: {names}"

    for inv in sell_invs:
        if not inv["settled"]:
            team = get_team(data, inv["team_id"])
            team["budget"] += inv["amount"] + (inv["profit"] or 0)
            if (inv.get("profit") or 0) > 0:
                team["total_profit"] += inv["profit"]
                team["activity_expense"] += inv["profit"]
            elif (inv.get("profit") or 0) < 0:
                team["total_profit"] += inv["profit"]
            inv["status"] = "sold"
            inv["settled"] = True

    round_obj["status"] = "settled"
    return True, "결산 완료"


def create_round(data, name, start_date, end_date):
    data["round_counter"] += 1
    r = {
        "id": data["round_counter"],
        "name": name,
        "start_date": start_date,
        "end_date": end_date,
        "status": "open",
        "created_at": datetime.now().isoformat(),
    }
    data["rounds"].append(r)
    return r


def add_monthly_budget(data):
    for team in data["teams"]:
        team["budget"] += 1_200_000
