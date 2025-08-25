# -*- coding: utf-8 -*-
"""
완전한 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템

이 모듈은 사용자가 요청한 완전한 온톨로지 기반 시뮬레이션 자동 생성 시스템의
최종 통합 버전입니다.

🎯 핵심 아키텍처:
Undefined Input Source → Ontology + SWRL Rule Inference → Automatic Simulation Generation

✨ 주요 기능:
- 일반화된 제조 온톨로지 (owlready2 기반)
- 강화된 SWRL 추론 엔진 (PDF 119개 규칙)
- 기존 시나리오 지식 활용
- 유연한 입력 소스 처리
- 완전 자동화된 SimPy 시뮬레이션 생성

🚀 사용법:
python onto_scenario.py
또는
from onto_scenario import CompleteOntologySystem
system = CompleteOntologySystem()
scenario = system.generate_from_input("냉장고 100개 제조")
"""

import os
import sys
from datetime import datetime
from typing import Dict, List, Any, Optional, Union


# 프로젝트 루트 경로를 명확히 sys.path에 추가 (src import 보장)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 온톨로지 시스템 모듈들

# src/onto/ 경로의 절대경로 import
from src.onto.ontology import GeneralizedManufacturingOntology, create_generalized_manufacturing_ontology
from src.onto.swrl_engine import EnhancedSWRLInferenceEngine, create_enhanced_swrl_engine
from src.onto.knowledge_extractor import ScenarioKnowledgeExtractor, create_scenario_knowledge_extractor
from src.onto.scenario_generator import OntologyBasedScenarioGenerator, create_ontology_based_scenario_generator, ManufacturingRequirement, GeneratedScenario
from src.onto.input_handler import UndefinedInputSourceHandler, create_undefined_input_handler, InputProcessingResult

# 기존 시뮬레이션 인프라
from src.utils.log_util import LogContext, log_execution


