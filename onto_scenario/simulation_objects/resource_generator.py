# -*- coding: utf-8 -*-
"""
리소스 객체 생성기

파싱된 리소스 정보를 바탕으로 시뮬레이션에서 사용할 리소스 객체들을 자동 생성합니다.
"""

import sys
import os
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

import simpy
from src.Resource.machine import Machine
from src.Resource.buffer import Buffer, BufferPolicy  
from src.Resource.worker import Worker
from src.Resource.transport import Transport
from src.Resource.product import Product
from src.Resource.resource_base import Resource


class ResourceObjectGenerator:
    """
    파싱된 리소스 데이터를 기반으로 시뮬레이션 리소스 객체를 자동 생성하는 클래스
    """
    
    def __init__(self, env: simpy.Environment):
        """
        생성기 초기화
        
        Args:
            env: SimPy 시뮬레이션 환경
        """
        self.env = env
        self.resource_factory = ResourceFactory()
        self.created_resources = {}  # resource_id -> resource_object 매핑
        
    def generate_all_resources(self, resources_data: List[Dict[str, Any]]) -> Dict[str, Resource]:
        """
        모든 리소스 데이터를 처리하여 시뮬레이션 객체로 변환
        
        Args:
            resources_data: 파싱된 리소스 데이터 리스트
            
        Returns:
            Dict[str, Resource]: 생성된 리소스 객체들 (resource_id -> resource_object)
        """
        self.created_resources = {}
        
        print(f"🏭 리소스 객체 생성 시작: {len(resources_data)}개 리소스")
        
        for resource_data in resources_data:
            try:
                resource_obj = self.generate_single_resource(resource_data)
                if resource_obj:
                    self.created_resources[resource_data['resource_id']] = resource_obj
                    print(f"✓ 리소스 생성 완료: {resource_data['resource_id']} ({resource_data['resource_type']})")
                    
            except Exception as e:
                print(f"❌ 리소스 생성 실패 - {resource_data.get('resource_id', 'Unknown')}: {e}")
                continue
        
        print(f"🎯 리소스 객체 생성 완료: {len(self.created_resources)}개 생성")
        return self.created_resources
        
    def generate_single_resource(self, resource_data: Dict[str, Any]) -> Optional[Resource]:
        """
        단일 리소스 데이터를 시뮬레이션 객체로 변환
        
        Args:
            resource_data: 단일 리소스 데이터
            
        Returns:
            Resource: 생성된 리소스 객체 또는 None
        """
        resource_type = resource_data.get('resource_type')
        if not resource_type:
            raise ValueError("resource_type이 지정되지 않았습니다.")
            
        return self.resource_factory.create_resource(self.env, resource_type, resource_data)
    
    def get_resource(self, resource_id: str) -> Optional[Resource]:
        """
        생성된 리소스를 ID로 조회
        
        Args:
            resource_id: 조회할 리소스 ID
            
        Returns:
            Resource: 해당 리소스 객체 또는 None
        """
        return self.created_resources.get(resource_id)
    
    def get_resources_by_type(self, resource_type: str) -> List[Resource]:
        """
        특정 타입의 리소스들을 모두 조회
        
        Args:
            resource_type: 조회할 리소스 타입 (영어 또는 한국어)
            
        Returns:
            List[Resource]: 해당 타입의 리소스 객체 리스트
        """
        # 영어 -> 한국어 매핑
        type_mapping = {
            'machine': '기계',
            'buffer': '버퍼',
            'worker': '작업자',
            'transport': '운송',
            'product': '제품',
            'raw_material': '원자재',
            'semi_finished': '반제품',
            'finished_product': '완제품'
        }
        
        # 입력값을 한국어로 변환 (이미 한국어라면 그대로 사용)
        target_type = type_mapping.get(resource_type.lower(), resource_type)
        
        return [
            resource for resource in self.created_resources.values()
            if hasattr(resource, 'resource_type') and resource.resource_type.value == target_type
        ]
    
    def get_summary(self) -> Dict[str, Any]:
        """
        생성된 리소스들의 요약 정보 반환
        
        Returns:
            Dict[str, Any]: 요약 정보
        """
        resource_types = {}
        for resource in self.created_resources.values():
            if hasattr(resource, 'resource_type'):
                rtype = resource.resource_type.value
                resource_types[rtype] = resource_types.get(rtype, 0) + 1
        
        return {
            'total_resources': len(self.created_resources),
            'resource_types': resource_types,
            'resource_ids': list(self.created_resources.keys())
        }


