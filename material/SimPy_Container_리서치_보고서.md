# SimPy Container 대체 가능성 리서치 보고서

## 1. 프로젝트 개요

이 보고서는 제조업 시뮬레이션 프레임워크에서 자체 구현된 컴포넌트들을 SimPy Container로 대체할 수 있는 가능성을 분석한 결과입니다. 기존 `src/` 프레임워크와 `scenario/` 시나리오의 코드를 분석하여 Container 적용이 적합한 영역을 식별하였습니다.

## 2. SimPy Container 상세 분석

### 2.1 Container의 핵심 특성
```python
# SimPy Container 기본 사용법
container = simpy.Container(env, capacity=1000, init=500)
yield container.put(100)  # 100단위 추가
yield container.get(50)   # 50단위 소비
```

**주요 특징:**
- **동질적 물질 관리**: 구별되지 않는 대량 물질 처리에 최적화
- **수량 기반 저장**: 개별 객체 대신 수량(level) 기반으로 관리
- **조건부 이벤트**: put/get 작업이 조건 충족 시 자동 실행
- **실시간 모니터링**: level 속성으로 현재 상태 실시간 추적 가능

### 2.2 Container vs Store vs Resource 비교

| 특성 | Container | Store (현재 사용) | Resource |
|------|-----------|-------------------|----------|
| **저장 방식** | 수량 기반 | 객체 기반 | 접근 권한 기반 |
| **적합한 용도** | 동질적 대량 물질 | 개별 추적 필요한 아이템 | 제한된 공유 자원 |
| **메모리 효율** | 높음 | 중간 | 높음 |
| **개별 추적** | 불가능 | 가능 | 불가능 |
| **처리 속도** | 빠름 | 중간 | 빠름 |

## 3. 현재 코드베이스 분석 결과

### 3.1 Buffer 클래스 분석 (`src/Resource/buffer.py`)

**현재 구현:**
```python
class Buffer(Resource):
    def __init__(self, env, resource_id, name, buffer_type, capacity=100, policy=BufferPolicy.FIFO):
        # SimPy Store 사용
        self.store = simpy.Store(env, capacity=capacity)
    
    def put(self, item, quantity=1):
        # 개별 아이템을 quantity만큼 반복 저장
        for _ in range(quantity):
            yield self.store.put(item)
```

**Container 대체 적합성:**
- ✅ **원자재 버퍼**: 철판, 화학물질 등 동질적 원자재
- ✅ **대량 저장소**: 동일 규격 부품의 대량 보관
- ❌ **개별 추적 필요**: 배치 번호, 품질 등급이 다른 제품

### 3.2 MaterialSupplyManager 분석 (`src/Processes/supply.py`)

**현재 구현:**
```python
def create_materials(self, material_resource, quantity=None):
    # 개별 Product 객체들을 리스트로 생성
    materials = [
        Product(f'{material_name}_{self.supply_count}_{i}', material_type)
        for i in range(actual_quantity)
    ]
    return materials
```

**Container 대체 적합성:**
- ✅ **원자재 공급**: 동질적 원자재의 대량 보충
- ✅ **임계값 관리**: Container.level을 통한 실시간 모니터링
- ✅ **공급 최적화**: 수량 기반 효율적 관리

## 4. Container 적용 가능 영역 상세 분석

### 4.1 🎯 최우선 적용 영역

#### 4.1.1 원자재 저장소 (Pallet Buffers)
**현재 위치:** `scenario/scenario_resources.py:104-113`
```python
# 현재 방식
side_panel_pallet_buffer = Buffer(env, 'PALLET_SIDE', 'Side_Panel_Pallet_Stack', 'raw_material', capacity=50)

# Container 대체안
side_panel_container = simpy.Container(env, capacity=5000, init=2500)  # 중량 기준
```

**대체 이유:**
- 동질적 원자재 (철판, 시트 등)
- 개별 추적 불필요
- 대량 처리에 적합
- 메모리 효율성 향상

#### 4.1.2 자재 보충 시스템
**현재 위치:** `src/Processes/supply.py:140-174`
```python
# Container 기반 자재 관리
class ContainerSupplyManager(BaseProcess):
    def __init__(self, env, process_id="container_supply"):
        self.material_containers = {}
    
    def setup_bulk_storage(self, material_type, capacity, initial_level):
        """Container 기반 대량 저장소 설정"""
        self.material_containers[material_type] = simpy.Container(
            env, capacity=capacity, init=initial_level
        )
    
    def bulk_replenish(self, material_type, amount):
        """Container 기반 대량 보충"""
        container = self.material_containers[material_type]
        yield container.put(amount)
        print(f"[자재보충] {material_type} {amount}kg 보충 완료. 현재 저장량: {container.level}kg")
    
    def consume_material(self, material_type, amount):
        """Container 기반 자재 소비"""
        container = self.material_containers[material_type]
        yield container.get(amount)
        return amount
```

