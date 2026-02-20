"""
로깅 유틸리티
"""
from pathlib import Path
from datetime import datetime
from typing import Tuple


class Logger:
    """로그 파일 관리 클래스"""
    
    def __init__(self, base_dir: Path):
        """
        Args:
            base_dir: 기본 디렉토리 경로
        """
        self.base_dir = base_dir
        self.log_dir = None
        self.success_log_file = None
        self.fail_log_file = None
        self._setup_logging()
    
    def _setup_logging(self):
        """로깅 디렉토리 및 파일 설정"""
        today = datetime.now().strftime("%Y%m%d")
        self.log_dir = self.base_dir / "log" / today
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.success_log_file = self.log_dir / "success.log"
        self.fail_log_file = self.log_dir / "fail.log"
    
    def write_log(self, log_file: Path, message: str):
        """로그 파일에 메시지 작성"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] {message}\n")
    
    def log_success(self, message: str):
        """성공 로그 작성"""
        self.write_log(self.success_log_file, message)
    
    def log_fail(self, message: str):
        """실패 로그 작성"""
        self.write_log(self.fail_log_file, message)
    
    def log_summary(self, success_count: int, fail_count: int):
        """요약 로그 작성"""
        self.log_success(f"=== 총 {success_count}개 성공 ===")
        self.log_fail(f"=== 총 {fail_count}개 실패 ===")
