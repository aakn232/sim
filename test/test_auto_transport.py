"""
_execute_auto_transport 메서드 테스트

MaterialSupplyManager의 _execute_auto_transport 메서드가 올바르게 작동하는지 테스트합니다.
"""

import sys
import os
import simpy
import unittest
from unittest.mock import Mock, patch

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Processes.supply import MaterialSupplyManager, SupplyStrategy
from src.Processes.transport_process import TransportProcess
from src.core.resource_manager import ResourceManager
from src.Resource.product import Product
from src.Resource.transport import Transport


class TestAutoTransport(unittest.TestCase):
    """_execute_auto_transport 메서드 테스트 클래스"""
    
    def setUp(self):
        """테스트 설정"""
        self.env = simpy.Environment()
        
        # Mock ResourceManager 생성
        self.mock_resource_manager = Mock(spec=ResourceManager)
        self.mock_resource_manager._notify_transport_completion = Mock()
        
        # Mock target_buffer 생성
        self.mock_target_buffer = Mock()
        self.mock_target_buffer.put = Mock(return_value=simpy.Event(self.env))
        
        # MaterialSupplyManager 인스턴스 생성
        self.supply_manager = MaterialSupplyManager(
            env=self.env,
            resource_name="test_material",
            target_buffer=self.mock_target_buffer,
            supply_time=1.0,
            transport_time=2.0,
            initial_inventory_count=10,
            resource_manager=self.mock_resource_manager
        )
        
        # Mock TransportProcess 생성
        self.mock_transport_process = Mock(spec=TransportProcess)
        self.mock_transport_process.process_logic = Mock(return_value=iter([]))
        
        # auto_created_transport_process 설정
        self.supply_manager.auto_created_transport_process = self.mock_transport_process
    
    def test_execute_auto_transport_success(self):
        """_execute_auto_transport 성공 케이스 테스트"""
        print("\n=== _execute_auto_transport 성공 케이스 테스트 ===")
        
        # 테스트 데이터
        quantity = 5
        
        # _execute_auto_transport 실행
        process = self.supply_manager._execute_auto_transport(quantity)
        
        # Generator가 생성되었는지 확인
        self.assertIsNotNone(process)
        
        # SimPy 환경에서 실행
        self.env.process(process)
        self.env.run()
        
        # TransportProcess의 process_logic이 올바른 인자로 호출되었는지 확인
        self.mock_transport_process.process_logic.assert_called_once()
        call_args = self.mock_transport_process.process_logic.call_args[0][0]
        
        # input_data 검증
        self.assertIn('resource_manager', call_args)
        self.assertIn('original_allocation_id', call_args)
        self.assertIn('requester_id', call_args)
        self.assertEqual(call_args['resource_manager'], self.mock_resource_manager)
        self.assertEqual(call_args['original_allocation_id'], "test_material_auto_transport")
        self.assertEqual(call_args['requester_id'], "test_material_supply_manager")
        
        print("✅ _execute_auto_transport 성공 케이스 테스트 통과")
    
    def test_execute_auto_transport_no_transport_process(self):
        """auto_created_transport_process가 None인 경우 테스트"""
        print("\n=== auto_created_transport_process가 None인 경우 테스트 ===")
        
        # auto_created_transport_process를 None으로 설정
        self.supply_manager.auto_created_transport_process = None
        
        # ValueError가 발생하는지 확인
        with self.assertRaises(ValueError) as context:
            list(self.supply_manager._execute_auto_transport(5))
        
        # 에러 메시지 확인
        self.assertIn("자동 생성된 TransportProcess가 없습니다", str(context.exception))
        
        print("✅ auto_created_transport_process가 None인 경우 테스트 통과")
    
    def test_execute_auto_transport_with_different_quantities(self):
        """다양한 수량으로 _execute_auto_transport 테스트"""
        print("\n=== 다양한 수량으로 _execute_auto_transport 테스트 ===")
        
        test_quantities = [1, 10, 100, 0]
        
        for quantity in test_quantities:
            with self.subTest(quantity=quantity):
                # Mock 초기화
                self.mock_transport_process.reset_mock()
                
                # _execute_auto_transport 실행
                process = self.supply_manager._execute_auto_transport(quantity)
                
                # SimPy 환경에서 실행
                self.env.process(process)
                self.env.run()
                
                # TransportProcess가 호출되었는지 확인
                self.mock_transport_process.process_logic.assert_called_once()
                
                print(f"  수량 {quantity}: 통과")
        
        print("✅ 다양한 수량으로 _execute_auto_transport 테스트 통과")
    
    def test_execute_auto_transport_process_logic_exception(self):
        """TransportProcess.process_logic에서 예외 발생 시 테스트"""
        print("\n=== TransportProcess.process_logic에서 예외 발생 시 테스트 ===")
        
        # process_logic에서 예외 발생하도록 설정
        def failing_process_logic(input_data):
            raise Exception("TransportProcess 실행 실패")
        
        self.mock_transport_process.process_logic = Mock(side_effect=failing_process_logic)
        
        # _execute_auto_transport 실행
        process = self.supply_manager._execute_auto_transport(5)
        
        # SimPy 환경에서 실행 (예외가 발생해야 함)
        with self.assertRaises(Exception) as context:
            self.env.process(process)
            self.env.run()
        
        # 예외 메시지 확인
        self.assertIn("TransportProcess 실행 실패", str(context.exception))
        
        print("✅ TransportProcess.process_logic에서 예외 발생 시 테스트 통과")
    
    def test_execute_auto_transport_integration(self):
        """실제 TransportProcess와의 통합 테스트"""
        print("\n=== 실제 TransportProcess와의 통합 테스트 ===")
        
        # Mock 자원 요구사항 생성
        from src.Resource.resource_base import ResourceRequirement, ResourceType
        mock_requirement = ResourceRequirement(
            resource_type=ResourceType.MACHINE,
            quantity=1,
            duration=1.0
        )
        
        # 실제 TransportProcess 생성 (필수 인자 모두 포함)
        real_transport_process = TransportProcess(
            env=self.env,
            process_id="test_transport_001",
            process_name="test_transport",
            machines=[],  # 빈 리스트
            workers=[],   # 빈 리스트
            resource_requirements=[mock_requirement],
            loading_time=0.5,
            transport_time=1.0,
            unloading_time=0.5,
            from_location="test_from",
            to_location="test_to",
            cooldown_time=0.5
        )
        
        # auto_created_transport_process 설정
        self.supply_manager.auto_created_transport_process = real_transport_process
        
        # _execute_auto_transport 실행
        process = self.supply_manager._execute_auto_transport(3)
        
        # SimPy 환경에서 실행
        self.env.process(process)
        self.env.run()
        
        print("✅ 실제 TransportProcess와의 통합 테스트 통과")


def run_auto_transport_tests():
    """_execute_auto_transport 테스트 실행"""
    print("=" * 60)
    print("_execute_auto_transport 메서드 테스트 시작")
    print("=" * 60)
    
    # 테스트 스위트 생성
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestAutoTransport)
    
    # 테스트 실행
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    print("\n" + "=" * 60)
    print(f"테스트 결과: {result.testsRun}개 테스트 실행")
    print(f"성공: {result.testsRun - len(result.failures) - len(result.errors)}개")
    print(f"실패: {len(result.failures)}개")
    print(f"오류: {len(result.errors)}개")
    print("=" * 60)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_auto_transport_tests()
    sys.exit(0 if success else 1)
