# -*- coding: utf-8 -*-
"""
제조 온톨로지 정의

Owlready2를 사용하여 제조 시뮬레이션을 위한 OWL 온톨로지를 정의합니다.
기존 scenario 코드의 클래스 구조를 온톨로지로 표현합니다.
"""

from owlready2 import *
import os
from pathlib import Path
from typing import Optional, List, Dict, Any

class ManufacturingOntology:
    """제조 온톨로지 관리 클래스"""
    
    def __init__(self, base_uri: str = "http://manufacturing-simulation.org/ontology#"):
        """
        Args:
            base_uri: 온톨로지 기본 URI
        """
        self.base_uri = base_uri
        self.onto = None
        self.setup_ontology()
    
    def setup_ontology(self):
        """온톨로지를 설정하고 클래스/프로퍼티를 정의합니다."""
        # 온톨로지 생성
        self.onto = get_ontology(self.base_uri)
        
        with self.onto:
            # === 최상위 클래스 ===
            class ManufacturingEntity(Thing):
                """제조 엔티티 최상위 클래스"""
                pass
            
            # === 주요 클래스 계층 ===
            
            # Process 계층
            class Process(ManufacturingEntity):
                """공정 기본 클래스"""
                pass
                
            class ManufacturingProcess(Process):
                """기본 제조 공정 (Blanking, Drawing, Piercing 등)"""
                pass
                
            class AssemblyProcess(Process):
                """조립 공정 (Door Assembly, Main Assembly)"""
                pass
                
            class TransportProcess(Process):
                """운송 공정 (AGV, Conveyor)"""
                pass
                
            class QualityControlProcess(Process):
                """품질 관리 공정 (Inspection)"""
                pass
            
            # Resource 계층
            class Resource(ManufacturingEntity):
                """자원 기본 클래스"""
                pass
                
            class Machine(Resource):
                """기계 자원"""
                pass
                
            class PressMachine(Machine):
                """프레스 기계"""
                pass
                
            class AssemblyRobot(Machine):
                """조립 로봇"""
                pass
                
            class FillingMachine(Machine):
                """충진 기계"""
                pass
                
            class FinalAssemblyRobot(Machine):
                """최종 조립 로봇"""
                pass
                
            class InspectionMachine(Machine):
                """검사 기계"""
                pass
                
            class WarehouseEquipment(Machine):
                """창고 장비"""
                pass
                
            class Transport(Resource):
                """운송 자원"""
                pass
                
            class AGV(Transport):
                """무인 운반차"""
                pass
                
            class Conveyor(Transport):
                """컨베이어"""
                pass
                
            class Buffer(Resource):
                """버퍼/저장소"""
                pass
                
            class PalletBuffer(Buffer):
                """팰릿 버퍼 (원자재 보관)"""
                pass
                
            class IntermediateBuffer(Buffer):
                """중간 버퍼 (Unit 간 저장)"""
                pass
            
            # Product 계층
            class Product(ManufacturingEntity):
                """제품 기본 클래스"""
                pass
                
            class RawMaterial(Product):
                """원자재"""
                pass
                
            class SemiFinishedProduct(Product):
                """반제품"""
                pass
                
            class FinishedProduct(Product):
                """완제품"""
                pass
            
            # Workflow 계층
            class Workflow(ManufacturingEntity):
                """워크플로우 기본 클래스"""
                pass
                
            class ProcessChain(Workflow):
                """공정 체인 (순차적 공정 연결)"""
                pass
                
            class PipelineWorkflow(Workflow):
                """파이프라인 워크플로우"""
                pass
                
            class ProductionLine(Workflow):
                """생산 라인"""
                pass
            
            # === Object Properties (관계) ===
            
            # 공정-제품 관계
            class hasInput(ObjectProperty):
                """공정이 입력으로 받는 제품"""
                domain = [Process]
                range = [Product]
                
            class hasOutput(ObjectProperty):
                """공정이 출력으로 생성하는 제품"""
                domain = [Process]
                range = [Product]
            
            # 공정-자원 관계
            class usesResource(ObjectProperty):
                """공정이 사용하는 자원"""
                domain = [Process]
                range = [Resource]
                
            class assignedMachine(ObjectProperty):
                """공정에 할당된 기계"""
                domain = [Process]
                range = [Machine]
                
            class assignedTransport(ObjectProperty):
                """공정에 할당된 운송 자원"""
                domain = [Process]
                range = [Transport]
            
            # 공정 순서 관계
            class precedes(ObjectProperty):
                """공정 순서 관계 (A precedes B: A가 B보다 먼저 실행)"""
                domain = [Process]
                range = [Process]
                
            class followedBy(ObjectProperty):
                """연속 관계 (A followedBy B: A 다음에 B 실행)"""
                domain = [Process]
                range = [Process]
            
            # 저장 관계
            class isStoredIn(ObjectProperty):
                """제품이 저장되는 버퍼"""
                domain = [Product]
                range = [Buffer]
                
            class storesProduct(ObjectProperty):
                """버퍼가 저장하는 제품"""
                domain = [Buffer]
                range = [Product]
            
            # 워크플로우 관계
            class containsProcess(ObjectProperty):
                """워크플로우가 포함하는 공정"""
                domain = [Workflow]
                range = [Process]
                
            class belongsToLine(ObjectProperty):
                """공정이 속하는 생산 라인"""
                domain = [Process]
                range = [ProductionLine]
            
            # 위치 관계 (Data Property로 변경)
            class hasLocation(DataProperty):
                """엔티티의 위치"""
                domain = [ManufacturingEntity]
                range = [str]
            
            # 운송 관계 (Data Property로 변경)
            class transportsFrom(DataProperty):
                """운송 출발 위치"""
                domain = [TransportProcess]
                range = [str]
                
            class transportsTo(DataProperty):
                """운송 도착 위치"""
                domain = [TransportProcess]
                range = [str]
            
            # === Data Properties (속성) ===
            
            # 시간 관련 속성
            class hasProcessingTime(DataProperty):
                """공정 처리 시간"""
                domain = [Process]
                range = [float]
                
            class hasLoadingTime(DataProperty):
                """운송 로딩 시간"""
                domain = [TransportProcess]
                range = [float]
                
            class hasTransportTime(DataProperty):
                """운송 시간"""
                domain = [TransportProcess]
                range = [float]
                
            class hasUnloadingTime(DataProperty):
                """운송 언로딩 시간"""
                domain = [TransportProcess]
                range = [float]
                
            class hasCooldownTime(DataProperty):
                """운송 대기 시간"""
                domain = [TransportProcess]
                range = [float]
            
            # 용량 관련 속성
            class hasCapacity(DataProperty):
                """자원의 용량"""
                domain = [Resource]
                range = [int]
                
            class hasCurrentStock(DataProperty):
                """버퍼의 현재 재고량"""
                domain = [Buffer]
                range = [int]
                
            class hasMinThreshold(DataProperty):
                """버퍼의 최소 임계값"""
                domain = [Buffer]
                range = [int]
                
            class hasWarningThreshold(DataProperty):
                """버퍼의 경고 임계값"""
                domain = [Buffer]
                range = [int]
            
            # 수량 관련 속성
            class inputQuantity(DataProperty):
                """입력 제품 수량"""
                domain = [Process]
                range = [float]
                
            class outputQuantity(DataProperty):
                """출력 제품 수량"""
                domain = [Process]
                range = [float]
            
            # 식별자 속성
            class hasID(DataProperty):
                """엔티티 고유 ID"""
                domain = [ManufacturingEntity]
                range = [str]
                
            class hasName(DataProperty):
                """엔티티 이름"""
                domain = [ManufacturingEntity]
                range = [str]
                
            class hasKoreanName(DataProperty):
                """엔티티 한국어 이름"""
                domain = [ManufacturingEntity]
                range = [str]
            
            # 라인 관련 속성
            class hasLineID(DataProperty):
                """라인 ID (0-3)"""
                domain = [Process]
                range = [int]
                
            class hasUnitType(DataProperty):
                """Unit 타입 (unit1, unit2, unit3)"""
                domain = [Process]
                range = [str]
            
            # 상태 관련 속성
            class isAvailable(DataProperty):
                """자원 사용 가능 여부"""
                domain = [Resource]
                range = [bool]
                
            class hasEfficiency(DataProperty):
                """자원 효율성"""
                domain = [Resource]
                range = [float]
            
            # 속도 관련 속성
            class hasTransportSpeed(DataProperty):
                """운송 속도"""
                domain = [Transport]
                range = [float]
    
    def get_ontology(self):
        """온톨로지 인스턴스를 반환합니다."""
        return self.onto
    
    def save_ontology(self, file_path: str):
        """온톨로지를 파일로 저장합니다."""
        try:
            self.onto.save(file_path, format="rdfxml")
            print(f"온톨로지가 저장되었습니다: {file_path}")
        except Exception as e:
            print(f"온톨로지 저장 실패: {e}")
    
    def load_ontology(self, file_path: str):
        """파일에서 온톨로지를 로드합니다."""
        try:
            self.onto = get_ontology(f"file://{file_path}").load()
            print(f"온톨로지가 로드되었습니다: {file_path}")
        except Exception as e:
            print(f"온톨로지 로드 실패: {e}")
    
    def print_ontology_structure(self):
        """온톨로지 구조를 출력합니다."""
        print("=== 온톨로지 구조 ===")
        
        # 클래스 출력
        print("\\n📋 클래스:")
        for cls in self.onto.classes():
            print(f"  - {cls.name}")
            
        # Object Properties 출력  
        print("\\n🔗 Object Properties:")
        for prop in self.onto.object_properties():
            print(f"  - {prop.name}")
            
        # Data Properties 출력
        print("\\n📊 Data Properties:")
        for prop in self.onto.data_properties():
            print(f"  - {prop.name}")
    
    def create_instances_from_json_data(self, structured_data: Dict[str, Any]) -> Dict[str, List[Any]]:
        """JSON 데이터로부터 온톨로지 인스턴스를 생성합니다.
        
        Args:
            structured_data: 입력 처리기에서 구조화된 데이터
            
        Returns:
            생성된 인스턴스들의 딕셔너리
        """
        instances = {
            "products": [],
            "resources": [],
            "processes": [],
            "workflows": []
        }
        
        with self.onto:
            # 제품 인스턴스 생성
            entities = structured_data.get("entities", {})
            for product_id, product_data in entities.get("products", {}).items():
                category = product_data.get("category")
                
                if category == "raw_materials":
                    instance = self.onto.RawMaterial(product_id)
                elif category == "semi_finished":
                    instance = self.onto.SemiFinishedProduct(product_id)
                elif category == "finished_products":
                    instance = self.onto.FinishedProduct(product_id)
                else:
                    instance = self.onto.Product(product_id)
                
                # 속성 설정
                instance.hasID = [product_data.get("id")]
                instance.hasName = [product_data.get("name")]
                instance.hasKoreanName = [product_data.get("korean_name")]
                
                instances["products"].append(instance)
            
            # 자원 인스턴스 생성
            for resource_id, resource_data in entities.get("resources", {}).items():
                category = resource_data.get("category")
                resource_type = resource_data.get("type")
                
                # 기계 타입에 따른 인스턴스 생성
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
                instance.hasID = [resource_data.get("id")]
                instance.hasName = [resource_data.get("name")]
                instance.hasKoreanName = [resource_data.get("korean_name")]
                instance.hasCapacity = [resource_data.get("capacity", 1)]
                instance.hasLocation = [resource_data.get("location", "")]
                instance.isAvailable = [True]
                
                # 운송 자원 특별 속성
                if hasattr(instance, 'hasTransportSpeed') and 'transport_speed' in resource_data.get('properties', {}):
                    instance.hasTransportSpeed = [resource_data['properties']['transport_speed']]
                
                instances["resources"].append(instance)
            
            # 공정 인스턴스 생성
            for process_id, process_data in entities.get("processes", {}).items():
                process_type = process_data.get("process_type")
                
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
                
                # 속성 설정
                instance.hasID = [process_data.get("id")]
                instance.hasName = [process_data.get("name")]
                instance.hasKoreanName = [process_data.get("korean_name")]
                instance.hasProcessingTime = [process_data.get("processing_time", 0.0)]
                instance.hasLineID = [process_data.get("line_id", 0)]
                
                instances["processes"].append(instance)
        
        return instances