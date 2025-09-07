# Transport 할당 방식 분석 보고서

## 현재 시나리오에서 작동하는 방식: **4번 (기본 할당)**

### 문제점 분석

현재 manufacturing 공정이 끝나면 transport_process를 resource_manager에 요청할 때, **어떤 AGV인지 상관없이 첫 번째로 등록된 사용 가능한 AGV가 할당**됩니다.

### 1. 위치 정보 무시

```python
# ManufacturingProcess에서 호출
completion_event = self.resource_manager.request_transport(
    requester_id=self.process_id,
    output_products=output_products,
    priority=7
)
# from_location, to_location 정보가 전달되지 않음!
```

### 2. ResourceManager의 할당 로직

ResourceManager는 `_find_available_transport_process` 메서드를 통해 다음 우선순위로 transport를 할당합니다:

#### 1번 방식: 위치 기반 매칭 (최우선) - **현재 사용되지 않음**
```python
# from/to가 모두 지정된 경우: 정확히 매칭되는 TransportProcess 찾기
if from_location and to_location:
    for transport_id, transport_process in self.transport_processes.items():
        if (transport_process.from_location == from_location and 
            transport_process.to_location == to_location and
            transport_process.transport_status == "대기"):
            return (transport_id, transport_process)
```

#### 2번 방식: 출발지 매칭 - **현재 사용되지 않음**
```python
# from만 지정된 경우: 출발지가 매칭되는 TransportProcess 찾기
elif from_location:
    for transport_id, transport_process in self.transport_processes.items():
        if (transport_process.from_location == from_location and
            transport_process.transport_status == "대기"):
            return (transport_id, transport_process)
```

#### 3번 방식: 도착지 매칭 - **현재 사용되지 않음**
```python
# to만 지정된 경우: 도착지가 매칭되는 TransportProcess 찾기
elif to_location:
    for transport_id, transport_process in self.transport_processes.items():
        if (transport_process.to_location == to_location and
            transport_process.transport_status == "대기"):
            return (transport_id, transport_process)
```

#### 4번 방식: 기본 할당 (최후) - **현재 작동 중**
```python
# from/to가 지정되지 않은 경우: 첫 번째 사용 가능한 TransportProcess 반환
for transport_id, transport_process in self.transport_processes.items():
    if transport_process.transport_status == "대기":
        return (transport_id, transport_process)

# 첫 번째로 등록된 TransportProcess 반환 (기본값)
if self.transport_processes:
    first_item = next(iter(self.transport_processes.items()))
    return first_item
```

### 3. 실제 시나리오에서의 문제

시나리오에서는 각 라인별로 **특정 AGV가 할당**되어야 합니다:

```python
# 라인 0: agvs_u1_b1[0]이 할당되어야 함
transport_u1_b1 = TransportProcess(env, f'T_U1_B1_L{i}_RM', f'Unit1→Buffer1-라인{i}-RM운송', 
    [agvs_u1_b1[i]], [],  # 특정 AGV 지정
    from_location=piercing_process.output_store, 
    to_location=buffers1[i]
)

# 라인 1: agvs_u1_b1[1]이 할당되어야 함
# 라인 2: agvs_u1_b1[2]가 할당되어야 함
# 라인 3: agvs_u1_b1[3]이 할당되어야 함
```

하지만 현재는 **라인 0의 제조 공정이 완료되면 라인 3의 AGV가 할당될 수도 있고, 라인 1의 AGV가 할당될 수도 있습니다.**

## 해결 방안

ManufacturingProcess에서 위치 정보를 전달하도록 수정해야 합니다:

### 방법 1: request_transport_with_route 사용
```python
# 수정 전
completion_event = self.resource_manager.request_transport(
    requester_id=self.process_id,
    output_products=output_products,
    priority=7
)

# 수정 후
completion_event = self.resource_manager.request_transport_with_route(
    requester_id=self.process_id,
    from_location=self.output_store,  # 현재 공정의 출력 스토어
    to_location=self.next_destination,  # 다음 목적지
    priority=7
)
```

### 방법 2: request_transport에 위치 정보 추가
```python
# 수정 후
completion_event = self.resource_manager.request_transport(
    requester_id=self.process_id,
    output_products=output_products,
    priority=7,
    from_location=self.output_store,
    to_location=self.next_destination
)
```

## 결론

이렇게 수정하면 **1번 방식 (from/to 모두 지정된 경우: 정확히 매칭되는 TransportProcess 찾기)**이 작동하여 올바른 AGV가 할당됩니다.

현재는 비효율적인 4번 방식(기본 할당)이 작동하고 있어서, 각 라인별로 특정 AGV가 할당되어야 하는 시나리오에서 잘못된 AGV가 할당되는 문제가 발생하고 있습니다.
