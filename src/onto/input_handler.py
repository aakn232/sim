# -*- coding: utf-8 -*-
"""
Undefined Input Source 핸들러

이 모듈은 사용자의 요청에 따라 "undefined input source"를 처리하여
온톨로지 기반 자동 시뮬레이션 생성으로 연결하는 역할을 합니다.

지원하는 입력 형태:
- JSON 형태의 제조 요구사항
- 자연어 텍스트 형태의 요청
- 대화형 입력 인터페이스
- 파일 기반 입력 (JSON, YAML, CSV 등)

아키텍처:
Undefined Input Source → Input Processing → Ontology Inference → Simulation Generation
"""

import os
import sys
import json
import yaml
import csv
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
import re

# 프로젝트 루트 경로 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.onto.scenario_generator import (
    OntologyBasedScenarioGenerator, 
    ManufacturingRequirement,
    create_ontology_based_scenario_generator
)


class InputSourceType:
    """입력 소스 타입 정의"""
    JSON = "json"
    TEXT = "text"
    INTERACTIVE = "interactive"
    FILE = "file"
    NATURAL_LANGUAGE = "natural_language"
    UNDEFINED = "undefined"


@dataclass
class InputProcessingResult:
    """입력 처리 결과"""
    source_type: str
    processing_success: bool
    extracted_requirement: Optional[ManufacturingRequirement] = None
    error_message: str = ""
    processing_log: List[Dict[str, Any]] = field(default_factory=list)


