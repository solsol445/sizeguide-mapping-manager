"""
CK 사이즈표 생성 서비스
"""
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# 04_ck 모듈 import를 위한 경로 추가
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "04_ck"))
from ck_size_chart_generator import generate_ck_size_chart


class SizeChartGenerator:
    """CK 사이즈표 HTML 생성 클래스"""
    
    def __init__(self):
        pass
    
    def convert_to_ck_format(self, df) -> Dict[str, Dict]:
        """
        변환된 엑셀 데이터를 CK 사이즈표 생성 함수가 요구하는 형식으로 변환
        
        Args:
            df: 변환된 엑셀 데이터프레임
        
        Returns:
            {상품코드: {'sizes': [...], 'items': [...], 'size_data': {...}}}
        """
        products = {}
        
        for _, row in df.iterrows():
            product_code = row['자체상품코드']
            sizes_str = row['사이즈']
            item_name = row['항목명']
            values_str = row['값']
            
            # 상품코드별로 그룹화
            if product_code not in products:
                products[product_code] = {
                    'sizes': set(),
                    'items': [],
                    'size_data': {}
                }
            
            # 사이즈와 값 파싱
            sizes_list = [s.strip() for s in sizes_str.split(',') if s.strip()]
            values_list = [v.strip() for v in values_str.split(',') if v.strip()]
            
            # 사이즈와 값의 개수 확인
            if len(sizes_list) != len(values_list):
                continue
            
            # 데이터 추가
            products[product_code]['sizes'].update(sizes_list)
            
            if item_name not in products[product_code]['items']:
                products[product_code]['items'].append(item_name)
            
            # size_data 구조 생성
            for size, value in zip(sizes_list, values_list):
                if size not in products[product_code]['size_data']:
                    products[product_code]['size_data'][size] = {}
                products[product_code]['size_data'][size][item_name] = value
        
        # set을 list로 변환
        for product_code in products:
            products[product_code]['sizes'] = list(products[product_code]['sizes'])
        
        return products
    
    def generate_html(self, product_code: str, sizes: List[str], 
                     items: List[str], size_data: Dict) -> str:
        """HTML 사이즈표 생성"""
        return generate_ck_size_chart(product_code, sizes, items, size_data)
    
    def generate_all_html(self, products: Dict, output_dir: Path) -> Tuple[List[Path], int, int]:
        """
        모든 상품에 대해 HTML 사이즈표 생성
        
        Args:
            products: convert_to_ck_format의 반환값
            output_dir: HTML 파일 저장 디렉토리
        
        Returns:
            (html_files, success_count, fail_count)
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        html_files = []
        success_count = 0
        fail_count = 0
        
        for product_code, data in products.items():
            try:
                sizes = data['sizes']
                items = data['items']
                size_data = data['size_data']
                
                # HTML 생성
                html_table = self.generate_html(product_code, sizes, items, size_data)
                
                if not html_table:
                    raise Exception("HTML 생성 실패: 빈 HTML 반환")
                
                # 파일 저장
                html_file = output_dir / f"{product_code}_size_chart.html"
                with open(html_file, 'w', encoding='utf-8') as f:
                    f.write(html_table)
                
                html_files.append(html_file)
                success_count += 1
                
            except Exception as e:
                fail_count += 1
                print(f"생성 실패: {product_code} - {str(e)}")
        
        return html_files, success_count, fail_count
