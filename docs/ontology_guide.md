# Manufacturing Ontology 사용 가이드

## 📖 개요

Manufacturing Ontology는 제조 도메인의 지식을 체계적으로 표현하고 관리하는 시스템입니다. OWL(Web Ontology Language) 기반으로 구축되어 클래스 계층구조, 프로퍼티, 개체 간의 관계를 정의합니다.

## 🎯 핵심 개념

### 온톨로지란?
온톨로지는 특정 도메인의 개념과 관계를 명시적으로 정의한 형식적 명세입니다. 제조 온톨로지는 다음을 포함합니다:

- **클래스(Classes)**: 제조 엔티티의 타입 정의
- **프로퍼티(Properties)**: 엔티티 간의 관계
- **개체(Individuals)**: 구체적인 인스턴스
- **공리(Axioms)**: 제약 조건 및 규칙

## 🏗️ 온톨로지 구조

### 클래스 계층구조

```
Thing (최상위 클래스)
└── ManufacturingEntity
    ├── Process (제조 공정)
    │   ├── ManufacturingProcess
    │   │   ├── PressProcess
    │   │   │   ├── BlankingProcess
    │   │   │   ├── DrawingProcess
    │   │   │   └── PiercingProcess
    │   │   └── FillingProcess
    │   ├── AssemblyProcess
    │   ├── TransportProcess
    │   └── QualityControlProcess
    ├── Resource (제조 자원)
    │   ├── Machine
    │   │   ├── PressMachine
    │   │   ├── AssemblyRobot
    │   │   ├── FillingMachine
    │   │   └── InspectionMachine
    │   ├── Transport
    │   │   ├── Conveyor
    │   │   └── AGV
    │   ├── Worker
    │   └── Buffer
    └── Product (제품)
        ├── RawMaterial
        ├── SemiFinishedProduct
        │   └── RefrigeratorComponent
        │       ├── SidePanel
        │       ├── BackPanel
        │       ├── TopCover
        │       └── DoorShell
        └── FinishedProduct
            └── Refrigerator
```

## 📋 API 상세 가이드

### ManufacturingOntology 클래스

#### 클래스 관리

##### add_class()
```python
def add_class(self, class_name: str, parent_classes: List[str] = None, description: str = "") -> OntologyClass:
    """온톨로지 클래스 추가"""
```

**매개변수:**
- `class_name`: 클래스 이름
- `parent_classes`: 상위 클래스 목록
- `description`: 클래스 설명

**사용 예제:**
```python
ontology = ManufacturingOntology()

# 새로운 제조 공정 클래스 추가
welding_class = ontology.add_class(
    "WeldingProcess", 
    ["ManufacturingProcess"], 
    "용접 공정"
)

# 특수 기계 클래스 추가
laser_machine = ontology.add_class(
    "LaserMachine",
    ["Machine"],
    "레이저 가공 기계"
)

# 복합 상속 (다중 상위 클래스)
hybrid_process = ontology.add_class(
    "HybridProcess",
    ["ManufacturingProcess", "QualityControlProcess"],
    "제조와 품질관리가 결합된 공정"
)
```

##### get_class() / get_subclasses() / get_superclasses()
```python
def get_class(self, class_name: str) -> Optional[OntologyClass]:
    """클래스 정보 조회"""

def get_subclasses(self, class_name: str) -> List[str]:
    """하위 클래스들 조회"""

def get_superclasses(self, class_name: str) -> List[str]:
    """상위 클래스들 조회"""
```

**사용 예제:**
```python
# 클래스 정보 조회
process_class = ontology.get_class("Process")
if process_class:
    print(f"클래스: {process_class.name}")
    print(f"설명: {process_class.description}")
    print(f"상위 클래스: {process_class.parent_classes}")

# 계층구조 탐색
press_subclasses = ontology.get_subclasses("PressProcess")
print(f"PressProcess의 하위 클래스: {press_subclasses}")

machine_superclasses = ontology.get_superclasses("PressMachine")
print(f"PressMachine의 상위 클래스: {machine_superclasses}")

# 상속 관계 확인
is_subclass = ontology.is_subclass_of("BlankingProcess", "Process")
print(f"BlankingProcess는 Process의 하위 클래스인가? {is_subclass}")
```

