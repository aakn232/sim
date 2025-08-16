"""
로그 캡처 및 저장 유틸리티

이 모듈은 시뮬레이션 실행 중 발생하는 출력을 캡처하고 
마크다운 파일로 저장하는 기능을 제공합니다.

사용 예시:
    # 컨텍스트 매니저 사용
    with LogCapture("simulation_results") as logger:
        # 여기서 실행되는 모든 print 출력이 캡처됩니다
        print("시뮬레이션 시작")
        run_simulation()
        print("시뮬레이션 완료")
    # 자동으로 로그 파일이 저장됩니다
    
    # 수동 제어 사용
    logger = LogCapture("custom_log")
    logger.start_capture()
    print("캡처된 내용")
    logger.stop_capture()
    logger.save_to_file()
"""

import os
import sys
import io
from datetime import datetime
from typing import Optional, Union
from contextlib import contextmanager


class LogCapture:
    """
    stdout/stderr 출력을 캡처하고 마크다운 파일로 저장하는 유틸리티 클래스
    """
    
    def __init__(self, 
                 log_name: str,
                 log_dir: Optional[str] = None,
                 capture_stderr: bool = False,
                 auto_timestamp: bool = True,
                 encoding: str = 'utf-8'):
        """
        Args:
            log_name: 로그 파일의 기본 이름
            log_dir: 로그 파일이 저장될 디렉토리 (None이면 프로젝트 root/log 사용)
            capture_stderr: stderr도 함께 캡처할지 여부
            auto_timestamp: 파일명에 자동으로 타임스탬프를 추가할지 여부
            encoding: 파일 저장 시 사용할 인코딩
        """
        self.log_name = log_name
        self.capture_stderr = capture_stderr
        self.auto_timestamp = auto_timestamp
        self.encoding = encoding
        
        # 로그 디렉토리 설정
        if log_dir is None:
            # 프로젝트 루트/log 디렉토리 사용
            project_root = self._find_project_root()
            self.log_dir = os.path.join(project_root, 'log')
        else:
            self.log_dir = log_dir
            
        # 캡처 관련 변수들
        self._stdout_buffer = None
        self._stderr_buffer = None
        self._original_stdout = None
        self._original_stderr = None
        self._is_capturing = False
        
        # 로그 디렉토리 생성
        os.makedirs(self.log_dir, exist_ok=True)
    
    def _find_project_root(self) -> str:
        """프로젝트 루트 디렉토리를 찾습니다."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        while current_dir != '/':
            if os.path.exists(os.path.join(current_dir, 'setup.py')) or \
               os.path.exists(os.path.join(current_dir, 'requirements.txt')):
                return current_dir
            current_dir = os.path.dirname(current_dir)
        
        # 찾지 못한 경우 현재 디렉토리의 상위 3단계 위를 반환 (src/utils에서 3단계 위)
        current_file_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.dirname(os.path.dirname(os.path.dirname(current_file_dir)))
    
    def start_capture(self):
        """출력 캡처를 시작합니다."""
        if self._is_capturing:
            raise RuntimeError("이미 캡처가 진행 중입니다.")
        
        # 원본 출력 저장
        self._original_stdout = sys.stdout
        if self.capture_stderr:
            self._original_stderr = sys.stderr
        
        # 캡처 버퍼 생성
        self._stdout_buffer = io.StringIO()
        if self.capture_stderr:
            self._stderr_buffer = io.StringIO()
        
        # 출력을 버퍼로 리다이렉트
        sys.stdout = self._stdout_buffer
        if self.capture_stderr:
            sys.stderr = self._stderr_buffer
        
        self._is_capturing = True
    
    def stop_capture(self):
        """출력 캡처를 중지하고 원본 출력을 복원합니다."""
        if not self._is_capturing:
            return
        
        # 원본 출력 복원
        sys.stdout = self._original_stdout
        if self.capture_stderr and self._original_stderr:
            sys.stderr = self._original_stderr
        
        self._is_capturing = False
    
    def get_captured_content(self) -> dict:
        """캡처된 내용을 반환합니다."""
        if not self._stdout_buffer:
            return {"stdout": "", "stderr": ""}
        
        content = {
            "stdout": self._stdout_buffer.getvalue(),
            "stderr": self._stderr_buffer.getvalue() if self._stderr_buffer else ""
        }
        return content
    
    def generate_filename(self, custom_suffix: Optional[str] = None) -> str:
        """로그 파일명을 생성합니다."""
        if self.auto_timestamp:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{self.log_name}_{timestamp}"
        else:
            filename = self.log_name
        
        if custom_suffix:
            filename += f"_{custom_suffix}"
        
        return f"{filename}.md"
    
    def save_to_file(self, 
                     title: Optional[str] = None,
                     custom_suffix: Optional[str] = None,
                     additional_content: Optional[str] = None) -> str:
        """
        캡처된 내용을 마크다운 파일로 저장합니다.
        
        Args:
            title: 마크다운 파일의 제목
            custom_suffix: 파일명에 추가할 커스텀 접미사
            additional_content: 로그 출력 외에 추가로 포함할 내용
            
        Returns:
            저장된 파일의 전체 경로
        """
        content = self.get_captured_content()
        filename = self.generate_filename(custom_suffix)
        filepath = os.path.join(self.log_dir, filename)
        
        # 마크다운 내용 생성
        if title is None:
            title = f"{self.log_name.replace('_', ' ').title()} 실행 로그"
        
        md_content = f"""# {title}

