"""
CK 사이즈표 생성 API 서버
"""
from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path
import os
import requests
import tempfile
from datetime import datetime

import sys

# 현재 디렉토리를 Python 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))

from services.excel_processor import process_size_chart
from services.size_chart_generator import SizeChartGenerator
from services.mongodb_service import MongoDBService
from utils.logger import Logger
from utils.mongodb import mongodb

_CODE_DIR = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=str(_CODE_DIR / "static"))

# 기본 경로 설정 (size/)
BASE_DIR = _CODE_DIR.parent


@app.route('/')
def index():
    """업로드용 간단 프론트 페이지"""
    return send_from_directory(app.static_folder, 'index.html')


def download_excel_file(url: str) -> Path:
    """
    URL에서 엑셀 파일 다운로드
    
    Args:
        url: 엑셀 파일 URL
    
    Returns:
        다운로드된 파일 경로
    """
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # 임시 파일 생성
        temp_file = tempfile.NamedTemporaryFile(
            delete=False, 
            suffix='.xlsx',
            dir=BASE_DIR / "xlsx" / "in"
        )
        temp_file.write(response.content)
        temp_file.close()
        
        return Path(temp_file.name)
    except Exception as e:
        raise Exception(f"엑셀 파일 다운로드 실패: {str(e)}")


@app.route('/health', methods=['GET'])
def health_check():
    """헬스 체크 엔드포인트"""
    return jsonify({
        'status': 'ok',
        'mongodb_connected': mongodb.is_connected()
    }), 200


@app.route('/api/guide', methods=['POST'])
def get_api_guide():
    """
    API 요청 가이드 반환
    
    Request Body:
        {} (빈 객체 또는 없음)
    
    Returns:
        API 사용 가이드
    """
    guide = {
        'endpoints': {
            'GET /health': {
                'description': '서버 상태 및 MongoDB 연결 상태 확인',
                'method': 'GET',
                'url': '/health',
                'response': {
                    'status': 'ok',
                    'mongodb_connected': True
                }
            },
            'POST /api/mongodb/upload': {
                'description': '엑셀 파일 URL 또는 로컬 파일 경로를 받아서 처리 후 MongoDB에 업로드',
                'method': 'POST',
                'url': '/api/mongodb/upload',
                'request_body': {
                    'excel_url': 'https://example.com/file.xlsx',  # 또는 로컬 파일 경로
                    'database_name': 'my_database',
                    'collection_name': 'size_charts'
                },
                'request_body_alternative': {
                    'file_path': 'xlsx/in/사이즈표.xlsx',  # 상대 경로 또는 절대 경로
                    'database_name': 'my_database',
                    'collection_name': 'size_charts'
                },
                'response': {
                    'success': True,
                    'message': '업로드 완료',
                    'data': {
                        'uploaded_count': 197,
                        'total_documents': 197,
                        'database': 'my_database',
                        'collection': 'size_charts'
                    }
                }
            },
            'POST /api/guide': {
                'description': 'API 사용 가이드 반환',
                'method': 'POST',
                'url': '/api/guide'
            },
            'POST /api/log': {
                'description': '로그 파일 내용 반환',
                'method': 'POST',
                'url': '/api/log',
                'request_body': {
                    'log_type': 'success',  # 'success' or 'fail'
                    'date': '20260120'  # YYYYMMDD 형식, 선택사항 (없으면 오늘 날짜)
                }
            }
        }
    }
    
    return jsonify({
        'success': True,
        'guide': guide
    }), 200