class CompleteOntologySystem:
    """완전한 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템"""
    
    def __init__(self, initialize_system: bool = True):
        """시스템 초기화
        
        Args:
            initialize_system: 시스템 자동 초기화 여부
        """
        print("🎯 완전한 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템")
        print("=" * 80)
        print("✨ 기능: Undefined Input → Ontology Inference → Automatic Simulation")
        print("🔧 구성: 일반화된 온톨로지 + SWRL 규칙 + 자동 시나리오 생성")
        print("=" * 80)
        
        # 시스템 구성요소
        self.ontology_manager: Optional[GeneralizedManufacturingOntology] = None
        self.swrl_engine: Optional[EnhancedSWRLInferenceEngine] = None
        self.knowledge_extractor: Optional[ScenarioKnowledgeExtractor] = None
        self.scenario_generator: Optional[OntologyBasedScenarioGenerator] = None
        self.input_handler: Optional[UndefinedInputSourceHandler] = None
        
        # 시스템 상태
        self.is_initialized = False
        self.generation_history: List[Dict[str, Any]] = []
        
        if initialize_system:
            self.initialize_complete_system()
    
    def initialize_complete_system(self):
        """전체 시스템 초기화"""
        print("\n🚀 전체 시스템 초기화 시작...")
        start_time = datetime.now()
        
        try:
            # 1. 입력 소스 핸들러 초기화
            print("\n1️⃣ Undefined Input Source 핸들러 초기화...")
            self.input_handler = create_undefined_input_handler()
            
            # 2. 온톨로지 기반 시나리오 생성기 초기화 (내부적으로 모든 구성요소 초기화)
            print("\n2️⃣ 온톨로지 기반 시나리오 생성기 초기화...")
            self.scenario_generator = create_ontology_based_scenario_generator()
            
            # 생성기의 내부 구성요소에 접근
            self.ontology_manager = self.scenario_generator.ontology_manager
            self.swrl_engine = self.scenario_generator.swrl_engine
            self.knowledge_extractor = self.scenario_generator.knowledge_extractor
            
            # 초기화 완료
            self.is_initialized = True
            
            end_time = datetime.now()
            initialization_time = (end_time - start_time).total_seconds()
            
            print(f"\n✅ 전체 시스템 초기화 완료 (소요시간: {initialization_time:.1f}초)")
            self._print_system_status()
            
        except Exception as e:
            print(f"\n❌ 시스템 초기화 실패: {e}")
            import traceback
            traceback.print_exc()
            self.is_initialized = False
    
    def _print_system_status(self):
        """시스템 상태 출력"""
        print("\n📊 시스템 상태:")
        print(f"  ✓ 온톨로지 매니저: {'활성화' if self.ontology_manager else '비활성화'}")
        print(f"  ✓ SWRL 추론 엔진: {'활성화' if self.swrl_engine else '비활성화'}")
        if self.swrl_engine:
            stats = self.swrl_engine.get_engine_statistics()
            print(f"    - SWRL 규칙: {stats['total_rules']}개")
        print(f"  ✓ 지식 추출기: {'활성화' if self.knowledge_extractor else '비활성화'}")
        print(f"  ✓ 시나리오 생성기: {'활성화' if self.scenario_generator else '비활성화'}")
        print(f"  ✓ 입력 핸들러: {'활성화' if self.input_handler else '비활성화'}")
        if self.ontology_manager:
            info = self.ontology_manager.get_ontology_info()
            print(f"  📈 온톨로지 정보: {info['classes_count']}개 클래스, {info['individuals_count']}개 개체")
    
    def generate_from_input(self, input_data: Any, save_result: bool = True) -> Optional[GeneratedScenario]:
        """입력으로부터 시나리오 자동 생성
        
        Args:
            input_data: 알 수 없는 형태의 입력 데이터
            save_result: 결과 저장 여부
            
        Returns:
            생성된 시나리오 (생성 실패시 None)
        """
        if not self.is_initialized:
            print("❌ 시스템이 초기화되지 않았습니다. initialize_complete_system()을 먼저 호출하세요.")
            return None
        
        print(f"\n🎯 입력 기반 자동 시뮬레이션 생성 시작")
        print(f"입력 데이터: {input_data}")
        print("-" * 50)
        
        generation_start = datetime.now()
        
        try:
            # 1단계: 입력 처리
            print("1️⃣ Undefined Input 처리...")
            input_result = self.input_handler.process_undefined_input(input_data)
            
            if not input_result.processing_success:
                print(f"❌ 입력 처리 실패: {input_result.error_message}")
                return None
            
            print(f"✅ 입력 처리 완료 - 타입: {input_result.source_type}")
            print(f"   추론된 제품: {input_result.extracted_requirement.target_product}")
            
            # 2단계: 온톨로지 추론 및 시나리오 생성
            print("\n2️⃣ 온톨로지 추론 및 시나리오 자동 생성...")
            generated_scenario = self.scenario_generator.generate_scenario_from_requirement(
                input_result.extracted_requirement
            )
            
            # 3단계: 결과 저장
            if save_result:
                print("\n3️⃣ 생성된 시나리오 저장...")
                scenario_file, metadata_file = self.scenario_generator.save_generated_scenario(generated_scenario)
                generated_scenario.saved_files = {"scenario": scenario_file, "metadata": metadata_file}
            
            # 생성 기록 저장
            generation_end = datetime.now()
            generation_time = (generation_end - generation_start).total_seconds()
            
            self.generation_history.append({
                "timestamp": generation_start.isoformat(),
                "input_data": str(input_data)[:100],  # 처음 100자만 저장
                "input_type": input_result.source_type,
                "target_product": input_result.extracted_requirement.target_product,
                "scenario_name": generated_scenario.scenario_name,
                "generation_time": generation_time,
                "success": True
            })
            
            print(f"\n🎉 시나리오 자동 생성 완료!")
            print(f"   시나리오명: {generated_scenario.scenario_name}")
            print(f"   목표 제품: {generated_scenario.target_product}")
            print(f"   프로세스 수: {len(generated_scenario.inferred_processes)}")
            print(f"   예상 완료시간: {generated_scenario.estimated_completion_time:.1f}시간")
            print(f"   생성 소요시간: {generation_time:.1f}초")
            
            return generated_scenario
            
        except Exception as e:
            error_msg = f"시나리오 생성 중 오류 발생: {e}"
            print(f"❌ {error_msg}")
            
            # 실패 기록 저장
            self.generation_history.append({
                "timestamp": generation_start.isoformat(),
                "input_data": str(input_data)[:100],
                "error": error_msg,
                "success": False
            })
            
            import traceback
            traceback.print_exc()
            return None
    
    def demonstrate_system(self):
        """시스템 시연"""
        print("\n🎭 완전한 온톨로지 시스템 시연")
        print("=" * 60)
        
        # 다양한 입력 테스트
        demo_inputs = [
            # 1. 자연어 한국어 입력
            "냉장고 50개를 고품질로 제조해주세요",
            
            # 2. 자연어 영어 입력  
            "I need to manufacture 100 smartphones quickly",
            
            # 3. JSON 형태 입력
            {
                "target_product": "laptop_computer",
                "required_quantity": 200,
                "max_time": 150.0,
                "min_quality": 0.98,
                "priority": 9
            },
            
            # 4. 간단한 텍스트 입력
            "desk production 75 units",
            
            # 5. None 입력 (대화형 모드)
            None
        ]
        
        successful_generations = 0
        
        for i, demo_input in enumerate(demo_inputs, 1):
            print(f"\n📋 시연 {i}/5: {type(demo_input).__name__} 입력")
            print(f"입력: {demo_input}")
            
            result = self.generate_from_input(demo_input, save_result=False)
            
            if result:
                successful_generations += 1
                print(f"✅ 생성 성공: {result.scenario_name}")
            else:
                print(f"❌ 생성 실패")
            
            print("-" * 40)
        
        # 시연 결과 요약
        print(f"\n📊 시연 결과 요약:")
        print(f"   총 입력: {len(demo_inputs)}개")
        print(f"   성공: {successful_generations}개")
        print(f"   실패: {len(demo_inputs) - successful_generations}개")
        print(f"   성공률: {(successful_generations/len(demo_inputs)*100):.1f}%")
    
    def get_system_statistics(self) -> Dict[str, Any]:
        """시스템 통계 정보"""
        if not self.is_initialized:
            return {"error": "시스템이 초기화되지 않음"}
        
        stats = {
            "system_status": "활성화" if self.is_initialized else "비활성화",
            "total_generations": len(self.generation_history),
            "successful_generations": len([h for h in self.generation_history if h.get("success", False)]),
            "average_generation_time": 0.0
        }
        
        # 평균 생성 시간 계산
        successful_times = [h.get("generation_time", 0) for h in self.generation_history if h.get("success", False)]
        if successful_times:
            stats["average_generation_time"] = sum(successful_times) / len(successful_times)
        
        # 온톨로지 통계
        if self.ontology_manager:
            ontology_info = self.ontology_manager.get_ontology_info()
            stats["ontology"] = {
                "classes": ontology_info["classes_count"],
                "individuals": ontology_info["individuals_count"],
                "object_properties": ontology_info["object_properties_count"],
                "data_properties": ontology_info["data_properties_count"]
            }
        
        # SWRL 엔진 통계
        if self.swrl_engine:
            swrl_stats = self.swrl_engine.get_engine_statistics()
            stats["swrl_engine"] = swrl_stats
        
        return stats
    
    def cleanup(self):
        """시스템 정리"""
        print("\n🧹 시스템 정리 중...")
        
        if self.scenario_generator:
            self.scenario_generator.cleanup()
        
        if self.ontology_manager:
            self.ontology_manager.cleanup()
        
        self.is_initialized = False
        print("✅ 시스템 정리 완료")