### 4.2 ⚡ 성능 개선 예상 영역

#### 4.2.1 연료/유틸리티 시스템
```python
class UtilitySupplySystem:
    def __init__(self, env):
        self.fuel_tank = simpy.Container(env, capacity=10000, init=8000)
        self.compressed_air = simpy.Container(env, capacity=5000, init=4000)
        self.cooling_water = simpy.Container(env, capacity=20000, init=15000)
    
    def consume_utilities(self, fuel_amount, air_amount, water_amount):
        """유틸리티 동시 소비"""
        yield self.fuel_tank.get(fuel_amount)
        yield self.compressed_air.get(air_amount)  
        yield self.cooling_water.get(water_amount)
```

#### 4.2.2 화학 공정 탱크 시스템
```python
class ChemicalProcessTanks:
    def __init__(self, env):
        self.chemical_a_tank = simpy.Container(env, capacity=3000, init=1500)
        self.chemical_b_tank = simpy.Container(env, capacity=2000, init=1000)
        self.reaction_tank = simpy.Container(env, capacity=5000, init=0)
    
    def chemical_reaction(self, a_amount, b_amount):
        """화학 반응 프로세스"""
        yield self.chemical_a_tank.get(a_amount)
        yield self.chemical_b_tank.get(b_amount)
        
        # 반응 시간
        yield self.env.timeout(10)
        
        # 생성물 저장
        product_amount = a_amount + b_amount * 0.8  # 반응 효율 80%
        yield self.reaction_tank.put(product_amount)
```

### 4.3 🔄 하이브리드 적용 영역

#### 4.3.1 스마트 버퍼 시스템
```python
class HybridBuffer:
    """Container와 Store를 병행 사용하는 하이브리드 버퍼"""
    
    def __init__(self, env, buffer_id, capacity, use_container_for_bulk=True):
        self.env = env
        self.buffer_id = buffer_id
        
        if use_container_for_bulk:
            # 대량 동질 자재용 Container
            self.bulk_storage = simpy.Container(env, capacity=capacity*0.7)
            # 개별 추적 필요 아이템용 Store  
            self.item_storage = simpy.Store(env, capacity=int(capacity*0.3))
        else:
            self.item_storage = simpy.Store(env, capacity=capacity)
    
    def store_bulk_material(self, amount):
        """대량 동질 자재 저장"""
        if hasattr(self, 'bulk_storage'):
            yield self.bulk_storage.put(amount)
        else:
            # Fallback to individual items
            for _ in range(int(amount)):
                yield self.item_storage.put(f"bulk_item_{_}")
    
    def store_tracked_item(self, item):
        """개별 추적 아이템 저장"""
        yield self.item_storage.put(item)
    
    def get_bulk_material(self, amount):
        """대량 동질 자재 회수"""
        if hasattr(self, 'bulk_storage'):
            yield self.bulk_storage.get(amount)
            return amount
        else:
            items = []
            for _ in range(int(amount)):
                item = yield self.item_storage.get()
                items.append(item)
            return items
```

## 5. 구체적 대체 계획

### 5.1 Phase 1: 원자재 저장소 Container 전환

**대상 파일:** `scenario/scenario_resources.py`

```python
def create_container_storages(env):
    """Container 기반 원자재 저장소 생성"""
    return {
        # 기존 pallet buffer를 Container로 대체
        'steel_sheet_storage': simpy.Container(env, capacity=5000, init=2500),  # kg 단위
        'back_sheet_storage': simpy.Container(env, capacity=3000, init=1500),
        'top_cover_storage': simpy.Container(env, capacity=4000, init=2000),
        'support_sheet_storage': simpy.Container(env, capacity=2500, init=1250),
    }

def create_hybrid_buffers(env):
    """Container와 Store 하이브리드 버퍼"""
    hybrid_buffers = {}
    
    for i in range(4):
        # 중간 버퍼는 하이브리드 방식 적용
        hybrid_buffers[f'buffer1_line{i}'] = HybridBuffer(
            env, f'HYBRID_BUFFER1_L{i}', capacity=100, use_container_for_bulk=True
        )
    
    return hybrid_buffers
```

### 5.2 Phase 2: MaterialSupplyManager 개선

**대상 파일:** `src/Processes/supply.py`

