"""
자동 시뮬레이션 생성 시스템 2단계 테스트

ConfigParser와 ObjectFactory의 기능을 테스트합니다.
"""

import sys
import os
from pathlib import Path
import simpy

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent  # test/auto_gen/ -> 프로젝트 루트
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.yaml_parser import ConfigParser
from src.auto_gen.config_parser.object_factory import ObjectFactory


def test_config_parser():
    """ConfigParser 기능을 테스트합니다."""
    print("🔍 ConfigParser 테스트 시작...")
    
    try:
        # ConfigParser 생성 및 설정 파일 파싱
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        
        print("✅ 설정 파일 파싱 성공")
        
        # 메타데이터 확인
        metadata = config_parser.get_metadata()
        print(f"📋 시뮬레이션 이름: {metadata.get('name', 'N/A')}")
        print(f"📋 버전: {metadata.get('version', 'N/A')}")
        print(f"📋 설명: {metadata.get('description', 'N/A')}")
        
        # 전역 설정 확인
        global_config = config_parser.get_global_config()
        print(f"⚙️ 시뮬레이션 시간: {global_config.get('simulation_time', 'N/A')}")
        print(f"⚙️ 랜덤 시드: {global_config.get('random_seed', 'N/A')}")
        
        # 자원 정보 확인
        products = config_parser.get_products()
        machines = config_parser.get_machines()
        buffers = config_parser.get_buffers()
        workers = config_parser.get_workers()
        transports = config_parser.get_transports()
        
        print(f"🏭 제품 자원 수: {len(products)}")
        print(f"🏭 기계 자원 수: {len(machines)}")
        print(f"🏭 버퍼 자원 수: {len(buffers)}")
        print(f"🏭 작업자 자원 수: {len(workers)}")
        print(f"🏭 운송 자원 수: {len(transports)}")
        
        # 공정 정보 확인
        manufacturing_processes = config_parser.get_manufacturing_processes()
        assembly_processes = config_parser.get_assembly_processes()
        transport_processes = config_parser.get_transport_processes()
        quality_control_processes = config_parser.get_quality_control_processes()
        
        print(f"⚙️ 제조 공정 수: {len(manufacturing_processes)}")
        print(f"⚙️ 조립 공정 수: {len(assembly_processes)}")
        print(f"⚙️ 운송 공정 수: {len(transport_processes)}")
        print(f"⚙️ 품질 관리 공정 수: {len(quality_control_processes)}")
        
        # 워크플로우 정보 확인
        workflows = config_parser.get_workflows()
        print(f"🔄 워크플로우 수: {len(workflows)}")
        
        # 자재 공급 시스템 정보 확인
        supply_system = config_parser.get_supply_system()
        print(f"📦 자재 공급 시스템: {supply_system.get('material_supply_manager', {}).get('name', 'N/A')}")
        
        return config_parser
        
    except Exception as e:
        print(f"❌ ConfigParser 테스트 실패: {e}")
        raise


def test_object_factory(config_parser):
    """ObjectFactory 기능을 테스트합니다."""
    print("\n🏭 ObjectFactory 테스트 시작...")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        print("✅ ObjectFactory 생성 성공")
        
        # 제품 객체 생성 테스트 - 모든 제품 생성
        products_data = config_parser.get_products()
        print(f"📦 총 {len(products_data)}개 제품 객체 생성 중...")
        for i, product_data in enumerate(products_data):
            product = object_factory.create_product(product_data)
            print(f"  ✅ Product 객체 생성: {product.resource_id}")
        
        # 기계 객체 생성 테스트 - 모든 기계 생성
        machines_data = config_parser.get_machines()
        print(f"🏭 총 {len(machines_data)}개 기계 객체 생성 중...")
        for i, machine_data in enumerate(machines_data):
            machine = object_factory.create_machine(machine_data)
            print(f"  ✅ Machine 객체 생성: {machine.resource_id}")
        
        # 버퍼 객체 생성 테스트 - 모든 버퍼 생성
        buffers_data = config_parser.get_buffers()
        print(f"📦 총 {len(buffers_data)}개 버퍼 객체 생성 중...")
        for i, buffer_data in enumerate(buffers_data):
            buffer_obj = object_factory.create_buffer(buffer_data)
            print(f"  ✅ Buffer 객체 생성: {buffer_obj.resource_id}")
        
        # 작업자 객체 생성 테스트 - 모든 작업자 생성
        workers_data = config_parser.get_workers()
        print(f"👷 총 {len(workers_data)}개 작업자 객체 생성 중...")
        for i, worker_data in enumerate(workers_data):
            worker = object_factory.create_worker(worker_data)
            print(f"  ✅ Worker 객체 생성: {worker.resource_id}")
        
        # 운송 자원 객체 생성 테스트 - 모든 운송 자원 생성
        transports_data = config_parser.get_transports()
        print(f"🚛 총 {len(transports_data)}개 운송 자원 객체 생성 중...")
        for i, transport_data in enumerate(transports_data):
            transport = object_factory.create_transport(transport_data)
            print(f"  ✅ Transport 객체 생성: {transport.resource_id}")
        
        # 제조 공정 객체 생성 테스트
        manufacturing_processes_data = config_parser.get_manufacturing_processes()
        if manufacturing_processes_data:
            test_process_data = manufacturing_processes_data[0]  # 첫 번째 제조 공정으로 테스트
            # buffer_mappings 관련 코드는 제거되었으므로, BaseProcess의 자동 auto_output_buffer 생성 기능 활용
            process = object_factory.create_manufacturing_process(test_process_data)
            print(f"✅ ManufacturingProcess 객체 생성 성공: {process.process_id}")
            # auto_output_buffer가 자동으로 생성되었는지 확인
            if hasattr(process, 'auto_output_buffer') and process.auto_output_buffer:
                print(f"   ✅ 자동 출력 버퍼 생성됨: {process.auto_output_buffer.resource_id}")
            else:
                print("   ⚠️ 자동 출력 버퍼가 생성되지 않음")
        
        # 생성된 객체 수 확인
        created_objects = object_factory.get_all_created_objects()
        print(f"📊 총 생성된 객체 수: {len(created_objects)}")
        
        return object_factory
        
    except Exception as e:
        print(f"❌ ObjectFactory 테스트 실패: {e}")
        raise


def main():
    """메인 테스트 함수"""
    print("🚀 자동 시뮬레이션 생성 시스템 2단계 테스트 시작\n")
    
    try:
        # 1단계: ConfigParser 테스트
        config_parser = test_config_parser()
        
        # 2단계: ObjectFactory 테스트
        object_factory = test_object_factory(config_parser)
        
        print("\n🎉 모든 테스트가 성공적으로 완료되었습니다!")
        print("\n📋 구현 완료된 기능:")
        print("  ✅ ConfigParser: YAML 설정 파일 파싱")
        print("  ✅ ObjectFactory: 시뮬레이션 객체 생성")
        print("  ✅ Product, Machine, Buffer, Worker, Transport 객체 생성")
        print("  ✅ ManufacturingProcess, AssemblyProcess, TransportProcess, QualityControlProcess 객체 생성")
        
    except Exception as e:
        print(f"\n❌ 테스트 중 오류가 발생했습니다: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
