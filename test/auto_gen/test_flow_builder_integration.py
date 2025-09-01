"""
FlowBuilder 통합 테스트 모듈

실제 config.yaml 파일을 사용하여 FlowBuilder가 정상적으로 작동하는지 확인하는 테스트를 포함합니다.
"""

import unittest
import sys
import os
import yaml
from unittest.mock import Mock, patch
import simpy

# 프로젝트 루트를 Python 경로에 추가
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.flow_builder import FlowBuilder
from src.Flow.process_chain import ProcessChain
from src.Flow.multi_group_flow import MultiProcessGroup
from src.Flow.advanced_workflow import AdvancedWorkflowManager
from src.Processes.supply import MaterialSupplyManager, SupplyRoute
from src.Processes.base_process import BaseProcess


class TestFlowBuilderIntegration(unittest.TestCase):
    """실제 config.yaml을 사용한 FlowBuilder 통합 테스트"""
    
    def setUp(self):
        """테스트 전에 실행되는 설정 메서드"""
        # config.yaml 파일 로드
        config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config.yaml')
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config_data = yaml.safe_load(f)
        
        # Mock ObjectFactory 생성
        self.mock_object_factory = Mock(spec=ObjectFactory)
        
        # FlowBuilder 인스턴스 생성
        self.flow_builder = FlowBuilder(self.mock_object_factory)
        
        # 테스트용 자원 데이터 (실제 config.yaml의 구조에 맞춤)
        self.test_resources = {
            'machines': {
                'M_BLANK_1': Mock(),
                'M_DRAW_1': Mock(),
                'M_PIERCE_1': Mock(),
                'M_DOOR_ASSY_1': Mock(),
                'M_FOAM_1': Mock(),
                'M_MAIN_ASSY_1': Mock(),
                'M_HINGE_1': Mock(),
                'M_DOOR_INST_1': Mock(),
                'M_FUNC_1': Mock(),
                'M_FINISH_1': Mock(),
                'M_INSPECT_1': Mock()
            },
            'buffers': {
                'BUF_SIDE_PALLET': Mock(),
                'BUF_BACK_PALLET': Mock(),
                'BUF_TOP_PALLET': Mock(),
                'BUF_LOWER_PALLET': Mock(),
                'BUF_U1_B1_L1': Mock(),
                'BUF_ASSY_B2_L1': Mock(),
                'BUF_FILL_B3_L1': Mock()
            },
            'workers': {
                'INSPECT_W0': Mock(),
                'INSPECT_W1': Mock(),
                'INSPECT_W2': Mock(),
                'INSPECT_W3': Mock()
            },
            'transports': {
                'AGV_WH_SIDE': Mock(),
                'AGV_WH_BACK': Mock(),
                'AGV_WH_TOP': Mock(),
                'AGV_WH_LOWER': Mock(),
                'CONV_PALLET_SIDE': Mock(),
                'CONV_PALLET_BACK': Mock(),
                'CONV_PALLET_TOP': Mock(),
                'CONV_PALLET_LOWER': Mock()
            }
        }
        
        # 테스트용 공정 데이터 (실제 config.yaml의 공정 ID에 맞춤)
        self.test_processes = {
            'manufacturing': {
                'P_BLANK_1': self._create_mock_process('P_BLANK_1'),
                'P_DRAW_1': self._create_mock_process('P_DRAW_1'),
                'P_PIERCE_1': self._create_mock_process('P_PIERCE_1'),
                'P_BLANK_2': self._create_mock_process('P_BLANK_2'),
                'P_DRAW_2': self._create_mock_process('P_DRAW_2'),
                'P_PIERCE_2': self._create_mock_process('P_PIERCE_2'),
                'P_BLANK_3': self._create_mock_process('P_BLANK_3'),
                'P_DRAW_3': self._create_mock_process('P_DRAW_3'),
                'P_PIERCE_3': self._create_mock_process('P_PIERCE_3')
            },
            'assembly': {
                'P_DOOR_ASSY_1': self._create_mock_process('P_DOOR_ASSY_1'),
                'P_FOAM_1': self._create_mock_process('P_FOAM_1'),
                'P_MAIN_ASSY_1': self._create_mock_process('P_MAIN_ASSY_1'),
                'P_HINGE_1': self._create_mock_process('P_HINGE_1'),
                'P_DOOR_INST_1': self._create_mock_process('P_DOOR_INST_1'),
                'P_FUNC_1': self._create_mock_process('P_FUNC_1'),
                'P_FINISH_1': self._create_mock_process('P_FINISH_1'),
                'P_INSPECT_1': self._create_mock_process('P_INSPECT_1'),
                'P_DOOR_ASSY_2': self._create_mock_process('P_DOOR_ASSY_2'),
                'P_FOAM_2': self._create_mock_process('P_FOAM_2'),
                'P_MAIN_ASSY_2': self._create_mock_process('P_MAIN_ASSY_2'),
                'P_HINGE_2': self._create_mock_process('P_HINGE_2'),
                'P_DOOR_INST_2': self._create_mock_process('P_DOOR_INST_2'),
                'P_FUNC_2': self._create_mock_process('P_FUNC_2'),
                'P_FINISH_2': self._create_mock_process('P_FINISH_2'),
                'P_INSPECT_2': self._create_mock_process('P_INSPECT_2'),
                'P_DOOR_ASSY_3': self._create_mock_process('P_DOOR_ASSY_3'),
                'P_FOAM_3': self._create_mock_process('P_FOAM_3'),
                'P_MAIN_ASSY_3': self._create_mock_process('P_MAIN_ASSY_3'),
                'P_HINGE_3': self._create_mock_process('P_HINGE_3'),
                'P_DOOR_INST_3': self._create_mock_process('P_DOOR_INST_3'),
                'P_FUNC_3': self._create_mock_process('P_FUNC_3'),
                'P_FINISH_3': self._create_mock_process('P_FINISH_3'),
                'P_INSPECT_3': self._create_mock_process('P_INSPECT_3')
            },
            'transport': {
                'T_REPLENISH_SIDE': self._create_mock_process('T_REPLENISH_SIDE'),
                'T_REPLENISH_BACK': self._create_mock_process('T_REPLENISH_BACK'),
                'T_REPLENISH_TOP': self._create_mock_process('T_REPLENISH_TOP'),
                'T_REPLENISH_LOWER': self._create_mock_process('T_REPLENISH_LOWER'),
                'T_U1_B1_L1': self._create_mock_process('T_U1_B1_L1'),
                'T_B1_ASSY_L1': self._create_mock_process('T_B1_ASSY_L1'),
                'T_ASSY_B2_L1': self._create_mock_process('T_ASSY_B2_L1'),
                'T_B2_FILL_L1': self._create_mock_process('T_B2_FILL_L1'),
                'T_FILL_B3_L1': self._create_mock_process('T_FILL_B3_L1'),
                'T_B3_U3_L1': self._create_mock_process('T_B3_U3_L1')
            },
            'supply': {
                'material_supply_manager': Mock(spec=MaterialSupplyManager),
                'supply_routes': [
                    Mock(spec=SupplyRoute),
                    Mock(spec=SupplyRoute),
                    Mock(spec=SupplyRoute),
                    Mock(spec=SupplyRoute)
                ]
            }
        }
    
    def _create_mock_process(self, name):
        """BaseProcess를 상속받는 Mock 공정 객체를 생성합니다."""
        mock_process = Mock(spec=BaseProcess)
        mock_process.process_name = name
        mock_process.process_id = name
        return mock_process
    
    def test_config_structure(self):
        """config.yaml 파일의 구조가 올바른지 테스트"""
        self.assertIn('process_info', self.config_data)
        self.assertIn('metadata', self.config_data['process_info'])
        self.assertIn('resources', self.config_data['process_info'])
        self.assertIn('processes', self.config_data['process_info'])
        self.assertIn('workflows', self.config_data['process_info'])
        self.assertIn('supply_system', self.config_data['process_info'])
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_build_flow_with_real_config(self, mock_process_chain_class):
        """실제 config.yaml을 사용한 공정 흐름 빌드 테스트"""
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.config_data, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIn('process_chains', result)
        self.assertIn('workflows', result)
        self.assertIn('supply_network', result)
        
        # ProcessChain이 생성되었는지 확인 (workflows 섹션이 있으므로)
        self.assertGreater(len(result['process_chains']), 0)
        
        # 워크플로우가 생성되었는지 확인
        self.assertGreater(len(result['workflows']), 0)
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_workflows_from_real_config(self, mock_process_chain_class):
        """실제 config.yaml의 workflows가 올바르게 빌드되는지 테스트"""
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.config_data, self.test_resources, self.test_processes)
        
        # config.yaml에 정의된 workflows 확인
        expected_workflows = ['WF_LINE_1', 'WF_LINE_2', 'WF_LINE_3', 'WF_LINE_4']
        for workflow_id in expected_workflows:
            self.assertIn(workflow_id, result['process_chains'])
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_supply_network_from_real_config(self, mock_process_chain_class):
        """실제 config.yaml의 supply_system이 올바르게 빌드되는지 테스트"""
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.config_data, self.test_resources, self.test_processes)
        
        # supply_network가 구성되었는지 확인
        self.assertIn('supply_network', result)
        self.assertIn('manager', result['supply_network'])
        self.assertIn('routes', result['supply_network'])
        
        # 자재 공급 네트워크가 구성되었는지 확인
        self.assertIsNotNone(result['supply_network']['manager'])
        self.assertIsNotNone(result['supply_network']['routes'])
    
    def test_validate_flow_with_real_config(self):
        """실제 config.yaml으로 빌드된 공정 흐름의 유효성 검증 테스트"""
        # Mock 객체들 생성
        with patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain') as mock_process_chain_class, \
             patch('src.auto_gen.simulation_builder.flow_builder.AdvancedWorkflowManager') as mock_workflow_class:
            
            mock_chain = Mock(spec=ProcessChain)
            mock_chain.processes = [Mock()]  # 공정이 있는 체인
            mock_process_chain_class.return_value = mock_chain
            
            # Mock AdvancedWorkflowManager 생성
            mock_workflow = Mock(spec=AdvancedWorkflowManager)
            mock_workflow.processes = []  # 공정 리스트 초기화
            
            # register_process 메서드가 공정을 processes 리스트에 추가하도록 설정
            def mock_register_process(process):
                mock_workflow.processes.append(process)
            
            mock_workflow.register_process = mock_register_process
            mock_workflow_class.return_value = mock_workflow
            
            # 공정 흐름 빌드
            result = self.flow_builder.build_flow(self.config_data, self.test_resources, self.test_processes)
            
            # 유효성 검증
            errors = self.flow_builder.validate_flow()
            
            # 오류 내용 출력 (디버깅용)
            if errors:
                print(f"유효성 검증 오류: {errors}")
            
            # 오류가 없어야 함 (공정이 없는 경우는 경고일 뿐이므로 허용)
            # 실제로는 공정들이 Mock으로 생성되어 있으므로 오류가 없어야 함
            self.assertEqual(len(errors), 0)
    
    def test_execution_order_with_real_config(self):
        """실제 config.yaml으로 빌드된 공정 흐름의 실행 순서 테스트"""
        # Mock 객체들 생성
        with patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain') as mock_process_chain_class:
            mock_chain = Mock(spec=ProcessChain)
            mock_chain.processes = [Mock()]
            mock_process_chain_class.return_value = mock_chain
            
            # 공정 흐름 빌드
            result = self.flow_builder.build_flow(self.config_data, self.test_resources, self.test_processes)
            
            # 실행 순서 조회
            execution_order = self.flow_builder.get_execution_order()
            
            # 실행 순서가 비어있지 않아야 함
            self.assertGreater(len(execution_order), 0)
            
            # ProcessChain이 포함되어야 함
            has_chains = any('chain:' in order for order in execution_order)
            self.assertTrue(has_chains)
    
    def test_workflow_process_sequences(self):
        """실제 config.yaml의 워크플로우 공정 시퀀스가 올바른지 테스트"""
        workflows = self.config_data['process_info']['workflows']
        
        # 각 워크플로우에 대해 공정 시퀀스 확인
        for workflow in workflows:
            self.assertIn('id', workflow)
            self.assertIn('name', workflow)
            self.assertIn('workflow_type', workflow)
            self.assertIn('process_chain', workflow)
            self.assertIn('order_generation', workflow)
            
            # process_chain이 비어있지 않아야 함
            self.assertGreater(len(workflow['process_chain']), 0)
            
            # 각 공정이 order를 가지고 있어야 함
            for process in workflow['process_chain']:
                self.assertIn('process_id', process)
                self.assertIn('order', process)
    
    def test_supply_system_structure(self):
        """실제 config.yaml의 supply_system 구조가 올바른지 테스트"""
        supply_system = self.config_data['process_info']['supply_system']
        
        self.assertIn('material_supply_manager', supply_system)
        
        # material_supply_manager 구조 확인
        manager = supply_system['material_supply_manager']
        self.assertIn('id', manager)
        self.assertIn('name', manager)
        self.assertIn('supply_strategies', manager)
        self.assertIn('supply_routes', manager)
        
        # supply_strategies가 비어있지 않아야 함
        self.assertGreater(len(manager['supply_strategies']), 0)
        
        # supply_routes가 비어있지 않아야 함
        self.assertGreater(len(manager['supply_routes']), 0)


if __name__ == '__main__':
    # 테스트 실행
    unittest.main(verbosity=2)