#### 프로퍼티 관리

##### add_object_property()
```python
def add_object_property(self, property_name: str, domain: List[str], range_classes: List[str], 
                       description: str = "", functional: bool = False, inverse_of: str = None) -> OntologyProperty:
    """객체 프로퍼티 추가"""
```

**사용 예제:**
```python
# 기본 객체 프로퍼티
ontology.add_object_property(
    "usesTool",
    domain=["Process"],
    range_classes=["Tool"],
    description="공정이 사용하는 도구"
)

# 함수형 프로퍼티 (하나의 값만 가질 수 있음)
ontology.add_object_property(
    "hasMainMachine",
    domain=["Process"],
    range_classes=["Machine"],
    description="공정의 주요 기계",
    functional=True
)

# 역 프로퍼티 관계
ontology.add_object_property(
    "isPartOf",
    domain=["Component"],
    range_classes=["Product"],
    description="구성 요소가 속한 제품"
)

ontology.add_object_property(
    "hasPart",
    domain=["Product"],
    range_classes=["Component"],
    description="제품의 구성 요소",
    inverse_of="isPartOf"
)
```

##### add_data_property()
```python
def add_data_property(self, property_name: str, domain: List[str], data_types: List[str], 
                     description: str = "", functional: bool = False) -> OntologyProperty:
    """데이터 프로퍼티 추가"""
```

**사용 예제:**
```python
# 수치 데이터 프로퍼티
ontology.add_data_property(
    "efficiency",
    domain=["Machine"],
    data_types=["float"],
    description="기계 효율성 (0.0-1.0)",
    functional=True
)

# 문자열 데이터 프로퍼티
ontology.add_data_property(
    "manufacturerName",
    domain=["Machine"],
    data_types=["string"],
    description="제조업체명"
)

# 불린 데이터 프로퍼티
ontology.add_data_property(
    "requiresMaintenance",
    domain=["Machine"],
    data_types=["boolean"],
    description="유지보수 필요 여부"
)

# 날짜/시간 데이터 프로퍼티
ontology.add_data_property(
    "lastMaintenanceDate",
    domain=["Machine"],
    data_types=["datetime"],
    description="마지막 유지보수 날짜"
)
```

#### 개체(Individual) 관리

##### add_individual()
```python
def add_individual(self, individual_name: str, class_types: List[str], description: str = "") -> OntologyIndividual:
    """온톨로지 개체 추가"""
```

**사용 예제:**
```python
# 구체적인 기계 인스턴스
press_machine_1 = ontology.add_individual(
    "press_machine_001",
    ["PressMachine"],
    "1호 프레스 기계"
)

# 프로퍼티 값 설정
press_machine_1.set_property("capacity", 500)  # 용량: 500톤
press_machine_1.set_property("efficiency", 0.85)  # 효율성: 85%
press_machine_1.set_property("manufacturerName", "Schuler AG")
press_machine_1.set_property("isAvailable", True)
press_machine_1.set_property("requiresMaintenance", False)

# 복수 타입 개체 (다중 클래스 소속)
quality_robot = ontology.add_individual(
    "quality_robot_001",
    ["AssemblyRobot", "InspectionMachine"],
    "조립과 검사를 동시에 수행하는 로봇"
)

# 제품 인스턴스
refrigerator_model_a = ontology.add_individual(
    "refrigerator_model_a",
    ["Refrigerator"],
    "모델 A 냉장고"
)
refrigerator_model_a.set_property("productName", "SuperCool A1000")
refrigerator_model_a.set_property("qualityLevel", 0.98)
```

##### get_individuals_of_class()
```python
def get_individuals_of_class(self, class_name: str, include_subclasses: bool = True) -> List[str]:
    """특정 클래스의 개체들 조회"""
```

**사용 예제:**
```python
# 모든 기계 개체 조회 (하위 클래스 포함)
all_machines = ontology.get_individuals_of_class("Machine", include_subclasses=True)
print(f"모든 기계: {all_machines}")

# 프레스 기계만 조회
press_machines = ontology.get_individuals_of_class("PressMachine", include_subclasses=False)
print(f"프레스 기계들: {press_machines}")

# 개체 정보 상세 조회
for machine_name in press_machines:
    machine = ontology.get_individual(machine_name)
    if machine:
        print(f"{machine_name}:")
        print(f"  - 용량: {machine.get_property('capacity')}")
        print(f"  - 효율성: {machine.get_property('efficiency')}")
        print(f"  - 가용성: {machine.get_property('isAvailable')}")
```

