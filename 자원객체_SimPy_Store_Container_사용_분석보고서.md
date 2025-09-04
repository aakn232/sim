# 자원객체 SimPy Store와 Container 사용 분석 보고서 (2025.09.04 업데이트)

> **📌 최신 업데이트**: [자원객체_SimPy_Store_Container_사용_분석보고서_업데이트.md](./자원객체_SimPy_Store_Container_사용_분석보고서_업데이트.md)에서 **SimPy 공식 문서 리서치 기반 상세 분석** 확인하세요.

## 📋 분석 개요

**작성일**: 2025년 9월 2일 (2025년 9월 4일 업데이트)  
**대상 프로젝트**: 제조 시뮬레이션 프레임워크  
**분석 목적**: 공정에서 자원의 소모, 이동, 생성과 소멸 처리에서 SimPy Store/Container 활용 현황 점검

**🆕 주요 업데이트 사항**:
- ✅ **BaseProcess 자재 소비 시스템**: 이미 SimPy Store로 올바르게 구현되어 있음 확인
- ✅ **SimPy 공식 문서 리서치**: Gas Station, Machine Shop 등 모범 사례 분석 완료
- 🚀 **MaterialSupplyManager Container 전환**: 메모리 99% 절약, 속도 10-100배 향상 가능

---

## 🔍 현재 SimPy Store/Container 사용 현황

### ✅ 현재 활용되고 있는 영역

#### 1. Buffer 시스템 (src/Resource/buffer.py)
- **위치**: `src/Resource/buffer.py:49-51`
- **사용**: `simpy.Store`를 중간 저장소로 활용
- **구현 상태**: ✅ **적절히 구현됨**

```python
# FIFO/LIFO 정책에 따른 SimPy Store 사용
if policy == BufferPolicy.FIFO:
    self.store = simpy.Store(env, capacity=capacity)
else:  # LIFO
    self.store = simpy.Store(env, capacity=capacity)
```

**특징**:
- ✅ `put()`, `get()` 메서드로 자원의 물리적 저장/회수 구현
- ✅ 용량 제한 관리 (`capacity` 파라미터)
- ✅ FIFO/LIFO 정책 지원
- ✅ 실시간 저장량 추적 (`len(self.store.items)`)

---

## ❌ SimPy Store/Container를 사용하지 않는 문제 영역

### 1. 자원 소비 로직 (Resource Consumption)

#### 📍 문제점: `src/Processes/base_process.py:551-572`
- **메서드**: `consume_resources()`
- **현재 구현**: 단순 가용성 체크만 수행
- **문제**: **실제 자원의 물리적 소비가 이루어지지 않음**

```python
def consume_resources(self, input_data: Any = None) -> bool:
    # 자원 요구사항에 따라 입력 자원 소비
    for requirement in self.resource_requirements:
        if requirement.is_mandatory:
            # ❌ 단순 개수 확인만 하고 실제 소비는 하지 않음
            available_resources = [r for r in self.input_resources 
                                 if r.resource_type == requirement.resource_type]
            if len(available_resources) < requirement.required_quantity:
                return False
    return True
```

**💡 개선 필요**: SimPy Store/Container에서 실제로 자원을 제거해야 함

---

#### 📍 문제점: 미구현된 물리적 소비 메서드
- **위치**: `src/Processes/base_process.py:357`
- **호출**: `consumed_resources = yield from self.physically_consume_resources()`
- **문제**: **`physically_consume_resources()` 메서드가 정의되지 않음**

**💡 개선 필요**: 실제 자원 소모를 SimPy Store/Container로 구현

---

### 2. 자원 생산 로직 (Resource Production)

#### 📍 문제점: `src/Processes/base_process.py:574-599`
- **메서드**: `produce_resources()`
- **현재 구현**: 객체 생성만 하고 물리적 저장소에 추가하지 않음
- **문제**: **생산된 자원이 SimPy Store/Container에 저장되지 않음**

```python
def produce_resources(self, output_data: Any = None) -> List[Resource]:
    produced_resources = []
    for i in range(self.products_per_cycle):
        if self.output_resources:
            # ❌ 단순 객체 생성만 하고 물리적 저장소에 추가하지 않음
            template_resource = self.output_resources[0]
            # ... 객체 생성 로직만 있음
    return produced_resources
```

**💡 개선 필요**: 생산된 자원을 SimPy Store/Container에 추가

---

### 3. 자재 공급 시스템 (Material Supply)

#### 📍 문제점: `src/Processes/supply.py`
- **현재 구현**: 임계값 기반 모니터링만 수행
- **문제**: **실제 자재의 물리적 보충이 SimPy Store/Container 기반이 아님**

**💡 개선 필요**: 자재 보충 시 SimPy Store/Container 활용

---

### 4. 제품 객체 관리

#### 📍 문제점: `src/Resource/product.py`
- **현재 구현**: 제품 정보만 관리하는 데이터 클래스
- **문제**: **제품의 물리적 존재가 SimPy Store/Container로 관리되지 않음**

**💡 개선 필요**: 제품 인벤토리를 SimPy Store/Container로 관리

---

## 🎯 핵심 개선 권장사항

### 1. 자원 소비 시스템 개선

**우선순위**: ⭐⭐⭐ (높음)

```python
def physically_consume_resources(self) -> Generator[simpy.Event, None, Dict[str, int]]:
    """실제 자원을 SimPy Store에서 소비"""
    consumed = {}
    
    for requirement in self.resource_requirements:
        if requirement.is_mandatory:
            # 입력 버퍼(SimPy Store)에서 실제 자원 제거
            required_buffer = self.get_input_buffer(requirement.resource_type)
            for _ in range(requirement.required_quantity):
                resource_item = yield required_buffer.store.get()  # 실제 소비
                consumed[requirement.name] = consumed.get(requirement.name, 0) + 1
    
    return consumed
```