class UndefinedInputSourceHandler:
    """Undefined Input Source 핸들러"""
    
    def __init__(self):
        """Undefined Input Source 핸들러 초기화"""
        print("=== Undefined Input Source 핸들러 초기화 ===")
        
        # 지원되는 입력 패턴 정의
        self.input_patterns = {
            "product_request": [
                r"(?:제품|product)[\s:]*([a-zA-Z0-9_\-가-힣]+)",
                r"(?:생산|manufacture|make|create)[\s:]*([a-zA-Z0-9_\-가-힣]+)",
                r"(?:목표|target)[\s:]*([a-zA-Z0-9_\-가-힣]+)"
            ],
            "quantity_request": [
                r"(?:수량|quantity|amount)[\s:]*(\d+)",
                r"(\d+)(?:개|units?|pieces?)",
                r"(?:총|total)[\s:]*(\d+)"
            ],
            "time_constraint": [
                r"(?:시간|time|duration)[\s:]*(\d+(?:\.\d+)?)",
                r"(\d+(?:\.\d+)?)(?:시간|hours?|분|minutes?)",
                r"(?:최대|max|maximum)[\s:]*(\d+(?:\.\d+)?)"
            ],
            "quality_requirement": [
                r"(?:품질|quality)[\s:]*(\d+(?:\.\d+)?)",
                r"(\d+(?:\.\d+)?)(?:%|percent)",
                r"(?:최소|min|minimum)[\s:]*(\d+(?:\.\d+)?)"
            ]
        }
        
        # 기본 자원 목록
        self.default_resources = [
            "press_machine_1", "press_machine_2", "assembly_robot_1", 
            "transport_agv_1", "conveyor_system", "quality_inspector",
            "filling_machine_1", "inspection_device_1"
        ]
        
        print("Undefined Input Source 핸들러 초기화 완료")
    
    def process_undefined_input(self, input_data: Any) -> InputProcessingResult:
        """Undefined 입력 데이터 처리
        
        Args:
            input_data: 알 수 없는 형태의 입력 데이터
            
        Returns:
            처리 결과
        """
        print(f"=== Undefined Input 처리 시작 ===")
        print(f"입력 데이터 타입: {type(input_data)}")
        
        processing_log = []
        
        # 1. 입력 타입 감지
        detected_type = self._detect_input_type(input_data)
        processing_log.append({
            "step": "type_detection",
            "detected_type": detected_type,
            "timestamp": datetime.now().isoformat()
        })
        
        # 2. 타입별 처리
        try:
            if detected_type == InputSourceType.JSON:
                requirement = self._process_json_input(input_data)
            elif detected_type == InputSourceType.TEXT:
                requirement = self._process_text_input(input_data)
            elif detected_type == InputSourceType.FILE:
                requirement = self._process_file_input(input_data)
            elif detected_type == InputSourceType.NATURAL_LANGUAGE:
                requirement = self._process_natural_language_input(input_data)
            elif detected_type == InputSourceType.INTERACTIVE:
                requirement = self._process_interactive_input()
            else:
                # UNDEFINED 또는 알 수 없는 경우 - 기본 처리
                requirement = self._process_fallback_input(input_data)
            
            processing_log.append({
                "step": "requirement_extraction",
                "success": True,
                "extracted_product": requirement.target_product if requirement else None,
                "timestamp": datetime.now().isoformat()
            })
            
            return InputProcessingResult(
                source_type=detected_type,
                processing_success=True,
                extracted_requirement=requirement,
                processing_log=processing_log
            )
            
        except Exception as e:
            error_msg = f"입력 처리 중 오류 발생: {str(e)}"
            processing_log.append({
                "step": "error_handling",
                "error": error_msg,
                "timestamp": datetime.now().isoformat()
            })
            
            return InputProcessingResult(
                source_type=detected_type,
                processing_success=False,
                error_message=error_msg,
                processing_log=processing_log
            )
    
    def _detect_input_type(self, input_data: Any) -> str:
        """입력 타입 감지"""
        
        # None 또는 빈 입력
        if input_data is None or input_data == "":
            return InputSourceType.INTERACTIVE
        
        # 딕셔너리 형태 (JSON)
        if isinstance(input_data, dict):
            return InputSourceType.JSON
        
        # 문자열 형태
        if isinstance(input_data, str):
            # JSON 문자열인지 확인
            try:
                json.loads(input_data)
                return InputSourceType.JSON
            except:
                pass
            
            # 파일 경로인지 확인
            if os.path.exists(input_data):
                return InputSourceType.FILE
            
            # 자연어 패턴 확인
            if self._contains_natural_language_patterns(input_data):
                return InputSourceType.NATURAL_LANGUAGE
            
            # 기본 텍스트로 처리
            return InputSourceType.TEXT
        
        # 리스트나 다른 구조화된 데이터
        if isinstance(input_data, (list, tuple)):
            return InputSourceType.JSON
        
        # 알 수 없는 타입
        return InputSourceType.UNDEFINED
    
    def _contains_natural_language_patterns(self, text: str) -> bool:
        """자연어 패턴 포함 여부 확인"""
        natural_language_keywords = [
            "만들어", "생산해", "제조해", "필요해", "원해", "하고싶어",
            "make", "produce", "create", "manufacture", "want", "need"
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in natural_language_keywords)
    
    def _process_json_input(self, input_data: Union[dict, str]) -> ManufacturingRequirement:
        """JSON 형태 입력 처리"""
        print("JSON 형태 입력 처리 중...")
        
        # 문자열이면 파싱
        if isinstance(input_data, str):
            data = json.loads(input_data)
        else:
            data = input_data
        
        # ManufacturingRequirement 객체 생성
        requirement = ManufacturingRequirement(
            target_product=data.get("target_product", "generic_product"),
            required_quantity=data.get("required_quantity", 100),
            max_time=data.get("max_time"),
            min_quality=data.get("min_quality", 0.95),
            available_resources=data.get("available_resources", self.default_resources),
            constraints=data.get("constraints", {}),
            priority=data.get("priority", 5)
        )
        
        print(f"JSON 처리 완료 - 제품: {requirement.target_product}")
        return requirement
    
    def _process_text_input(self, input_data: str) -> ManufacturingRequirement:
        """텍스트 형태 입력 처리"""
        print("텍스트 형태 입력 처리 중...")
        
        # 기본값 설정
        target_product = "text_derived_product"
        quantity = 100
        max_time = None
        min_quality = 0.95
        
        # 패턴 매칭을 통한 정보 추출
        for pattern_type, patterns in self.input_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, input_data, re.IGNORECASE)
                if matches:
                    if pattern_type == "product_request":
                        target_product = matches[0]
                    elif pattern_type == "quantity_request":
                        quantity = int(matches[0])
                    elif pattern_type == "time_constraint":
                        max_time = float(matches[0])
                    elif pattern_type == "quality_requirement":
                        quality_value = float(matches[0])
                        min_quality = quality_value / 100 if quality_value > 1 else quality_value
        
        requirement = ManufacturingRequirement(
            target_product=target_product,
            required_quantity=quantity,
            max_time=max_time,
            min_quality=min_quality,
            available_resources=self.default_resources,
            constraints={},
            priority=5
        )
        
        print(f"텍스트 처리 완료 - 제품: {requirement.target_product}")
        return requirement
    
    def _process_file_input(self, file_path: str) -> ManufacturingRequirement:
        """파일 형태 입력 처리"""
        print(f"파일 입력 처리 중: {file_path}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == ".json":
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return self._process_json_input(data)
        
        elif file_ext in [".yaml", ".yml"]:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            return self._process_json_input(data)
        
        elif file_ext == ".csv":
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = next(reader)  # 첫 번째 행 사용
            return self._process_json_input(data)
        
        else:
            # 텍스트 파일로 처리
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return self._process_text_input(content)
    
    def _process_natural_language_input(self, input_data: str) -> ManufacturingRequirement:
        """자연어 형태 입력 처리"""
        print("자연어 형태 입력 처리 중...")
        
        # 자연어에서 키워드 추출
        product_keywords = ["냉장고", "의자", "책상", "자동차", "핸드폰", "컴퓨터"]
        detected_product = "natural_language_product"
        
        input_lower = input_data.lower()
        for keyword in product_keywords:
            if keyword in input_data or keyword in input_lower:
                detected_product = keyword
                break
        
        # 수량 추출
        quantity_match = re.search(r'(\d+)(?:개|units?)', input_data, re.IGNORECASE)
        quantity = int(quantity_match.group(1)) if quantity_match else 50
        
        requirement = ManufacturingRequirement(
            target_product=detected_product,
            required_quantity=quantity,
            max_time=120.0,  # 자연어 입력의 경우 기본 시간 제한
            min_quality=0.95,
            available_resources=self.default_resources,
            constraints={"natural_language_input": True},
            priority=7
        )
        
        print(f"자연어 처리 완료 - 제품: {requirement.target_product}")
        return requirement
    
    def _process_interactive_input(self) -> ManufacturingRequirement:
        """대화형 입력 처리"""
        print("=== 대화형 입력 모드 ===")
        
        # 기본값으로 처리 (실제로는 사용자 입력을 받을 수 있음)
        print("대화형 모드에서는 기본 제품으로 진행합니다.")
        
        requirement = ManufacturingRequirement(
            target_product="interactive_product",
            required_quantity=75,
            max_time=150.0,
            min_quality=0.95,
            available_resources=self.default_resources,
            constraints={"interactive_mode": True},
            priority=6
        )
        
        print(f"대화형 처리 완료 - 제품: {requirement.target_product}")
        return requirement
    
    def _process_fallback_input(self, input_data: Any) -> ManufacturingRequirement:
        """Fallback 입력 처리 (알 수 없는 입력)"""
        print(f"Fallback 모드로 입력 처리: {type(input_data)}")
        
        # 입력 데이터에서 가능한 정보 추출 시도
        target_product = "undefined_input_product"
        
        if hasattr(input_data, '__str__'):
            str_data = str(input_data)
            if len(str_data) > 0 and len(str_data) < 50:
                # 간단한 문자열이면 제품명으로 사용
                target_product = str_data.replace(" ", "_").replace(":", "_")
        
        requirement = ManufacturingRequirement(
            target_product=target_product,
            required_quantity=100,
            max_time=200.0,
            min_quality=0.90,
            available_resources=self.default_resources,
            constraints={"fallback_processing": True, "original_input_type": str(type(input_data))},
            priority=4
        )
        
        print(f"Fallback 처리 완료 - 제품: {requirement.target_product}")
        return requirement
    
    def demonstrate_various_inputs(self):
        """다양한 입력 형태 시연"""
        print("\n=== 다양한 Undefined Input 시연 ===")
        
        test_inputs = [
            # JSON 딕셔너리
            {
                "target_product": "smartphone",
                "required_quantity": 200,
                "max_time": 180.0,
                "available_resources": ["assembly_robot_1", "quality_inspector"]
            },
            
            # JSON 문자열
            '{"target_product": "laptop", "required_quantity": 150, "min_quality": 0.98}',
            
            # 자연어 텍스트
            "냉장고 100개를 2시간 안에 만들어주세요",
            
            # 영어 텍스트
            "I need to manufacture 50 chairs with high quality",
            
            # 간단한 텍스트
            "desk production",
            
            # None (대화형 모드)
            None,
            
            # 알 수 없는 객체
            [1, 2, 3, "unknown"]
        ]
        
        for i, test_input in enumerate(test_inputs, 1):
            print(f"\n--- 테스트 {i}: {type(test_input).__name__} ---")
            result = self.process_undefined_input(test_input)
            
            print(f"처리 결과: {'성공' if result.processing_success else '실패'}")
            if result.processing_success and result.extracted_requirement:
                req = result.extracted_requirement
                print(f"  제품: {req.target_product}")
                print(f"  수량: {req.required_quantity}")
                print(f"  최대시간: {req.max_time}")
                print(f"  최소품질: {req.min_quality}")
                print(f"  자원수: {len(req.available_resources)}")
            else:
                print(f"  오류: {result.error_message}")


def create_undefined_input_handler() -> UndefinedInputSourceHandler:
    """Undefined Input Source 핸들러 생성"""
    handler = UndefinedInputSourceHandler()
    
    print("Undefined Input Source 핸들러 준비 완료")
    return handler


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== Undefined Input Source 핸들러 테스트 ===")
    
    try:
        # 핸들러 생성
        handler = create_undefined_input_handler()
        
        # 다양한 입력 시연
        handler.demonstrate_various_inputs()
        
        # 온톨로지 생성기와 연동 테스트
        print("\n=== 온톨로지 생성기 연동 테스트 ===")
        
        # 테스트 입력
        test_input = "스마트폰 50개를 고품질로 제조해주세요"
        
        # 입력 처리
        processing_result = handler.process_undefined_input(test_input)
        
        if processing_result.processing_success:
            print(f"입력 처리 성공: {processing_result.source_type}")
            
            # 온톨로지 생성기로 시나리오 생성
            generator = create_ontology_based_scenario_generator()
            generated_scenario = generator.generate_scenario_from_requirement(processing_result.extracted_requirement)
            
            print(f"시나리오 생성 완료: {generated_scenario.scenario_name}")
            
            # 정리
            generator.cleanup()
        else:
            print(f"입력 처리 실패: {processing_result.error_message}")
        
        print("\n테스트 완료")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()