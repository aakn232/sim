"""
_execute_auto_transport 메서드 간단한 테스트

MaterialSupplyManager의 _execute_auto_transport 메서드가 올바르게 작동하는지 테스트합니다.
"""

import sys
import os
import simpy
import traceback

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Processes.supply import MaterialSupplyManager, SupplyStrategy
from src.Processes.transport_process import TransportProcess
from src.core.resource_manager import ResourceManager
from src.Resource.resource_base import ResourceRequirement, ResourceType


def test_execute_auto_transport_basic():
    """기본 _execute_auto_transport 테스트"""
    print("=== 기본 _execute_auto_transport 테스트 ===")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # Mock ResourceManager 생성
        mock_resource_manager = Mock()
        mock_resource_manager._notify_transport_completion = Mock()
        
        # Mock target_buffer 생성
        mock_target_buffer = Mock()
        mock_target_buffer.put = Mock(return_value=simpy.Event(env))
        
        # MaterialSupplyManager 인스턴스 생성
        supply_manager = MaterialSupplyManager(
            env=env,
            resource_name="test_material",
            target_buffer=mock_target_buffer,
            supply_time=1.0,
            transport_time=2.0,
            initial_inventory_count=10,
            resource_manager=mock_resource_manager
        )
        
        # Mock TransportProcess 생성
        mock_transport_process = Mock()
        mock_transport_process.process_logic = Mock(return_value=iter([]))
        
        # auto_created_transport_process 설정
        supply_manager.auto_created_transport_process = mock_transport_process
        
        # _execute_auto_transport 실행
        process = supply_manager._execute_auto_transport(5)
        
        # Generator가 생성되었는지 확인
        assert process is not None, "Generator가 생성되지 않았습니다"
        
        # SimPy 환경에서 실행
        env.process(process)
        env.run()
        
        # TransportProcess의 process_logic이 호출되었는지 확인
        mock_transport_process.process_logic.assert_called_once()
        call_args = mock_transport_process.process_logic.call_args[0][0]
        
        # input_data 검증
        assert 'resource_manager' in call_args, "resource_manager가 input_data에 없습니다"
        assert 'original_allocation_id' in call_args, "original_allocation_id가 input_data에 없습니다"
        assert 'requester_id' in call_args, "requester_id가 input_data에 없습니다"
        assert call_args['resource_manager'] == mock_resource_manager, "resource_manager가 올바르지 않습니다"
        assert call_args['original_allocation_id'] == "test_material_auto_transport", "original_allocation_id가 올바르지 않습니다"
        assert call_args['requester_id'] == "test_material_supply_manager", "requester_id가 올바르지 않습니다"
        
        print("✅ 기본 _execute_auto_transport 테스트 통과")
        return True
        
    except Exception as e:
        print(f"❌ 기본 _execute_auto_transport 테스트 실패: {e}")
        traceback.print_exc()
        return False


def test_execute_auto_transport_no_transport_process():
    """auto_created_transport_process가 None인 경우 테스트"""
    print("\n=== auto_created_transport_process가 None인 경우 테스트 ===")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # Mock ResourceManager 생성
        mock_resource_manager = Mock()
        
        # Mock target_buffer 생성
        mock_target_buffer = Mock()
        
        # MaterialSupplyManager 인스턴스 생성
        supply_manager = MaterialSupplyManager(
            env=env,
            resource_name="test_material",
            target_buffer=mock_target_buffer,
            supply_time=1.0,
            transport_time=2.0,
            initial_inventory_count=10,
            resource_manager=mock_resource_manager
        )
        
        # auto_created_transport_process를 None으로 설정
        supply_manager.auto_created_transport_process = None
        
        # ValueError가 발생하는지 확인
        try:
            list(supply_manager._execute_auto_transport(5))
            assert False, "ValueError가 발생해야 합니다"
        except ValueError as e:
            assert "자동 생성된 TransportProcess가 없습니다" in str(e), f"예상된 에러 메시지가 아닙니다: {e}"
        
        print("✅ auto_created_transport_process가 None인 경우 테스트 통과")
        return True
        
    except Exception as e:
        print(f"❌ auto_created_transport_process가 None인 경우 테스트 실패: {e}")
        traceback.print_exc()
        return False


def test_execute_auto_transport_with_different_quantities():
    """다양한 수량으로 _execute_auto_transport 테스트"""
    print("\n=== 다양한 수량으로 _execute_auto_transport 테스트 ===")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # Mock ResourceManager 생성
        mock_resource_manager = Mock()
        mock_resource_manager._notify_transport_completion = Mock()
        
        # Mock target_buffer 생성
        mock_target_buffer = Mock()
        mock_target_buffer.put = Mock(return_value=simpy.Event(env))
        
        # MaterialSupplyManager 인스턴스 생성
        supply_manager = MaterialSupplyManager(
            env=env,
            resource_name="test_material",
            target_buffer=mock_target_buffer,
            supply_time=1.0,
            transport_time=2.0,
            initial_inventory_count=10,
            resource_manager=mock_resource_manager
        )
        
        # Mock TransportProcess 생성
        mock_transport_process = Mock()
        mock_transport_process.process_logic = Mock(return_value=iter([]))
        
        # auto_created_transport_process 설정
        supply_manager.auto_created_transport_process = mock_transport_process
        
        # 다양한 수량으로 테스트
        test_quantities = [1, 5, 10, 0]
        
        for quantity in test_quantities:
            # Mock 초기화
            mock_transport_process.reset_mock()
            
            # _execute_auto_transport 실행
            process = supply_manager._execute_auto_transport(quantity)
            
            # SimPy 환경에서 실행
            env.process(process)
            env.run()
            
            # TransportProcess가 호출되었는지 확인
            mock_transport_process.process_logic.assert_called_once()
            
            print(f"  수량 {quantity}: 통과")
        
        print("✅ 다양한 수량으로 _execute_auto_transport 테스트 통과")
        return True
        
    except Exception as e:
        print(f"❌ 다양한 수량으로 _execute_auto_transport 테스트 실패: {e}")
        traceback.print_exc()
        return False


def run_all_tests():
    """모든 테스트 실행"""
    print("=" * 60)
    print("_execute_auto_transport 메서드 테스트 시작")
    print("=" * 60)
    
    tests = [
        test_execute_auto_transport_basic,
        test_execute_auto_transport_no_transport_process,
        test_execute_auto_transport_with_different_quantities
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        if test_func():
            passed += 1
    
    print("\n" + "=" * 60)
    print(f"테스트 결과: {passed}/{total}개 테스트 통과")
    print("=" * 60)
    
    return passed == total


if __name__ == "__main__":
    from unittest.mock import Mock
    success = run_all_tests()
    sys.exit(0 if success else 1)