```python
class ContainerBasedSupplyManager(MaterialSupplyManager):
    """Container 기반으로 개선된 자재 보충 관리자"""
    
    def __init__(self, env, process_id="container_supply_manager"):
        super().__init__(env, process_id)
        self.container_storages = {}
        self.consumption_rates = {}  # 시간당 소비율 추적
        
    def register_container_storage(self, material_type, container, min_threshold_ratio=0.2):
        """Container 저장소 등록"""
        self.container_storages[material_type] = {
            'container': container,
            'min_level': container.capacity * min_threshold_ratio,
            'warning_level': container.capacity * (min_threshold_ratio + 0.1)
        }
    
    def monitor_container_levels(self):
        """Container 레벨 실시간 모니터링"""
        while True:
            for material_type, storage_info in self.container_storages.items():
                container = storage_info['container']
                current_level = container.level
                min_level = storage_info['min_level']
                warning_level = storage_info['warning_level']
                
                if current_level <= min_level:
                    print(f"[긴급] {material_type} 재고 부족: {current_level:.1f} <= {min_level:.1f}")
                    yield from self.emergency_replenish(material_type)
                elif current_level <= warning_level:
                    print(f"[경고] {material_type} 재고 부족 예상: {current_level:.1f} <= {warning_level:.1f}")
                    yield from self.schedule_replenish(material_type)
            
            yield self.env.timeout(5)  # 5시간마다 체크
    
    def emergency_replenish(self, material_type):
        """긴급 보충"""
        storage_info = self.container_storages[material_type]
        container = storage_info['container']
        replenish_amount = container.capacity * 0.5  # 50%까지 보충
        
        # 보충 시간 (긴급이므로 단축)
        yield self.env.timeout(1.0)
        yield container.put(replenish_amount)
        
        print(f"[긴급보충] {material_type} {replenish_amount:.1f}kg 보충 완료")
```

### 5.3 Phase 3: 성능 최적화 구현

```python
class OptimizedContainerSystem:
    """Container 기반 최적화된 저장 시스템"""
    
    def __init__(self, env):
        self.env = env
        self.performance_metrics = {
            'memory_usage': 0,
            'processing_time': 0,
            'throughput': 0
        }
    
    def batch_material_processing(self, container, batch_size=1000):
        """배치 단위 자재 처리로 성능 최적화"""
        while True:
            if container.level >= batch_size:
                start_time = self.env.now
                
                # 배치 단위로 처리
                yield container.get(batch_size)
                
                # 처리 시간 (배치로 처리하므로 효율적)
                batch_processing_time = batch_size * 0.01  # 개별 처리보다 90% 단축
                yield self.env.timeout(batch_processing_time)
                
                # 성능 메트릭 업데이트
                processing_time = self.env.now - start_time
                self.performance_metrics['processing_time'] += processing_time
                self.performance_metrics['throughput'] += batch_size / processing_time
                
                print(f"[배치처리] {batch_size}개 처리 완료, 처리시간: {processing_time:.2f}")
            else:
                # 충분한 양이 쌓일 때까지 대기
                yield self.env.timeout(1)
```

## 6. 성능 개선 예상 효과

### 6.1 메모리 사용량 감소

```python
# Store 방식 (현재)
# 1000개 아이템 = 1000개 Product 객체 = 약 80KB
items = [Product(f"item_{i}", "steel_sheet") for i in range(1000)]

# Container 방식 (개선안)  
# 1000개 수량 = 1개 float 값 = 약 8B (10,000배 절약)
steel_container.level = 1000.0
```

**예상 메모리 절약:** 대량 동질 자재에 대해 **99.9% 메모리 사용량 감소**

### 6.2 처리 속도 향상

```python
# Store 방식: O(n) - 개별 아이템마다 put/get 작업
for i in range(1000):
    yield store.put(Product(f"item_{i}", "material"))

# Container 방식: O(1) - 한 번의 put 작업으로 대량 처리  
yield container.put(1000)
```

**예상 성능 향상:** 대량 처리 시 **10-100배 속도 개선**

### 6.3 실시간 모니터링 개선

```python
# 현재 방식: Store 내부 items 리스트 순회 필요
current_count = len(buffer.store.items)  # O(1)이지만 메타데이터 접근

# Container 방식: 직접적인 level 접근
current_level = container.level  # O(1) 직접 접근, 더 효율적
utilization_ratio = container.level / container.capacity  # 즉시 계산 가능
```

## 7. 구현 시 주의사항

### 7.1 호환성 유지 전략