## 🎨 실제 사용 시나리오

### 시나리오 1: 자동차 제조 온톨로지 확장

```python
# 1. 자동차 제조 관련 클래스 추가
automotive_classes = [
    ("AutomotiveProcess", ["ManufacturingProcess"], "자동차 제조 공정"),
    ("StampingProcess", ["AutomotiveProcess"], "스탬핑 공정"),
    ("PaintingProcess", ["AutomotiveProcess"], "도장 공정"),
    ("EngineAssembly", ["AssemblyProcess"], "엔진 조립"),
    ("VehicleBody", ["SemiFinishedProduct"], "차체"),
    ("Engine", ["SemiFinishedProduct"], "엔진"),
    ("Automobile", ["FinishedProduct"], "완성차")
]

for class_name, parents, description in automotive_classes:
    ontology.add_class(class_name, parents, description)

# 2. 자동차 특화 프로퍼티 추가
automotive_properties = [
    # 객체 프로퍼티
    ("hasEngine", ["Automobile"], ["Engine"], "자동차가 가진 엔진"),
    ("hasBody", ["Automobile"], ["VehicleBody"], "자동차의 차체"),
    ("requiresJig", ["AutomotiveProcess"], ["Jig"], "공정에 필요한 지그"),
    
    # 데이터 프로퍼티
    ("displacement", ["Engine"], ["float"], "엔진 배기량"),
    ("horsepower", ["Engine"], ["int"], "엔진 출력"),
    ("paintColor", ["VehicleBody"], ["string"], "차체 색상"),
    ("processingTemperature", ["PaintingProcess"], ["float"], "도장 공정 온도")
]

for prop_name, domain, range_val, desc in automotive_properties:
    if any(r in ["string", "int", "float", "boolean"] for r in range_val):
        ontology.add_data_property(prop_name, domain, range_val, desc)
    else:
        ontology.add_object_property(prop_name, domain, range_val, desc)

# 3. 구체적인 자동차 제조 개체 생성
# 엔진 인스턴스
v6_engine = ontology.add_individual("v6_engine_001", ["Engine"], "V6 3.0L 엔진")
v6_engine.set_property("displacement", 3.0)
v6_engine.set_property("horsepower", 280)

# 차체 인스턴스
sedan_body = ontology.add_individual("sedan_body_001", ["VehicleBody"], "세단 차체")
sedan_body.set_property("paintColor", "Pearl White")

# 완성차 인스턴스
luxury_sedan = ontology.add_individual("luxury_sedan_001", ["Automobile"], "럭셔리 세단")
# 객체 프로퍼티는 개체 이름으로 설정
luxury_sedan.set_property("hasEngine", "v6_engine_001")
luxury_sedan.set_property("hasBody", "sedan_body_001")

print("자동차 제조 온톨로지 확장 완료")
```

### 시나리오 2: 동적 공정 구성

