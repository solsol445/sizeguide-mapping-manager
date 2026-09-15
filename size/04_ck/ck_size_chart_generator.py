"""
CK 클라이언트 전용 사이즈표 생성 모듈

이 모듈은 CK 클라이언트의 사이즈표 HTML 생성 기능을 제공합니다.
- 사이즈 정렬 (알파벳: xxs, xs, s, m, l, xl, xxl / 숫자: 작은 것부터)
- 열 기반 패턴 (일반 항목)
- 행 기반 패턴 (엉덩이 항목 포함 시)
"""

from typing import List, Dict


def sort_sizes_ck(sizes: List[str]) -> List[str]:
    """CK 클라이언트용 사이즈 정렬
    알파벳 사이즈: xxs, xs, s, m, l, xl, xxl 순서
    숫자 사이즈: 작은 것부터 큰 순서
    
    Args:
        sizes: 정렬할 사이즈 리스트
        
    Returns:
        정렬된 사이즈 리스트
    """
    # 사이즈 정렬 순서 정의
    size_order = {
        'xxs': 1,
        'xs': 2,
        's': 3,
        'm': 4,
        'l': 5,
        'xl': 6,
        'xxl': 7
    }
    
    def get_size_sort_key(size: str) -> tuple:
        """사이즈 정렬 키 생성"""
        size_lower = size.lower().strip()
        prefix = size_lower[:3]

        # 앞 3글자에 알파벳 사이즈가 포함되면 그 순서로 정렬 (긴 키부터 매칭)
        for key in ('xxs', 'xxl', 'xs', 'xl', 's', 'm', 'l'):
            if key in prefix:
                return (0, size_order[key], size)

        # 숫자인 경우
        try:
            num_value = float(size_lower)
            return (1, num_value, size)  # (타입, 숫자값, 원본)
        except ValueError:
            # 숫자가 아닌 경우 알파벳 순서로 정렬
            return (2, size_lower, size)  # (타입, 알파벳, 원본)
    
    # 정렬된 사이즈 리스트 반환
    return sorted(sizes, key=get_size_sort_key)


def sort_items_ck(items: List[str]) -> List[str]:
    """CK 클라이언트용 항목명 정렬
    
    정렬 규칙:
    1. 어깨너비, 가슴단면, 소매길이, 총장이 있으면 → A.어깨너비, B.가슴단면, C.소매길이, D.총장
    2. 허리단면, 엉덩이단면, 허벅지단면, 밑단단면, 밑위길이(앞), 총길이 → A.허리단면, B.엉덩이단면, C.허벅지단면, D.밑단단면, E.밑위길이(앞), G.총길이
    3. 허리단면, 엉덩이단면, 밑단단면, 총길이 → A.허리단면, B.엉덩이단면, C.밑단단면, D.총길이
    
    Args:
        items: 정렬할 항목명 리스트
        
    Returns:
        정렬된 항목명 리스트
    """
    items_set = set(items)
    
    # 케이스 1: 어깨너비, 가슴단면, 소매길이, 총장
    case1_items = ['어깨너비', '가슴단면', '소매길이', '총장']
    if all(item in items_set for item in case1_items):
        # 순서: 어깨너비, 가슴단면, 소매길이, 총장
        ordered = []
        for item in case1_items:
            if item in items_set:
                ordered.append(item)
        # 나머지 항목은 원래 순서 유지
        for item in items:
            if item not in ordered:
                ordered.append(item)
        return ordered
    
    # 케이스 2: 허리단면, 엉덩이단면, 허벅지단면, 밑단단면, 밑위길이(앞), 총길이
    case2_items = ['허리단면', '엉덩이단면', '허벅지단면', '밑단단면', '밑위길이(앞)', '총길이']
    if all(item in items_set for item in case2_items):
        # 순서: 허리단면, 엉덩이단면, 허벅지단면, 밑단단면, 밑위길이(앞), 총길이
        ordered = []
        for item in case2_items:
            if item in items_set:
                ordered.append(item)
        # 나머지 항목은 원래 순서 유지
        for item in items:
            if item not in ordered:
                ordered.append(item)
        return ordered
    
    # 케이스 3: 허리단면, 엉덩이단면, 밑단단면, 총길이
    case3_items = ['허리단면', '엉덩이단면', '밑단단면', '총길이']
    if all(item in items_set for item in case3_items):
        # 순서: 허리단면, 엉덩이단면, 밑단단면, 총길이
        ordered = []
        for item in case3_items:
            if item in items_set:
                ordered.append(item)
        # 나머지 항목은 원래 순서 유지
        for item in items:
            if item not in ordered:
                ordered.append(item)
        return ordered
    
    # 매칭되는 케이스가 없으면 원래 순서 유지
    return items


