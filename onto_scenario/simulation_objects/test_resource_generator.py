# -*- coding: utf-8 -*-
"""
리소스 생성기 단위 테스트

Machine, Buffer, Worker, Transport 객체의 생성 기능을 검증합니다.
"""

import sys
import os
import unittest

# 프로젝트 루트를 모듈 경로에 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

import simpy
from resource_generator import ResourceObjectGenerator, ResourceFactory
from src.Resource.machine import Machine
from src.Resource.buffer import Buffer, BufferPolicy
from src.Resource.worker import Worker
from src.Resource.transport import Transport
from src.Resource.product import Product
from src.Resource.resource_base import ResourceType


class TestResourceFactory(unittest.TestCase):
    """리소스 팩토리 테스트"""
    
    def setUp(self):
        """테스트 환경 설정"""
        self.env = simpy.Environment()
        self.factory = ResourceFactory()
    
    def test_machine_creation(self):
        """Machine 객체 생성 테스트"""
        machine_data = {
            'resource_id': 'TEST_M1',
            'name': '테스트기계1',
            'capacity': 2,
            'processing_time': 5.0,
            'failure_probability': 0.1,
            'mean_time_to_failure': 100.0,
            'mean_time_to_repair': 10.0
        }
        
        machine = self.factory.create_resource(self.env, 'machine', machine_data)
        
        # 타입 검증
        self.assertIsInstance(machine, Machine)
        
        # 속성 검증
        self.assertEqual(machine.resource_id, 'TEST_M1')
        self.assertEqual(machine.name, '테스트기계1')
        self.assertEqual(machine.capacity, 2)
        self.assertEqual(machine.processing_time, 5.0)
        self.assertEqual(machine.failure_probability, 0.1)
        self.assertEqual(machine.mean_time_to_failure, 100.0)
        self.assertEqual(machine.mean_time_to_repair, 10.0)
        self.assertEqual(machine.resource_type, ResourceType.MACHINE)
        
        # SimPy 리소스 생성 확인
        self.assertIsNotNone(machine.simpy_resource)
        self.assertEqual(machine.simpy_resource.capacity, 2)
    
    def test_buffer_creation(self):
        """Buffer 객체 생성 테스트"""
        buffer_data = {
            'resource_id': 'TEST_B1',
            'name': '테스트버퍼1',
            'buffer_type': 'intermediate',
            'capacity': 50,
            'buffer_policy': 'lifo'
        }
        
        buffer = self.factory.create_resource(self.env, 'buffer', buffer_data)
        
        # 타입 검증
        self.assertIsInstance(buffer, Buffer)
        
        # 속성 검증
        self.assertEqual(buffer.resource_id, 'TEST_B1')
        self.assertEqual(buffer.name, '테스트버퍼1')
        self.assertEqual(buffer.buffer_type, 'intermediate')
        self.assertEqual(buffer.capacity, 50)
        self.assertEqual(buffer.policy, BufferPolicy.LIFO)
        self.assertEqual(buffer.resource_type, ResourceType.BUFFER)
        
        # SimPy Store 생성 확인
        self.assertIsNotNone(buffer.store)
        self.assertEqual(buffer.store.capacity, 50)
    
    def test_buffer_default_values(self):
        """Buffer 기본값 테스트"""
        buffer_data = {
            'resource_id': 'TEST_B2',
            'name': '테스트버퍼2'
        }
        
        buffer = self.factory.create_resource(self.env, 'buffer', buffer_data)
        
        # 기본값 검증
        self.assertEqual(buffer.buffer_type, 'intermediate')
        self.assertEqual(buffer.capacity, 100)
        self.assertEqual(buffer.policy, BufferPolicy.FIFO)
    
    def test_worker_creation(self):
        """Worker 객체 생성 테스트"""
        worker_data = {
            'resource_id': 'TEST_W1',
            'name': '테스트작업자1',
            'skills': ['welding', 'assembly'],
            'work_speed': 1.2,
            'error_probability': 0.05,
            'mean_time_to_rest': 240.0,
            'mean_rest_time': 15.0
        }
        
        worker = self.factory.create_resource(self.env, 'worker', worker_data)
        
        # 타입 검증
        self.assertIsInstance(worker, Worker)
        
        # 속성 검증
        self.assertEqual(worker.resource_id, 'TEST_W1')
        self.assertEqual(worker.name, '테스트작업자1')
        self.assertEqual(worker.skills, ['welding', 'assembly'])
        self.assertEqual(worker.work_speed, 1.2)
        self.assertEqual(worker.error_probability, 0.05)
        self.assertEqual(worker.mean_time_to_rest, 240.0)
        self.assertEqual(worker.mean_rest_time, 15.0)
        self.assertEqual(worker.resource_type, ResourceType.WORKER)
    
    def test_transport_creation(self):
        """Transport 객체 생성 테스트"""
        transport_data = {
            'resource_id': 'TEST_T1',
            'name': '테스트운송1',
            'capacity': 15,
            'transport_speed': 2.5,
            'transport_type': 'agv'
        }
        
        transport = self.factory.create_resource(self.env, 'transport', transport_data)
        
        # 타입 검증
        self.assertIsInstance(transport, Transport)
        
        # 속성 검증
        self.assertEqual(transport.resource_id, 'TEST_T1')
        self.assertEqual(transport.name, '테스트운송1')
        self.assertEqual(transport.capacity, 15)
        self.assertEqual(transport.transport_speed, 2.5)
        self.assertEqual(transport.transport_type, 'agv')
        self.assertEqual(transport.resource_type, ResourceType.TRANSPORT)
    
    def test_product_creation(self):
        """Product 객체 생성 테스트"""
        # 원자재 생성 테스트
        raw_material_data = {
            'resource_id': 'TEST_RM1',
            'name': '테스트원자재1',
            'product_type': 'raw_material',
            'specifications': {'material': 'steel', 'thickness': 2.0}
        }
        
        product = self.factory.create_resource(self.env, 'product', raw_material_data)
        
        # 타입 검증
        self.assertIsInstance(product, Product)
        
        # 속성 검증
        self.assertEqual(product.resource_id, 'TEST_RM1')
        self.assertEqual(product.name, '테스트원자재1')
        self.assertEqual(product.product_type, 'raw_material')
        self.assertEqual(product.resource_type, ResourceType.RAW_MATERIAL)
        self.assertEqual(product.specifications['material'], 'steel')
        self.assertEqual(product.specifications['thickness'], 2.0)
    
    def test_unknown_resource_type(self):
        """지원하지 않는 리소스 타입 테스트"""
        unknown_data = {
            'resource_id': 'TEST_UNKNOWN',
            'name': '알 수 없는 리소스'
        }
        
        with self.assertRaises(ValueError) as context:
            self.factory.create_resource(self.env, 'unknown_type', unknown_data)
        
        self.assertIn('지원하지 않는 리소스 타입', str(context.exception))