@log_execution("onto_scenario")
def main():
    """메인 실행 함수"""
    print("🚀 완전한 온톨로지 기반 제조 시뮬레이션 자동 생성 시스템 실행")
    
    try:
        # 시스템 생성 및 초기화
        system = CompleteOntologySystem(initialize_system=True)
        
        if not system.is_initialized:
            print("❌ 시스템 초기화 실패로 종료")
            return
        
        # 시스템 시연
        system.demonstrate_system()
        
        # 통계 출력
        print("\n📊 최종 시스템 통계:")
        stats = system.get_system_statistics()
        for key, value in stats.items():
            if isinstance(value, dict):
                print(f"  {key}:")
                for sub_key, sub_value in value.items():
                    print(f"    {sub_key}: {sub_value}")
            else:
                print(f"  {key}: {value}")
        
        # 실제 사용 예시
        print("\n🔧 실제 사용 예시:")
        print("=" * 50)
        
        # 사용자 입력 시뮬레이션
        user_input = "스마트워치 30개를 최고 품질로 제조해주세요"
        print(f"사용자 입력: '{user_input}'")
        
        final_scenario = system.generate_from_input(user_input, save_result=True)
        
        if final_scenario:
            print(f"\n🎯 최종 생성 결과:")
            print(f"  📄 시나리오 파일: {final_scenario.saved_files['scenario']}")
            print(f"  📋 메타데이터: {final_scenario.saved_files['metadata']}")
            print(f"  ⏱️ 예상 완료시간: {final_scenario.estimated_completion_time:.1f}시간")
        
        # 정리
        system.cleanup()
        print("\n🏁 시스템 실행 완료")
        
    except Exception as e:
        print(f"❌ 시스템 실행 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()