def get_item_label(item: str, items: List[str]) -> str:
    """항목명에 따른 라벨 반환 (특수 케이스 처리)
    
    케이스 2: 허리단면(A), 엉덩이단면(B), 허벅지단면(C), 밑단단면(D), 밑위길이(앞)(E), 총길이(G)
    
    Args:
        item: 항목명
        items: 전체 항목명 리스트
        
    Returns:
        라벨 (A, B, C, D, E, G 등)
    """
    items_set = set(items)
    
    # 케이스 2: 허리단면, 엉덩이단면, 허벅지단면, 밑단단면, 밑위길이(앞), 총길이
    case2_items = ['허리단면', '엉덩이단면', '허벅지단면', '밑단단면', '밑위길이(앞)', '총길이']
    if all(item_name in items_set for item_name in case2_items):
        label_map = {
            '허리단면': 'A',
            '엉덩이단면': 'B',
            '허벅지단면': 'C',
            '밑단단면': 'D',
            '밑위길이(앞)': 'E',
            '총길이': 'G'
        }
        if item in label_map:
            return label_map[item]
    
    # 기본: 순차적으로 A, B, C, D...
    idx = items.index(item)
    return chr(65 + idx)  # A=65, B=66, C=67...


def generate_html_table_from_data_ck(ref: str, sizes: List[str], items: List[str], size_data: Dict[str, Dict[str, str]]) -> str:
    """CK 클라이언트용: 항목명 기준 HTML 테이블 생성 (열 기반 패턴)
    
    thead: 사이즈(cm) | A 항목명1 | B 항목명2 | ...
    tbody: 각 사이즈별 행으로 값 표시
    
    Args:
        ref: 상품 코드 (REF)
        sizes: 사이즈 리스트
        items: 항목명 리스트
        size_data: {사이즈: {항목명: 값}} 형태의 데이터 딕셔너리
        
    Returns:
        생성된 HTML 테이블 문자열
    """
    # CK 클라이언트용 사이즈 정렬 적용
    sizes = sort_sizes_ck(sizes)
    
    # CK 클라이언트용 항목명 정렬 적용
    items = sort_items_ck(items)
    
    # 사이즈 개수와 항목 개수 계산
    num_sizes = len(sizes)
    num_items = len(items)
    
    if num_sizes == 0 or num_items == 0:
        return ""
    
    # HTML 구조 생성
    html = '<table style="width: 100%; max-width: 812px; margin: 0 auto; border-collapse: collapse; font-size: 14px; font-family: Arial, sans-serif;"><thead>'
    
    # thead 첫 번째 행: "사이즈(cm)" + 항목명들 (모두 회색 배경)
    html += '<tr>'
    # 사이즈(cm) 헤더 - 회색 배경
    html += '<th style="border: 1px solid #CCCCCC; padding: 12px; font-weight: 400; color: #000; text-align: center; vertical-align: middle; background-color: #F5F5F5;">사이즈(cm)</th>'
    
    # 항목명을 thead에 추가 (A, B, C, D... 순서로) - 회색 배경
    for item in items:
        label = get_item_label(item, items)
        html += f'<th style="border: 1px solid #CCCCCC; padding: 12px; text-align: center; font-weight: 400; color: #000; background-color: #F5F5F5;">{label} {item}</th>'
    
    html += '</tr>'
    html += '</thead><tbody>'
    
    # 각 사이즈별 행 추가 (모든 행 흰색 배경)
    for size in sizes:
        html += '<tr>'
        # 사이즈 셀 - 흰색 배경, normal font-weight
        html += f'<td style="border: 1px solid #CCCCCC; padding: 12px; text-align: center; font-weight: 400; color: #000; background-color: #FFFFFF;">{size}</td>'
        
        # 각 항목별 값 추가 - 흰색 배경
        for item in items:
            value = size_data.get(size, {}).get(item, "")
            html += f'<td style="border: 1px solid #CCCCCC; padding: 12px; text-align: center; font-weight: 400; color: #000; background-color: #FFFFFF;">{value}</td>'
        
        html += '</tr>'
    
    html += '</tbody></table>'
    
    return html