@app.route('/api/log', methods=['POST'])
def get_log():
    """
    로그 파일 내용 반환
    
    Request Body:
        {
            "log_type": "success",  // "success" or "fail"
            "date": "20260120"      // YYYYMMDD 형식, 선택사항 (없으면 오늘 날짜)
        }
    
    Returns:
        로그 파일 내용
    """
    try:
        data = request.get_json() or {}
        
        log_type = data.get('log_type', 'success')
        date_str = data.get('date', datetime.now().strftime('%Y%m%d'))
        
        # log_type 검증
        if log_type not in ['success', 'fail']:
            return jsonify({
                'success': False,
                'message': 'log_type은 "success" 또는 "fail"이어야 합니다.'
            }), 400
        
        # 로그 파일 경로
        log_file = BASE_DIR / "log" / date_str / f"{log_type}.log"
        
        if not log_file.exists():
            return jsonify({
                'success': False,
                'message': f'로그 파일을 찾을 수 없습니다: {log_file.relative_to(BASE_DIR)}'
            }), 404
        
        # 로그 파일 읽기
        with open(log_file, 'r', encoding='utf-8') as f:
            log_content = f.read()
        
        # 로그 라인별로 분리
        log_lines = log_content.strip().split('\n') if log_content.strip() else []
        
        return jsonify({
            'success': True,
            'data': {
                'log_type': log_type,
                'date': date_str,
                'file_path': str(log_file.relative_to(BASE_DIR)),
                'total_lines': len(log_lines),
                'content': log_content,
                'lines': log_lines
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'로그 파일 읽기 중 오류 발생: {str(e)}'
        }), 500


@app.route('/api/mongodb/upload/guide', methods=['GET', 'POST'])
def mongodb_upload_guide():
    """
    POST /api/mongodb/upload 전용 가이드 반환
    
    Returns:
        {
            "success": true,
            "guide": {
                "endpoint": "POST /api/mongodb/upload",
                "description": "...",
                "request_examples": [...],
                "response_examples": [...]
            }
        }
    """
    guide = {
        "endpoint": "POST /api/mongodb/upload",
        "description": "엑셀 파일 URL 또는 로컬 파일 경로를 받아서 처리 후 MongoDB에 업로드",
        "method": "POST",
        "url": "/api/mongodb/upload",
        "required_fields": {
            "database_name": "MongoDB 데이터베이스 이름 (필수)",
            "collection_name": "MongoDB 컬렉션 이름 (필수)",
            "excel_url 또는 file_path": "엑셀 파일 경로 (필수, 둘 중 하나)"
        },
        "optional_fields": {
            "clear_existing": "기존 컬렉션의 모든 문서 삭제 후 업로드 (선택, 기본값: false)"
        },
        "request_examples": [
            {
                "description": "파일 직접 업로드 (multipart/form-data) - 권장",
                "content_type": "multipart/form-data",
                "body": {
                    "file": "[엑셀 파일 선택]",
                    "database_name": "my_database",
                    "collection_name": "size_charts",
                    "clear_existing": "true (선택사항: 기존 데이터 삭제)"
                },
                "note": "Postman에서 Body > form-data 선택 후, file 필드에서 파일 선택. clear_existing=true로 설정하면 기존 컬렉션의 모든 문서를 삭제하고 새로 업로드합니다."
            },
            {
                "description": "기존 데이터 유지하면서 업로드 (같은 ref는 덮어쓰기)",
                "content_type": "multipart/form-data",
                "body": {
                    "file": "[엑셀 파일 선택]",
                    "database_name": "my_database",
                    "collection_name": "size_charts",
                    "clear_existing": "false (또는 생략)"
                },
                "note": "clear_existing을 false로 설정하거나 생략하면, 같은 ref 값이 있으면 자동으로 덮어쓰기(upsert)되고, 새로운 ref는 추가됩니다."
            },
            {
                "description": "URL로 엑셀 파일 업로드",
                "content_type": "application/json",
                "body": {
                    "excel_url": "https://example.com/file.xlsx",
                    "database_name": "my_database",
                    "collection_name": "size_charts"
                }
            },
            {
                "description": "서버 파일 경로로 업로드 (file_path 사용)",
                "content_type": "application/json",
                "body": {
                    "file_path": "xlsx/in/사이즈표.xlsx",
                    "database_name": "my_database",
                    "collection_name": "size_charts"
                },
                "note": "서버 컨테이너 내부의 파일 경로를 사용 (절대 경로: /app/xlsx/in/사이즈표.xlsx 또는 상대 경로: xlsx/in/사이즈표.xlsx)"
            }
        ],
        "response_success": {
            "success": True,
            "message": "업로드 완료",
            "data": {
                "uploaded_count": 197,
                "total_documents": 197,
                "total_products": 197,
                "success_count": 197,
                "fail_count": 0,
                "database": "my_database",
                "collection": "size_charts",
                "excel_url": "https://example.com/file.xlsx",
                "file_path": None
            }
        },
        "response_errors": [
            {
                "error": "잘못된 요청 - 필수 필드 누락",
                "status": 400,
                "response": {
                    "success": False,
                    "message": "잘못된 요청입니다. 필수 필드를 확인해주세요.",
                    "error_details": {
                        "missing_fields": ["database_name"],
                        "guide": "POST /api/mongodb/upload/guide 엔드포인트를 참고하세요."
                    }
                }
            },
            {
                "error": "파일을 찾을 수 없음",
                "status": 404,
                "response": {
                    "success": False,
                    "message": "파일을 찾을 수 없습니다: C:/path/to/file.xlsx"
                }
            }
        ],
        "notes": [
            "파일 직접 업로드 방식이 가장 간단하고 권장됩니다 (로컬 파일 사용 시).",
            "multipart/form-data 방식: file 필드에 엑셀 파일 업로드, database_name, collection_name을 form-data로 전송",
            "JSON 방식: excel_url 또는 file_path 중 하나만 제공하면 됩니다.",
            "excel_url은 URL(http://, https://)을 지원합니다.",
            "file_path는 서버 컨테이너 내부의 파일 경로를 사용합니다 (절대 경로 또는 상대 경로).",
            "clear_existing 옵션:",
            "  - true: 업로드 전에 해당 컬렉션의 모든 문서를 삭제한 후 새로 업로드",
            "  - false 또는 생략: 기존 데이터 유지, 같은 ref 값이 있으면 자동으로 덮어쓰기(upsert)",
            "ref 필드: 각 문서는 HTML 파일명에서 추출된 ref 값을 가지며, 같은 ref가 있으면 자동으로 덮어쓰기됩니다.",
            "더 자세한 가이드는 POST /api/guide 엔드포인트를 참고하세요."
        ]
    }
    
    return jsonify({
        'success': True,
        'guide': guide
    }), 200


@app.route('/api/mongodb/upload', methods=['POST'])
def upload_to_mongodb():
    """
    엑셀 파일 직접 업로드, URL, 또는 로컬 파일 경로를 받아서 처리 후 MongoDB에 업로드
    
    방식 1: 파일 직접 업로드 (multipart/form-data)
        - file: 엑셀 파일 (직접 업로드)
        - database_name: MongoDB 데이터베이스 이름
        - collection_name: MongoDB 컬렉션 이름
    
    방식 2: JSON 요청
        {
            "excel_url": "https://example.com/file.xlsx",  // 또는 로컬 파일 경로
            "database_name": "my_database",
            "collection_name": "size_charts"
        }
    
    방식 3: 서버 파일 경로 (JSON 요청)
        {
            "file_path": "xlsx/in/사이즈표.xlsx",  // 서버 내 파일 경로 (상대/절대)
            "database_name": "my_database",
            "collection_name": "size_charts"
        }
    
    Returns:
        {
            "success": true,
            "message": "업로드 완료",
            "data": {
                "uploaded_count": 197,
                "total_documents": 197,
                "database": "my_database",
                "collection": "size_charts"
            }
        }
    """
    try:
        # 파일 직접 업로드 확인 (multipart/form-data)
        uploaded_file = request.files.get('file')
        
        # 디버깅: 요청 정보 확인
        print(f"Content-Type: {request.content_type}")
        print(f"Files: {list(request.files.keys())}")
        print(f"Form data: {list(request.form.keys())}")
        print(f"Uploaded file: {uploaded_file}")
        
        # 파일이 있고 파일명이 있는 경우
        if uploaded_file and uploaded_file.filename:
            # 방식 1: 파일 직접 업로드
            database_name = request.form.get('database_name')
            collection_name = request.form.get('collection_name')
            
            if not database_name or not collection_name:
                return jsonify({
                    'success': False,
                    'message': '잘못된 요청입니다. database_name과 collection_name이 필요합니다.',
                    'error_details': {
                        'missing_fields': [
                            'database_name' if not database_name else None,
                            'collection_name' if not collection_name else None
                        ],
                        'received_form_fields': list(request.form.keys()),
                        'required_fields': {
                            'file': '엑셀 파일 (multipart/form-data로 업로드)',
                            'database_name': 'MongoDB 데이터베이스 이름 (필수)',
                            'collection_name': 'MongoDB 컬렉션 이름 (필수)'
                        },
                        'guide': 'POST /api/mongodb/upload/guide 엔드포인트를 참고하세요.'
                    }
                }), 400
            
            # 업로드된 파일 저장 (클라이언트 원본 파일은 안전 - Flask는 복사본만 읽음)
            # Flask의 request.files는 HTTP 요청으로 전송된 파일 데이터의 복사본을 메모리/임시 파일에서 읽어오므로
            # 클라이언트 측 원본 파일에는 전혀 영향을 주지 않습니다.
            input_file = BASE_DIR / "xlsx" / "in" / uploaded_file.filename
            uploaded_file.save(str(input_file))  # 서버에 복사본 저장 (클라이언트 원본은 안전)
            print(f"파일 저장 완료: {input_file}")
            is_temp_file = False  # 서버에 저장한 파일은 원본이므로 삭제하지 않음 (보관)
            excel_url = None  # 파일 업로드 방식에서는 excel_url 없음
            file_path = None  # 파일 업로드 방식에서는 file_path 없음
            clear_existing = request.form.get('clear_existing', 'false').strip().lower() == 'true'
            
        else:
            # 파일 업로드 시도했지만 파일이 없는 경우 오류 메시지 개선
            if request.content_type and 'multipart/form-data' in request.content_type:
                return jsonify({
                    'success': False,
                    'message': '파일 업로드가 필요합니다. file 필드를 확인해주세요.',
                    'error_details': {
                        'content_type': request.content_type,
                        'received_files': list(request.files.keys()),
                        'received_form_fields': list(request.form.keys()),
                        'required_fields': {
                            'file': '엑셀 파일 (multipart/form-data로 업로드, 타입: File)',
                            'database_name': 'MongoDB 데이터베이스 이름 (필수, 타입: Text)',
                            'collection_name': 'MongoDB 컬렉션 이름 (필수, 타입: Text)'
                        },
                        'guide': 'POST /api/mongodb/upload/guide 엔드포인트를 참고하세요.'
                    }
                }), 400
            
            # 방식 2, 3: JSON 요청
            # Content-Type이 application/json인 경우에만 JSON 파싱 시도
            data = None
            if request.is_json:
                data = request.get_json(silent=True)
            
            # 필수 필드 확인
            if not data:
                return jsonify({
                    'success': False,
                    'message': '잘못된 요청입니다. 요청 데이터가 필요합니다.',
                    'error_details': {
                        'content_type': request.content_type,
                        'received': None,
                        'required': ['database_name', 'collection_name', 'excel_url 또는 file_path'],
                        'guide': 'POST /api/mongodb/upload/guide 엔드포인트를 참고하세요.'
                    }
                }), 400
            
            # excel_url 또는 file_path 확인
            excel_url = data.get('excel_url')
            file_path = data.get('file_path')
            
            missing_fields = []
            
            if not excel_url and not file_path:
                missing_fields.append('excel_url 또는 file_path')
            
            if not data.get('database_name'):
                missing_fields.append('database_name')
            
            if not data.get('collection_name'):
                missing_fields.append('collection_name')
            
            if missing_fields:
                return jsonify({
                    'success': False,
                    'message': '잘못된 요청입니다. 필수 필드를 확인해주세요.',
                    'error_details': {
                        'missing_fields': missing_fields,
                        'received_fields': list(data.keys()) if data else [],
                        'required_fields': {
                            'database_name': 'MongoDB 데이터베이스 이름 (필수)',
                            'collection_name': 'MongoDB 컬렉션 이름 (필수)',
                            'excel_url 또는 file_path': '엑셀 파일 경로 (필수, 둘 중 하나)'
                        },
                        'guide': 'POST /api/mongodb/upload/guide 엔드포인트를 참고하세요.'
                    }
                }), 400
            
            database_name = data['database_name']
            collection_name = data['collection_name']
            ce = data.get('clear_existing', False)
            clear_existing = ce is True or (isinstance(ce, str) and str(ce).strip().lower() == 'true')

            # 엑셀 파일 경로 결정
            input_file = None
            is_temp_file = False
            
            if excel_url:
                # URL인지 로컬 경로인지 확인
                if excel_url.startswith('http://') or excel_url.startswith('https://'):
                    # URL인 경우 다운로드
                    print(f"엑셀 파일 다운로드 중: {excel_url}")
                    input_file = download_excel_file(excel_url)
                    is_temp_file = True
                else:
                    # 로컬 파일 경로인 경우
                    if os.path.isabs(excel_url):
                        # 절대 경로
                        input_file = Path(excel_url)
                    else:
                        # 상대 경로
                        input_file = BASE_DIR / excel_url
            elif file_path:
                # file_path 사용
                if os.path.isabs(file_path):
                    # 절대 경로
                    input_file = Path(file_path)
                else:
                    # 상대 경로
                    input_file = BASE_DIR / file_path
            
            # 파일 존재 확인
            if not input_file.exists():
                return jsonify({
                    'success': False,
                    'message': f'파일을 찾을 수 없습니다: {input_file}'
                }), 404
        
        # MongoDB 연결 확인
        if not mongodb.is_connected():
            return jsonify({
                'success': False,
                'message': 'MongoDB에 연결되지 않았습니다.'
            }), 500
        
        try:
            # 2. 로깅 설정
            logger = Logger(BASE_DIR)
            logger.log_success("=== 사이즈표 생성 및 MongoDB 업로드 시작 ===")
            logger.log_fail("=== 사이즈표 생성 및 MongoDB 업로드 시작 ===")
            
            # 3. 엑셀 파일 변환
            excel_output_file = BASE_DIR / "xlsx" / "out" / "사이즈표_정렬.xlsx"
            result_df = process_size_chart(input_file, excel_output_file)
            
            if result_df is None:
                return jsonify({
                    'success': False,
                    'message': '엑셀 파일 변환에 실패했습니다.'
                }), 500
            
            # 4. CK 형식으로 변환
            generator = SizeChartGenerator()
            products = generator.convert_to_ck_format(result_df)
            
            # 5. HTML 생성
            html_output_dir = BASE_DIR / "xlsx" / "out" / "html"
            html_files, success_count, fail_count = generator.generate_all_html(
                products, html_output_dir
            )
            
            # 6. 로깅
            for html_file in html_files:
                logger.log_success(f"{html_file.name}: {html_file}")
            
            logger.log_summary(success_count, fail_count)
            
            # 7. MongoDB 업로드용 문서 생성
            mongodb_service = MongoDBService()
            mongodb_documents = mongodb_service.create_mongodb_documents(html_files)
            
            if len(mongodb_documents) == 0:
                return jsonify({
                    'success': False,
                    'message': '업로드할 문서가 없습니다.'
                }), 400
            
            # 8. MongoDB 업로드
            uploaded_count = mongodb_service.upload_to_mongodb(
                documents=mongodb_documents,
                database_name=database_name,
                collection_name=collection_name,
                clear_existing=clear_existing
            )
            
            return jsonify({
                'success': True,
                'message': '업로드 완료',
                'data': {
                    'uploaded_count': uploaded_count,
                    'total_documents': len(mongodb_documents),
                    'total_products': len(products),
                    'success_count': success_count,
                    'fail_count': fail_count,
                    'database': database_name,
                    'collection': collection_name,
                    'excel_url': excel_url if excel_url else None,
                    'file_path': file_path if file_path else None
                }
            }), 200
        
        finally:
            # 임시 파일 삭제 (다운로드한 파일만)
            if is_temp_file and input_file and input_file.exists():
                os.unlink(input_file)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'처리 중 오류 발생: {str(e)}'
        }), 500


