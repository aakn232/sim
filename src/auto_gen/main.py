"""
자동 시뮬레이션 생성 메인 실행 파일

config.yaml 파일을 기반으로 시뮬레이션을 자동으로 생성하고 실행합니다.
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.auto_gen.config_parser import ConfigParser, ObjectFactory
from src.auto_gen.simulation_builder import ResourceBuilder, ProcessBuilder, FlowBuilder
from src.auto_gen.simulation_runner import Executor, ResultHandler


def main():
    """메인 실행 함수"""
    try:
        print("🚀 자동 시뮬레이션 생성을 시작합니다...")
        
        # 1단계: 설정 파싱
        print("📋 1단계: 설정 파일 파싱 중...")
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        print(f"   ✅ 설정 파일 파싱 완료: {len(config_data)} 섹션")
        
        # 2단계: 객체 팩토리 생성
        print("🏭 2단계: 객체 팩토리 생성 중...")
        object_factory = ObjectFactory()
        print("   ✅ 객체 팩토리 생성 완료")
        
        # 3단계: 시뮬레이션 빌드
        print("🔨 3단계: 시뮬레이션 빌드 중...")
        
        # 3.1: 자원 빌드
        print("   🔧 자원 빌드 중...")
        resource_builder = ResourceBuilder(object_factory)
        resources = resource_builder.build_resources(config_data)
        print(f"   ✅ 자원 빌드 완료: {len(resources['machines'])} 기계, {len(resources['products'])} 제품")
        
        # 자원 검증
        resource_errors = resource_builder.validate_resources()
        if resource_errors:
            print("   ⚠️ 자원 검증 경고:")
            for error in resource_errors:
                print(f"      - {error}")
        else:
            print("   ✅ 자원 검증 통과")
        
        # 3.2: 공정 빌드
        print("   ⚙️ 공정 빌드 중...")
        process_builder = ProcessBuilder(object_factory)
        processes = process_builder.build_processes(config_data)
        print(f"   ✅ 공정 빌드 완료: {len(processes['manufacturing'])} 제조공정, {len(processes['assembly'])} 조립공정")
        
        # 공정 검증
        process_errors = process_builder.validate_processes()
        if process_errors:
            print("   ⚠️ 공정 검증 경고:")
            for error in process_errors:
                print(f"      - {error}")
        else:
            print("   ✅ 공정 검증 통과")
        
        # 3.3: 흐름 빌드
        print("   🔄 흐름 빌드 중...")
        flow_builder = FlowBuilder(object_factory)
        flow_structure = flow_builder.build_flow(config_data, resources, processes)
        print(f"   ✅ 흐름 빌드 완료: {len(flow_structure['process_chains'])} 프로세스체인, {len(flow_structure['workflows'])} 워크플로우")
        
        # 흐름 검증
        flow_errors = flow_builder.validate_flow()
        if flow_errors:
            print("   ⚠️ 흐름 검증 경고:")
            for error in flow_errors:
                print(f"      - {error}")
        else:
            print("   ✅ 흐름 검증 통과")
        
        # 실행 순서 출력
        execution_order = flow_builder.get_execution_order()
        print(f"   📋 실행 순서: {', '.join(execution_order)}")
        
        # 4단계: 시뮬레이션 실행 (준비)
        print("▶️ 4단계: 시뮬레이션 실행 준비 중...")
        executor = Executor()
        result_handler = ResultHandler()
        print("   ✅ 시뮬레이션 실행 준비 완료")
        
        # 빌드된 구조 요약 출력
        print("\n📊 빌드된 시뮬레이션 구조 요약:")
        print(f"   - 자원: {len(resources['machines'])} 기계, {len(resources['buffers'])} 버퍼, {len(resources['workers'])} 작업자")
        print(f"   - 공정: {len(processes['manufacturing'])} 제조, {len(processes['assembly'])} 조립, {len(processes['quality_control'])} 품질관리")
        print(f"   - 흐름: {len(flow_structure['process_chains'])} 체인, {len(flow_structure['workflows'])} 워크플로우")
        
        print("\n✅ 모든 단계가 성공적으로 완료되었습니다!")
        
    except Exception as e:
        print(f"❌ 오류가 발생했습니다: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
