# 시나리오 구현에 필요한 Supply 메서드 가이드

## 개요

시나리오 구현에 필요한 `MaterialSupplyManager` 클래스의 핵심 메서드들과 사용법을 정리한 가이드입니다. 이 가이드는 제조 시뮬레이션에서 자재 보충 시스템을 구현할 때 필요한 모든 메서드와 사용 예시를 포함합니다.

## 1. MaterialSupplyManager 클래스의 핵심 메서드들

### 1.1 초기화 및 설정 메서드

#### MaterialSupplyManager 생성
```python
# MaterialSupplyManager 생성
material_supply_manager = MaterialSupplyManager(
    env=env,
    process_id="supply_manager",
    process_name="자재보충관리자"
)
```

#### 자재 리소스 설정
```python
# 자재 리소스 설정
material_supply_manager.configure_material_resource(resource, {
    'default_quantity': 30,      # 기본 공급 수량
    'min_threshold': 10,         # 최소 임계값
    'warning_threshold': 20,     # 경고 임계값
    'supply_time': 2.0           # 공급 소요 시간
})

# 자재 등록
material_supply_manager.register_material(resource)
```

### 1.2 공급 경로 설정 메서드

#### 공급 경로 등록
```python
# 공급 경로 등록
supply_route = SupplyRoute(
    source_id="창고",
    target_buffer=buffer,
    transport_process=transport_process,
    material_resource=material_resource
)
material_supply_manager.register_supply_route(route_id, supply_route)
```

### 1.3 자재 생성 및 공급 메서드

#### 자재 생성 (SimPy 제너레이터)
```python
# 자재 생성 (SimPy 제너레이터)
materials = yield from material_supply_manager.create_materials(material_resource, quantity)
```

#### 자동 보충 실행
```python
# 자동 보충 실행
yield from material_supply_manager.auto_replenish(route_id, quantity)
```

#### 강제 보충 (모든 경로)
```python
# 강제 보충 (모든 경로)
material_supply_manager.force_replenish_all()
```

### 1.4 모니터링 및 제어 메서드

#### 모니터링 시작
```python
# 모니터링 시작
material_supply_manager.start_supply_monitoring(strategy=SupplyStrategy.THRESHOLD_BASED)
```

#### 모니터링 중지
```python
# 모니터링 중지
material_supply_manager.stop_supply_monitoring()
```

#### 초기 재고 설정
```python
# 초기 재고 설정
material_supply_manager.setup_initial_inventory(material_quantities)
```

#### 공급 통계 조회
```python
# 공급 통계 조회
stats = material_supply_manager.get_supply_statistics()
```

## 2. 시나리오에서의 실제 사용 예시

### 2.1 create_material_supply_system 함수 예시

현재 코드베이스에서 `scenario_processes.py`의 `create_material_supply_system` 함수에서 다음과 같이 사용되고 있습니다:

```python
def create_material_supply_system(env, all_resources):
    # 1. MaterialSupplyManager 생성
    material_supply_manager = MaterialSupplyManager(
        env=env,
        process_id="supply_manager",
        process_name="자재보충관리자"
    )
    
    # 2. 자재 리소스들 설정
    material_resources = [side_panel_sheet, back_sheet, top_cover_sheet, top_support_sheet]
    for resource in material_resources:
        material_supply_manager.configure_material_resource(resource, {
            'default_quantity': 30,
            'min_threshold': 10,
            'warning_threshold': 20,
            'supply_time': 2.0
        })
        material_supply_manager.register_material(resource)
    
    # 3. TransportProcess 생성 (자재 운송용)
    replenish_transport_side = TransportProcess(
        env, 'T_REPLENISH_SIDE', '창고→사이드팰릿보충운송', 
        [agv_warehouse_side], [], 
        {"SidePanelSheet": 1}, {"SidePanelSheet": 1}, [], 
        1.0, 3.0, 1.0, 0.5, 
        from_location=None, to_location=side_panel_pallet_buffer
    )
    
    # 4. 공급 경로 등록
    supply_route = SupplyRoute(
        source_id="창고",
        target_buffer=side_panel_pallet_buffer,
        transport_process=replenish_transport_side,
        material_resource=side_panel_sheet
    )
    material_supply_manager.register_supply_route("SUPPLY_SIDE", supply_route)
    
    return {
        'material_supply_manager': material_supply_manager,
        'supply_routes': supply_routes,
        'replenish_transports': replenish_transports
    }
```

