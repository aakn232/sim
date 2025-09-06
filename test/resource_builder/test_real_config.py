"""
ResourceBuilder 실제 config.yaml 테스트 모듈

이 모듈은 실제 config.yaml 파일의 일부를 사용하여 ResourceBuilder를 테스트합니다.
"""

import sys
import simpy
import yaml
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder


def test_with_real_config_section():
    """실제 config.yaml의 일부를 사용하여 ResourceBuilder를 테스트합니다."""
    print("=== 실제 config.yaml 일부를 사용한 ResourceBuilder 테스트 ===")
    
    try:
        # 1. config.yaml에서 특정 섹션만 로드
        print("1. config.yaml에서 자원 섹션 로드...")
        config_path = project_root / 'config.yaml'
        
        if not config_path.exists():
            print("   ❌ config.yaml 파일을 찾을 수 없습니다.")
            return False
            
        with open(config_path, 'r', encoding='utf-8') as f:
            full_config = yaml.safe_load(f)
        
        # 자원 섹션만 추출
        if 'process_info' in full_config and 'resources' in full_config['process_info']:
            resources_config = full_config['process_info']['resources']
            print("   ✓ 자원 섹션 로드 완료")
        else:
            print("   ❌ config.yaml에서 자원 섹션을 찾을 수 없습니다.")
            return False
        
        # 2. SimPy 환경 및 ObjectFactory 생성
        print("2. SimPy 환경 및 ObjectFactory 생성...")
        env = simpy.Environment()
        object_factory = ObjectFactory(env)
        print("   ✓ SimPy 환경 및 ObjectFactory 생성 완료")
        
        # 3. ResourceBuilder 생성 및 실행
        print("3. ResourceBuilder 생성 및 실행...")
        resource_builder = ResourceBuilder(object_factory)
        
        # 자원 섹션만 포함하는 테스트 설정 생성
        test_config = {
            'process_info': {
                'resources': resources_config
            }
        }
        
        built_resources = resource_builder.build_resources(test_config)
        print("   ✓ ResourceBuilder 실행 완료")
        
        # 4. 빌드된 자원 통계 출력
        print("\n--- 빌드된 자원 통계 ---")
        print(f"제품: {len(built_resources['products'])}개")
        print(f"기계: {len(built_resources['machines'])}개")
        print(f"버퍼: {len(built_resources['buffers'])}개")
        print(f"작업자: {len(built_resources['workers'])}개")
        print(f"운송 수단: {len(built_resources['transports'])}개")
        
        # 5. 제품 타입별 상세 통계
        products = built_resources['products']
        if products:
            print("\n--- 제품 타입별 통계 ---")
            
            # 제품 타입별로 분류
            raw_materials = []
            semi_finished = []
            finished_products = []
            
            for product in products.values():
                if hasattr(product, 'resource_type'):
                    if product.resource_type.name == 'RAW_MATERIAL':
                        raw_materials.append(product)
                    elif product.resource_type.name == 'SEMI_FINISHED':
                        semi_finished.append(product)
                    elif product.resource_type.name == 'FINISHED_PRODUCT':
                        finished_products.append(product)
            
            print(f"원재료: {len(raw_materials)}개")
            if raw_materials:
                print("  - 예시:", [p.resource_name for p in raw_materials[:3]])
            
            print(f"중간제품: {len(semi_finished)}개")
            if semi_finished:
                print("  - 예시:", [p.resource_name for p in semi_finished[:3]])
            
            print(f"완성품: {len(finished_products)}개")
            if finished_products:
                print("  - 예시:", [p.resource_name for p in finished_products[:3]])
        
        # 6. 기계 정보 출력
        machines = built_resources['machines']
        if machines:
            print("\n--- 기계 정보 ---")
            for machine_id, machine in list(machines.items())[:5]:  # 처음 5개만 출력
                print(f"  {machine_id}: {machine.resource_name} (용량: {machine.capacity}, 처리시간: {machine.processing_time})")
            if len(machines) > 5:
                print(f"  ... 및 {len(machines) - 5}개 더")
        
        # 7. 버퍼 정보 출력
        buffers = built_resources['buffers']
        if buffers:
            print("\n--- 버퍼 정보 ---")
            for buffer_id, buffer in list(buffers.items())[:5]:  # 처음 5개만 출력
                print(f"  {buffer_id}: {buffer.resource_name} (용량: {buffer.capacity}, 타입: {buffer.buffer_type})")
            if len(buffers) > 5:
                print(f"  ... 및 {len(buffers) - 5}개 더")
        
        # 8. 작업자 정보 출력
        workers = built_resources['workers']
        if workers:
            print("\n--- 작업자 정보 ---")
            for worker_id, worker in list(workers.items())[:5]:  # 처음 5개만 출력
                print(f"  {worker_id}: {worker.resource_name}")
            if len(workers) > 5:
                print(f"  ... 및 {len(workers) - 5}개 더")
        
        # 9. 운송 수단 정보 출력
        transports = built_resources['transports']
        if transports:
            print("\n--- 운송 수단 정보 ---")
            for transport_id, transport in list(transports.items())[:5]:  # 처음 5개만 출력
                print(f"  {transport_id}: {transport.resource_name} (용량: {transport.capacity}, 속도: {transport.transport_speed})")
            if len(transports) > 5:
                print(f"  ... 및 {len(transports) - 5}개 더")
        
        # 10. 자원 검증
        print("\n--- 자원 검증 ---")
        validation_errors = resource_builder.validate_resources()
        if validation_errors:
            print(f"⚠️ 자원 검증 경고: {validation_errors}")
        else:
            print("✓ 자원 검증 완료 (오류 없음)")
        
        # 11. 특정 자원 조회 테스트
        print("\n--- 특정 자원 조회 테스트 ---")
        if machines:
            first_machine_id = list(machines.keys())[0]
            retrieved_machine = resource_builder.get_resource('machines', first_machine_id)
            if retrieved_machine:
                print(f"✓ {first_machine_id} 기계 조회 성공: {retrieved_machine.resource_name}")
            else:
                print(f"❌ {first_machine_id} 기계 조회 실패")
        
        if products:
            first_product_id = list(products.keys())[0]
            retrieved_product = resource_builder.get_resource('products', first_product_id)
            if retrieved_product:
                print(f"✓ {first_product_id} 제품 조회 성공: {retrieved_product.resource_name}")
            else:
                print(f"❌ {first_product_id} 제품 조회 실패")
        
        print("\n=== 실제 config.yaml 테스트 완료! ===")
        return True
        
    except Exception as e:
        print(f"\n❌ 실제 config.yaml 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_with_real_config_section()
    sys.exit(0 if success else 1)
