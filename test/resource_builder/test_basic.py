"""
ResourceBuilder 간단 테스트 모듈

이 모듈은 ResourceBuilder 클래스의 기본 기능만을 빠르게 테스트합니다.
"""

import sys
import simpy
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder


def test_basic_functionality():
    """ResourceBuilder의 기본 기능을 간단하게 테스트합니다."""
    print("=== ResourceBuilder 기본 기능 테스트 ===")
    
    try:
        # 1. 기본 객체들 생성
        env = simpy.Environment()
        object_factory = ObjectFactory(env)
        resource_builder = ResourceBuilder(object_factory)
        print("✓ 기본 객체 생성 완료")
        
        # 2. 간단한 테스트 데이터로 자원 빌드
        test_config = {
            'products': {
                'raw_materials': [
                    {
                        'id': 'test_raw',
                        'name': 'TestRaw',
                        'resource_type': 'RAW_MATERIAL'
                    }
                ]
            },
            'machines': [
                {
                    'id': 'test_machine',
                    'name': 'TestMachine',
                    'capacity': 1,
                    'processing_time': 1.0
                }
            ]
        }
        
        # 3. 자원 빌드 실행
        built_resources = resource_builder.build_resources(test_config)
        print("✓ 자원 빌드 완료")
        
        # 4. 기본 검증
        assert len(built_resources['products']) == 1, "제품이 생성되지 않았습니다"
        assert len(built_resources['machines']) == 1, "기계가 생성되지 않았습니다"
        print("✓ 기본 검증 완료")
        
        # 5. 메서드 테스트
        machine = resource_builder.get_resource('machines', 'test_machine')
        assert machine is not None, "get_resource가 작동하지 않습니다"
        print("✓ 메서드 테스트 완료")
        
        print("\n🎉 ResourceBuilder 기본 기능 테스트 성공!")
        return True
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_basic_functionality()
    sys.exit(0 if success else 1)
