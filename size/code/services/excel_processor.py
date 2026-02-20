"""
엑셀 파일 처리 서비스
"""
import pandas as pd
from pathlib import Path
from typing import Optional, List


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
from typing import Optional, Dict, List


class ExcelProcessor:
    """엑셀 파일을 읽어서 정렬된 형식으로 변환하는 클래스"""
    
    # 상품코드가 아닌 항목명 목록
    EXCLUDED_ITEM_NAMES = [
        "사이즈(cm)", "어깨너비", "총장", "소매길이", "밑단",
        "엉덩이단면", "허리단면", "허벅지단면", "밑단단면",
        "밑위길이(앞)", "총길이"
    ]
    
    def __init__(self, input_file: Path):
        """
        Args:
            input_file: 입력 엑셀 파일 경로
        """
        self.input_file = input_file
        self.df = None
        self.result_rows = []
    
    def read_excel(self) -> bool:
        """엑셀 파일 읽기"""
        try:
            self.df = pd.read_excel(self.input_file, header=None)
            return True
        except Exception as e:
            print(f"엑셀 파일 읽기 실패: {e}")
            return False
    
    def is_product_code(self, text: str) -> bool:
        """상품코드인지 확인"""
        if not text or len(text) < 5 or len(text) > 15:
            return False
        
        if text in self.EXCLUDED_ITEM_NAMES:
            return False
        
        if (text.startswith("사이즈") or 
            text.endswith("cm") or 
            text.startswith("8")):
            return False
        
        return True
    
    def find_product_code(self, start_idx: int, max_backward: int = 10) -> Optional[str]:
        """이전 행에서 상품코드 찾기"""
        for j in range(start_idx - 1, max(-1, start_idx - max_backward), -1):
            prev_row = self.df.iloc[j]
            prev_first_col = prev_row.iloc[0]
            
            if pd.notna(prev_first_col):
                prev_first_col_str = str(prev_first_col).strip()
                if self.is_product_code(prev_first_col_str):
                    return prev_first_col_str
        return None
    
    def extract_sizes(self, row_idx: int) -> List[str]:
        """사이즈 추출"""
        size_row = self.df.iloc[row_idx]
        sizes = []
        
        for col_idx in range(1, len(size_row)):
            val = size_row.iloc[col_idx]
            if pd.notna(val):
                size_val = format_number(val)
                if size_val and size_val not in ["", "nan"]:
                    sizes.append(size_val)
        
        return sizes
    
    def extract_item_data(self, row_idx: int, sizes: List[str], product_code: str) -> bool:
        """항목 데이터 추출"""
        data_row = self.df.iloc[row_idx]
        item_name = data_row.iloc[0]
        item_name_str = str(item_name).strip() if pd.notna(item_name) else ""
        
        # 빈 행 확인
        if not item_name_str:
            has_value = any(
                col_idx < len(data_row) and pd.notna(data_row.iloc[col_idx])
                for col_idx in range(1, min(len(data_row), len(sizes) + 1))
            )
            if not has_value:
                return False
        
        # 다음 상품코드인지 확인
        if item_name_str and self.is_product_code(item_name_str):
            return False
        
        if item_name_str == "사이즈(cm)":
            return False
        
        # 유효한 항목명인지 확인
        if (not item_name_str or 
            item_name_str in ["사이즈(cm)", "nan", ""] or
            item_name_str.startswith("8")):
            if not item_name_str:
                item_name_str = ""
            else:
                return False
        
        # 사이즈별 값 추출
        size_values = []
        valid_sizes = []
        
        for size_idx, size in enumerate(sizes):
            col_idx = size_idx + 1
            if col_idx < len(data_row):
                value = data_row.iloc[col_idx]
                if pd.notna(value):
                    value_str = format_number(value)
                    if value_str and value_str != "nan":
                        valid_sizes.append(size)
                        size_values.append(value_str)
        
        # 데이터 저장
        if len(valid_sizes) > 0:
            self.result_rows.append({
                '자체상품코드': product_code,
                '사이즈': ",".join(valid_sizes),
                '항목명': item_name_str if item_name_str else "항목명없음",
                '값': ",".join(size_values)
            })
        
        return True
    
    def process(self) -> Optional[pd.DataFrame]:
        """엑셀 파일 처리"""
        if not self.read_excel():
            return None
        
        i = 0
        current_product_code = None
        
        while i < len(self.df):
            row = self.df.iloc[i]
            first_col = row.iloc[0]
            first_col_str = str(first_col).strip() if pd.notna(first_col) else ""
            
            # "사이즈(cm)" 행 처리
            if first_col_str == "사이즈(cm)":
                if not current_product_code:
                    current_product_code = self.find_product_code(i)
                
                sizes = self.extract_sizes(i)
                
                if len(sizes) > 0 and current_product_code:
                    i += 1
                    # 다음 상품코드나 "사이즈(cm)"가 나올 때까지 항목 읽기
                    while i < len(self.df):
                        if not self.extract_item_data(i, sizes, current_product_code):
                            break
                        i += 1
                    continue
            
            # 상품코드 확인
            elif self.is_product_code(first_col_str):
                current_product_code = first_col_str
            
            i += 1
        
        # 결과 데이터프레임 생성
        if len(self.result_rows) == 0:
            return None
        
        result_df = pd.DataFrame(self.result_rows)
        result_df = result_df.sort_values(['자체상품코드', '항목명'])
        
        return result_df


def process_size_chart(input_file: Path, output_file: Optional[Path] = None) -> Optional[pd.DataFrame]:
    """
    사이즈표 엑셀 파일을 읽어서 정렬된 형식으로 변환
    
    Args:
        input_file: 입력 엑셀 파일 경로
        output_file: 출력 엑셀 파일 경로 (None이면 저장 안 함)
    
    Returns:
        변환된 데이터프레임 또는 None
    """
    processor = ExcelProcessor(input_file)
    result_df = processor.process()
    
    if result_df is None:
        return None
    
    # 파일 저장
    if output_file:
        output_file.parent.mkdir(parents=True, exist_ok=True)
        result_df.to_excel(output_file, index=False, engine='openpyxl')
    
    return result_df