```python
def create_dynamic_process_configuration(ontology, product_requirements):
    """제품 요구사항에 따른 동적 공정 구성"""
    
    # 1. 요구사항 분석
    quality_level = product_requirements.get("quality_level", 0.9)
    production_volume = product_requirements.get("volume", 1000)
    deadline = product_requirements.get("deadline", 30)  # 일 단위
    
    # 2. 품질 수준에 따른 공정 선택
    if quality_level > 0.95:
        process_type = "PrecisionManufacturingProcess"
        machine_type = "PrecisionMachine"
    elif quality_level > 0.85:
        process_type = "StandardManufacturingProcess" 
        machine_type = "StandardMachine"
    else:
        process_type = "EconomyManufacturingProcess"
        machine_type = "EconomyMachine"
    
    # 3. 동적 클래스 생성
    if not ontology.get_class(process_type):
        ontology.add_class(process_type, ["ManufacturingProcess"], f"품질 레벨 {quality_level}용 공정")
    
    if not ontology.get_class(machine_type):
        ontology.add_class(machine_type, ["Machine"], f"품질 레벨 {quality_level}용 기계")
    
    # 4. 생산량에 따른 자원 인스턴스 생성
    required_machines = max(1, production_volume // 500)  # 500개당 1대
    
    machine_instances = []
    for i in range(required_machines):
        machine_name = f"{machine_type.lower()}_{i+1}"
        machine = ontology.add_individual(machine_name, [machine_type])
        machine.set_property("capacity", 500)
        machine.set_property("qualityCapability", quality_level)
        machine_instances.append(machine_name)
    
    # 5. 공정 인스턴스 생성
    process_name = f"dynamic_process_{hash(str(product_requirements)) % 10000}"
    process = ontology.add_individual(process_name, [process_type])
    process.set_property("targetQuality", quality_level)
    process.set_property("plannedVolume", production_volume)
    process.set_property("deadline", deadline)
    
    return {
        "process": process_name,
        "machines": machine_instances,
        "process_type": process_type,
        "machine_type": machine_type
    }

# 사용 예제
high_quality_req = {
    "quality_level": 0.98,
    "volume": 2000,
    "deadline": 45
}

economy_req = {
    "quality_level": 0.80,
    "volume": 5000,
    "deadline": 20
}

# 동적 구성 생성
hq_config = create_dynamic_process_configuration(ontology, high_quality_req)
eco_config = create_dynamic_process_configuration(ontology, economy_req)

print(f"고품질 구성: {hq_config}")
print(f"이코노미 구성: {eco_config}")
```

### 시나리오 3: 온톨로지 기반 쿼리 시스템

```python
class OntologyQuerySystem:
    """온톨로지 기반 쿼리 시스템"""
    
    def __init__(self, ontology: ManufacturingOntology):
        self.ontology = ontology
    
    def find_capable_machines(self, required_capability: float, process_type: str = None) -> List[str]:
        """특정 능력을 가진 기계들 찾기"""
        capable_machines = []
        
        # 모든 기계 개체 검색
        all_machines = self.ontology.get_individuals_of_class("Machine")
        
        for machine_name in all_machines:
            machine = self.ontology.get_individual(machine_name)
            if machine:
                capability = machine.get_property("qualityCapability", 0.0)
                if capability >= required_capability:
                    # 공정 타입 필터 적용
                    if process_type:
                        machine_types = machine.class_types
                        if any(self.ontology.is_subclass_of(mt, process_type + "Machine") for mt in machine_types):
                            capable_machines.append(machine_name)
                    else:
                        capable_machines.append(machine_name)
        
        return capable_machines
    
    def find_process_chain(self, start_material: str, end_product: str) -> List[str]:
        """재료에서 제품까지의 공정 체인 찾기"""
        # 간단한 구현 - 실제로는 더 복잡한 그래프 탐색 필요
        process_chain = []
        
        # 모든 공정 개체 검색
        all_processes = self.ontology.get_individuals_of_class("Process")
        
        current_material = start_material
        max_iterations = 10
        iteration = 0
        
        while current_material != end_product and iteration < max_iterations:
            found_next_process = False
            
            for process_name in all_processes:
                process = self.ontology.get_individual(process_name)
                if process:
                    inputs = process.get_property("inputs", [])
                    outputs = process.get_property("outputs", [])
                    
                    if current_material in inputs:
                        process_chain.append(process_name)
                        if outputs:
                            current_material = outputs[0]  # 첫 번째 출력 선택
                            found_next_process = True
                            break
            
            if not found_next_process:
                break
                
            iteration += 1
        
        return process_chain
    
    def get_resource_utilization_report(self) -> Dict[str, Any]:
        """자원 활용률 보고서 생성"""
        report = {
            "machines": {},
            "total_capacity": 0,
            "available_capacity": 0,
            "utilization_rate": 0.0
        }
        
        all_machines = self.ontology.get_individuals_of_class("Machine")
        
        for machine_name in all_machines:
            machine = self.ontology.get_individual(machine_name)
            if machine:
                capacity = machine.get_property("capacity", 0)
                is_available = machine.get_property("isAvailable", False)
                current_load = machine.get_property("currentLoad", 0)
                
                report["machines"][machine_name] = {
                    "capacity": capacity,
                    "available": is_available,
                    "current_load": current_load,
                    "utilization": current_load / capacity if capacity > 0 else 0
                }
                
                report["total_capacity"] += capacity
                if is_available:
                    report["available_capacity"] += capacity - current_load
        
        if report["total_capacity"] > 0:
            report["utilization_rate"] = (report["total_capacity"] - report["available_capacity"]) / report["total_capacity"]
        
        return report

# 쿼리 시스템 사용
query_system = OntologyQuerySystem(ontology)

# 고품질 능력을 가진 기계 찾기
high_precision_machines = query_system.find_capable_machines(0.95, "Precision")
print(f"고정밀 기계들: {high_precision_machines}")

# 공정 체인 찾기
chain = query_system.find_process_chain("steel_sheet", "car_body")
print(f"스틸 시트 → 차체 공정 체인: {chain}")

# 자원 활용률 보고서
utilization_report = query_system.get_resource_utilization_report()
print(f"자원 활용률: {utilization_report['utilization_rate']:.2%}")
```

