# Resource Manager 모듈화 분석 보고서

## 1. 현재 코드 분석

### 1.1 코드 구조 개요
`src/core/resource_manager.py` 파일은 1,247줄의 대규모 단일 클래스로 구성되어 있으며, 다음과 같은 주요 기능들을 포함하고 있습니다:

- **자원 관리**: Product, Buffer, Machine, Transport, Worker 등 다양한 자원 타입 관리
- **자원 할당**: 우선순위 기반 자원 할당 및 예약 시스템
- **Transport 관리**: TransportProcess 등록 및 실행 관리
- **통계 및 모니터링**: 자원 활용률, 대기시간, 성공률 등 메트릭 수집
- **이벤트 관리**: Transport 완료 이벤트 및 알림 시스템

### 1.2 현재 코드의 문제점

#### 1.2.1 단일 책임 원칙 위반 (SRP Violation)
- `AdvancedResourceManager` 클래스가 너무 많은 책임을 가지고 있음
- 자원 등록, 할당, 예약, 통계, Transport 관리 등 서로 다른 도메인을 모두 처리

#### 1.2.2 코드 복잡성
- 1,247줄의 거대한 단일 파일
- 메서드가 많고 복잡함 (총 40개 이상의 메서드)
- 중첩된 조건문과 반복적인 코드 패턴

#### 1.2.3 유지보수성 문제
- 새로운 자원 타입 추가 시 기존 코드 수정 필요
- 테스트 작성이 어려움 (의존성이 복잡)
- 코드 재사용성 낮음

#### 1.2.4 의존성 문제
- SimPy 환경에 강하게 결합됨
- 다른 모듈들과의 결합도가 높음

## 2. 모듈화 설계 방안

### 2.1 아키텍처 개선 방향

#### 2.1.1 계층화 아키텍처 (Layered Architecture)
```
┌─────────────────────────────────────┐
│           API Layer                 │  ← ResourceManagerFacade
├─────────────────────────────────────┤
│         Service Layer               │  ← ResourceService, AllocationService
├─────────────────────────────────────┤
│         Domain Layer                │  ← Resource, Allocation, Reservation
├─────────────────────────────────────┤
│        Infrastructure Layer         │  ← SimPyResourceAdapter, MetricsCollector
└─────────────────────────────────────┘
```

#### 2.1.2 도메인 기반 모듈 분리
- **Resource Management**: 자원 등록, 조회, 상태 관리
- **Allocation Management**: 자원 할당, 예약, 우선순위 처리
- **Transport Management**: TransportProcess 관리 및 실행
- **Metrics & Monitoring**: 통계 수집, 모니터링, 알림
- **Event Management**: 이벤트 처리 및 알림 시스템

### 2.2 구체적인 모듈 분리 방안

#### 2.2.1 핵심 도메인 모듈

**1. ResourceRegistry (자원 등록소)**
```python
# src/core/resource_registry.py
class ResourceRegistry:
    """자원 등록 및 조회를 담당하는 모듈"""
    def register_resource(self, resource_id: str, resource_type: ResourceType, **metadata)
    def get_resource(self, resource_id: str) -> Optional[Any]
    def list_resources(self, resource_type: Optional[ResourceType] = None) -> List[str]
    def unregister_resource(self, resource_id: str) -> bool
```

**2. AllocationService (할당 서비스)**
```python
# src/core/allocation_service.py
class AllocationService:
    """자원 할당 및 예약을 담당하는 서비스"""
    def request_resource(self, resource_id: str, requester_id: str, priority: int) -> Generator
    def make_reservation(self, resource_id: str, requester_id: str, start_time: float, duration: float) -> str
    def cancel_reservation(self, reservation_id: str) -> bool
    def get_allocation_status(self, allocation_id: str) -> Optional[Dict]
```

**3. TransportManager (운송 관리자)**
```python
# src/core/transport_manager.py
class TransportManager:
    """TransportProcess 관리 및 실행을 담당하는 모듈"""
    def register_transport_process(self, transport_id: str, transport_process: Any)
    def find_available_transport(self, from_location: str = None, to_location: str = None) -> Optional[Tuple]
    def execute_transport(self, transport_process: Any, requester_id: str) -> Generator
    def get_transport_status(self) -> Dict[str, Any]
```

**4. MetricsCollector (메트릭 수집기)**
```python
# src/core/metrics_collector.py
class MetricsCollector:
    """자원 사용 메트릭을 수집하고 분석하는 모듈"""
    def record_allocation(self, resource_id: str, allocation_time: float, wait_time: float)
    def get_resource_utilization(self, resource_id: str) -> float
    def get_statistics(self) -> Dict[str, Any]
    def get_resource_metrics(self, resource_id: str) -> ResourceMetrics
```

**5. EventManager (이벤트 관리자)**
```python
# src/core/event_manager.py
class EventManager:
    """이벤트 처리 및 알림을 담당하는 모듈"""
    def create_completion_event(self, allocation_id: str) -> simpy.Event
    def notify_completion(self, allocation_id: str, success: bool = True)
    def register_callback(self, event_type: str, callback: Callable)
```

#### 2.2.2 어댑터 패턴 적용

