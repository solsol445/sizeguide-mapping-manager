# CK 클라이언트 사이즈표 생성 모듈

## 개요

CK 클라이언트 전용 사이즈표 HTML 생성 모듈입니다. 이 모듈은 `03_update_html_mapping` 프로젝트에서 사용되던 CK 클라이언트 사이즈표 생성 기능을 독립적으로 분리한 것입니다.

## 기능

### 1. 사이즈 정렬 (`sort_sizes_ck`)
- 알파벳 사이즈: `xxs, xs, s, m, l, xl, xxl` 순서로 정렬
- 숫자 사이즈: 작은 것부터 큰 순서로 정렬
- 기타: 알파벳 순서로 정렬

### 2. 열 기반 패턴 (`generate_html_table_from_data_ck`)
- 일반 항목에 사용되는 패턴
- thead: `사이즈(cm) | A 항목명1 | B 항목명2 | ...`
- tbody: 각 사이즈별 행으로 값 표시

### 3. 행 기반 패턴 (`generate_html_table_from_data_ck_rowwise`)
- "엉덩이" 항목이 포함된 경우 사용되는 패턴
- thead: `빈 셀 | S | M | L | ...`
- tbody: `A. 항목명 | 값1 | 값2 | ...`

### 4. 메인 함수 (`generate_ck_size_chart`)
- 항목명을 분석하여 적절한 패턴을 자동 선택
- "엉덩이"가 포함되면 행 기반 패턴, 그 외는 열 기반 패턴

## 사용 예시

```python
from ck_size_chart_generator import generate_ck_size_chart

# 데이터 준비
ref = "REF001"
sizes = ["S", "M", "L", "XL"]
items = ["어깨너비", "가슴단면", "소매길이"]
size_data = {
    "S": {"어깨너비": "48.0", "가슴단면": "50.0", "소매길이": "53.0"},
    "M": {"어깨너비": "57.0", "가슴단면": "59.0", "소매길이": "62.0"},
    "L": {"어깨너비": "58.5", "가슴단면": "59.0", "소매길이": "60.0"},
    "XL": {"어깨너비": "60.0", "가슴단면": "61.0", "소매길이": "63.0"}
}

# HTML 생성
html_table = generate_ck_size_chart(ref, sizes, items, size_data)
print(html_table)
```

## 스타일링

생성되는 HTML 테이블은 다음 스타일을 사용합니다:
- 테이블: `width: 100%; max-width: 812px; margin: 0 auto; border-collapse: collapse; font-size: 14px; font-family: Arial, sans-serif;`
- 테두리: `border: 1px solid #CCCCCC;`
- 배경색:
  - 헤더 (회색): `background-color: #F5F5F5;`
  - 데이터 (흰색): `background-color: #FFFFFF;`
  - 행 기반 패턴의 교대 행: `#F5F5F5` / `#FFFFFF`
- 폰트: `font-weight: 400; color: #000;`

## 의존성

- Python 3.8+
- 표준 라이브러리만 사용 (외부 의존성 없음)

## 참고

이 모듈은 `03_update_html_mapping/backend/modules/excel_routes.py`에서 추출되었습니다.
