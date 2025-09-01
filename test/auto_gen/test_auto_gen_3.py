"""
자동 시뮬레이션 생성 시스템 3단계 테스트

ResourceBuilder, ProcessBuilder, FlowBuilder의 기능을 테스트합니다.
"""

import sys
import os
from pathlib import Path
import simpy

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser.yaml_parser import ConfigParser
from src.auto_gen.config_parser.object_factory import ObjectFactory
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder
from src.auto_gen.simulation_builder.process_builder import ProcessBuilder
from src.auto_gen.simulation_builder.flow_builder import FlowBuilder


def test_resource_builder(object_factory, config_data):
    """ResourceBuilder 기능을 테스트합니다."""
    print("🔧 ResourceBuilder 테스트 시작...")
    
    try:
        # ResourceBuilder 생성
        resource_builder = ResourceBuilder(object_factory)
        print("✅ ResourceBuilder 생성 성공")
        
        # 자원 빌드
        resources = resource_builder.build_resources(config_data)
        print("✅ 자원 빌드 완료")
        
        # 빌드된 자원 수 확인
        print(f"📊 빌드된 자원 요약:")
        print(f"  - 기계: {len(resources['machines'])}개")
        print(f"  - 버퍼: {len(resources['buffers'])}개")
        print(f"  - 제품: {len(resources['products'])}개")
        print(f"  - 작업자: {len(resources['workers'])}개")
        print(f"  - 운송수단: {len(resources['transports'])}개")
        
        # 자원 검증
        resource_errors = resource_builder.validate_resources()
        if resource_errors:
            print("⚠️ 자원 검증 경고:")
            for error in resource_errors:
                print(f"    - {error}")
        else:
            print("✅ 자원 검증 통과")
        
        # 특정 자원 조회 테스트
        if resources['machines']:
            first_machine_id = list(resources['machines'].keys())[0]
            machine = resource_builder.get_resource('machines', first_machine_id)
            print(f"✅ 자원 조회 테스트: {first_machine_id} -> {type(machine).__name__}")
        
        return resource_builder, resources
        
    except Exception as e:
        print(f"❌ ResourceBuilder 테스트 실패: {e}")
        raise


def test_process_builder(object_factory, config_data):
    """ProcessBuilder 기능을 테스트합니다."""
    print("\n⚙️ ProcessBuilder 테스트 시작...")
    
    try:
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        print("✅ ProcessBuilder 생성 성공")
        
        # 공정 빌드
        processes = process_builder.build_processes(config_data)
        print("✅ 공정 빌드 완료")
        
        # 빌드된 공정 수 확인
        print(f"📊 빌드된 공정 요약:")
        print(f"  - 제조공정: {len(processes['manufacturing'])}개")
        print(f"  - 조립공정: {len(processes['assembly'])}개")
        print(f"  - 품질관리공정: {len(processes['quality_control'])}개")
        print(f"  - 운송공정: {len(processes['transport'])}개")
        print(f"  - 공급관리: {len(processes['supply'])}개")
        
        # 공정 검증
        process_errors = process_builder.validate_processes()
        if process_errors:
            print("   ⚠️ 공정 검증 경고:")
            for error in process_errors:
                print(f"      - {error}")
        else:
            print("   ✅ 공정 검증 통과")
        
        # auto_output_buffer 자동 생성 확인
        print("   🔍 auto_output_buffer 자동 생성 확인...")
        auto_buffer_count = 0
        for process_type, process_list in processes.items():
            for process_id, process in process_list.items():
                if hasattr(process, 'auto_output_buffer') and process.auto_output_buffer:
                    auto_buffer_count += 1
        print(f"   ✅ {auto_buffer_count}개의 공정에서 auto_output_buffer 자동 생성됨")
        
        # 공정 카테고리별 그룹화 확인
        process_sequence = process_builder.get_processes_by_category()
        print(f"📋 공정 카테고리별 그룹화:")
        for seq_item in process_sequence:
            category = seq_item['category']
            process_list = seq_item['processes']
            print(f"    - {category}: {', '.join(process_list)}")
        
        # 특정 공정 조회 테스트
        if processes['manufacturing']:
            first_process_id = list(processes['manufacturing'].keys())[0]
            process = process_builder.get_process('manufacturing', first_process_id)
            print(f"✅ 공정 조회 테스트: {first_process_id} -> {type(process).__name__}")
        
        return process_builder, processes
        
    except Exception as e:
        print(f"❌ ProcessBuilder 테스트 실패: {e}")
        raise