## 💾 온톨로지 저장 및 로딩

### JSON 형식 저장/로드

```python
# 온톨로지 저장
ontology.save_to_json("manufacturing_ontology_v2.json")

# 새로운 온톨로지 인스턴스에 로드
new_ontology = ManufacturingOntology()
new_ontology.load_from_json("manufacturing_ontology_v2.json")

# 저장된 내용 확인
stats = new_ontology.get_ontology_statistics()
print(f"로드된 온톨로지 통계: {stats}")
```

### 백업 및 버전 관리

```python
import json
from datetime import datetime

def backup_ontology_with_version(ontology, base_filename="ontology_backup"):
    """버전 정보와 함께 온톨로지 백업"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{base_filename}_{timestamp}.json"
    
    # 메타데이터 추가
    backup_data = {
        "version": "1.0",
        "created_at": datetime.now().isoformat(),
        "statistics": ontology.get_ontology_statistics(),
        "ontology_data": {}
    }
    
    # 기존 저장 메소드 호출하여 임시 파일 생성
    temp_file = "temp_ontology.json"
    ontology.save_to_json(temp_file)
    
    # 임시 파일 내용 읽어서 백업 데이터에 포함
    with open(temp_file, 'r', encoding='utf-8') as f:
        backup_data["ontology_data"] = json.load(f)
    
    # 최종 백업 파일 저장
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2)
    
    # 임시 파일 삭제
    import os
    os.remove(temp_file)
    
    print(f"온톨로지 백업 완료: {filename}")
    return filename

# 백업 실행
backup_file = backup_ontology_with_version(ontology)
```

## 🔍 성능 최적화

### 인덱싱 시스템