class ResourceFactory:
    """
    리소스 타입에 따라 적절한 리소스 객체를 생성하는 팩토리 클래스
    """
    
    def __init__(self):
        """팩토리 초기화"""
        self.builders = {
            'machine': self._build_machine,
            'buffer': self._build_buffer,
            'worker': self._build_worker,
            'transport': self._build_transport,
            'product': self._build_product
        }
    
    def create_resource(self, env: simpy.Environment, resource_type: str, resource_data: Dict[str, Any]) -> Resource:
        """
        리소스 타입에 맞는 객체를 생성
        
        Args:
            env: SimPy 환경
            resource_type: 리소스 타입
            resource_data: 리소스 데이터
            
        Returns:
            Resource: 생성된 리소스 객체
            
        Raises:
            ValueError: 지원하지 않는 리소스 타입인 경우
        """
        builder = self.builders.get(resource_type.lower())
        if not builder:
            raise ValueError(f"지원하지 않는 리소스 타입입니다: {resource_type}")
            
        return builder(env, resource_data)
    
    def _build_machine(self, env: simpy.Environment, data: Dict[str, Any]) -> Machine:
        """Machine 객체 생성"""
        return Machine(
            env=env,
            resource_id=data['resource_id'],
            name=data['name'],
            capacity=data.get('capacity', 1),
            processing_time=data.get('processing_time', 1.0),
            failure_probability=data.get('failure_probability'),
            mean_time_to_failure=data.get('mean_time_to_failure'),
            mean_time_to_repair=data.get('mean_time_to_repair')
        )
    
    def _build_buffer(self, env: simpy.Environment, data: Dict[str, Any]) -> Buffer:
        """Buffer 객체 생성"""
        # 버퍼 정책 결정
        policy_str = data.get('buffer_policy', 'fifo').lower()
        policy = BufferPolicy.FIFO if policy_str == 'fifo' else BufferPolicy.LIFO
        
        return Buffer(
            env=env,
            resource_id=data['resource_id'],
            name=data['name'],
            buffer_type=data.get('buffer_type', 'intermediate'),
            capacity=data.get('capacity', 100),
            policy=policy
        )
    
    def _build_worker(self, env: simpy.Environment, data: Dict[str, Any]) -> Worker:
        """Worker 객체 생성"""
        return Worker(
            env=env,
            resource_id=data['resource_id'],
            name=data['name'],
            skills=data.get('skills', []),
            work_speed=data.get('work_speed', 1.0),
            error_probability=data.get('error_probability'),
            mean_time_to_rest=data.get('mean_time_to_rest'),
            mean_rest_time=data.get('mean_rest_time')
        )
    
    def _build_transport(self, env: simpy.Environment, data: Dict[str, Any]) -> Transport:
        """Transport 객체 생성"""
        return Transport(
            env=env,
            resource_id=data['resource_id'],
            name=data['name'],
            capacity=data.get('capacity', 10),
            transport_speed=data.get('transport_speed', 1.0),
            transport_type=data.get('transport_type', 'general')
        )
    
    def _build_product(self, env: simpy.Environment, data: Dict[str, Any]) -> Product:
        """Product 객체 생성"""
        from src.Resource.resource_base import ResourceType
        
        product_type = data.get('product_type', 'raw_material').lower()
        
        # product_type에 따른 ResourceType 매핑
        resource_type_mapping = {
            'raw_material': ResourceType.RAW_MATERIAL,
            'semi_finished': ResourceType.SEMI_FINISHED,
            'intermediate': ResourceType.SEMI_FINISHED,
            'finished_product': ResourceType.FINISHED_PRODUCT,
            'final': ResourceType.FINISHED_PRODUCT
        }
        
        resource_type = resource_type_mapping.get(product_type, ResourceType.RAW_MATERIAL)
        
        return Product(
            resource_id=data['resource_id'],
            name=data['name'],
            product_type=data.get('product_type', 'raw_material'),
            specifications=data.get('specifications', {}),
            resource_type=resource_type
        )


if __name__ == "__main__":
    """테스트용 코드"""
    import json
    
    # SimPy 환경 생성
    env = simpy.Environment()
    
    # 리소스 생성기 초기화
    generator = ResourceObjectGenerator(env)
    
    # 샘플 데이터 로드 및 테스트
    sample_data_path = os.path.join(
        os.path.dirname(__file__), 
        '..', 'input_data', 'refrigerator_manufacturing_sample.json'
    )
    
    try:
        if os.path.exists(sample_data_path):
            with open(sample_data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            resources_data = data.get('resources', [])
            print(f"📖 샘플 데이터에서 {len(resources_data)}개 리소스 로드")
            
            # 리소스 생성 테스트
            created_resources = generator.generate_all_resources(resources_data)
            
            # 결과 출력
            print(f"\n📊 생성 결과:")
            summary = generator.get_summary()
            for key, value in summary.items():
                print(f"  {key}: {value}")
            
            # 특정 리소스 테스트
            print(f"\n🔍 생성된 리소스 샘플:")
            for resource_id in list(created_resources.keys())[:3]:  # 처음 3개만
                resource = generator.get_resource(resource_id)
                print(f"  {resource_id}: {type(resource).__name__}")
                
        else:
            print(f"❌ 샘플 데이터 파일을 찾을 수 없습니다: {sample_data_path}")
            
    except Exception as e:
        print(f"❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()