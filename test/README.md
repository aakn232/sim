# 테스트 폴더 구조

이 폴더는 manufacturing-simulation-framework의 모든 테스트를 포함합니다.

## 📁 폴더 구조

```
test/
├── __init__.py                    # 테스트 패키지 초기화
├── README.md                      # 이 파일
├── resource_builder/              # ResourceBuilder 관련 테스트
│   ├── __init__.py               # ResourceBuilder 테스트 패키지 초기화
│   ├── test_basic.py             # 기본 기능 테스트
│   ├── test_detailed.py          # 상세 기능 테스트
│   ├── test_real_config.py       # 실제 config.yaml 테스트
│   ├── test_edge_cases.py        # 에러 케이스 및 경계 조건 테스트
│   └── run_all_tests.py          # 통합 테스트 실행기
└── auto_gen/                      # Auto Generation 관련 테스트
    ├── __init__.py               # Auto Generation 테스트 패키지 초기화
    ├── test_auto_gen_2.py        # Auto Generation 테스트 2
    └── test_auto_gen_3.py        # Auto Generation 테스트 3
```

## 🧪 테스트 실행 방법

### 1. 개별 테스트 실행

```bash
# ResourceBuilder 기본 테스트
python test/resource_builder/test_basic.py

# ResourceBuilder 상세 테스트
python test/resource_builder/test_detailed.py

# ResourceBuilder 실제 config.yaml 테스트
python test/resource_builder/test_real_config.py

# ResourceBuilder 에러 케이스 테스트
python test/resource_builder/test_edge_cases.py

# Auto Generation 테스트
python test/auto_gen/test_auto_gen_2.py
python test/auto_gen/test_auto_gen_3.py
```

### 2. 통합 테스트 실행

```bash
# ResourceBuilder 모든 테스트 실행
python test/resource_builder/run_all_tests.py
```

### 3. Python 모듈로 실행

```bash
# 프로젝트 루트에서
python -m test.resource_builder.test_basic
python -m test.resource_builder.run_all_tests
```

## 📋 테스트 설명

### ResourceBuilder 테스트

- **test_basic.py**: ResourceBuilder의 기본 기능을 빠르게 테스트
- **test_detailed.py**: ResourceBuilder의 포괄적인 기능을 상세하게 테스트
- **test_real_config.py**: 실제 config.yaml 파일을 사용한 테스트
- **test_edge_cases.py**: 에러 케이스와 경계 조건을 테스트
- **run_all_tests.py**: 모든 ResourceBuilder 테스트를 순차적으로 실행

### Auto Generation 테스트

- **test_auto_gen_2.py**: 자동 생성 시스템 테스트 2
- **test_auto_gen_3.py**: 자동 생성 시스템 테스트 3

## 🔧 테스트 환경 설정

테스트를 실행하기 전에 다음 사항을 확인하세요:

1. **conda 환경 활성화**: `conda activate sim`
2. **의존성 설치**: `pip install -r requirements.txt`
3. **프로젝트 루트에서 실행**: 모든 테스트는 프로젝트 루트 디렉토리에서 실행해야 합니다.

## 📊 테스트 결과

테스트가 성공적으로 완료되면 다음과 같은 결과를 볼 수 있습니다:

- ✅ **통과**: 테스트가 성공적으로 완료됨
- ❌ **실패**: 테스트에서 오류가 발생함
- ⚠️ **경고**: 테스트는 통과했지만 주의사항이 있음
- 💥 **예외**: 예상치 못한 오류가 발생함

## 🚀 새로운 테스트 추가

새로운 테스트를 추가할 때는 다음 규칙을 따르세요:

1. **파일명**: `test_<기능명>.py` 형식으로 작성
2. **함수명**: `test_<기능명>()` 형식으로 작성
3. **반환값**: 성공 시 `True`, 실패 시 `False` 반환
4. **에러 처리**: `try-except` 블록으로 예외 상황 처리
5. **로깅**: 진행 상황을 명확하게 출력

## 📝 테스트 작성 가이드

```python
def test_example():
    """예시 테스트 함수"""
    try:
        # 1. 테스트 준비
        print("1. 테스트 준비...")
        
        # 2. 테스트 실행
        print("2. 테스트 실행...")
        result = some_function()
        
        # 3. 결과 검증
        print("3. 결과 검증...")
        assert result is not None, "결과가 None입니다"
        
        print("✓ 테스트 성공!")
        return True
        
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        return False
```

## 🤝 기여하기

테스트 개선이나 새로운 테스트 추가에 기여하고 싶다면:

1. 기존 테스트 구조를 참고하여 작성
2. 명확한 설명과 주석 추가
3. 에러 처리와 경계 조건 고려
4. 테스트 실행 시간 최적화

---

**참고**: 모든 테스트는 `src/` 폴더의 실제 코드와 연동되어 작동합니다.