if __name__ == '__main__':
    import socket
    
    # 출력 디렉토리 생성
    (BASE_DIR / "xlsx" / "in").mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "xlsx" / "out" / "html").mkdir(parents=True, exist_ok=True)
    
    # 서버 IP 주소 가져오기
    def get_local_ip():
        """로컬 IP 주소 가져오기"""
        try:
            # 외부 서버에 연결하여 로컬 IP 확인
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"
    
    local_ip = get_local_ip()
    port = int(os.getenv('PORT', 2520))
    
    print("=" * 80)
    print("CK 사이즈표 생성 API 서버 시작")
    print("=" * 80)
    print(f"MongoDB 연결 상태: {'✓ 연결됨' if mongodb.is_connected() else '✗ 연결 실패'}")
    print(f"\n서버 접속 주소:")
    print(f"  - 로컬 접속:    http://localhost:{port}")
    print(f"  - 로컬 접속:    http://127.0.0.1:{port}")
    print(f"  - 내부망 접속:  http://{local_ip}:{port}")
    print(f"\n포트: {port}")
    print("=" * 80)
    print("\n사용 가능한 엔드포인트:")
    print("  GET  /                            - 업로드용 웹 페이지 (브라우저)")
    print("  GET  /health                      - 서버 상태 확인")
    print("  POST /api/guide                   - API 가이드 반환")
    print("  POST /api/log                     - 로그 파일 읽기")
    print("  GET/POST /api/mongodb/upload/guide - MongoDB 업로드 전용 가이드")
    print("  POST /api/mongodb/upload          - 엑셀 파일 처리 후 MongoDB 업로드")
    print("=" * 80)
    print("\n서버 실행 중... (종료: Ctrl+C)")
    print("=" * 80)
    
    debug_mode = os.getenv('FLASK_ENV', 'production') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
