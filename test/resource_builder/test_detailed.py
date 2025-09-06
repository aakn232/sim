"""
ResourceBuilder 상세 테스트 모듈

이 모듈은 ResourceBuilder 클래스의 다양한 기능을 상세하게 테스트합니다.
"""

import sys
import simpy
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder


def test_comprehensive_functionality():
    """ResourceBuilder의 포괄적인 기능을 테스트합니다."""
    print("=== ResourceBuilder 포괄적 기능 테스트 ===")
    
    try:
        # 1. 기본 객체들 생성
        env = simpy.Environment()
        object_factory = ObjectFactory(env)
        resource_builder = ResourceBuilder(object_factory)
        print("✓ 기본 객체 생성 완료")
        
        # 2. 포괄적인 테스트 데이터 생성
        test_config = {
            'process_info': {
                'resources': {
                    'products': {
                        'raw_materials': [
                            {
                                'id': 'R_SIDE_S',
                                'name': 'SidePanelSheet',
                                'resource_type': 'RAW_MATERIAL',
                                'display_name': '사이드 패널 시트',
                                'unit': 'piece',
                                'initial_quantity': 100
                            },
                            {
                                'id': 'R_BACK_S',
                                'name': 'BackSheet',
                                'resource_type': 'RAW_MATERIAL',
                                'display_name': '백 시트',
                                'unit': 'piece',
                                'initial_quantity': 100
                            }
                        ],
                        'semi_finished': [
                            {
                                'id': 'R_SIDE_P',
                                'name': 'SidePanel',
                                'resource_type': 'SEMI_FINISHED',
                                'display_name': '사이드 패널',
                                'unit': 'piece',
                                'initial_quantity': 50
                            }
                        ],
                        'finished_product': [
                            {
                                'id': 'R_COMPLETE',
                                'name': 'Complete_Refrigerator',
                                'resource_type': 'FINISHED_PRODUCT',
                                'display_name': '완성된 냉장고',
                                'unit': 'piece',
                                'initial_quantity': 10
                            }
                        ]
                    },
                    'machines': [
                        {
                            'id': 'M_CUTTING_1',
                            'name': 'CuttingMachine1',
                            'capacity': 2,
                            'processing_time': 3.0,
                            'failure_rate': 0.005,
                            'location': 'Line1'
                        },
                        {
                            'id': 'M_BENDING_1',
                            'name': 'BendingMachine1',
                            'capacity': 1,
                            'processing_time': 2.5,
                            'failure_rate': 0.003,
                            'location': 'Line1'
                        }
                    ],
                    'buffers': [
                        {
                            'id': 'B_INPUT_1',
                            'name': 'InputBuffer1',
                            'buffer_type': 'INPUT',
                            'capacity': 500,
                            'location': 'Line1'
                        },
                        {
                            'id': 'B_OUTPUT_1',
                            'name': 'OutputBuffer1',
                            'buffer_type': 'OUTPUT',
                            'capacity': 300,
                            'location': 'Line1'
                        }
                    ],
                    'workers': [
                        {
                            'id': 'W_OPERATOR_1',
                            'name': 'Operator1',
                            'skill_level': 'expert',
                            'efficiency': 0.95,
                            'work_hours': 8.0,
                            'location': 'Line1'
                        },
                        {
                            'id': 'W_SUPERVISOR_1',
                            'name': 'Supervisor1',
                            'skill_level': 'senior',
                            'efficiency': 0.98,
                            'work_hours': 8.0,
                            'location': 'Line1'
                        }
                    ],
                    'transports': [
                        {
                            'id': 'T_AGV_1',
                            'name': 'AGV1',
                            'capacity': 10,
                            'speed': 2.5,
                            'transport_type': 'AGV',
                            'location': 'Line1'
                        }
                    ]
                }
            }
        }
        
        # 3. 자원 빌드 실행
        print("✓ 테스트 데이터 생성 완료")
        built_resources = resource_builder.build_resources(test_config)
        print("✓ 자원 빌드 완료")
        
        # 4. 상세 검증
        print("\n--- 자원 생성 결과 검증 ---")
        
        # 제품 검증
        products = built_resources['products']
        print(f"제품: {len(products)}개 생성됨")
        assert len(products) == 4, f"제품 개수 오류: 예상 4개, 실제 {len(products)}개"
        
        # 제품 타입별 검증
        raw_materials = [p for p in products.values() if p.resource_type.name == 'RAW_MATERIAL']
        semi_finished = [p for p in products.values() if p.resource_type.name == 'SEMI_FINISHED']
        finished_products = [p for p in products.values() if p.resource_type.name == 'FINISHED_PRODUCT']
        
        print(f"  - 원재료: {len(raw_materials)}개")
        print(f"  - 중간제품: {len(semi_finished)}개")
        print(f"  - 완성품: {len(finished_products)}개")
        
        # 기계 검증
        machines = built_resources['machines']
        print(f"기계: {len(machines)}개 생성됨")
        assert len(machines) == 2, f"기계 개수 오류: 예상 2개, 실제 {len(machines)}개"
        
        # 버퍼 검증
        buffers = built_resources['buffers']
        print(f"버퍼: {len(buffers)}개 생성됨")
        assert len(buffers) == 2, f"버퍼 개수 오류: 예상 2개, 실제 {len(buffers)}개"
        
        # 작업자 검증
        workers = built_resources['workers']
        print(f"작업자: {len(workers)}개 생성됨")
        assert len(workers) == 2, f"작업자 개수 오류: 예상 2개, 실제 {len(workers)}개"
        
        # 운송 수단 검증
        transports = built_resources['transports']
        print(f"운송 수단: {len(transports)}개 생성됨")
        assert len(transports) == 1, f"운송 수단 개수 오류: 예상 1개, 실제 {len(transports)}개"
        
        # 5. 개별 자원 속성 검증
        print("\n--- 개별 자원 속성 검증 ---")
        
        # 제품 속성 검증
        side_sheet = products['R_SIDE_S']
        assert side_sheet.resource_name == 'SidePanelSheet', f"제품 이름 오류: {side_sheet.resource_name}"
        assert side_sheet.resource_type.name == 'RAW_MATERIAL', f"제품 타입 오류: {side_sheet.resource_type.name}"
        print("✓ 제품 속성 검증 완료")
        
        # 기계 속성 검증
        cutting_machine = machines['M_CUTTING_1']
        assert cutting_machine.resource_name == 'CuttingMachine1', f"기계 이름 오류: {cutting_machine.resource_name}"
        assert cutting_machine.capacity == 2, f"기계 용량 오류: {cutting_machine.capacity}"
        assert cutting_machine.processing_time == 3.0, f"기계 처리시간 오류: {cutting_machine.processing_time}"
        print("✓ 기계 속성 검증 완료")
        
        # 버퍼 속성 검증
        input_buffer = buffers['B_INPUT_1']
        assert input_buffer.resource_name == 'InputBuffer1', f"버퍼 이름 오류: {input_buffer.resource_name}"
        assert input_buffer.capacity == 500, f"버퍼 용량 오류: {input_buffer.capacity}"
        print("✓ 버퍼 속성 검증 완료")
        
        # 작업자 속성 검증
        operator = workers['W_OPERATOR_1']
        assert operator.resource_name == 'Operator1', f"작업자 이름 오류: {operator.resource_name}"
        print("✓ 작업자 속성 검증 완료")
        
        # 운송 수단 속성 검증
        agv = transports['T_AGV_1']
        assert agv.resource_name == 'AGV1', f"운송 수단 이름 오류: {agv.resource_name}"
        assert agv.capacity == 10, f"운송 수단 용량 오류: {agv.capacity}"
        print("✓ 운송 수단 속성 검증 완료")
        
        # 6. 메서드 기능 검증
        print("\n--- 메서드 기능 검증 ---")
        
        # get_resource 메서드 테스트
        retrieved_machine = resource_builder.get_resource('machines', 'M_CUTTING_1')
        assert retrieved_machine is not None, "get_resource가 None을 반환했습니다"
        assert retrieved_machine.resource_id == 'M_CUTTING_1', "get_resource가 잘못된 자원을 반환했습니다"
        print("✓ get_resource 메서드 검증 완료")
        
        # 존재하지 않는 자원 조회 테스트
        non_existent = resource_builder.get_resource('machines', 'NON_EXISTENT')
        assert non_existent is None, "존재하지 않는 자원 조회 시 None이 반환되지 않았습니다"
        print("✓ 존재하지 않는 자원 조회 검증 완료")
        
        # get_all_resources 메서드 테스트
        all_resources = resource_builder.get_all_resources()
        assert all_resources == built_resources, "get_all_resources가 예상과 다른 결과를 반환했습니다"
        print("✓ get_all_resources 메서드 검증 완료")
        
        # 7. 자원 검증 메서드 테스트
        print("\n--- 자원 검증 메서드 테스트 ---")
        validation_errors = resource_builder.validate_resources()
        if validation_errors:
            print(f"⚠️ 자원 검증 경고: {validation_errors}")
        else:
            print("✓ 자원 검증 완료 (오류 없음)")
        
        print("\n🎉 ResourceBuilder 포괄적 기능 테스트 성공!")
        return True
        
    except Exception as e:
        print(f"\n❌ 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_comprehensive_functionality()
    sys.exit(0 if success else 1)