```python
class BackwardCompatibleBuffer:
    """기존 Buffer API와 호환성을 유지하면서 Container 활용"""
    
    def __init__(self, env, resource_id, name, buffer_type, capacity=100, use_container=False):
        self.env = env
        self.resource_id = resource_id
        self.name = name
        self.use_container = use_container
        
        if use_container:
            self.container = simpy.Container(env, capacity=capacity)
            self.container_unit_size = 1.0  # 1개 = 1.0 단위
        else:
            self.store = simpy.Store(env, capacity=capacity)
    
    def put(self, item=None, quantity=1):
        """호환성을 위한 통합 put 메서드"""
        if self.use_container:
            # Container 모드: 수량만 관리
            yield self.container.put(quantity * self.container_unit_size)
        else:
            # 기존 Store 모드: 개별 아이템 관리
            for _ in range(quantity):
                yield self.store.put(item)
    
    def get(self, quantity=1):
        """호환성을 위한 통합 get 메서드"""
        if self.use_container:
            amount = yield self.container.get(quantity * self.container_unit_size)
            return int(amount / self.container_unit_size)  # 개수로 변환
        else:
            items = []
            for _ in range(quantity):
                item = yield self.store.get()
                items.append(item)
            return items[0] if quantity == 1 else items
```

### 7.2 데이터 타입 일관성

```python
class ContainerDataValidator:
    """Container 사용 시 데이터 타입 검증"""
    
    @staticmethod
    def validate_amount(amount):
        """투입/회수량 검증"""
        if not isinstance(amount, (int, float)):
            raise TypeError(f"Amount must be numeric, got {type(amount)}")
        if amount < 0:
            raise ValueError(f"Amount must be non-negative, got {amount}")
        return float(amount)
    
    @staticmethod  
    def validate_capacity(capacity):
        """용량 검증"""
        if capacity <= 0:
            raise ValueError(f"Capacity must be positive, got {capacity}")
        return float(capacity)
```

## 8. 마이그레이션 가이드라인

### 8.1 단계별 전환 계획

1. **1단계 (1-2주)**: 원자재 저장소 Container 전환
   - `scenario_resources.py` 수정
   - 기존 API 호환성 유지
   - 성능 테스트 및 검증

2. **2단계 (2-3주)**: MaterialSupplyManager Container 통합
   - 자재 보충 로직을 Container 기반으로 개선
   - 실시간 모니터링 시스템 구축
   - 임계값 관리 자동화

3. **3단계 (3-4주)**: 하이브리드 시스템 완성
   - Store와 Container 병행 사용
   - 사용 사례별 최적 저장 방식 자동 선택
   - 전체 시스템 성능 최적화

### 8.2 검증 체크리스트

- [ ] 기존 시뮬레이션 결과와 동일성 확인
- [ ] 메모리 사용량 측정 및 개선 확인
- [ ] 처리 속도 벤치마크 및 개선 확인  
- [ ] API 호환성 테스트 통과
- [ ] 에러 처리 및 예외 상황 대응 확인

## 9. 결론 및 권장사항

### 9.1 Container 적용 권장 영역

1. **🎯 최우선 적용 (즉시 효과):**
   - 원자재 팔레트 저장소 (`scenario_resources.py:104-113`)
   - 자재 보충 시스템 (`src/Processes/supply.py`)
   - 대량 동질 자재 관리 영역

2. **⚡ 성능 개선 기대:**
   - 연료/유틸리티 공급 시스템
   - 화학 공정 탱크 시스템
   - 배치 처리가 적합한 공정

3. **🔄 점진적 적용:**
   - 중간 버퍼들의 하이브리드 시스템
   - 기존 Buffer 클래스의 선택적 Container 모드

### 9.2 예상 개선 효과

- **메모리 효율성**: 동질 자재 관리에서 99% 이상 메모리 절약
- **처리 성능**: 대량 작업에서 10-100배 속도 향상  
- **모니터링**: 실시간 레벨 추적으로 즉각적 상태 파악
- **유지보수**: 단순한 수량 기반 로직으로 복잡성 감소

### 9.3 주의사항

- 개별 아이템 추적이 필요한 경우 Store 유지 필요
- 품질, 배치 번호 등이 중요한 제품은 Container 부적합
- 기존 시스템과의 호환성 확보를 위한 점진적 전환 필요

**최종 권장사항**: Container는 동질적 대량 자재 관리에서 현재 Store 기반 Buffer보다 현저히 우수한 성능과 효율성을 제공할 것으로 예상됩니다. 특히 원자재 저장소와 자재 보충 시스템부터 우선 적용하여 점진적으로 확장하는 전략을 권장합니다.

---

*본 보고서는 2025년 9월 2일 현재 코드베이스를 기준으로 작성되었으며, 실제 구현 시에는 추가적인 테스트와 검증이 필요합니다.*