def test_flow_builder(object_factory, config_data, resources, processes):
    """FlowBuilder 기능을 테스트합니다."""
    print("\n🔄 FlowBuilder 테스트 시작...")
    
    try:
        # FlowBuilder 생성
        flow_builder = FlowBuilder(object_factory)
        print("✅ FlowBuilder 생성 성공")
        
        # 공정 흐름 빌드
        flow_structure = flow_builder.build_flow(config_data, resources, processes)
        print("✅ 공정 흐름 빌드 완료")
        
        # 빌드된 흐름 구조 확인
        print(f"📊 빌드된 흐름 구조 요약:")
        print(f"  - 프로세스체인: {len(flow_structure['process_chains'])}개")
        print(f"  - 워크플로우: {len(flow_structure['workflows'])}개")
        print(f"  - 공급네트워크: {len(flow_structure['supply_network'])}개")
        
        # 흐름 검증
        flow_errors = flow_builder.validate_flow()
        if flow_errors:
            print("⚠️ 흐름 검증 경고:")
            for error in flow_errors:
                print(f"    - {error}")
        else:
            print("✅ 흐름 검증 통과")
        
        # 실행 순서 확인
        execution_order = flow_builder.get_execution_order()
        print(f"📋 실행 순서: {', '.join(execution_order)}")
        
        # 특정 프로세스체인 조회 테스트
        if flow_structure['process_chains']:
            first_chain_id = list(flow_structure['process_chains'].keys())[0]
            chain = flow_builder.get_process_chain(first_chain_id)
            print(f"✅ 프로세스체인 조회 테스트: {first_chain_id} -> {type(chain).__name__}")
        
        return flow_builder, flow_structure
        
    except Exception as e:
        print(f"❌ FlowBuilder 테스트 실패: {e}")
        raise


def test_integration(config_parser, object_factory, resource_builder, process_builder, flow_builder):
    """통합 테스트를 수행합니다."""
    print("\n🔗 통합 테스트 시작...")
    
    try:
        # 전체 시뮬레이션 구조 요약
        print("📊 전체 시뮬레이션 구조 요약:")
        
        # 자원 요약
        resources = resource_builder.get_all_resources()
        print(f"  🏭 자원:")
        print(f"    - 기계: {len(resources['machines'])}개")
        print(f"    - 버퍼: {len(resources['buffers'])}개")
        print(f"    - 제품: {len(resources['products'])}개")
        print(f"    - 작업자: {len(resources['workers'])}개")
        print(f"    - 운송수단: {len(resources['transports'])}개")
        
        # 공정 요약
        processes = process_builder.get_all_processes()
        print(f"  ⚙️ 공정:")
        print(f"    - 제조공정: {len(processes['manufacturing'])}개")
        print(f"    - 조립공정: {len(processes['assembly'])}개")
        print(f"    - 품질관리공정: {len(processes['quality_control'])}개")
        print(f"    - 운송공정: {len(processes['transport'])}개")
        print(f"    - 공급관리: {len(processes['supply'])}개")
        
        # 흐름 요약
        flow_structure = {
            'process_chains': flow_builder.process_chains,
            'workflows': flow_builder.workflows,
            'supply_network': flow_builder.supply_network
        }
        print(f"  🔄 흐름:")
        print(f"    - 프로세스체인: {len(flow_structure['process_chains'])}개")
        print(f"    - 워크플로우: {len(flow_structure['workflows'])}개")
        print(f"    - 공급네트워크: {len(flow_structure['supply_network'])}개")
        
        print("✅ 통합 테스트 완료")
        
    except Exception as e:
        print(f"❌ 통합 테스트 실패: {e}")
        raise


def main():
    """메인 테스트 함수"""
    print("🚀 자동 시뮬레이션 생성 시스템 3단계 테스트 시작\n")
    
    try:
        # 1단계: ConfigParser 테스트
        print("📋 1단계: ConfigParser 테스트")
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        print("✅ 설정 파일 파싱 완료\n")
        
        # 2단계: ObjectFactory 테스트
        print("🏭 2단계: ObjectFactory 테스트")
        env = simpy.Environment()
        object_factory = ObjectFactory(env)
        print("✅ ObjectFactory 생성 완료\n")
        
        # 3단계: 시뮬레이션 빌드 테스트
        print("🔨 3단계: 시뮬레이션 빌드 테스트")
        
        # 3.1: ResourceBuilder 테스트
        resource_builder, resources = test_resource_builder(object_factory, config_data)
        
        # 3.2: ProcessBuilder 테스트
        process_builder, processes = test_process_builder(object_factory, config_data)
        
        # 3.3: FlowBuilder 테스트
        flow_builder, flow_structure = test_flow_builder(object_factory, config_data, resources, processes)
        
        # 통합 테스트
        test_integration(config_parser, object_factory, resource_builder, process_builder, flow_builder)
        

        print("\n📋 구현 완료된 기능:")
        print("  ✅ ConfigParser: YAML 설정 파일 파싱")
        print("  ✅ ObjectFactory: 시뮬레이션 객체 생성")
        print("  ✅ ResourceBuilder: 자원 객체 생성 및 관리")
        print("  ✅ ProcessBuilder: 공정 객체 생성 및 관리")
        print("  ✅ FlowBuilder: 공정 흐름 구성 및 관리")
        print("  ✅ 통합 시뮬레이션 구조 빌드")
        
    except Exception as e:
        print(f"\n❌ 테스트 중 오류가 발생했습니다: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
