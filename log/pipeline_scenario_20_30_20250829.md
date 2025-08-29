# pipeline_scenario

**실행 시간**: 2025-08-29 20:30:58

## 메타데이터

- **시나리오파일**: scenario.py

## 로그 내용

```
### 파이프라인 기반 냉장고 제조공정 시뮬레이션 시작 ###
### 파이프라인 기반 냉장고 제조공정 시뮬레이션 초기화 ###
[시간 0.0] 고급 자원 등록 (우선순위 지원): transport (용량: 10, 타입: TRANSPORT)
기존 Unit별 프로세스 생성 중...


## 오류 발생

**오류 타입**: ValueError

**오류 메시지**: 공정 '자재보충관리자'에는 machine 또는 worker 중 하나 이상이 필요합니다.

**스택 트레이스**:
```
Traceback (most recent call last):
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\src\utils\log_util.py", line 200, in wrapper
    return func(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario.py", line 92, in main
    scenario_data = create_pipeline_refrigerator_scenario()
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario.py", line 62, in create_pipeline_refrigerator_scenario
    pipeline_components = create_pipeline_scenario_components(
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario_processes.py", line 501, in create_pipeline_scenario_components
    material_supply_components = create_material_supply_system(env, all_resources)
                                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario_processes.py", line 76, in create_material_supply_system
    material_supply_manager = MaterialSupplyManager(
                              ^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\src\Processes\supply.py", line 61, in __init__
    super().__init__(
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\src\Processes\base_process.py", line 58, in __init__
    raise ValueError(f"공정 '{process_name}'에는 machine 또는 worker 중 하나 이상이 필요합니다.")
ValueError: 공정 '자재보충관리자'에는 machine 또는 worker 중 하나 이상이 필요합니다.

```

```
