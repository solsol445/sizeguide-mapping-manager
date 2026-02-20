import pandas as pd
from pathlib import Path


def format_number(value) -> str:
    """숫자 값을 문자열로 변환 (정수면 .0 제거)"""
    try:
        # 숫자인지 확인
        if isinstance(value, (int, float)):
            # 정수인지 확인 (소수점이 없으면)
            if isinstance(value, int) or (isinstance(value, float) and value.is_integer()):
                return str(int(value))
            else:
                # 소수점이 있으면 그대로 반환
                return str(value)
        else:
            # 숫자가 아니면 문자열로 변환
            value_str = str(value).strip()
            # 문자열이 숫자로 변환 가능한지 확인
            try:
                num_value = float(value_str)
                if num_value.is_integer():
                    return str(int(num_value))
                else:
                    return value_str
            except ValueError:
                return value_str
    except Exception:
        return str(value).strip()


def process_size_chart(input_file, output_file):
    """
    사이즈표 엑셀 파일을 읽어서 정렬된 형식으로 변환합니다.
    
    입력 형식:
    - 행 1: 상품코드 (예: 44D170G)
    - 행 2: "사이즈(cm)" | XXS | XS | S | M | L | XL | XXL
    - 행 3~: 항목명 | 값1 | 값2 | 값3 | ...
    
    출력 형식:
    - 자체상품코드 | 사이즈 | 항목명 | 값
    - 사이즈와 값은 각 항목명별로 콤마로 구분되어 한 줄에 표시
    """
    # 엑셀 파일 읽기 (헤더 없이)
    df = pd.read_excel(input_file, header=None)
    
    print(f"원본 데이터 행 수: {len(df)}")
    
    # 결과를 저장할 리스트
    result_rows = []
    
    i = 0
    current_product_code = None
    
    while i < len(df):
        row = df.iloc[i]
        first_col = row.iloc[0]
        first_col_str = str(first_col).strip() if pd.notna(first_col) else ""
        
        # "사이즈(cm)" 행을 찾으면 처리 시작
        if first_col_str == "사이즈(cm)":
            # 이전 행에서 상품코드 찾기
            if not current_product_code and i > 0:
                for j in range(i - 1, max(-1, i - 10), -1):  # 최대 10행 이전까지 검색
                    prev_row = df.iloc[j]
                    prev_first_col = prev_row.iloc[0]
                    if pd.notna(prev_first_col):
                        prev_first_col_str = str(prev_first_col).strip()
                        if (prev_first_col_str and 
                            len(prev_first_col_str) >= 5 and len(prev_first_col_str) <= 15 and 
                            prev_first_col_str not in ["사이즈(cm)", "어깨너비", "총장", "소매길이", "밑단"] and
                            not prev_first_col_str.startswith("사이즈") and
                            not prev_first_col_str.endswith("cm") and
                            not prev_first_col_str.startswith("8")):
                            current_product_code = prev_first_col_str
                            break
            
            size_row = df.iloc[i]
            
            # 사이즈 추출 (열 1부터)
            sizes = []
            for col_idx in range(1, len(size_row)):
                val = size_row.iloc[col_idx]
                if pd.notna(val):
                    size_val = format_number(val)
                    if size_val and size_val not in ["", "nan"]:
                        sizes.append(size_val)
            
            if len(sizes) > 0 and current_product_code:
                i += 1
                
                # 다음 상품코드나 "사이즈(cm)"가 나올 때까지 모든 항목 읽기
                while i < len(df):
                    data_row = df.iloc[i]
                    item_name = data_row.iloc[0]
                    
                    # 첫 열이 비어있어도 다른 열에 값이 있으면 처리
                    item_name_str = str(item_name).strip() if pd.notna(item_name) else ""
                    
                    # 첫 열이 비어있고 다른 열에도 값이 없으면 건너뛰기
                    if not item_name_str or item_name_str == "":
                        # 다른 열에 값이 있는지 확인
                        has_value = False
                        for col_idx in range(1, min(len(data_row), len(sizes) + 1)):
                            if col_idx < len(data_row) and pd.notna(data_row.iloc[col_idx]):
                                val_str = str(data_row.iloc[col_idx]).strip()
                                if val_str and val_str != "nan":
                                    has_value = True
                                    break
                        
                        if not has_value:
                            i += 1
                            continue
                        else:
                            # 첫 열이 비어있지만 다른 열에 값이 있으면 항목명을 빈 문자열로 처리
                            item_name_str = ""
                    
                    # 다음 상품코드가 나오면 중단
                    if item_name_str and (len(item_name_str) >= 5 and len(item_name_str) <= 15 and
                        item_name_str not in ["사이즈(cm)", "어깨너비", "총장", "소매길이", "밑단", "엉덩이단면", "허리단면", "허벅지단면", "밑단단면", "밑위길이(앞)", "총길이"] and
                        not item_name_str.startswith("사이즈") and
                        not item_name_str.endswith("cm") and
                        not item_name_str.startswith("8")):
                        break
                    
                    if item_name_str == "사이즈(cm)":
                        break
                    
                    # 유효한 항목명인지 확인 (첫 열이 비어있어도 값이 있으면 처리)
                    if (item_name_str and 
                        item_name_str not in ["사이즈(cm)", "nan", ""] and
                        len(item_name_str) > 0 and
                        not item_name_str.startswith("8")) or (not item_name_str):
                        
                        # 각 사이즈별 값 추출 (값이 있는 것만 저장)
                        size_values = []
                        valid_sizes = []
                        
                        for size_idx, size in enumerate(sizes):
                            col_idx = size_idx + 1
                            if col_idx < len(data_row):
                                value = data_row.iloc[col_idx]
                                # 값이 있으면 저장 (빈값은 제외)
                                if pd.notna(value):
                                    value_str = format_number(value)
                                    if value_str and value_str != "nan":
                                        valid_sizes.append(size)
                                        size_values.append(value_str)
                        
                        # 항목명이 있고 값이 하나라도 있으면 저장
                        if len(valid_sizes) > 0:
                            sizes_str = ",".join(valid_sizes)
                            values_str = ",".join(size_values)
                            
                            result_rows.append({
                                '자체상품코드': current_product_code,
                                '사이즈': sizes_str,
                                '항목명': item_name_str if item_name_str else "항목명없음",
                                '값': values_str
                            })
                    
                    i += 1
                continue
        
        # 상품코드인지 확인 (예: 44D170G, 47D281G 등)
        elif (first_col_str and 
              len(first_col_str) >= 5 and len(first_col_str) <= 15 and 
              first_col_str not in ["사이즈(cm)", "어깨너비", "총장", "소매길이", "밑단"] and
              not first_col_str.startswith("사이즈") and
              not first_col_str.endswith("cm") and
              not first_col_str.startswith("8")):
            current_product_code = first_col_str
        
        i += 1
    
    # 결과 데이터프레임 생성
    if len(result_rows) == 0:
        print("경고: 변환된 데이터가 없습니다.")
        return None
    
    result_df = pd.DataFrame(result_rows)
    
    # 컬럼명 확인
    print(f"\n생성된 컬럼: {result_df.columns.tolist()}")
    print(f"변환된 데이터 행 수: {len(result_df)}")
    
    # 자체상품코드, 항목명 순으로 정렬
    if len(result_df) > 0:
        result_df = result_df.sort_values(['자체상품코드', '항목명'])
        
        print("\n변환된 데이터 샘플:")
        print(result_df.head(20))
        
        # 결과를 엑셀 파일로 저장
        result_df.to_excel(output_file, index=False, engine='openpyxl')
        print(f"\n결과 파일 저장 완료: {output_file}")
    
    return result_df

if __name__ == "__main__":
    # 파일 경로 설정
    base_dir = Path(__file__).parent.parent
    input_file = base_dir / "xlsx" / "in" / "사이즈표.xlsx"
    output_file = base_dir / "xlsx" / "out" / "사이즈표_정렬.xlsx"
    
    # 출력 디렉토리 생성
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 처리 실행
    result_df = process_size_chart(input_file, output_file)
    
    if result_df is not None:
        print(f"\n총 {len(result_df)}개의 행이 생성되었습니다.")
    else:
        print("\n데이터 변환에 실패했습니다.")