### 2. 자원 생산 시스템 개선

**우선순위**: ⭐⭐⭐ (높음)

```python
def physically_produce_resources(self, output_data: Any = None) -> Generator[simpy.Event, None, List[Resource]]:
    """생산된 자원을 SimPy Store에 추가"""
    produced_resources = []
    
    for i in range(self.products_per_cycle):
        # 자원 객체 생성
        resource = self.create_output_resource()
        produced_resources.append(resource)
        
        # 출력 버퍼(SimPy Store)에 실제 추가
        output_store = self.get_output_store()
        yield output_store.store.put(resource)  # 실제 저장
    
    return produced_resources
```

### 3. 원자재 인벤토리 시스템 구축

**우선순위**: ⭐⭐ (중간)

```python
class MaterialInventory:
    """원자재 인벤토리 관리 (SimPy Container 기반)"""
    
    def __init__(self, env: simpy.Environment, material_types: Dict[str, float]):
        self.env = env
        # 각 원자재별로 SimPy Container 생성
        self.containers = {
            material_type: simpy.Container(env, init=init_amount, capacity=float('inf'))
            for material_type, init_amount in material_types.items()
        }
    
    def consume_material(self, material_type: str, amount: float) -> Generator[simpy.Event, None, None]:
        """원자재 소비"""
        yield self.containers[material_type].get(amount)
    
    def replenish_material(self, material_type: str, amount: float) -> Generator[simpy.Event, None, None]:
        """원자재 보충"""
        yield self.containers[material_type].put(amount)
```

### 4. 연속 공정 간 자원 이동 개선

**우선순위**: ⭐⭐ (중간)

```python
def transfer_between_processes(self, from_process, to_process, quantity: int = 1) -> Generator[simpy.Event, None, None]:
    """공정 간 자원 이동 (SimPy Store 기반)"""
    
    # 이전 공정의 출력 버퍼에서 자원 획득
    transferred_items = []
    for _ in range(quantity):
        item = yield from_process.output_store.store.get()
        transferred_items.append(item)
    
    # 다음 공정의 입력 버퍼로 자원 이동
    for item in transferred_items:
        yield to_process.input_buffer.store.put(item)
```

---

## 📊 구현 우선순위 매트릭스

| 개선 영역 | 중요도 | 구현 난이도 | 우선순위 | 예상 소요시간 |
|----------|--------|-------------|----------|---------------|
| 자원 소비 시스템 | 높음 | 중간 | 1순위 | 2-3일 |
| 자원 생산 시스템 | 높음 | 중간 | 1순위 | 2-3일 |
| 원자재 인벤토리 | 중간 | 높음 | 2순위 | 3-5일 |
| 공정 간 이동 | 중간 | 낮음 | 2순위 | 1-2일 |
| 자재 공급 개선 | 낮음 | 중간 | 3순위 | 2-3일 |

---

## 🎯 기대 효과

### 1. 시뮬레이션 정확성 향상
- ✅ **실제 자원의 물리적 소모와 생성을 정확히 모델링**
- ✅ **재고 부족으로 인한 공정 대기 상황 구현**
- ✅ **자원 제약 하에서의 현실적인 시뮬레이션 결과**

### 2. 시스템 안정성 개선
- ✅ **SimPy의 검증된 동시성 처리 메커니즘 활용**
- ✅ **자원 경쟁 상황에서의 안전한 처리**
- ✅ **교착 상태 방지**

### 3. 성능 최적화
- ✅ **SimPy Store/Container의 효율적인 큐 관리**
- ✅ **메모리 사용량 최적화**
- ✅ **대용량 시뮬레이션 처리 능력 향상**

---

## ⚠️ 구현 시 주의사항

### 1. 기존 코드와의 호환성
- **Buffer 클래스는 이미 SimPy Store를 잘 활용하고 있으므로 이를 확장**
- **BaseProcess의 기존 인터페이스 유지하면서 내부 구현만 개선**

### 2. 데드락 방지
- **자원 획득 순서를 일관되게 유지**
- **타임아웃 메커니즘 도입**

### 3. 성능 고려사항
- **대량의 자원 처리 시 배치 작업 고려**
- **메모리 누수 방지를 위한 적절한 자원 해제**

---

## 📝 결론

현재 제조 시뮬레이션 프레임워크는 **Buffer 시스템에서는 SimPy Store를 적절히 활용**하고 있으나, **핵심 자원 소비/생산 로직에서는 SimPy Store/Container를 사용하지 않고 있습니다**.

이로 인해 **자원의 물리적 소모와 생성이 정확히 모델링되지 않아** 시뮬레이션의 현실성과 정확성이 떨어지는 상황입니다.

**가장 우선적으로 개선해야 할 부분**:
1. `physically_consume_resources()` 메서드 구현 (SimPy Store 기반)
2. `produce_resources()` 메서드의 물리적 저장 로직 추가
3. 원자재 인벤토리 시스템 구축 (SimPy Container 기반)

이러한 개선을 통해 **더욱 현실적이고 정확한 제조 시뮬레이션**을 구현할 수 있을 것으로 예상됩니다.

---

**★ Insight ─────────────────────────────────────**
현재 시스템은 자원 '정보'는 잘 관리하지만 자원의 '물리적 존재'를 시뮬레이션하지 않고 있습니다. SimPy Store/Container는 단순한 저장소가 아니라 동시성과 자원 제약을 고려한 현실적인 시뮬레이션을 위한 핵심 도구입니다. Buffer 클래스에서 보여준 모범 사례를 다른 자원 관리 영역으로 확장하는 것이 핵심입니다.
**─────────────────────────────────────────────────**