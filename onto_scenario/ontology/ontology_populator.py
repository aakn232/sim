# -*- coding: utf-8 -*-
"""
온톨로지 인스턴스 생성기

JSON 입력 데이터로부터 온톨로지 인스턴스를 생성하고 관계를 설정합니다.
"""

from typing import Dict, Any, List, Optional, Tuple
from owlready2 import *
import logging

from .manufacturing_ontology import ManufacturingOntology

logger = logging.getLogger(__name__)

class OntologyPopulationError(Exception):
    """온톨로지 인스턴스 생성 중 발생하는 에러"""
    pass

class ManufacturingOntologyPopulator:
    """제조 온톨로지 인스턴스 생성 및 관계 설정"""
    
    def __init__(self, ontology: ManufacturingOntology):
        """
        Args:
            ontology: 제조 온톨로지 인스턴스
        """
        self.ontology = ontology
        self.onto = ontology.get_ontology()
        self.instances = {
            "products": {},
            "resources": {},
            "processes": {},
            "workflows": {}
        }
    
    def populate_from_structured_data(self, structured_data: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """구조화된 데이터로부터 온톨로지를 완전히 채웁니다.
        
        Args:
            structured_data: 입력 처리기에서 구조화된 데이터
            
        Returns:
            생성된 인스턴스들의 딕셔너리
            
        Raises:
            OntologyPopulationError: 인스턴스 생성 실패
        """
        try:
            logger.info("온톨로지 인스턴스 생성 시작")
            
            # 1단계: 기본 엔티티 인스턴스 생성
            self._create_entity_instances(structured_data)
            
            # 2단계: 관계 설정
            self._establish_relationships(structured_data)
            
            # 3단계: 워크플로우 생성
            self._create_workflow_instances(structured_data)
            
            logger.info("온톨로지 인스턴스 생성 완료")
            return self.instances
            
        except Exception as e:
            logger.error(f"온톨로지 인스턴스 생성 실패: {e}")
            raise OntologyPopulationError(f"온톨로지 인스턴스 생성 실패: {e}")
    
    def _create_entity_instances(self, structured_data: Dict[str, Any]):
        """기본 엔티티 인스턴스를 생성합니다."""
        entities = structured_data.get("entities", {})
        
        with self.onto:
            # 제품 인스턴스 생성
            logger.info("제품 인스턴스 생성 중...")
            for product_id, product_data in entities.get("products", {}).items():
                instance = self._create_product_instance(product_id, product_data)
                self.instances["products"][product_id] = instance
            
            # 자원 인스턴스 생성
            logger.info("자원 인스턴스 생성 중...")
            for resource_id, resource_data in entities.get("resources", {}).items():
                instance = self._create_resource_instance(resource_id, resource_data)
                self.instances["resources"][resource_id] = instance
            
            # 공정 인스턴스 생성
            logger.info("공정 인스턴스 생성 중...")
            for process_id, process_data in entities.get("processes", {}).items():
                instance = self._create_process_instance(process_id, process_data)
                self.instances["processes"][process_id] = instance
    
    def _create_product_instance(self, product_id: str, product_data: Dict[str, Any]):
        """제품 인스턴스를 생성합니다."""
        category = product_data.get("category")
        
        # 카테고리에 따른 클래스 선택
        if category == "raw_materials":
            instance = self.onto.RawMaterial(product_id)
        elif category == "semi_finished":
            instance = self.onto.SemiFinishedProduct(product_id)
        elif category == "finished_products":
            instance = self.onto.FinishedProduct(product_id)
        else:
            instance = self.onto.Product(product_id)
        
        # 기본 속성 설정
        instance.hasID = [product_data.get("id", "")]
        instance.hasName = [product_data.get("name", "")]
        instance.hasKoreanName = [product_data.get("korean_name", "")]
        
        return instance
    
    def _create_resource_instance(self, resource_id: str, resource_data: Dict[str, Any]):
        """자원 인스턴스를 생성합니다."""
        category = resource_data.get("category")
        resource_type = resource_data.get("type", "")
        
        # 카테고리와 타입에 따른 클래스 선택
        instance = None
        
        if category == "machines":
            if resource_type == "press":
                instance = self.onto.PressMachine(resource_id)
            elif resource_type == "assembly_robot":
                instance = self.onto.AssemblyRobot(resource_id)
            elif resource_type == "filling_machine":
                instance = self.onto.FillingMachine(resource_id)
            elif resource_type == "final_assembly_robot":
                instance = self.onto.FinalAssemblyRobot(resource_id)
            elif resource_type == "inspection_machine":
                instance = self.onto.InspectionMachine(resource_id)
            elif resource_type == "warehouse_equipment":
                instance = self.onto.WarehouseEquipment(resource_id)
            else:
                instance = self.onto.Machine(resource_id)
                
        elif category == "transport":
            if resource_type == "agv":
                instance = self.onto.AGV(resource_id)
            elif resource_type == "conveyor":
                instance = self.onto.Conveyor(resource_id)
            else:
                instance = self.onto.Transport(resource_id)
                
        elif category == "buffers":
            if resource_type == "raw_material":
                instance = self.onto.PalletBuffer(resource_id)
            elif resource_type == "intermediate":
                instance = self.onto.IntermediateBuffer(resource_id)
            else:
                instance = self.onto.Buffer(resource_id)
        else:
            instance = self.onto.Resource(resource_id)
        
        # 공통 속성 설정
        instance.hasID = [resource_data.get("id", "")]
        instance.hasName = [resource_data.get("name", "")]
        instance.hasKoreanName = [resource_data.get("korean_name", "")]
        instance.hasCapacity = [resource_data.get("capacity", 1)]
        instance.hasLocation = [resource_data.get("location", "")]
        instance.isAvailable = [True]
        
        # 자원별 특별 속성 설정
        properties = resource_data.get("properties", {})
        
        # 운송 자원의 속도 설정
        if category == "transport" and "transport_speed" in properties:
            instance.hasTransportSpeed = [properties["transport_speed"]]
        
        # 버퍼의 임계값 설정 (기본값)
        if category == "buffers":
            instance.hasCurrentStock = [0]
            instance.hasMinThreshold = [10]  # 기본 최소 임계값
            instance.hasWarningThreshold = [20]  # 기본 경고 임계값
        
        return instance
    
    def _create_process_instance(self, process_id: str, process_data: Dict[str, Any]):
        """공정 인스턴스를 생성합니다."""
        process_type = process_data.get("process_type")
        
        # 공정 타입에 따른 클래스 선택
        if process_type == "manufacturing":
            instance = self.onto.ManufacturingProcess(process_id)
        elif process_type == "assembly":
            instance = self.onto.AssemblyProcess(process_id)
        elif process_type == "transport":
            instance = self.onto.TransportProcess(process_id)
        elif process_type == "quality_control":
            instance = self.onto.QualityControlProcess(process_id)
        else:
            instance = self.onto.Process(process_id)
        
        # 기본 속성 설정
        instance.hasID = [process_data.get("id", "")]
        instance.hasName = [process_data.get("name", "")]
        instance.hasKoreanName = [process_data.get("korean_name", "")]
        instance.hasProcessingTime = [process_data.get("processing_time", 0.0)]
        instance.hasLineID = [process_data.get("line_id", 0)]
        
        # 운송 공정의 특별 속성
        transport_info = process_data.get("transport_info", {})
        if transport_info and process_type == "transport":
            instance.hasLoadingTime = [transport_info.get("loading_time", 0.0)]
            instance.hasTransportTime = [transport_info.get("transport_time", 0.0)]
            instance.hasUnloadingTime = [transport_info.get("unloading_time", 0.0)]
            instance.hasCooldownTime = [transport_info.get("cooldown_time", 0.0)]
        
        return instance
    
    def _establish_relationships(self, structured_data: Dict[str, Any]):
        """엔티티 간 관계를 설정합니다."""
        logger.info("관계 설정 중...")
        
        relationships = structured_data.get("relationships", {})
        
        with self.onto:
            # 공정-제품 입력 관계 설정
            for rel in relationships.get("process_input", []):
                process_id = rel.get("process_id")
                product_id = rel.get("product_id")
                
                process_instance = self.instances["processes"].get(process_id)
                product_instance = self.instances["products"].get(product_id)
                
                if process_instance and product_instance:
                    process_instance.hasInput.append(product_instance)
            
            # 공정-제품 출력 관계 설정
            for rel in relationships.get("process_output", []):
                process_id = rel.get("process_id")
                product_id = rel.get("product_id")
                
                process_instance = self.instances["processes"].get(process_id)
                product_instance = self.instances["products"].get(product_id)
                
                if process_instance and product_instance:
                    process_instance.hasOutput.append(product_instance)
            
            # 공정-자원 관계 설정
            for rel in relationships.get("process_resource", []):
                process_id = rel.get("process_id")
                resource_id = rel.get("resource_id")
                
                process_instance = self.instances["processes"].get(process_id)
                resource_instance = self.instances["resources"].get(resource_id)
                
                if process_instance and resource_instance:
                    process_instance.usesResource.append(resource_instance)
                    
                    # 자원 타입에 따른 특별 관계 설정
                    if isinstance(resource_instance, self.onto.Machine):
                        process_instance.assignedMachine.append(resource_instance)
                    elif isinstance(resource_instance, self.onto.Transport):
                        process_instance.assignedTransport.append(resource_instance)
            
            # 공정 순서 관계 설정
            for rel in relationships.get("process_sequence", []):
                predecessor_id = rel.get("predecessor")
                successor_id = rel.get("successor")
                
                predecessor = self.instances["processes"].get(predecessor_id)
                successor = self.instances["processes"].get(successor_id)
                
                if predecessor and successor:
                    predecessor.precedes.append(successor)
                    predecessor.followedBy.append(successor)
    
    def _create_workflow_instances(self, structured_data: Dict[str, Any]):
        """워크플로우 인스턴스를 생성합니다."""
        logger.info("워크플로우 인스턴스 생성 중...")
        
        workflows = structured_data.get("workflows", {})
        process_chains = workflows.get("process_chains", [])
        
        with self.onto:
            # 공정 체인 생성
            for chain_data in process_chains:
                chain_id = chain_data.get("chain_id")
                chain_name = chain_data.get("name", "")
                line_id = chain_data.get("line_id", 0)
                unit_type = chain_data.get("unit_type", "")
                process_sequence = chain_data.get("process_sequence", [])
                
                # ProcessChain 인스턴스 생성
                chain_instance = self.onto.ProcessChain(chain_id)
                chain_instance.hasID = [chain_id]
                chain_instance.hasName = [chain_name]
                chain_instance.hasLineID = [line_id]
                chain_instance.hasUnitType = [unit_type]
                
                # 공정 체인에 공정들 추가
                for process_id in process_sequence:
                    process_instance = self.instances["processes"].get(process_id)
                    if process_instance:
                        chain_instance.containsProcess.append(process_instance)
                
                self.instances["workflows"][chain_id] = chain_instance
            
            # 파이프라인 워크플로우 생성
            pipeline_config = workflows.get("pipeline_config", {})
            if pipeline_config.get("pipeline_enabled", False):
                pipeline_instance = self.onto.PipelineWorkflow("refrigerator_pipeline")
                pipeline_instance.hasID = ["refrigerator_pipeline"]
                pipeline_instance.hasName = ["냉장고 제조 파이프라인"]
                
                # 모든 공정 체인을 파이프라인에 추가
                for chain_instance in self.instances["workflows"].values():
                    if isinstance(chain_instance, self.onto.ProcessChain):
                        pipeline_instance.containsProcess.extend(chain_instance.containsProcess)
                
                self.instances["workflows"]["refrigerator_pipeline"] = pipeline_instance
    
    def get_instance_by_id(self, entity_type: str, entity_id: str) -> Optional[Any]:
        """ID로 인스턴스를 검색합니다.
        
        Args:
            entity_type: "products", "resources", "processes", "workflows" 중 하나
            entity_id: 엔티티 ID
            
        Returns:
            해당 인스턴스 (없으면 None)
        """
        return self.instances.get(entity_type, {}).get(entity_id)
    
    def get_all_instances(self) -> Dict[str, Dict[str, Any]]:
        """모든 인스턴스를 반환합니다."""
        return self.instances.copy()
    
    def print_instance_summary(self):
        """생성된 인스턴스 요약을 출력합니다."""
        print("=== 생성된 온톨로지 인스턴스 요약 ===")
        
        for category, instances in self.instances.items():
            print(f"\\n📋 {category}: {len(instances)}개")
            
            # 카테고리별 세부 분석
            if category == "products":
                product_types = {}
                for instance in instances.values():
                    class_name = instance.__class__.__name__
                    product_types[class_name] = product_types.get(class_name, 0) + 1
                
                for prod_type, count in product_types.items():
                    print(f"  - {prod_type}: {count}개")
            
            elif category == "resources":
                resource_types = {}
                for instance in instances.values():
                    class_name = instance.__class__.__name__
                    resource_types[class_name] = resource_types.get(class_name, 0) + 1
                
                for res_type, count in resource_types.items():
                    print(f"  - {res_type}: {count}개")
            
            elif category == "processes":
                process_types = {}
                for instance in instances.values():
                    class_name = instance.__class__.__name__
                    process_types[class_name] = process_types.get(class_name, 0) + 1
                
                for proc_type, count in process_types.items():
                    print(f"  - {proc_type}: {count}개")
    
    def validate_instances(self) -> Tuple[bool, List[str]]:
        """생성된 인스턴스의 유효성을 검증합니다.
        
        Returns:
            (검증 성공 여부, 에러 메시지 리스트)
        """
        errors = []
        
        # 기본 인스턴스 존재 확인
        if not self.instances["products"]:
            errors.append("제품 인스턴스가 생성되지 않았습니다")
        
        if not self.instances["resources"]:
            errors.append("자원 인스턴스가 생성되지 않았습니다")
        
        if not self.instances["processes"]:
            errors.append("공정 인스턴스가 생성되지 않았습니다")
        
        # 관계 검증
        with self.onto:
            process_with_inputs = 0
            process_with_outputs = 0
            process_with_resources = 0
            
            for process in self.instances["processes"].values():
                if hasattr(process, 'hasInput') and process.hasInput:
                    process_with_inputs += 1
                if hasattr(process, 'hasOutput') and process.hasOutput:
                    process_with_outputs += 1
                if hasattr(process, 'usesResource') and process.usesResource:
                    process_with_resources += 1
            
            logger.info(f"입력 관계가 있는 공정: {process_with_inputs}개")
            logger.info(f"출력 관계가 있는 공정: {process_with_outputs}개")
            logger.info(f"자원 관계가 있는 공정: {process_with_resources}개")
        
        is_valid = len(errors) == 0
        return is_valid, errors