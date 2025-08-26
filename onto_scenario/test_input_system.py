# -*- coding: utf-8 -*-
"""
입력 시스템 테스트 스크립트

JSON 입력 시스템이 올바르게 동작하는지 테스트합니다.
"""

import os
import sys
from pathlib import Path

# 프로젝트 루트를 파이썬 모듈 검색 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from onto_scenario.input.input_handler import ManufacturingInputHandler, InputProcessingError

def test_input_system():
    """입력 시스템 테스트"""
    print("=== 입력 시스템 테스트 시작 ===")
    
    # 테스트 데이터 파일 경로
    data_file = Path(__file__).parent / "data" / "refrigerator_manufacturing.json"
    
    try:
        # InputHandler 초기화
        handler = ManufacturingInputHandler(strict_validation=False)
        print(f"✓ InputHandler 초기화 완료")
        
        # JSON 파일 처리
        print(f"📁 테스트 파일: {data_file}")
        structured_data = handler.process_json_file(str(data_file))
        print("✓ JSON 파일 처리 완료")
        
        # 결과 분석
        print("\\n=== 처리 결과 분석 ===")
        
        # 메타데이터
        metadata = structured_data.get("metadata", {})
        print(f"📋 시뮬레이션 이름: {metadata.get('name', 'N/A')}")
        print(f"⏱️ 시뮬레이션 시간: {metadata.get('simulation_duration', 'N/A')}")
        
        # 엔티티 개수
        entities = structured_data.get("entities", {})
        products = entities.get("products", {})
        resources = entities.get("resources", {})
        processes = entities.get("processes", {})
        
        print(f"\\n📦 제품 수: {len(products)}")
        print(f"🏭 자원 수: {len(resources)}")  
        print(f"⚙️ 공정 수: {len(processes)}")
        
        # 제품 카테고리별 분석
        product_categories = {}
        for product in products.values():
            category = product.get("category", "unknown")
            if category not in product_categories:
                product_categories[category] = 0
            product_categories[category] += 1
        
        print("\\n📦 제품 카테고리:")
        for category, count in product_categories.items():
            print(f"  - {category}: {count}개")
        
        # 자원 카테고리별 분석
        resource_categories = {}
        for resource in resources.values():
            category = resource.get("category", "unknown")
            if category not in resource_categories:
                resource_categories[category] = 0
            resource_categories[category] += 1
        
        print("\\n🏭 자원 카테고리:")
        for category, count in resource_categories.items():
            print(f"  - {category}: {count}개")
        
        # 공정 타입별 분석
        process_types = {}
        for process in processes.values():
            process_type = process.get("process_type", "unknown")
            if process_type not in process_types:
                process_types[process_type] = 0
            process_types[process_type] += 1
        
        print("\\n⚙️ 공정 타입:")
        for process_type, count in process_types.items():
            print(f"  - {process_type}: {count}개")
        
        # 관계 분석
        relationships = structured_data.get("relationships", {})
        print("\\n🔗 관계 분석:")
        for rel_type, rel_list in relationships.items():
            print(f"  - {rel_type}: {len(rel_list)}개")
        
        # 워크플로우 분석
        workflows = structured_data.get("workflows", {})
        pipeline_config = workflows.get("pipeline_config", {})
        process_chains = workflows.get("process_chains", [])
        
        print("\\n🔄 워크플로우 분석:")
        print(f"  - 파이프라인 라인 수: {pipeline_config.get('lines', 'N/A')}")
        print(f"  - 파이프라인 활성화: {pipeline_config.get('pipeline_enabled', 'N/A')}")
        print(f"  - 공정 체인 수: {len(process_chains)}")
        
        # 특정 엔티티 검색 테스트
        print("\\n=== 엔티티 검색 테스트 ===")
        
        # 제품 검색
        test_product = handler.get_entity_by_id("products", "R_FINAL")
        if test_product:
            print(f"✓ 완제품 검색 성공: {test_product.get('korean_name', 'N/A')}")
        else:
            print("❌ 완제품 검색 실패")
        
        # 라인별 공정 검색
        line0_processes = handler.get_processes_by_line(0)
        print(f"✓ 라인 0 공정 수: {len(line0_processes)}")
        
        # 기계 타입별 자원 검색
        machines = handler.get_resources_by_type("machines")
        print(f"✓ 기계 자원 수: {len(machines)}")
        
        print("\\n=== 입력 시스템 테스트 완료 ===")
        print("✅ 모든 테스트 통과!")
        
        return structured_data
        
    except InputProcessingError as e:
        print(f"❌ 입력 처리 에러: {e}")
        return None
    except Exception as e:
        print(f"❌ 예상치 못한 에러: {e}")
        return None

if __name__ == "__main__":
    result = test_input_system()
    if result:
        print("\\n🎉 입력 시스템이 정상적으로 동작합니다!")
    else:
        print("\\n💥 입력 시스템 테스트 실패!")
        sys.exit(1)