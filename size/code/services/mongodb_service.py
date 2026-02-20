"""
MongoDB 업로드 서비스
"""
import json
from pathlib import Path
from typing import List, Dict
from datetime import datetime


class MongoDBService:
    """MongoDB 업로드를 위한 데이터 준비 서비스"""
    
    def __init__(self):
        pass
    
    def extract_ref_from_filename(self, html_file: Path) -> str:
        """
        HTML 파일명에서 ref 추출
        
        Args:
            html_file: HTML 파일 경로 (예: 4LB305G_size_chart.html)
        
        Returns:
            ref 값 (예: 4LB305G)
        """
        filename = html_file.stem  # 확장자 제거
        # _size_chart 제거
        ref = filename.replace('_size_chart', '')
        return ref
    
    def read_html_content(self, html_file: Path) -> str:
        """
        HTML 파일 내용 읽기
        
        Args:
            html_file: HTML 파일 경로
        
        Returns:
            HTML 내용 문자열
        """
        with open(html_file, 'r', encoding='utf-8') as f:
            return f.read()
    
    def create_mongodb_documents(self, html_files: List[Path]) -> List[Dict]:
        """
        MongoDB 업로드용 문서 생성
        
        Args:
            html_files: HTML 파일 경로 리스트
        
        Returns:
            MongoDB 문서 리스트 [{"ref": "...", "html": "..."}, ...]
        """
        documents = []
        
        for html_file in html_files:
            try:
                ref = self.extract_ref_from_filename(html_file)
                html_content = self.read_html_content(html_file)
                
                document = {
                    "ref": ref,
                    "html": html_content,
                    "created_at": datetime.now().isoformat(),
                    "updated_at": datetime.now().isoformat()
                }
                
                documents.append(document)
            
            except Exception as e:
                print(f"문서 생성 실패: {html_file} - {str(e)}")
        
        return documents
    
    def save_to_json(self, documents: List[Dict], output_file: Path):
        """
        MongoDB 문서를 JSON 파일로 저장 (테스트용)
        
        Args:
            documents: MongoDB 문서 리스트
            output_file: 출력 JSON 파일 경로
        """
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)
        
        print(f"JSON 파일 저장 완료: {output_file}")
        print(f"총 {len(documents)}개의 문서가 저장되었습니다.")
    
    def load_from_json(self, json_file: Path) -> List[Dict]:
        """
        JSON 파일에서 문서 로드
        
        Args:
            json_file: JSON 파일 경로
        
        Returns:
            MongoDB 문서 리스트
        """
        with open(json_file, 'r', encoding='utf-8') as f:
            documents = json.load(f)
        return documents
    
    def upload_to_mongodb(self, documents: List[Dict], database_name: str, collection_name: str, 
                         clear_existing: bool = False):
        """
        MongoDB에 문서 업로드 (같은 ref가 있으면 덮어쓰기)
        
        Args:
            documents: MongoDB 문서 리스트
            database_name: 데이터베이스 이름
            collection_name: 컬렉션 이름
            clear_existing: 기존 문서 삭제 여부 (기본값: False)
        
        Returns:
            업로드/업데이트된 문서 수
        """
        from utils.mongodb import mongodb
        
        if not mongodb.is_connected():
            raise Exception("MongoDB에 연결되지 않았습니다.")
        
        try:
            # 데이터베이스 선택
            db = mongodb.get_database(database_name)
            collection = db[collection_name]
            
            # 기존 문서 삭제 (선택사항)
            if clear_existing:
                deleted_count = collection.delete_many({}).deleted_count
                print(f"기존 문서 {deleted_count}개 삭제됨")
            
            # 문서 업로드/업데이트 (같은 ref가 있으면 덮어쓰기)
            updated_count = 0
            inserted_count = 0
            
            for doc in documents:
                # ref 필드를 기준으로 검색
                filter_query = {"ref": doc["ref"]}
                
                # updated_at 필드 추가
                doc["updated_at"] = datetime.now().isoformat()
                
                # upsert: 있으면 업데이트, 없으면 삽입
                result = collection.replace_one(
                    filter_query,
                    doc,
                    upsert=True
                )
                
                if result.upserted_id:
                    # 새로 삽입된 경우
                    inserted_count += 1
                else:
                    # 업데이트된 경우
                    updated_count += 1
            
            total_count = updated_count + inserted_count
            print(f"MongoDB 업로드 완료: 총 {total_count}개 문서 (새로 생성: {inserted_count}개, 업데이트: {updated_count}개)")
            return total_count
        
        except Exception as e:
            raise Exception(f"MongoDB 업로드 실패: {str(e)}")