class TestResourceObjectGenerator(unittest.TestCase):
    """리소스 객체 생성기 테스트"""
    
    def setUp(self):
        """테스트 환경 설정"""
        self.env = simpy.Environment()
        self.generator = ResourceObjectGenerator(self.env)
    
    def test_generate_multiple_resources(self):
        """다중 리소스 생성 테스트"""
        resources_data = [
            {
                'resource_id': 'M1',
                'name': '기계1',
                'resource_type': 'machine',
                'capacity': 1,
                'processing_time': 10.0
            },
            {
                'resource_id': 'B1',
                'name': '버퍼1',
                'resource_type': 'buffer',
                'capacity': 30,
                'buffer_type': 'intermediate'
            },
            {
                'resource_id': 'W1',
                'name': '작업자1',
                'resource_type': 'worker',
                'skills': ['assembly'],
                'work_speed': 1.0
            }
        ]
        
        created_resources = self.generator.generate_all_resources(resources_data)
        
        # 생성된 리소스 수 검증
        self.assertEqual(len(created_resources), 3)
        
        # 각 리소스 타입 검증
        self.assertIsInstance(created_resources['M1'], Machine)
        self.assertIsInstance(created_resources['B1'], Buffer)
        self.assertIsInstance(created_resources['W1'], Worker)
    
    def test_get_resources_by_type(self):
        """타입별 리소스 조회 테스트"""
        resources_data = [
            {
                'resource_id': 'M1',
                'name': '기계1',
                'resource_type': 'machine',
                'capacity': 1
            },
            {
                'resource_id': 'M2',
                'name': '기계2',
                'resource_type': 'machine',
                'capacity': 2
            },
            {
                'resource_id': 'B1',
                'name': '버퍼1',
                'resource_type': 'buffer',
                'capacity': 50
            }
        ]
        
        self.generator.generate_all_resources(resources_data)
        
        # 기계 타입 리소스만 조회
        machines = self.generator.get_resources_by_type('machine')
        self.assertEqual(len(machines), 2)
        
        # 버퍼 타입 리소스만 조회
        buffers = self.generator.get_resources_by_type('buffer')
        self.assertEqual(len(buffers), 1)
        
        # 존재하지 않는 타입 조회
        workers = self.generator.get_resources_by_type('worker')
        self.assertEqual(len(workers), 0)
    
    def test_summary_generation(self):
        """요약 정보 생성 테스트"""
        resources_data = [
            {
                'resource_id': 'M1',
                'name': '기계1',
                'resource_type': 'machine'
            },
            {
                'resource_id': 'M2',
                'name': '기계2',
                'resource_type': 'machine'
            },
            {
                'resource_id': 'B1',
                'name': '버퍼1',
                'resource_type': 'buffer'
            }
        ]
        
        self.generator.generate_all_resources(resources_data)
        summary = self.generator.get_summary()
        
        # 요약 정보 검증
        self.assertEqual(summary['total_resources'], 3)
        self.assertEqual(summary['resource_types']['기계'], 2)
        self.assertEqual(summary['resource_types']['버퍼'], 1)
        self.assertIn('M1', summary['resource_ids'])
        self.assertIn('M2', summary['resource_ids'])
        self.assertIn('B1', summary['resource_ids'])


if __name__ == '__main__':
    # 테스트 실행
    unittest.main(verbosity=2)