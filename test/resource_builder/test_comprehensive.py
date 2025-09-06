"""
ResourceBuilder 테스트 모듈

이 모듈은 ResourceBuilder 클래스의 정상 작동을 확인합니다.
"""

import sys
import os
import simpy
import yaml
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder


def test_resource_builder():
    """ResourceBuilder의 기본 기능을 테스트합니다."""
    print("=== ResourceBuilder 테스트 시작 ===")
    
    try:
        # 1. SimPy 환경 생성
        print("1. SimPy 환경 생성...")
        env = simpy.Environment()
        print("   ✓ SimPy 환경 생성 완료")
        
        # 2. ObjectFactory 생성
        print("2. ObjectFactory 생성...")
        object_factory = ObjectFactory(env)
        print("   ✓ ObjectFactory 생성 완료")
        
        # 3. ResourceBuilder 생성
        print("3. ResourceBuilder 생성...")
        resource_builder = ResourceBuilder(object_factory)
        print("   ✓ ResourceBuilder 생성 완료")
        
        # 4. 테스트용 설정 데이터 생성
        print("4. 테스트용 설정 데이터 생성...")
        test_config = {
            'process_info': {
                'resources': {
                    'products': {
                        'raw_materials': [
                            {
                                'id': 'test_raw_1',
                                'name': 'TestRawMaterial1',
                                'resource_type': 'RAW_MATERIAL',
                                'display_name': '테스트 원재료 1',
                                'unit': 'piece',
                                'initial_quantity': 100
                            }
                        ],
                        'semi_finished': [
                            {
                                'id': 'test_semi_1',
                                'name': 'TestSemiFinished1',
                                'resource_type': 'SEMI_FINISHED',
                                'display_name': '테스트 중간제품 1',
                                'unit': 'piece',
                                'initial_quantity': 50
                            }
                        ]
                    },
                    'machines': [
                        {
                            'id': 'test_machine_1',
                            'name': 'TestMachine1',
                            'capacity': 2,
                            'processing_time': 5.0,
                            'failure_rate': 0.01,
                            'location': 'Line1'
                        }
                    ],
                    'buffers': [
                        {
                            'id': 'test_buffer_1',
                            'name': 'TestBuffer1',
                            'buffer_type': 'INTERMEDIATE',
                            'capacity': 200,
                            'location': 'Line1'
                        }
                    ],
                    'workers': [
                        {
                            'id': 'test_worker_1',
                            'name': 'TestWorker1',
                            'skill_level': 'expert',
                            'efficiency': 0.95,
                            'work_hours': 8.0,
                            'location': 'Line1'
                        }
                    ],
                    'transports': [
                        {
                            'id': 'test_transport_1',
                            'name': 'TestTransport1',
                            'capacity': 5,
                            'speed': 2.0,
                            'transport_type': 'AGV',
                            'location': 'Line1'
                        }
                    ]
                }
            }
        }
        print("   ✓ 테스트용 설정 데이터 생성 완료")
        
        # 5. 자원 빌드 실행
        print("5. 자원 빌드 실행...")
        built_resources = resource_builder.build_resources(test_config)
        print("   ✓ 자원 빌드 완료")
        
        # 6. 빌드된 자원 검증
        print("6. 빌드된 자원 검증...")
        
        # 제품 검증
        assert 'products' in built_resources, "제품 자원이 생성되지 않았습니다."
        assert len(built_resources['products']) == 2, f"제품 개수가 예상과 다릅니다. 예상: 2, 실제: {len(built_resources['products'])}"
        print("   ✓ 제품 자원 검증 완료")
        
        # 기계 검증
        assert 'machines' in built_resources, "기계 자원이 생성되지 않았습니다."
        assert len(built_resources['machines']) == 1, f"기계 개수가 예상과 다릅니다. 예상: 1, 실제: {len(built_resources['machines'])}"
        print("   ✓ 기계 자원 검증 완료")
        
        # 버퍼 검증
        assert 'buffers' in built_resources, "버퍼 자원이 생성되지 않았습니다."
        assert len(built_resources['buffers']) == 1, f"버퍼 개수가 예상과 다릅니다. 예상: 1, 실제: {len(built_resources['buffers'])}"
        print("   ✓ 버퍼 자원 검증 완료")
        
        # 작업자 검증
        assert 'workers' in built_resources, "작업자 자원이 생성되지 않았습니다."
        assert len(built_resources['workers']) == 1, f"작업자 개수가 예상과 다릅니다. 예상: 1, 실제: {len(built_resources['workers'])}"
        print("   ✓ 작업자 자원 검증 완료")
        
        # 운송 수단 검증
        assert 'transports' in built_resources, "운송 수단 자원이 생성되지 않았습니다."
        assert len(built_resources['transports']) == 1, f"운송 수단 개수가 예상과 다릅니다. 예상: 1, 실제: {len(built_resources['transports'])}"
        print("   ✓ 운송 수단 자원 검증 완료")
        
        # 7. 개별 자원 검증
        print("7. 개별 자원 상세 검증...")
        
        # 제품 상세 검증
        test_product = built_resources['products']['test_raw_1']
        assert test_product.resource_name == 'TestRawMaterial1', f"제품 이름이 일치하지 않습니다. 예상: TestRawMaterial1, 실제: {test_product.resource_name}"
        print("   ✓ 제품 상세 검증 완료")
        
        # 기계 상세 검증
        test_machine = built_resources['machines']['test_machine_1']
        assert test_machine.resource_name == 'TestMachine1', f"기계 이름이 일치하지 않습니다. 예상: TestMachine1, 실제: {test_machine.resource_name}"
        assert test_machine.capacity == 2, f"기계 용량이 일치하지 않습니다. 예상: 2, 실제: {test_machine.capacity}"
        print("   ✓ 기계 상세 검증 완료")
        
        # 버퍼 상세 검증
        test_buffer = built_resources['buffers']['test_buffer_1']
        assert test_buffer.resource_name == 'TestBuffer1', f"버퍼 이름이 일치하지 않습니다. 예상: TestBuffer1, 실제: {test_buffer.resource_name}"
        assert test_buffer.capacity == 200, f"버퍼 용량이 일치하지 않습니다. 예상: 200, 실제: {test_buffer.capacity}"
        print("   ✓ 버퍼 상세 검증 완료")
        
        # 작업자 상세 검증
        test_worker = built_resources['workers']['test_worker_1']
        assert test_worker.resource_name == 'TestWorker1', f"작업자 이름이 일치하지 않습니다. 예상: TestWorker1, 실제: {test_worker.resource_name}"
        print("   ✓ 작업자 상세 검증 완료")
        
        # 운송 수단 상세 검증
        test_transport = built_resources['transports']['test_transport_1']
        assert test_transport.resource_name == 'TestTransport1', f"운송 수단 이름이 일치하지 않습니다. 예상: TestTransport1, 실제: {test_transport.resource_name}"
        assert test_transport.capacity == 5, f"운송 수단 용량이 일치하지 않습니다. 예상: 5, 실제: {test_transport.capacity}"
        print("   ✓ 운송 수단 상세 검증 완료")
        
        # 8. 자원 검증 메서드 테스트
        print("8. 자원 검증 메서드 테스트...")
        validation_errors = resource_builder.validate_resources()
        assert len(validation_errors) == 0, f"자원 검증에서 오류가 발생했습니다: {validation_errors}"
        print("   ✓ 자원 검증 메서드 테스트 완료")
        
        # 9. get_resource 메서드 테스트
        print("9. get_resource 메서드 테스트...")
        retrieved_machine = resource_builder.get_resource('machines', 'test_machine_1')
        assert retrieved_machine is not None, "get_resource 메서드가 자원을 반환하지 않았습니다."
        assert retrieved_machine.resource_id == 'test_machine_1', "반환된 자원의 ID가 일치하지 않습니다."
        print("   ✓ get_resource 메서드 테스트 완료")
        
        # 10. get_all_resources 메서드 테스트
        print("10. get_all_resources 메서드 테스트...")
        all_resources = resource_builder.get_all_resources()
        assert all_resources == built_resources, "get_all_resources 메서드가 예상과 다른 결과를 반환했습니다."
        print("   ✓ get_all_resources 메서드 테스트 완료")
        
        print("\n=== 모든 테스트 통과! ResourceBuilder가 정상 작동합니다. ===")
        return True
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_real_config():
    """실제 config.yaml 파일을 사용하여 ResourceBuilder를 테스트합니다."""
    print("\n=== 실제 config.yaml을 사용한 ResourceBuilder 테스트 시작 ===")
    
    try:
        # 1. config.yaml 파일 로드
        print("1. config.yaml 파일 로드...")
        config_path = Path(__file__).parent.parent / 'config.yaml'
        
        if not config_path.exists():
            print("   ❌ config.yaml 파일을 찾을 수 없습니다.")
            return False
            
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        print("   ✓ config.yaml 파일 로드 완료")
        
        # 2. SimPy 환경 및 ObjectFactory 생성
        print("2. SimPy 환경 및 ObjectFactory 생성...")
        env = simpy.Environment()
        object_factory = ObjectFactory(env)
        print("   ✓ SimPy 환경 및 ObjectFactory 생성 완료")
        
        # 3. ResourceBuilder 생성 및 실행
        print("3. ResourceBuilder 생성 및 실행...")
        resource_builder = ResourceBuilder(object_factory)
        built_resources = resource_builder.build_resources(config_data)
        print("   ✓ ResourceBuilder 실행 완료")
        
        # 4. 빌드된 자원 통계 출력
        print("4. 빌드된 자원 통계:")
        print(f"   - 제품: {len(built_resources['products'])}개")
        print(f"   - 기계: {len(built_resources['machines'])}개")
        print(f"   - 버퍼: {len(built_resources['buffers'])}개")
        print(f"   - 작업자: {len(built_resources['workers'])}개")
        print(f"   - 운송 수단: {len(built_resources['transports'])}개")
        
        # 5. 자원 검증
        print("5. 자원 검증...")
        validation_errors = resource_builder.validate_resources()
        if validation_errors:
            print(f"   ⚠️ 자원 검증 경고: {validation_errors}")
        else:
            print("   ✓ 자원 검증 완료 (오류 없음)")
        
        print("\n=== 실제 config.yaml 테스트 완료! ===")
        return True
        
    except Exception as e:
        print(f"\n❌ 실제 config.yaml 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # 기본 테스트 실행
    success1 = test_resource_builder()
    
    # 실제 config.yaml 테스트 실행
    success2 = test_with_real_config()
    
    if success1 and success2:
        print("\n🎉 모든 테스트가 성공적으로 완료되었습니다!")
        sys.exit(0)
    else:
        print("\n💥 일부 테스트가 실패했습니다.")
        sys.exit(1)