## 3. 주요 Supply 전략

### 3.1 SupplyStrategy 열거형

```python
class SupplyStrategy(Enum):
    IMMEDIATE = "immediate"      # 즉시 보충
    SCHEDULED = "scheduled"      # 스케줄 기반 보충
    THRESHOLD_BASED = "threshold"  # 임계값 기반 보충 (기본값)
```

### 3.2 전략별 사용법

#### 임계값 기반 보충 (기본값)
```python
# 임계값 기반 모니터링 시작
material_supply_manager.start_supply_monitoring(strategy=SupplyStrategy.THRESHOLD_BASED)
```

#### 스케줄 기반 보충
```python
# 스케줄 기반 모니터링 시작
material_supply_manager.start_supply_monitoring(strategy=SupplyStrategy.SCHEDULED)
```

## 4. 시나리오 실행 시 필요한 단계

### 4.1 초기화 단계
1. **MaterialSupplyManager 생성**: 환경과 기본 설정으로 인스턴스 생성
2. **자재 등록**: 각 원자재에 대한 설정 적용
3. **공급 경로 설정**: 버퍼와 운송 프로세스 연결

### 4.2 실행 단계
4. **모니터링 시작**: 임계값 기반 자동 보충 활성화
5. **초기 재고 설정**: 시뮬레이션 시작 전 초기 재고 공급

### 4.3 완전한 시나리오 구현 예시

```python
# 1. 환경 및 리소스 생성
env = simpy.Environment()
all_resources = create_all_resources(env, resource_manager)

# 2. 자재 보충 시스템 생성
material_supply_components = create_material_supply_system(env, all_resources)
material_supply_manager = material_supply_components['material_supply_manager']

# 3. 모니터링 시작
material_supply_manager.start_supply_monitoring(strategy=SupplyStrategy.THRESHOLD_BASED)

# 4. 초기 재고 설정
material_supply_manager.setup_initial_inventory()

# 5. 시뮬레이션 실행
engine.run(until=500)
```

## 5. 주요 클래스 및 데이터 구조

### 5.1 SupplyRoute 데이터 클래스

```python
@dataclass
class SupplyRoute:
    """자재 공급 경로 설정 (Resource 클래스 활용)"""
    source_id: str
    target_buffer: Any
    transport_process: TransportProcess
    material_resource: Any  # Resource 객체 직접 사용
```

### 5.2 MaterialSupplyManager 주요 속성

- `supply_routes`: 공급 경로 관리 딕셔너리
- `supply_count`: 공급 횟수 카운터
- `total_supplies`: 자재별 총 공급량
- `report_manager`: ReportManager 인스턴스
- `_monitoring_process`: 모니터링 프로세스

## 6. 주의사항 및 권장사항

### 6.1 하드코딩 방지
- 하드코딩된 값 대신 `process_builder`와 `resource_builder` 사용 권장
- 설정값은 config.yaml 파일에서 관리

### 6.2 메모리 관리
- 시뮬레이션 완료 후 `stop_supply_monitoring()` 호출로 리소스 정리
- 대용량 시뮬레이션 시 통계 데이터 주기적 정리

### 6.3 에러 처리
- 공급 경로 등록 시 유효성 검사
- 자재 생성 실패 시 적절한 예외 처리
- 모니터링 프로세스 중단 시 안전한 종료

## 7. 관련 파일

- `src/Processes/supply.py`: MaterialSupplyManager 클래스 정의
- `scenario/scenario_processes.py`: 시나리오별 사용 예시
- `config.yaml`: 자재 보충 시스템 설정
- `scenario/scenario.py`: 메인 시나리오 실행 파일

---

이 가이드를 참고하여 시나리오에서 자재 보충 시스템을 효과적으로 구현할 수 있습니다.