**SimPyResourceAdapter**
```python
# src/core/adapters/simpy_resource_adapter.py
class SimPyResourceAdapter:
    """SimPy 자원을 추상화하는 어댑터"""
    def create_resource(self, env: simpy.Environment, capacity: int) -> simpy.Resource
    def create_store(self, env: simpy.Environment, capacity: int) -> simpy.Store
    def request_resource(self, resource: simpy.Resource, priority: int) -> Generator
```

#### 2.2.3 전략 패턴 적용

**AllocationStrategy**
```python
# src/core/strategies/allocation_strategy.py
class AllocationStrategy(ABC):
    @abstractmethod
    def select_resource(self, available_resources: List[str], request_context: Dict) -> Optional[str]

class FIFOStrategy(AllocationStrategy):
    def select_resource(self, available_resources: List[str], request_context: Dict) -> Optional[str]

class PriorityStrategy(AllocationStrategy):
    def select_resource(self, available_resources: List[str], request_context: Dict) -> Optional[str]
```

### 2.3 통합 인터페이스

**ResourceManagerFacade**
```python
# src/core/resource_manager_facade.py
class ResourceManagerFacade:
    """모든 자원 관리 기능을 통합하는 파사드"""
    def __init__(self, env: simpy.Environment, strategy: AllocationStrategy = AllocationStrategy.FIFO):
        self.resource_registry = ResourceRegistry()
        self.allocation_service = AllocationService(env, self.resource_registry)
        self.transport_manager = TransportManager(env, self.resource_registry)
        self.metrics_collector = MetricsCollector()
        self.event_manager = EventManager(env)
    
    # 기존 API와 호환되는 메서드들
    def register_resource(self, resource_id: str, **kwargs):
        return self.resource_registry.register_resource(resource_id, **kwargs)
    
    def request_resource_with_priority(self, resource_id: str, requester_id: str, priority: int):
        return self.allocation_service.request_resource(resource_id, requester_id, priority)
```

## 3. 모듈화 구현 계획

### 3.1 1단계: 핵심 도메인 모듈 분리
1. **ResourceRegistry** 모듈 생성
2. **AllocationService** 모듈 생성
3. **MetricsCollector** 모듈 생성
4. 기존 코드에서 해당 기능들을 새 모듈로 이동

### 3.2 2단계: Transport 관리 모듈화
1. **TransportManager** 모듈 생성
2. Transport 관련 로직을 별도 모듈로 분리
3. 이벤트 관리 시스템 개선

### 3.3 3단계: 전략 패턴 및 어댑터 적용
1. **AllocationStrategy** 인터페이스 구현
2. **SimPyResourceAdapter** 구현
3. 전략 패턴을 통한 할당 로직 개선

### 3.4 4단계: 통합 및 테스트
1. **ResourceManagerFacade** 구현
2. 기존 API 호환성 보장
3. 단위 테스트 및 통합 테스트 작성

## 4. 모듈화의 장점

### 4.1 유지보수성 향상
- 각 모듈이 단일 책임을 가짐
- 코드 변경 시 영향 범위 최소화
- 테스트 작성이 용이해짐

### 4.2 확장성 개선
- 새로운 자원 타입 추가가 쉬워짐
- 새로운 할당 전략 추가 가능
- 플러그인 아키텍처 구현 가능

### 4.3 재사용성 증대
- 각 모듈을 독립적으로 사용 가능
- 다른 프로젝트에서 모듈 재사용 가능
- API 설계가 명확해짐

### 4.4 성능 최적화
- 필요한 모듈만 로드 가능
- 메모리 사용량 최적화
- 병렬 처리 개선 가능

## 5. 마이그레이션 전략

### 5.1 점진적 마이그레이션
1. **Phase 1**: 새 모듈 생성 및 기존 코드와 병행 운영
2. **Phase 2**: 기존 코드를 새 모듈로 점진적 이동
3. **Phase 3**: 기존 코드 제거 및 최종 통합

### 5.2 호환성 보장
- 기존 API 인터페이스 유지
- Deprecation 경고를 통한 점진적 변경
- 마이그레이션 가이드 제공

### 5.3 테스트 전략
- 각 모듈별 단위 테스트
- 통합 테스트를 통한 호환성 검증
- 성능 테스트를 통한 회귀 방지

## 6. 결론

현재의 `AdvancedResourceManager` 클래스는 기능적으로는 잘 작동하지만, 단일 책임 원칙을 위반하고 있어 유지보수성과 확장성에 문제가 있습니다. 

제안된 모듈화 방안을 통해 다음과 같은 개선을 달성할 수 있습니다:

1. **코드 품질 향상**: 각 모듈이 명확한 책임을 가짐
2. **유지보수성 개선**: 변경 사항의 영향 범위 최소화
3. **확장성 증대**: 새로운 기능 추가가 용이해짐
4. **테스트 용이성**: 각 모듈을 독립적으로 테스트 가능
5. **재사용성 향상**: 모듈별 독립적 사용 가능

이러한 모듈화를 통해 더욱 견고하고 확장 가능한 제조 시뮬레이션 프레임워크를 구축할 수 있을 것입니다.
