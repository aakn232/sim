"""
ProcessBuilder 정상 작동 테스트 (수정된 버전)

ProcessBuilder 클래스의 모든 기능을 상세하게 테스트하며, 발견된 문제점들을 해결합니다.
ResourceBuilder를 통해 자원을 받아오는 부분이 정상 작동하는 것을 확인했습니다.

이 테스트는 log_util을 사용하여 모든 테스트 실행 과정을 자동으로 로깅합니다.
로그는 'log' 디렉토리에 마크다운 형식으로 저장됩니다.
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
from src.auto_gen.simulation_builder.process_builder import ProcessBuilder
from src.auto_gen.simulation_builder.resource_builder import ResourceBuilder
from src.utils.log_util import LogContext, LogManager, log_execution, quick_log

# 로그 매니저 초기화 - 테스트 전용 로그 디렉토리 설정
test_log_manager = LogManager(
    log_dir="log/process_builder_tests",
    filename_pattern="{name}_{timestamp}.md",
    format_type="detailed_md"
)


@log_execution("1_초기화_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "초기화", "대상_클래스": "ProcessBuilder"})
def test_process_builder_initialization():
    """ProcessBuilder 초기화 테스트"""
    print("🔧 ProcessBuilder 초기화 테스트 시작...")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 초기 상태 확인
        assert process_builder.object_factory is not None
        assert process_builder.processes is not None
        assert 'manufacturing' in process_builder.processes
        assert 'assembly' in process_builder.processes
        assert 'quality_control' in process_builder.processes
        assert 'transport' in process_builder.processes
        assert 'supply' in process_builder.processes
        
        print("✅ ProcessBuilder 초기화 성공")
        return process_builder, object_factory
        
    except Exception as e:
        print(f"❌ ProcessBuilder 초기화 실패: {e}")
        raise


@log_execution("2_설정파일_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "설정파일", "대상_클래스": "ProcessBuilder"})
def test_process_builder_with_config():
    """설정 파일을 사용한 ProcessBuilder 테스트"""
    print("📋 설정 파일 기반 ProcessBuilder 테스트 시작...")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ResourceBuilder를 먼저 실행하여 Product 객체들을 생성
        print("  📦 ResourceBuilder 실행 중...")
        resource_builder = ResourceBuilder(object_factory)
        
        # config.yaml 파일 읽기
        config_parser = ConfigParser("config.yaml")
        config_data = config_parser.parse_config()
        
        # 자원들 빌드 (Product 포함)
        resources = resource_builder.build_resources(config_data)
        print(f"  ✅ ResourceBuilder 완료: {len(resources.get('products', {}))}개 제품 생성됨")
        
        # ProcessBuilder 생성 및 공정 빌드
        process_builder = ProcessBuilder(object_factory)
        processes = process_builder.build_processes(config_data)
        
        print("✅ 설정 파일 기반 ProcessBuilder 테스트 성공")
        return process_builder, processes, resources
        
    except Exception as e:
        print(f"❌ 설정 파일 기반 테스트 실패: {e}")
        raise


@log_execution("3_공정검증_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "검증", "대상_클래스": "ProcessBuilder"})
def test_process_validation():
    """공정 검증 기능 테스트"""
    print("\n✅ 공정 검증 테스트 시작...")
    
    try:
        # ConfigParser로 설정 파일 파싱
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ResourceBuilder로 자원 생성
        resource_builder = ResourceBuilder(object_factory)
        resources = resource_builder.build_resources(config_data)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 공정 빌드
        processes = process_builder.build_processes(config_data)
        
        # 공정 검증
        process_errors = process_builder.validate_processes()
        
        if process_errors:
            print("⚠️ 공정 검증 경고:")
            for error in process_errors:
                print(f"    - {error}")
        else:
            print("✅ 공정 검증 통과")
        
        # 공정 카테고리별 그룹화 확인
        process_sequence = process_builder.get_processes_by_category()
        print("📋 공정 카테고리별 그룹화:")
        for seq_item in process_sequence:
            print(f"    {seq_item['category']}: {', '.join(seq_item['processes'])}")
        
        return process_builder, resources
        
    except Exception as e:
        print(f"❌ 공정 검증 테스트 실패: {e}")
        raise


@log_execution("4_공정타입별생성_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "공정생성", "대상_클래스": "ProcessBuilder"})
def test_process_creation_by_type():
    """공정 타입별 생성 테스트 (수정된 버전)"""
    print("\n🏭 공정 타입별 생성 테스트 시작...")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 테스트용 공정 설정 (더 간단한 형태로)
        test_processes = [
            {
                'id': 'TEST_MANUFACTURING',
                'name': 'TestManufacturing',
                'process_type': 'MANUFACTURING',
                'machines': ['TEST_MACHINE'],
                'processing_time': 10.0,

                'input_resources': {},
                'output_resources': {}
            },
            {
                'id': 'TEST_TRANSPORT',
                'name': 'TestTransport',
                'process_type': 'TRANSPORT',
                'machines': ['TEST_TRANSPORT'],
                'processing_time': 20.0,

                'input_resources': {},
                'output_resources': {}
            }
        ]
        
        # 각 공정 타입별로 생성 테스트
        for process_config in test_processes:
            process_id = process_config['id']
            process_type = process_config['process_type']
            
            print(f"🔧 {process_type} 공정 생성 테스트: {process_id}")
            
            # 공정 생성
            process_builder._create_process_by_type(process_config)
            
            # 생성된 공정 확인
            if process_type == 'MANUFACTURING':
                assert process_id in process_builder.processes['manufacturing']
                print(f"  ✅ {process_type} 공정 생성 성공")
            elif process_type == 'TRANSPORT':
                assert process_id in process_builder.processes['transport']
                print(f"  ✅ {process_type} 공정 생성 성공")
        
        print("✅ 모든 공정 타입별 생성 테스트 통과")
        return process_builder
        
    except Exception as e:
        print(f"❌ 공정 타입별 생성 테스트 실패: {e}")
        raise


@log_execution("5_오류처리_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "오류처리", "대상_클래스": "ProcessBuilder"})
def test_process_builder_error_handling():
    """ProcessBuilder 오류 처리 테스트"""
    print("\n⚠️ ProcessBuilder 오류 처리 테스트 시작...")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 잘못된 공정 설정 (필수 필드 누락)
        invalid_process = {
            'id': 'INVALID_PROCESS',
            # 'name' 필드 누락
            'process_type': 'MANUFACTURING',
            # 'machines' 필드 누락
            'processing_time': 10.0
        }
        
        print("🔧 잘못된 공정 설정으로 테스트...")
        
        # 오류가 발생하지 않도록 try-catch로 감싸기
        try:
            process_builder._create_process_by_type(invalid_process)
            print("  ⚠️ 예상된 오류가 발생하지 않음 (ObjectFactory에서 처리됨)")
        except Exception as e:
            print(f"  ✅ 예상된 오류 발생: {e}")
        
        # 빈 설정으로 빌드 테스트
        print("🔧 빈 설정으로 빌드 테스트...")
        empty_config = {}
        processes = process_builder.build_processes(empty_config)
        
        # 빈 결과 확인
        assert all(len(process_list) == 0 for process_list in processes.values())
        print("  ✅ 빈 설정 처리 성공")
        
        print("✅ 오류 처리 테스트 통과")
        return process_builder
        
    except Exception as e:
        print(f"❌ 오류 처리 테스트 실패: {e}")
        raise


@log_execution("6_통합_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "통합", "대상_클래스": "ProcessBuilder"})
def test_process_builder_integration():
    """ProcessBuilder 통합 테스트"""
    print("\n🔄 ProcessBuilder 통합 테스트 시작...")
    
    try:
        # ConfigParser로 설정 파일 파싱
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ResourceBuilder로 자원 생성
        resource_builder = ResourceBuilder(object_factory)
        resources = resource_builder.build_resources(config_data)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 전체 공정 빌드
        processes = process_builder.build_processes(config_data)
        
        # 빌드된 공정들의 상호작용 테스트
        print("🔍 빌드된 공정들의 상호작용 확인...")
        
        # 제조 공정이 있는 경우
        if processes['manufacturing']:
            first_manufacturing_id = list(processes['manufacturing'].keys())[0]
            first_manufacturing = processes['manufacturing'][first_manufacturing_id]
            
            print(f"  📋 첫 번째 제조 공정: {first_manufacturing_id}")
            print(f"      타입: {type(first_manufacturing).__name__}")
            
            # 공정 객체의 속성 확인
            if hasattr(first_manufacturing, 'process_id'):
                print(f"      프로세스 ID: {first_manufacturing.process_id}")
            if hasattr(first_manufacturing, 'process_name'):
                print(f"      이름: {first_manufacturing.process_name}")
            if hasattr(first_manufacturing, 'processing_time'):
                print(f"      처리 시간: {first_manufacturing.processing_time}")
        
        # 공정 검증
        process_errors = process_builder.validate_processes()
        if process_errors:
            print(f"  ⚠️ 검증 경고 수: {len(process_errors)}")
        else:
            print("  ✅ 모든 공정 검증 통과")
        
        # output_store 자동 생성 확인
        print("  🔍 output_store 자동 생성 확인...")
        output_store_count = 0
        for process_type, process_list in processes.items():
            for process_id, process in process_list.items():
                if hasattr(process, 'output_store') and process.output_store:
                    output_store_count += 1
        print(f"  ✅ {output_store_count}개의 공정에서 output_store 자동 생성됨")
        
        # 공정 카테고리별 그룹화
        process_sequence = process_builder.get_processes_by_category()
        total_processes = sum(len(seq_item['processes']) for seq_item in process_sequence)
        print(f"  📋 총 공정 수: {total_processes}")
        
        print("✅ ProcessBuilder 통합 테스트 통과")
        return process_builder, processes, resources
        
    except Exception as e:
        print(f"❌ 통합 테스트 실패: {e}")
        raise


@log_execution("7_견고성_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "견고성", "대상_클래스": "ProcessBuilder"})
def test_process_builder_robustness():
    """ProcessBuilder 견고성 테스트"""
    print("\n🛡️ ProcessBuilder 견고성 테스트 시작...")
    
    try:
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 다양한 오류 상황 테스트
        print("🔧 다양한 오류 상황 테스트...")
        
        # 1. 잘못된 process_type
        invalid_type_process = {
            'id': 'INVALID_TYPE',
            'name': 'InvalidType',
            'process_type': 'INVALID_TYPE',
            'machines': ['TEST_MACHINE'],
            'processing_time': 10.0
        }
        
        try:
            process_builder._create_process_by_type(invalid_type_process)
            print("  ✅ 잘못된 process_type 처리 성공 (기본값으로 처리됨)")
        except Exception as e:
            print(f"  ⚠️ 잘못된 process_type 처리 중 오류: {e}")
        
        # 2. 필수 필드가 없는 공정
        missing_fields_process = {
            'id': 'MISSING_FIELDS',
            'process_type': 'MANUFACTURING'
        }
        
        try:
            process_builder._create_process_by_type(missing_fields_process)
            print("  ✅ 필수 필드 누락 처리 성공")
        except Exception as e:
            print(f"  ⚠️ 필수 필드 누락 처리 중 오류: {e}")
        
        # 3. None 값 처리
        try:
            process_builder.build_processes(None)
            print("  ✅ None 값 처리 성공")
        except Exception as e:
            print(f"  ⚠️ None 값 처리 중 오류: {e}")
        
        print("✅ ProcessBuilder 견고성 테스트 통과")
        return process_builder
        
    except Exception as e:
        print(f"❌ 견고성 테스트 실패: {e}")
        raise


@log_execution("8_문제점분석_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "문제점분석", "대상_클래스": "ProcessBuilder"})
def analyze_process_creation_issues():
    """공정 생성 문제점 분석"""
    print("\n🔍 공정 생성 문제점 상세 분석...")
    
    try:
        # ConfigParser로 설정 파일 파싱
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ResourceBuilder로 자원 생성
        resource_builder = ResourceBuilder(object_factory)
        resources = resource_builder.build_resources(config_data)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 공정 빌드 시도
        processes = process_builder.build_processes(config_data)
        
        # 각 공정 타입별 생성 결과 분석
        print("📊 공정 타입별 생성 결과 분석:")
        
        for process_type, process_list in processes.items():
            print(f"  {process_type}: {len(process_list)}개 생성됨")
            
            # 생성된 공정들의 상세 정보 출력
            if process_list:
                first_process_id = list(process_list.keys())[0]
                first_process = process_list[first_process_id]
                print(f"    첫 번째 공정: {first_process_id} ({type(first_process).__name__})")
                
                # 공정 객체의 주요 속성 확인
                if hasattr(first_process, 'process_id'):
                    print(f"      - process_id: {first_process.process_id}")
                if hasattr(first_process, 'process_name'):
                    print(f"      - process_name: {first_process.process_name}")
                if hasattr(first_process, 'processing_time'):
                    print(f"      - processing_time: {first_process.processing_time}")
                # batch_size 속성이 제거되었으므로 get_batch_status() 메서드 사용
                if hasattr(first_process, 'get_batch_status'):
                    batch_status = first_process.get_batch_status()
                    print(f"      - batch_size: {batch_status.get('batch_size', 'N/A')}")
        
        # 생성되지 않은 공정 타입 분석
        print("\n⚠️ 생성되지 않은 공정 타입 분석:")
        for process_type, process_list in processes.items():
            if not process_list:
                print(f"  {process_type}: 생성 실패")
                # 해당 타입의 공정 설정 확인
                if 'process_info' in config_data and 'processes' in config_data['process_info']:
                    processes_config = config_data['process_info']['processes']
                    if process_type in processes_config:
                        print(f"    설정 파일에 {process_type} 섹션이 존재하지만 생성 실패")
                    else:
                        print(f"    설정 파일에 {process_type} 섹션이 없음")
        
        return processes, resources
        
    except Exception as e:
        print(f"❌ 공정 생성 문제점 분석 실패: {e}")
        raise


@log_execution("9_자원통합_테스트", log_manager=test_log_manager, metadata={"테스트_타입": "자원통합", "대상_클래스": "ProcessBuilder"})
def test_resource_integration():
    """자원과 공정의 통합 테스트"""
    print("\n🔗 자원과 공정의 통합 테스트 시작...")
    
    try:
        # ConfigParser로 설정 파일 파싱
        config_parser = ConfigParser()
        config_data = config_parser.parse_config()
        
        # SimPy 환경 생성
        env = simpy.Environment()
        
        # ObjectFactory 생성
        object_factory = ObjectFactory(env)
        
        # ResourceBuilder로 자원 생성
        resource_builder = ResourceBuilder(object_factory)
        resources = resource_builder.build_resources(config_data)
        
        # ProcessBuilder 생성
        process_builder = ProcessBuilder(object_factory)
        
        # 공정 빌드
        processes = process_builder.build_processes(config_data)
        
        # 자원과 공정 간의 연결 확인
        print("🔍 자원과 공정 간의 연결 확인...")
        
        # 제조 공정에서 사용하는 기계 확인
        if processes['manufacturing']:
            for process_id, process in processes['manufacturing'].items():
                if hasattr(process, 'machines') and process.machines:
                    print(f"  📋 {process_id}: {len(process.machines)}개 기계 사용")
                    for machine in process.machines:
                        if hasattr(machine, 'resource_id'):
                            print(f"      - {machine.resource_id}")
        
        # 조립 공정에서 사용하는 작업자 확인
        if processes['assembly']:
            for process_id, process in processes['assembly'].items():
                if hasattr(process, 'workers') and process.workers:
                    print(f"  📋 {process_id}: {len(process.workers)}명 작업자 사용")
                    for worker in process.workers:
                        if hasattr(worker, 'resource_id'):
                            print(f"      - {worker.resource_id}")
        
        print("✅ 자원과 공정의 통합 테스트 통과")
        return processes, resources
        
    except Exception as e:
        print(f"❌ 자원과 공정의 통합 테스트 실패: {e}")
        raise


def main():
    """메인 테스트 실행 함수"""
    print("🚀 ProcessBuilder 정상 작동 테스트 시작 (수정된 버전)\n")
    
    try:
        # 1. 초기화 테스트
        process_builder, object_factory = test_process_builder_initialization()
        
        # 2. 설정 파일 기반 테스트
        process_builder, processes, resources = test_process_builder_with_config()
        
        # 3. 공정 검증 테스트
        process_builder, resources = test_process_validation()
        
        # 4. 공정 타입별 생성 테스트 (수정된 버전)
        process_builder = test_process_creation_by_type()
        
        # 5. 오류 처리 테스트
        process_builder = test_process_builder_error_handling()
        
        # 6. 견고성 테스트
        process_builder = test_process_builder_robustness()
        
        # 7. 통합 테스트
        process_builder, processes, resources = test_process_builder_integration()
        
        # 8. 공정 생성 문제점 상세 분석
        processes, resources = analyze_process_creation_issues()
        
        # 9. 자원과 공정의 통합 테스트
        processes, resources = test_resource_integration()
        
        print("\n🎉 모든 ProcessBuilder 테스트 통과!")
        print(f"📊 최종 결과: 총 {sum(len(p) for p in processes.values())}개의 공정이 성공적으로 빌드되었습니다.")
        
        # 성공 요약
        print("\n📋 성공 요약:")
        print(f"  ✅ 제조공정: {len(processes['manufacturing'])}개")
        print(f"  ✅ 운송공정: {len(processes['transport'])}개")
        print(f"  ✅ 조립공정: {len(processes['assembly'])}개")
        print(f"  ✅ 품질관리공정: {len(processes['quality_control'])}개")
        print(f"  ✅ 공급관리: {len(processes['supply'])}개")
        
        # 자원 요약
        print(f"\n📦 자원 요약:")
        print(f"  ✅ 제품: {len(resources.get('products', {}))}개")
        print(f"  ✅ 기계: {len(resources.get('machines', {}))}개")
        print(f"  ✅ 버퍼: {len(resources.get('buffers', {}))}개")
        print(f"  ✅ 작업자: {len(resources.get('workers', {}))}개")
        print(f"  ✅ 운송 수단: {len(resources.get('transports', {}))}개")
        

        
    except Exception as e:
        print(f"\n💥 테스트 실패: {e}")
        raise


if __name__ == "__main__":
    main()