def generate_html_table_from_data_ck_rowwise(ref: str, sizes: List[str], items: List[str], size_data: Dict[str, Dict[str, str]]) -> str:
    """CK 클라이언트용: 항목명을 행으로 두는 패턴 (행 기반 패턴)
    
    thead: 빈 셀 | S | M | L ...
    tbody: A. 항목명 | 값1 | 값2 | ...
    
    Args:
        ref: 상품 코드 (REF)
        sizes: 사이즈 리스트
        items: 항목명 리스트
        size_data: {사이즈: {항목명: 값}} 형태의 데이터 딕셔너리
        
    Returns:
        생성된 HTML 테이블 문자열
    """
    # CK 클라이언트용 사이즈 정렬 적용
    sizes = sort_sizes_ck(sizes)
    
    # CK 클라이언트용 항목명 정렬 적용
    items = sort_items_ck(items)
    
    num_sizes = len(sizes)
    num_items = len(items)
    if num_sizes == 0 or num_items == 0:
        return ""
    
    html = '<table style="width: 100%; max-width: 812px; margin: 0 auto; border-collapse: collapse; font-size: 14px; font-family: Arial, sans-serif;"><thead>'
    html += '<tr>'
    # 첫 번째 셀은 빈 셀 (회색 배경)
    html += '<th style="border: 1px solid #CCCCCC; padding: 12px; font-weight: 400; color: #000; text-align: center; vertical-align: middle; background-color: #F5F5F5;"></th>'
    # 사이즈 헤더들 - 회색 배경
    for size in sizes:
        html += f'<th style="border: 1px solid #CCCCCC; padding: 12px; text-align: center; font-weight: 400; color: #000; background-color: #F5F5F5;">{size}</th>'
    html += '</tr></thead><tbody>'
    
    # 항목명을 행으로 (두 번째 행부터 회색 배경)
    for idx, item in enumerate(items):
        label = get_item_label(item, items)
        html += '<tr>'
        # 행 배경색 결정 (idx 0=첫 행은 흰색, idx 1=두 번째 행부터 회색)
        row_bg = '#F5F5F5' if idx % 2 == 1 else '#FFFFFF'
        # 항목명 셀 - 행 배경색과 동일
        html += f'<td style="border: 1px solid #CCCCCC; padding: 12px; text-align: center; font-weight: 400; color: #000; background-color: {row_bg};">{label}. {item}</td>'
        # 각 사이즈별 값 - 행 배경색과 동일
        for size in sizes:
            value = size_data.get(size, {}).get(item, "")
            html += f'<td style="border: 1px solid #CCCCCC; padding: 12px; text-align: center; font-weight: 400; color: #000; background-color: {row_bg};">{value}</td>'
        html += '</tr>'
    
    html += '</tbody></table>'
    return html


def generate_ck_size_chart(ref: str, sizes: List[str], items: List[str], size_data: Dict[str, Dict[str, str]]) -> str:
    """CK 클라이언트 사이즈표 생성 메인 함수
    
    항목명에 "엉덩이"가 포함된 경우 행 기반 패턴을 사용하고,
    그 외의 경우 열 기반 패턴을 사용합니다.
    
    Args:
        ref: 상품 코드 (REF)
        sizes: 사이즈 리스트
        items: 항목명 리스트
        size_data: {사이즈: {항목명: 값}} 형태의 데이터 딕셔너리
        
    Returns:
        생성된 HTML 테이블 문자열
    """
    # 항목명에 "엉덩이"가 포함된 경우 행 기반 패턴 사용
    has_rowwise_pattern = any('엉덩' in item for item in items)
    
    if has_rowwise_pattern:
        return generate_html_table_from_data_ck_rowwise(ref, sizes, items, size_data)
    else:
        return generate_html_table_from_data_ck(ref, sizes, items, size_data)
