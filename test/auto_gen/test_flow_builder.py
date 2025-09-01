"""
FlowBuilder 클래스 테스트 모듈

이 모듈은 FlowBuilder가 정상적으로 작동하는지 확인하는 테스트를 포함합니다.
"""

import unittest
import sys
import os
from unittest.mock import Mock, MagicMock, patch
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


class TestFlowBuilder(unittest.TestCase):
    """FlowBuilder 클래스의 기능을 테스트하는 클래스"""
    
    def setUp(self):
        """테스트 전에 실행되는 설정 메서드"""
        # Mock ObjectFactory 생성
        self.mock_object_factory = Mock(spec=ObjectFactory)
        
        # FlowBuilder 인스턴스 생성
        self.flow_builder = FlowBuilder(self.mock_object_factory)
        
        # 테스트용 설정 데이터
        self.test_config = {
            'process_info': {
                'process_chains': [
                    {
                        'id': 'CHAIN_1',
                        'name': 'Test Process Chain 1',
                        'description': '테스트용 공정 체인 1',
                        'process_sequence': ['P_BLANK_1', 'P_DRAW_1', 'P_PIERCE_1']
                    },
                    {
                        'id': 'CHAIN_2',
                        'name': 'Test Process Chain 2',
                        'description': '테스트용 공정 체인 2',
                        'process_sequence': ['P_DOOR_ASSY_1', 'P_FOAM_1']
                    }
                ],
                'multi_group_flows': [
                    {
                        'id': 'MULTI_1',
                        'name': 'Test Multi Group Flow',
                        'description': '테스트용 멀티 그룹 플로우',
                        'groups': [
                            {
                                'name': 'Group A',
                                'processes': ['P_BLANK_1', 'P_DRAW_1']
                            },
                            {
                                'name': 'Group B',
                                'processes': ['P_PIERCE_1', 'P_DOOR_ASSY_1']
                            }
                        ]
                    }
                ],
                'advanced_workflows': [
                    {
                        'id': 'ADV_1',
                        'name': 'Test Advanced Workflow',
                        'description': '테스트용 고급 워크플로우',
                        'steps': [
                            {
                                'name': 'Step 1',
                                'processes': ['P_BLANK_1', 'P_DRAW_1']
                            },
                            {
                                'name': 'Step 2',
                                'processes': ['P_PIERCE_1']
                            }
                        ]
                    }
                ],
                'supply_system': {
                    'material_supply_manager': {
                        'supply_routes': [
                            {
                                'id': 'ROUTE_1',
                                'source': 'SUPPLIER_A',
                                'destination': 'BUF_SIDE_PALLET'
                            },
                            {
                                'id': 'ROUTE_2',
                                'source': 'SUPPLIER_B',
                                'destination': 'BUF_BACK_PALLET'
                            }
                        ]
                    },
                    'supply_patterns': [
                        {
                            'type': 'just_in_time',
                            'material_id': 'R_SIDE_S',
                            'buffer_id': 'BUF_SIDE_PALLET'
                        },
                        {
                            'type': 'kanban',
                            'material_id': 'R_BACK_S',
                            'buffer_id': 'BUF_BACK_PALLET'
                        }
                    ]
                }
            }
        }
        
        # 테스트용 자원 데이터
        self.test_resources = {
            'machines': {
                'M_BLANK_1': Mock(),
                'M_DRAW_1': Mock(),
                'M_PIERCE_1': Mock()
            },
            'buffers': {
                'BUF_SIDE_PALLET': Mock(),
                'BUF_BACK_PALLET': Mock()
            }
        }
        
        # 테스트용 공정 데이터 - BaseProcess를 상속받는 Mock 객체 생성
        self.test_processes = {
            'manufacturing': {
                'P_BLANK_1': self._create_mock_process('P_BLANK_1'),
                'P_DRAW_1': self._create_mock_process('P_DRAW_1'),
                'P_PIERCE_1': self._create_mock_process('P_PIERCE_1')
            },
            'assembly': {
                'P_DOOR_ASSY_1': self._create_mock_process('P_DOOR_ASSY_1'),
                'P_FOAM_1': self._create_mock_process('P_FOAM_1')
            },
            'supply': {
                'material_supply_manager': Mock(spec=MaterialSupplyManager),
                'supply_routes': [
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
    
    def test_flow_builder_initialization(self):
        """FlowBuilder 초기화 테스트"""
        self.assertIsNotNone(self.flow_builder)
        self.assertEqual(self.flow_builder.object_factory, self.mock_object_factory)
        self.assertEqual(self.flow_builder.process_chains, {})
        self.assertEqual(self.flow_builder.workflows, {})
        self.assertEqual(self.flow_builder.supply_network, {})
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_build_flow_with_process_chains(self, mock_process_chain_class):
        """ProcessChain 빌드 테스트"""
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.test_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIn('process_chains', result)
        self.assertIn('CHAIN_1', result['process_chains'])
        self.assertIn('CHAIN_2', result['process_chains'])
        
        # ProcessChain이 생성되었는지 확인
        self.assertEqual(len(result['process_chains']), 2)
    
    @patch('src.auto_gen.simulation_builder.flow_builder.MultiProcessGroup')
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_build_flow_with_multi_group_flows(self, mock_process_chain_class, mock_multi_group_class):
        """MultiProcessGroup 빌드 테스트"""
        # Mock 객체들 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        mock_flow = Mock(spec=MultiProcessGroup)
        mock_multi_group_class.return_value = mock_flow
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.test_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIn('workflows', result)
        self.assertIn('multi_group_MULTI_1', result['workflows'])
        
        # MultiProcessGroup이 생성되었는지 확인
        # advanced_workflows도 함께 빌드되므로 2개가 됨
        self.assertEqual(len(result['workflows']), 2)
    
    @patch('src.auto_gen.simulation_builder.flow_builder.AdvancedWorkflowManager')
    @patch('src.auto_gen.simulation_builder.flow_builder.MultiProcessGroup')
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_build_flow_with_advanced_workflows(self, mock_process_chain_class, mock_multi_group_class, mock_advanced_workflow_class):
        """AdvancedWorkflowManager 빌드 테스트"""
        # Mock 객체들 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        mock_flow = Mock(spec=MultiProcessGroup)
        mock_multi_group_class.return_value = mock_flow
        
        mock_workflow = Mock(spec=AdvancedWorkflowManager)
        mock_workflow.register_process = Mock()
        mock_advanced_workflow_class.return_value = mock_workflow
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.test_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIn('workflows', result)
        self.assertIn('advanced_ADV_1', result['workflows'])
        
        # AdvancedWorkflowManager가 생성되었는지 확인
        self.assertEqual(len(result['workflows']), 2)  # multi_group + advanced
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_build_flow_with_supply_network(self, mock_process_chain_class):
        """자재 공급 네트워크 빌드 테스트"""
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(self.test_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIn('supply_network', result)
        self.assertIn('manager', result['supply_network'])
        self.assertIn('routes', result['supply_network'])
        
        # 자재 공급 네트워크가 구성되었는지 확인
        self.assertIsNotNone(result['supply_network']['manager'])
        self.assertIsNotNone(result['supply_network']['routes'])
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_create_process_chain(self, mock_process_chain_class):
        """개별 ProcessChain 생성 테스트"""
        chain_config = {
            'id': 'TEST_CHAIN',
            'name': 'Test Chain',
            'description': '테스트 체인',
            'process_sequence': ['P_BLANK_1', 'P_DRAW_1']
        }
        
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # ProcessChain 생성
        chain = self.flow_builder._create_process_chain(chain_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIsNotNone(chain)
        self.assertEqual(chain, mock_chain)
    
    @patch('src.auto_gen.simulation_builder.flow_builder.MultiProcessGroup')
    def test_create_multi_process_group(self, mock_multi_group_class):
        """개별 MultiProcessGroup 생성 테스트"""
        flow_config = {
            'id': 'TEST_MULTI',
            'name': 'Test Multi',
            'description': '테스트 멀티',
            'groups': [
                {
                    'name': 'Group A',
                    'processes': ['P_BLANK_1']
                }
            ]
        }
        
        # Mock MultiProcessGroup 생성
        mock_flow = Mock(spec=MultiProcessGroup)
        mock_multi_group_class.return_value = mock_flow
        
        # MultiProcessGroup 생성
        flow = self.flow_builder._create_multi_process_group(flow_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIsNotNone(flow)
        self.assertEqual(flow, mock_flow)
    
    @patch('src.auto_gen.simulation_builder.flow_builder.AdvancedWorkflowManager')
    def test_create_advanced_workflow_manager(self, mock_advanced_workflow_class):
        """개별 AdvancedWorkflowManager 생성 테스트"""
        workflow_config = {
            'id': 'TEST_ADV',
            'name': 'Test Advanced',
            'description': '테스트 고급',
            'steps': [
                {
                    'name': 'Step 1',
                    'processes': ['P_BLANK_1']
                }
            ]
        }
        
        # Mock AdvancedWorkflowManager 생성
        mock_workflow = Mock(spec=AdvancedWorkflowManager)
        mock_workflow.register_process = Mock()
        mock_advanced_workflow_class.return_value = mock_workflow
        
        # AdvancedWorkflowManager 생성
        workflow = self.flow_builder._create_advanced_workflow_manager(workflow_config, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIsNotNone(workflow)
        self.assertEqual(workflow, mock_workflow)
    
    def test_get_process_chain(self):
        """ProcessChain 조회 테스트"""
        # 테스트용 ProcessChain 추가
        mock_chain = Mock(spec=ProcessChain)
        self.flow_builder.process_chains['TEST_CHAIN'] = mock_chain
        
        # ProcessChain 조회
        chain = self.flow_builder.get_process_chain('TEST_CHAIN')
        
        # 결과 검증
        self.assertEqual(chain, mock_chain)
        
        # 존재하지 않는 체인 조회
        non_existent_chain = self.flow_builder.get_process_chain('NON_EXISTENT')
        self.assertIsNone(non_existent_chain)
    
    def test_get_workflow(self):
        """워크플로우 조회 테스트"""
        # 테스트용 워크플로우 추가
        mock_workflow = Mock()
        self.flow_builder.workflows['TEST_WORKFLOW'] = mock_workflow
        
        # 워크플로우 조회
        workflow = self.flow_builder.get_workflow('TEST_WORKFLOW')
        
        # 결과 검증
        self.assertEqual(workflow, mock_workflow)
        
        # 존재하지 않는 워크플로우 조회
        non_existent_workflow = self.flow_builder.get_workflow('NON_EXISTENT')
        self.assertIsNone(non_existent_workflow)
    
    def test_get_supply_network(self):
        """자재 공급 네트워크 조회 테스트"""
        # 테스트용 공급 네트워크 추가
        test_network = {'test': 'data'}
        self.flow_builder.supply_network = test_network
        
        # 자재 공급 네트워크 조회
        network = self.flow_builder.get_supply_network()
        
        # 결과 검증
        self.assertEqual(network, test_network)
    
    def test_validate_flow(self):
        """공정 흐름 유효성 검증 테스트"""
        # 빈 상태에서 검증
        errors = self.flow_builder.validate_flow()
        self.assertIn("자재 공급 네트워크가 구성되지 않았습니다.", errors)
        
        # ProcessChain 추가 후 검증
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []  # 빈 공정 리스트
        self.flow_builder.process_chains['TEST_CHAIN'] = mock_chain
        
        errors = self.flow_builder.validate_flow()
        self.assertIn("ProcessChain TEST_CHAIN에 공정이 없습니다.", errors)
        
        # 정상적인 ProcessChain 추가
        mock_chain.processes = [Mock()]  # 공정이 있는 체인
        errors = self.flow_builder.validate_flow()
        self.assertNotIn("ProcessChain TEST_CHAIN에 공정이 없습니다.", errors)
    
    def test_get_execution_order(self):
        """실행 순서 조회 테스트"""
        # 테스트용 데이터 추가
        mock_chain = Mock(spec=ProcessChain)
        mock_workflow = Mock()
        
        self.flow_builder.process_chains['CHAIN_1'] = mock_chain
        self.flow_builder.workflows['WORKFLOW_1'] = mock_workflow
        
        # 실행 순서 조회
        execution_order = self.flow_builder.get_execution_order()
        
        # 결과 검증
        self.assertIn('chain:CHAIN_1', execution_order)
        self.assertIn('workflow:WORKFLOW_1', execution_order)
        self.assertEqual(len(execution_order), 2)
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_build_flow_without_process_info(self, mock_process_chain_class):
        """process_info가 없는 설정으로 빌드 테스트 (하위 호환성)"""
        config_without_process_info = {
            'process_chains': [
                {
                    'id': 'CHAIN_1',
                    'name': 'Test Chain',
                    'process_sequence': ['P_BLANK_1']
                }
            ]
        }
        
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # 공정 흐름 빌드
        result = self.flow_builder.build_flow(config_without_process_info, self.test_resources, self.test_processes)
        
        # 결과 검증
        self.assertIn('process_chains', result)
        self.assertIn('CHAIN_1', result['process_chains'])
    
    @patch('src.auto_gen.simulation_builder.flow_builder.ProcessChain')
    def test_error_handling_for_missing_processes(self, mock_process_chain_class):
        """존재하지 않는 공정에 대한 오류 처리 테스트"""
        chain_config = {
            'id': 'ERROR_CHAIN',
            'name': 'Error Chain',
            'process_sequence': ['NON_EXISTENT_PROCESS']
        }
        
        # Mock ProcessChain 생성
        mock_chain = Mock(spec=ProcessChain)
        mock_chain.processes = []
        mock_process_chain_class.return_value = mock_chain
        
        # ProcessChain 생성 (경고 메시지가 출력되어야 함)
        # print 문을 사용하므로 stdout을 캡처하여 검증
        import io
        from contextlib import redirect_stdout
        
        f = io.StringIO()
        with redirect_stdout(f):
            chain = self.flow_builder._create_process_chain(chain_config, self.test_resources, self.test_processes)
        
        output = f.getvalue()
        
        # 결과 검증
        self.assertIsNotNone(chain)
        self.assertEqual(len(chain.processes), 0)  # 공정이 없어야 함
        self.assertIn("경고: 공정 NON_EXISTENT_PROCESS를 찾을 수 없습니다.", output)


if __name__ == '__main__':
    # 테스트 실행
    unittest.main(verbosity=2)