```python
class IndexedManufacturingOntology(ManufacturingOntology):
    """인덱싱 기능이 추가된 온톨로지"""
    
    def __init__(self):
        super().__init__()
        self.property_index = {}  # 프로퍼티별 개체 인덱스
        self.class_index = {}     # 클래스별 개체 인덱스
        self._build_indices()
    
    def _build_indices(self):
        """인덱스 구축"""
        for individual_name, individual in self.individuals.items():
            # 클래스별 인덱스
            for class_type in individual.class_types:
                if class_type not in self.class_index:
                    self.class_index[class_type] = []
                self.class_index[class_type].append(individual_name)
            
            # 프로퍼티별 인덱스
            for prop_name, prop_value in individual.properties.items():
                if prop_name not in self.property_index:
                    self.property_index[prop_name] = {}
                if prop_value not in self.property_index[prop_name]:
                    self.property_index[prop_name][prop_value] = []
                self.property_index[prop_name][prop_value].append(individual_name)
    
    def find_by_property_value(self, property_name: str, property_value: Any) -> List[str]:
        """프로퍼티 값으로 개체 빠른 검색"""
        return self.property_index.get(property_name, {}).get(property_value, [])
    
    def get_individuals_of_class_fast(self, class_name: str) -> List[str]:
        """인덱스를 사용한 빠른 클래스별 개체 조회"""
        return self.class_index.get(class_name, [])
    
    def add_individual(self, individual_name: str, class_types: List[str], description: str = "") -> OntologyIndividual:
        """개체 추가 시 인덱스 업데이트"""
        individual = super().add_individual(individual_name, class_types, description)
        
        # 인덱스 업데이트
        for class_type in class_types:
            if class_type not in self.class_index:
                self.class_index[class_type] = []
            self.class_index[class_type].append(individual_name)
        
        return individual

# 성능 테스트
import time

# 일반 온톨로지 vs 인덱스 온톨로지 성능 비교
def performance_test():
    regular_ontology = ManufacturingOntology()
    indexed_ontology = IndexedManufacturingOntology()
    
    # 대량 데이터 생성 (1000개 개체)
    for i in range(1000):
        machine_name = f"machine_{i}"
        regular_ontology.add_individual(machine_name, ["Machine"])
        indexed_ontology.add_individual(machine_name, ["Machine"])
        
        regular_ontology.get_individual(machine_name).set_property("capacity", i % 100)
        indexed_ontology.get_individual(machine_name).set_property("capacity", i % 100)
    
    # 검색 성능 테스트
    start_time = time.time()
    regular_result = regular_ontology.get_individuals_of_class("Machine")
    regular_time = time.time() - start_time
    
    start_time = time.time()
    indexed_result = indexed_ontology.get_individuals_of_class_fast("Machine")
    indexed_time = time.time() - start_time
    
    print(f"일반 검색: {regular_time:.4f}초 ({len(regular_result)}개 결과)")
    print(f"인덱스 검색: {indexed_time:.4f}초 ({len(indexed_result)}개 결과)")
    print(f"성능 향상: {regular_time / indexed_time:.2f}배")

# performance_test()  # 주석 해제하여 테스트 실행
```

## 🚨 주의사항 및 모범 사례

### 1. 클래스 설계 원칙
```python
# ✅ 좋은 예: 명확하고 계층적인 구조
ontology.add_class("AutomotiveWeldingProcess", ["WeldingProcess"], "자동차 용접 전용 공정")

# ❌ 나쁜 예: 모호하고 너무 일반적
ontology.add_class("SomeProcess", ["Thing"], "어떤 공정")
```

### 2. 프로퍼티 명명 규칙
```python
# ✅ 좋은 예: 의미가 명확한 이름
ontology.add_object_property("operatesAt", ["Process"], ["Location"], "공정이 수행되는 위치")

# ❌ 나쁜 예: 모호한 이름
ontology.add_object_property("relatedTo", ["Process"], ["Thing"], "관련됨")
```

### 3. 개체 프로퍼티 일관성
```python
# 개체 생성 시 필수 프로퍼티 설정 확인
def create_machine_with_validation(ontology, name, machine_type, capacity):
    """검증 로직이 포함된 기계 개체 생성"""
    if capacity <= 0:
        raise ValueError("기계 용량은 0보다 커야 합니다")
    
    machine = ontology.add_individual(name, [machine_type])
    machine.set_property("capacity", capacity)
    machine.set_property("isAvailable", True)
    machine.set_property("createdAt", datetime.now().isoformat())
    
    return machine

# 사용
try:
    new_machine = create_machine_with_validation(ontology, "press_001", "PressMachine", 500)
except ValueError as e:
    print(f"기계 생성 오류: {e}")
```

### 4. 메모리 관리
```python
# 대용량 온톨로지 처리 시 메모리 효율적 방법
def process_large_ontology_efficiently(ontology):
    """메모리 효율적인 온톨로지 처리"""
    batch_size = 100
    all_individuals = list(ontology.individuals.keys())
    
    for i in range(0, len(all_individuals), batch_size):
        batch = all_individuals[i:i+batch_size]
        
        # 배치 단위로 처리
        for individual_name in batch:
            individual = ontology.get_individual(individual_name)
            # 개체 처리 로직
            
        # 중간중간 가비지 컬렉션
        if i % 500 == 0:
            import gc
            gc.collect()
```

이 가이드를 통해 Manufacturing Ontology의 모든 기능을 효과적으로 활용하고, 제조 도메인의 지식을 체계적으로 관리할 수 있습니다. 복잡한 제조 시스템의 온톨로지 설계 시 이 가이드를 참고하세요!