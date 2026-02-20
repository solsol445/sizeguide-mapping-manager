"""
MongoDB 연결 유틸리티
"""
import os
from pymongo import MongoClient
from typing import Optional


class MongoDBConnection:
    """MongoDB 연결 관리 클래스"""
    
    def __init__(self):
        self.client: Optional[MongoClient] = None
        self.db = None
        self._connect()
    
    def _get_mongodb_uri(self) -> str:
        """환경 변수에서 MongoDB URI 가져오기 (없으면 기본값 사용)"""
        mongodb_uri = os.getenv('MONGODB_URI')
        if not mongodb_uri:
            # 로컬 개발용 임시 기본값
            mongodb_uri = "mongodb://admin:virunInterPdpClouD%232025@3.36.118.9:27017/?directConnection=true&authSource=admin"
            print("⚠️  MONGODB_URI 환경 변수가 설정되지 않아 기본값을 사용합니다.")
            print("   프로덕션 환경에서는 환경 변수를 설정해주세요.")
        return mongodb_uri
    
    def _connect(self):
        """MongoDB 연결"""
        try:
            mongodb_uri = self._get_mongodb_uri()
            self.client = MongoClient(mongodb_uri)
            self.db = self.client.admin
            # 연결 테스트
            self.client.admin.command('ping')
            print("MongoDB 연결 성공")
        except ValueError as e:
            print(f"MongoDB 연결 실패: {e}")
            self.client = None
            self.db = None
        except Exception as e:
            print(f"MongoDB 연결 실패: {e}")
            self.client = None
            self.db = None
    
    def is_connected(self) -> bool:
        """연결 상태 확인"""
        return self.client is not None
    
    def get_database(self, database_name: str):
        """
        데이터베이스 가져오기
        
        Args:
            database_name: 데이터베이스 이름
        
        Returns:
            데이터베이스 객체
        """
        if not self.is_connected():
            raise Exception("MongoDB에 연결되지 않았습니다.")
        return self.client[database_name]
    
    def close(self):
        """연결 종료"""
        if self.client:
            self.client.close()


# 전역 MongoDB 연결 인스턴스
mongodb = MongoDBConnection()
