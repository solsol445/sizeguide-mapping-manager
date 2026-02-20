"""
엑셀 파일을 읽어서 변환하고 CK 사이즈표 HTML을 생성하는 통합 스크립트
(기존 호환성을 위한 래퍼)
"""
from pathlib import Path
from services.excel_processor import process_size_chart
from services.size_chart_generator import SizeChartGenerator
from services.mongodb_service import MongoDBService
from utils.logger import Logger


def process_excel_to_ck_size_chart(input_file: Path, excel_output_file: Path = None, html_output_dir: Path = None):
    """
    엑셀 파일을 읽어서 변환하고 CK 사이즈표 HTML을 생성하는 메인 함수
    
    Args:
        input_file: 입력 엑셀 파일 경로
        excel_output_file: 변환된 엑셀 파일 저장 경로 (None이면 저장 안 함)
        html_output_dir: HTML 파일 저장 디렉토리 (None이면 기본 경로 사용)
    """
    # 기본 경로 설정
    base_dir = Path(__file__).parent.parent
    
    if excel_output_file is None:
        excel_output_file = base_dir / "xlsx" / "out" / "사이즈표_정렬.xlsx"
    
    if html_output_dir is None:
        html_output_dir = base_dir / "xlsx" / "out" / "html"
    
    # 1. 엑셀 파일 변환
    print("=" * 80)
    print("1단계: 엑셀 파일 변환 중...")
    print("=" * 80)
    result_df = process_size_chart(input_file, excel_output_file)
    
    if result_df is None:
        print("엑셀 파일 변환에 실패했습니다.")
        return None
    
    # 2. CK 형식으로 변환
    print("\n" + "=" * 80)
    print("2단계: CK 사이즈표 형식으로 변환 중...")
    print("=" * 80)
    generator = SizeChartGenerator()
    products = generator.convert_to_ck_format(result_df)
    
    print(f"\n총 {len(products)}개의 상품이 발견되었습니다.")
    for product_code in list(products.keys())[:10]:  # 처음 10개만 출력
        print(f"  - {product_code}: {len(products[product_code]['items'])}개 항목, {len(products[product_code]['sizes'])}개 사이즈")
    if len(products) > 10:
        print(f"  ... 외 {len(products) - 10}개")
    
    # 3. 로깅 설정
    logger = Logger(base_dir)
    logger.log_success("=== 사이즈표 생성 시작 ===")
    logger.log_fail("=== 사이즈표 생성 시작 ===")
    
    # 4. HTML 생성
    print("\n" + "=" * 80)
    print("3단계: HTML 사이즈표 생성 중...")
    print("=" * 80)
    html_files, success_count, fail_count = generator.generate_all_html(
        products, html_output_dir
    )
    
    # 로깅
    for html_file in html_files:
        logger.log_success(f"{html_file.name}: {html_file}")
    
    logger.log_summary(success_count, fail_count)
    
    # 5. MongoDB 업로드용 JSON 생성
    print("\n" + "=" * 80)
    print("4단계: MongoDB 업로드용 JSON 생성 중...")
    print("=" * 80)
    mongodb_service = MongoDBService()
    mongodb_documents = mongodb_service.create_mongodb_documents(html_files)
    
    # JSON 파일로 저장 (테스트용)
    json_output_file = base_dir / "xlsx" / "out" / "mongodb_data.json"
    mongodb_service.save_to_json(mongodb_documents, json_output_file)
    
    print(f"\n총 {len(html_files)}개의 HTML 파일이 생성되었습니다.")
    print(f"성공: {success_count}개, 실패: {fail_count}개")
    print(f"MongoDB 문서: {len(mongodb_documents)}개")
    print(f"JSON 파일: {json_output_file}")
    print(f"성공 로그: {logger.success_log_file}")
    print(f"실패 로그: {logger.fail_log_file}")
    
    return {
        'excel_file': excel_output_file,
        'html_files': html_files,
        'products': products,
        'success_count': success_count,
        'fail_count': fail_count,
        'success_log_file': logger.success_log_file,
        'fail_log_file': logger.fail_log_file,
        'json_file': json_output_file,
        'mongodb_documents': mongodb_documents
    }


if __name__ == "__main__":
    # 파일 경로 설정
    base_dir = Path(__file__).parent.parent
    input_file = base_dir / "xlsx" / "in" / "사이즈표.xlsx"
    
    # 처리 실행
    result = process_excel_to_ck_size_chart(input_file)
    
    if result:
        print("\n" + "=" * 80)
        print("처리 완료!")
        print("=" * 80)
        print(f"변환된 엑셀 파일: {result['excel_file']}")
        print(f"생성된 HTML 파일 수: {len(result['html_files'])}")
        print(f"HTML 파일 위치: {result['html_files'][0].parent if result['html_files'] else 'N/A'}")