**실행 시간**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

"""
        
        # 추가 내용이 있으면 먼저 포함
        if additional_content:
            md_content += f"{additional_content}\n\n"
        
        # 표준 출력 내용 포함
        if content["stdout"].strip():
            md_content += f"""## 실행 로그

```
{content["stdout"]}
```

"""
        
        # 에러 출력 내용이 있으면 포함
        if self.capture_stderr and content["stderr"].strip():
            md_content += f"""## 에러 로그

```
{content["stderr"]}
```

"""
        
        # 파일 저장
        try:
            with open(filepath, 'w', encoding=self.encoding) as f:
                f.write(md_content)
            return filepath
        except Exception as e:
            # 원본 출력으로 에러 메시지 출력
            if self._original_stdout:
                self._original_stdout.write(f"로그 파일 저장 중 오류 발생: {e}\n")
            raise
    
    def __enter__(self):
        """컨텍스트 매니저 진입"""
        self.start_capture()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """컨텍스트 매니저 종료"""
        self.stop_capture()
        if exc_type is None:  # 에러가 발생하지 않은 경우에만 자동 저장
            filepath = self.save_to_file()
            # 원본 출력으로 저장 완료 메시지 출력
            if self._original_stdout:
                self._original_stdout.write(f"\n로그가 '{filepath}' 파일로 저장되었습니다.\n")


# 편의 함수들
def capture_to_markdown(log_name: str, 
                       title: Optional[str] = None,
                       log_dir: Optional[str] = None):
    """
    데코레이터로 사용할 수 있는 로그 캡처 함수
    
    사용 예시:
        @capture_to_markdown("my_simulation")
        def run_simulation():
            print("시뮬레이션 실행 중...")
            # ... 시뮬레이션 코드 ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            with LogCapture(log_name, log_dir=log_dir) as logger:
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator


@contextmanager
def quick_log(log_name: str, **kwargs):
    """
    빠른 로그 캡처를 위한 컨텍스트 매니저
    
    사용 예시:
        with quick_log("test_run"):
            print("테스트 실행")
            run_test()
    """
    logger = LogCapture(log_name, **kwargs)
    try:
        logger.start_capture()
        yield logger
    finally:
        logger.stop_capture()
        filepath = logger.save_to_file()
        print(f"\n로그가 '{filepath}' 파일로 저장되었습니다.")