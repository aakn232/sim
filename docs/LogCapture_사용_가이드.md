# LogCapture 로그 캡처 프레임워크 사용 가이드

## 개요

`LogCapture`는 시뮬레이션 실행 중 발생하는 모든 출력(stdout/stderr)을 자동으로 캡처하고 마크다운 파일로 저장하는 유틸리티 프레임워크입니다. 기존의 복잡한 로그 저장 방식을 단순화하여 개발자가 쉽게 사용할 수 있도록 설계되었습니다.

## 주요 특징

- **자동 출력 캡처**: stdout과 stderr 출력을 자동으로 캡처
- **컨텍스트 매니저 지원**: `with` 문을 사용한 안전한 자원 관리
- **자동 파일 저장**: 타임스탬프를 포함한 마크다운 파일로 자동 저장
- **유연한 설정**: 로그 이름, 저장 경로, 인코딩 등 커스터마이징 가능
- **에러 안전성**: 예외 발생 시에도 원본 출력 스트림 복원 보장

## 설치 및 Import

```python
from src.utils.log_capture import LogCapture, quick_log, capture_to_markdown
```

## 기본 사용법

### 1. 컨텍스트 매니저 사용 (권장)

가장 간단하고 안전한 방법입니다:

```python
from src.utils.log_capture import LogCapture

# 기본 사용
with LogCapture("my_simulation") as logger:
    print("시뮬레이션 시작")
    run_simulation()  # 여러분의 시뮬레이션 코드
    print("시뮬레이션 완료")
# 자동으로 로그 파일이 저장됩니다
```

### 2. 빠른 로그 캡처

`quick_log` 함수를 사용하면 더 간단합니다:

```python
from src.utils.log_capture import quick_log

with quick_log("test_run"):
    print("테스트 실행")
    run_test()
```

### 3. 데코레이터 패턴

함수 전체를 자동으로 로그 캡처하려면 데코레이터를 사용할 수 있습니다:

```python
from src.utils.log_capture import capture_to_markdown

@capture_to_markdown("my_function_log")
def run_simulation():
    print("시뮬레이션 실행 중...")
    # ... 시뮬레이션 코드 ...
    print("시뮬레이션 완료")

run_simulation()  # 자동으로 로그가 캡처되고 저장됩니다
```

## 고급 사용법

### 커스텀 설정

```python
# 상세 설정을 포함한 사용
with LogCapture(
    log_name="custom_simulation",
    log_dir="/custom/path/to/logs",    # 커스텀 로그 디렉토리
    capture_stderr=True,               # stderr도 함께 캡처
    auto_timestamp=False,              # 타임스탬프 자동 추가 비활성화
    encoding='utf-8'                   # 파일 인코딩 설정
) as logger:
    print("커스텀 설정으로 실행")
    run_simulation()
```

### 수동 제어

더 세밀한 제어가 필요한 경우:

```python
logger = LogCapture("manual_control")

logger.start_capture()  # 캡처 시작
print("이 내용이 캡처됩니다")
logger.stop_capture()   # 캡처 중지

# 캡처된 내용 확인
content = logger.get_captured_content()
print(f"캡처된 출력: {content['stdout']}")

# 수동으로 파일 저장
filepath = logger.save_to_file(
    title="수동 제어 테스트",
    custom_suffix="manual",
    additional_content="## 추가 정보\n이 로그는 수동으로 제어되었습니다."
)
print(f"로그 저장됨: {filepath}")
```

## 기존 코드와의 비교

### 기존 방식 (복잡함)

```python
import io
import sys
from datetime import datetime

def old_way():
    output_capture = io.StringIO()
    original_stdout = sys.stdout
    
    try:
        sys.stdout = output_capture
        
        print("시뮬레이션 실행")
        run_simulation()
        
    finally:
        sys.stdout = original_stdout
        captured_output = output_capture.getvalue()
        output_capture.close()
        
        # 파일 저장 로직 (20+ 줄의 추가 코드 필요)
        save_to_file(captured_output)
```

### 새로운 방식 (간단함)

```python
from src.utils.log_capture import LogCapture

def new_way():
    with LogCapture("simulation_log"):
        print("시뮬레이션 실행")
        run_simulation()
    # 끝! 자동으로 저장됩니다.
```

## 실제 적용 예제

### scenario.py 리팩토링

기존 `scenario.py`의 `main()` 함수가 어떻게 간소화되었는지 보여줍니다:

**Before (기존 코드 - 50+ 줄)**:
```python
def main():
    output_capture = io.StringIO()
    original_stdout = sys.stdout
    
    try:
        sys.stdout = output_capture
        
        print("### 냉장고 제조공정 시뮬레이션 초기화 ###")
        scenario_data = create_refrigerator_scenario()
        # ... 시뮬레이션 실행 코드 ...
        
    finally:
        sys.stdout = original_stdout
        captured_output = output_capture.getvalue()
        output_capture.close()
        
        save_output_to_md(captured_output)
        print(captured_output)

def save_output_to_md(output_text):
    # 20+ 줄의 파일 저장 로직
    # ...
```

**After (새로운 코드 - 10 줄)**:
```python
def main():
    with LogCapture("refrigerator_simulation_log"):
        print("### 냉장고 제조공정 시뮬레이션 초기화 ###")
        scenario_data = create_refrigerator_scenario()
        # ... 시뮬레이션 실행 코드 ...
    # 자동으로 로그가 저장됩니다!
```

## 생성되는 파일 형식

LogCapture로 생성되는 마크다운 파일의 구조:

```markdown
# 시뮬레이션 실행 로그

**실행 시간**: 2024-01-15 14:30:25

## 실행 로그

```
### 냉장고 제조공정 시뮬레이션 초기화 ###
운송 시스템 구성 완료:
   - Unit1 컨베이어: 8대 (자동화)
   - Unit1→Buffer1 AGV: 4대
   ...
### 시뮬레이션 자동 실행 ###
시뮬레이션이 자동으로 시작됩니다...
```

## 에러 로그 (stderr 캡처 시에만 표시)

```
[에러가 있는 경우 여기에 표시]
```

## 파일 저장 위치

- **기본 위치**: `프로젝트_루트/log/`
- **파일 이름 패턴**: `{log_name}_{YYYYMMDD_HHMMSS}.md`
- **예시**: `refrigerator_simulation_log_20240115_143025.md`

## Best Practices

### 1. 적절한 로그 이름 사용
```python
# 좋은 예
with LogCapture("user_authentication_test"):
with LogCapture("production_line_simulation"):

# 피할 것
with LogCapture("test"):  # 너무 일반적
with LogCapture("log1"):  # 의미 없음
```

### 2. 긴 시뮬레이션에는 중간 체크포인트 추가
```python
with LogCapture("long_simulation") as logger:
    print("=== 1단계: 초기화 ===")
    initialize_system()
    
    print("=== 2단계: 시뮬레이션 실행 ===")
    run_simulation()
    
    print("=== 3단계: 결과 분석 ===")
    analyze_results()
```

### 3. 에러 발생 가능한 코드에는 stderr 캡처 활성화
```python
with LogCapture("error_prone_simulation", capture_stderr=True):
    # 에러가 발생할 수 있는 코드
    run_complex_simulation()
```

## 문제 해결

### 1. 로그 파일이 저장되지 않음
- 로그 디렉토리에 쓰기 권한이 있는지 확인
- 디스크 공간이 충분한지 확인

### 2. 출력이 캡처되지 않음
- `print()` 함수를 사용하고 있는지 확인 (다른 로그 라이브러리는 별도 설정 필요)
- 버퍼링 문제가 있다면 `print(..., flush=True)` 사용

### 3. 컨텍스트 매니저 사용 중 예외 발생
- LogCapture는 예외 발생 시에도 안전하게 원본 출력 스트림을 복원합니다
- 예외가 발생해도 로그 파일은 정상적으로 저장됩니다

## 마이그레이션 가이드

기존 프로젝트를 LogCapture로 마이그레이션하는 단계:

1. **Import 추가**:
   ```python
   from src.utils.log_capture import LogCapture
   ```

2. **기존 로그 캡처 코드 제거**:
   - `io.StringIO()` 관련 코드 제거
   - `sys.stdout` 조작 코드 제거
   - 커스텀 파일 저장 함수 제거

3. **컨텍스트 매니저로 교체**:
   ```python
   with LogCapture("적절한_로그_이름"):
       # 기존 시뮬레이션 코드
   ```

4. **테스트 및 검증**:
   - 로그 파일이 올바르게 생성되는지 확인
   - 모든 출력이 캡처되는지 확인

## 결론

LogCapture 프레임워크를 사용하면:
- **50+ 줄의 복잡한 로그 코드** → **3줄의 간단한 코드**
- **수동 파일 관리** → **자동 파일 저장**
- **에러 취약성** → **안전한 자원 관리**
- **반복적인 보일러플레이트** → **재사용 가능한 컴포넌트**

이를 통해 개발자는 로그 저장 로직보다는 핵심 비즈니스 로직에 집중할 수 있습니다.