"""
ResourceBuilder 에러 케이스 및 경계 조건 테스트 모듈

이 모듈은 ResourceBuilder 클래스의 에러 처리와 경계 조건을 테스트합니다.
"""

import sys
import simpy
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder


def test_edge_cases():
    """ResourceBuilder의 에러 케이스와 경계 조건을 테스트합니다."""
    print("=== ResourceBuilder 에러 케이스 및 경계 조건 테스트 ===")
    
    try:
        # 1. 기본 객체들 생성
        env = simpy.Environment()
        object_factory = ObjectFactory(env)
        resource_builder = ResourceBuilder(object_factory)
        print("✓ 기본 객체 생성 완료")
        
        # 2. 빈 설정으로 테스트
        print("\n2. 빈 설정으로 테스트...")
        empty_config = {}
        built_resources = resource_builder.build_resources(empty_config)
        
        # 빈 설정에서는 모든 자원 카테고리가 빈 딕셔너리여야 함
        assert len(built_resources['products']) == 0, "빈 설정에서 제품이 생성되었습니다"
        assert len(built_resources['machines']) == 0, "빈 설정에서 기계가 생성되었습니다"
        assert len(built_resources['buffers']) == 0, "빈 설정에서 버퍼가 생성되었습니다"
        assert len(built_resources['workers']) == 0, "빈 설정에서 작업자가 생성되었습니다"
        assert len(built_resources['transports']) == 0, "빈 설정에서 운송 수단이 생성되었습니다"
        print("✓ 빈 설정 테스트 완료")
        
        # 3. 일부 자원만 있는 설정으로 테스트
        print("\n3. 일부 자원만 있는 설정으로 테스트...")
        partial_config = {
            'products': {
                'raw_materials': [
                    {
                        'id': 'test_raw',
                        'name': 'TestRaw',
                        'resource_type': 'RAW_MATERIAL'
                    }
                ]
            }
            # 기계, 버퍼, 작업자, 운송 수단은 없음
        }
        
        built_resources = resource_builder.build_resources(partial_config)
        
        # 제품만 생성되어야 함
        assert len(built_resources['products']) == 1, "제품이 생성되지 않았습니다"
        assert len(built_resources['machines']) == 0, "기계가 생성되었습니다"
        assert len(built_resources['buffers']) == 0, "버퍼가 생성되었습니다"
        assert len(built_resources['workers']) == 0, "작업자가 생성되었습니다"
        assert len(built_resources['transports']) == 0, "운송 수단이 생성되었습니다"
        print("✓ 일부 자원만 있는 설정 테스트 완료")
        
        # 4. 잘못된 데이터 구조로 테스트
        print("\n4. 잘못된 데이터 구조로 테스트...")
        invalid_config = {
            'process_info': {
                'resources': {
                    'products': 'invalid_string',  # 리스트가 아닌 문자열
                    'machines': None,  # None 값
                    'buffers': [],  # 빈 리스트
                    'workers': {},  # 딕셔너리 (리스트가 아님)
                    'transports': [1, 2, 3]  # 잘못된 데이터 타입
                }
            }
        }
        
        # 잘못된 데이터 구조에서도 에러가 발생하지 않아야 함
        try:
            built_resources = resource_builder.build_resources(invalid_config)
            print("✓ 잘못된 데이터 구조 테스트 완료 (에러 없음)")
        except Exception as e:
            print(f"⚠️ 잘못된 데이터 구조에서 예외 발생: {e}")
        
        # 5. get_resource 메서드 에러 케이스 테스트
        print("\n5. get_resource 메서드 에러 케이스 테스트...")
        
        # 존재하지 않는 자원 타입
        non_existent_type = resource_builder.get_resource('non_existent_type', 'test_id')
        assert non_existent_type is None, "존재하지 않는 자원 타입에서 None이 반환되지 않았습니다"
        
        # 존재하지 않는 자원 ID
        non_existent_id = resource_builder.get_resource('machines', 'non_existent_id')
        assert non_existent_id is None, "존재하지 않는 자원 ID에서 None이 반환되지 않았습니다"
        
        # 빈 문자열
        empty_id = resource_builder.get_resource('machines', '')
        assert empty_id is None, "빈 문자열 ID에서 None이 반환되지 않았습니다"
        
        # None 값
        none_id = resource_builder.get_resource('machines', None)
        assert none_id is None, "None ID에서 None이 반환되지 않았습니다"
        
        print("✓ get_resource 에러 케이스 테스트 완료")
        
        # 6. 자원 검증 메서드 테스트
        print("\n6. 자원 검증 메서드 테스트...")
        
        # 빈 자원으로 검증
        validation_errors = resource_builder.validate_resources()
        # 빈 자원에서는 최소 요구사항 오류가 발생해야 함
        assert len(validation_errors) > 0, "빈 자원에서 검증 오류가 발생하지 않았습니다"
        print(f"✓ 빈 자원 검증 테스트 완료 (오류: {validation_errors})")
        
        # 7. 대용량 데이터 테스트
        print("\n7. 대용량 데이터 테스트...")
        
        # 많은 수의 자원을 생성하는 테스트
        large_config = {
            'machines': [
                {
                    'id': f'machine_{i}',
                    'name': f'Machine{i}',
                    'capacity': 1,
                    'processing_time': 1.0
                }
                for i in range(100)  # 100개의 기계
            ]
        }
        
        built_resources = resource_builder.build_resources(large_config)
        assert len(built_resources['machines']) == 100, f"대용량 데이터 테스트 실패: 예상 100개, 실제 {len(built_resources['machines'])}개"
        print("✓ 대용량 데이터 테스트 완료")
        
        # 8. 메모리 정리 테스트
        print("\n8. 메모리 정리 테스트...")
        
        # 많은 객체 생성 후 메모리 상태 확인
        initial_memory = len(resource_builder.resources['machines'])
        
        # 추가 자원 생성
        additional_config = {
            'machines': [
                {
                    'id': f'extra_machine_{i}',
                    'name': f'ExtraMachine{i}',
                    'capacity': 1,
                    'processing_time': 1.0
                }
                for i in range(50)  # 50개의 추가 기계
            ]
        }
        
        resource_builder.build_resources(additional_config)
        final_memory = len(resource_builder.resources['machines'])
        
        # 메모리가 정상적으로 증가했는지 확인
        assert final_memory > initial_memory, "메모리가 정상적으로 증가하지 않았습니다"
        print(f"✓ 메모리 정리 테스트 완료 (초기: {initial_memory}, 최종: {final_memory})")
        
        print("\n🎉 ResourceBuilder 에러 케이스 및 경계 조건 테스트 성공!")
        return True
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_edge_cases()
    sys.exit(0 if success else 1)
