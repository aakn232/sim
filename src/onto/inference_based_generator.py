# -*- coding: utf-8 -*-
"""
추론 기반 워크플로우 생성기 (Inference-Based Workflow Generator)

이 모듈은 Pellet 추론기의 결과를 기반으로 논리적으로 검증된 
제조 워크플로우를 자동 생성합니다.

핵심 기능:
- SWRL 추론 결과 파싱 및 해석
- 논리적 근거가 있는 프로세스 시퀀싱
- 추론 과정 완전 추적
- 일관성 검증 자동 수행

아키텍처:
SWRL Rules → Pellet Reasoner → Inferred Facts → Logically Validated Workflows
"""

import os
import sys
from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime
import json

# 프로젝트 루트 경로 추가
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.onto.ontology import GeneralizedManufacturingOntology
from src.onto.swrl_engine import EnhancedSWRLInferenceEngine


@dataclass
class InferenceTrace:
    """추론 과정 추적 정보"""
    rule_id: str
    rule_text: str
    triggered_by: List[str]  # 규칙을 발동시킨 사실들
    inferred_facts: List[str]  # 추론된 새로운 사실들
    timestamp: str
    confidence: float = 1.0


@dataclass
class LogicalWorkflowNode:
    """논리적 워크플로우 노드"""
    node_id: str
    node_type: str  # "process", "decision", "merge", "split"
    process_info: Optional[Dict[str, Any]] = None
    logical_dependencies: List[str] = field(default_factory=list)
    inference_basis: List[str] = field(default_factory=list)  # 이 노드의 추론 근거
    confidence_score: float = 1.0


@dataclass
class ValidatedWorkflow:
    """검증된 워크플로우"""
    workflow_id: str
    target_product: str
    workflow_nodes: List[LogicalWorkflowNode]
    logical_sequences: List[Tuple[str, str]]
    inference_traces: List[InferenceTrace]
    consistency_verified: bool
    total_confidence: float
    generation_metadata: Dict[str, Any]


class InferenceBasedWorkflowGenerator:
    """추론 기반 워크플로우 생성기"""
    
    def __init__(self, swrl_engine: EnhancedSWRLInferenceEngine):
        """추론 기반 워크플로우 생성기 초기화
        
        Args:
            swrl_engine: 강화된 SWRL 추론 엔진
        """
        self.swrl_engine = swrl_engine
        self.ontology_manager = swrl_engine.ontology_manager
        
        # 추론 기록 저장소
        self.inference_traces: List[InferenceTrace] = []
        self.generated_workflows: List[ValidatedWorkflow] = []
        
        print("추론 기반 워크플로우 생성기 초기화 완료")
    
    def generate_logically_validated_workflow(self, target_product: str, 
                                            available_resources: List[str],
                                            constraints: Optional[Dict[str, Any]] = None) -> ValidatedWorkflow:
        """논리적으로 검증된 워크플로우 생성
        
        Args:
            target_product: 목표 제품
            available_resources: 가용 자원 목록
            constraints: 제약 조건
            
        Returns:
            검증된 워크플로우
        """
        print(f"=== 논리적 검증된 워크플로우 생성 시작 ===")
        print(f"목표 제품: {target_product}")
        print(f"가용 자원: {len(available_resources)}개")
        
        generation_start = datetime.now()
        
        # 1. SWRL 추론 엔진을 통한 기본 워크플로우 추론
        basic_workflow = self.swrl_engine.infer_manufacturing_workflow(
            target_product, available_resources, constraints
        )
        
        # 2. 추론 결과 분석 및 검증
        inference_metadata = basic_workflow.get("inference_metadata", {})
        consistency_verified = inference_metadata.get("consistency_check", False)
        
        # 3. 논리적 워크플로우 노드 생성
        workflow_nodes = self._create_logical_workflow_nodes(
            basic_workflow["inferred_processes"],
            basic_workflow.get("resource_allocations", {}),
            inference_metadata
        )
        
        # 4. 논리적 시퀀스 검증 및 구성
        logical_sequences = self._validate_and_create_logical_sequences(
            basic_workflow.get("workflow_sequence", []),
            workflow_nodes
        )
        
        # 5. 추론 과정 추적
        inference_traces = self._create_inference_traces(
            basic_workflow,
            inference_metadata
        )
        
        # 6. 전체 신뢰도 계산
        total_confidence = self._calculate_workflow_confidence(
            workflow_nodes, logical_sequences, inference_traces
        )
        
        # 7. 검증된 워크플로우 구성
        generation_end = datetime.now()
        workflow_id = f"inferred_workflow_{target_product}_{generation_start.strftime('%Y%m%d_%H%M%S')}"
        
        validated_workflow = ValidatedWorkflow(
            workflow_id=workflow_id,
            target_product=target_product,
            workflow_nodes=workflow_nodes,
            logical_sequences=logical_sequences,
            inference_traces=inference_traces,
            consistency_verified=consistency_verified,
            total_confidence=total_confidence,
            generation_metadata={
                "generation_time": (generation_end - generation_start).total_seconds(),
                "timestamp": generation_end.isoformat(),
                "available_resources": available_resources,
                "constraints": constraints or {},
                "swrl_rules_applied": len(self.swrl_engine.rules),
                "pellet_inference_time": inference_metadata.get("execution_time", 0)
            }
        )
        
        # 8. 생성된 워크플로우 저장
        self.generated_workflows.append(validated_workflow)
        self.inference_traces.extend(inference_traces)
        
        print(f"논리적 검증된 워크플로우 생성 완료:")
        print(f"  - 워크플로우 ID: {workflow_id}")
        print(f"  - 노드 수: {len(workflow_nodes)}")
        print(f"  - 논리적 시퀀스: {len(logical_sequences)}개")
        print(f"  - 일관성 검증: {'통과' if consistency_verified else '실패'}")
        print(f"  - 전체 신뢰도: {total_confidence:.2%}")
        print(f"  - 생성 시간: {validated_workflow.generation_metadata['generation_time']:.2f}초")
        
        return validated_workflow
    
    def _create_logical_workflow_nodes(self, processes: List[Dict[str, Any]], 
                                     resource_allocations: Dict[str, List[str]],
                                     inference_metadata: Dict[str, Any]) -> List[LogicalWorkflowNode]:
        """논리적 워크플로우 노드 생성"""
        print("논리적 워크플로우 노드 생성 중...")
        
        nodes = []
        
        for process in processes:
            process_id = process.get("process_id", "unknown")
            
            # 추론 근거 수집
            inference_basis = []
            if process.get("is_executable", False):
                inference_basis.append("canExecute 추론 규칙 적용")
            if process.get("is_schedulable", False):
                inference_basis.append("canSchedule 추론 규칙 적용")
            
            # 논리적 종속성 분석
            logical_dependencies = []
            if process_id in resource_allocations:
                allocated_resources = resource_allocations[process_id]
                logical_dependencies.extend([f"requires:{res}" for res in allocated_resources])
            
            # 신뢰도 점수 계산
            confidence_score = self._calculate_node_confidence(process, inference_metadata)
            
            node = LogicalWorkflowNode(
                node_id=process_id,
                node_type="process",
                process_info={
                    "name": process.get("process_name", process_id),
                    "type": process.get("process_type", "Unknown"),
                    "processing_time": process.get("processing_time", 0),
                    "setup_time": process.get("setup_time", 0),
                    "priority": process.get("priority", 5)
                },
                logical_dependencies=logical_dependencies,
                inference_basis=inference_basis,
                confidence_score=confidence_score
            )
            
            nodes.append(node)
        
        print(f"논리적 워크플로우 노드 생성 완료: {len(nodes)}개")
        return nodes
    
    def _validate_and_create_logical_sequences(self, basic_sequences: List[Tuple[str, str]], 
                                             workflow_nodes: List[LogicalWorkflowNode]) -> List[Tuple[str, str]]:
        """논리적 시퀀스 검증 및 생성"""
        print("논리적 시퀀스 검증 중...")
        
        validated_sequences = []
        node_ids = {node.node_id for node in workflow_nodes}
        
        for pred, succ in basic_sequences:
            # 노드 존재 확인
            if pred in node_ids and succ in node_ids:
                # 논리적 종속성 확인
                if self._validate_logical_dependency(pred, succ, workflow_nodes):
                    validated_sequences.append((pred, succ))
                    print(f"  검증된 시퀀스: {pred} → {succ}")
                else:
                    print(f"  논리적 종속성 실패: {pred} → {succ}")
            else:
                print(f"  노드 부재로 제외: {pred} → {succ}")
        
        print(f"논리적 시퀀스 검증 완료: {len(validated_sequences)}개 검증됨")
        return validated_sequences
    
    def _validate_logical_dependency(self, predecessor: str, successor: str, 
                                   workflow_nodes: List[LogicalWorkflowNode]) -> bool:
        """논리적 종속성 검증"""
        # 간단한 논리적 종속성 검증 (실제로는 더 복잡한 로직 필요)
        
        pred_node = next((n for n in workflow_nodes if n.node_id == predecessor), None)
        succ_node = next((n for n in workflow_nodes if n.node_id == successor), None)
        
        if not pred_node or not succ_node:
            return False
        
        # 프로세스 타입 기반 검증
        pred_type = pred_node.process_info.get("type", "") if pred_node.process_info else ""
        succ_type = succ_node.process_info.get("type", "") if succ_node.process_info else ""
        
        # 기본 논리적 규칙: 제조 → 조립 → 품질관리
        logical_order = {
            "ManufacturingProcess": 1,
            "AssemblyProcess": 2,
            "QualityControlProcess": 3,
            "TransportProcess": 4
        }
        
        pred_order = logical_order.get(pred_type, 0)
        succ_order = logical_order.get(succ_type, 0)
        
        # 순서가 논리적으로 맞는지 확인
        return pred_order <= succ_order
    
    def _create_inference_traces(self, basic_workflow: Dict[str, Any], 
                               inference_metadata: Dict[str, Any]) -> List[InferenceTrace]:
        """추론 과정 추적 생성"""
        traces = []
        
        timestamp = inference_metadata.get("timestamp", datetime.now().isoformat())
        
        # 실행 가능성 추론 추적
        if basic_workflow.get("inferred_processes"):
            trace = InferenceTrace(
                rule_id="execution_inference",
                rule_text="Process(?p) ∧ hasInput(?p, ?i) → canExecute(?p)",
                triggered_by=["프로세스 입력 조건 만족"],
                inferred_facts=[f"canExecute({p['process_id']})" for p in basic_workflow["inferred_processes"]],
                timestamp=timestamp,
                confidence=0.95
            )
            traces.append(trace)
        
        # 스케줄링 추론 추적
        schedulable_processes = [p for p in basic_workflow.get("inferred_processes", []) 
                               if p.get("is_schedulable", False)]
        if schedulable_processes:
            trace = InferenceTrace(
                rule_id="scheduling_inference",
                rule_text="Process(?p) ∧ requiresResource(?p, ?r) ∧ isAvailable(?r, true) → canSchedule(?p)",
                triggered_by=["자원 가용성 조건 만족"],
                inferred_facts=[f"canSchedule({p['process_id']})" for p in schedulable_processes],
                timestamp=timestamp,
                confidence=0.90
            )
            traces.append(trace)
        
        # 자원 할당 추론 추적
        if basic_workflow.get("resource_allocations"):
            allocations = basic_workflow["resource_allocations"]
            inferred_facts = [f"canAllocateResource({proc}, {res})" 
                            for proc, resources in allocations.items() 
                            for res in resources]
            
            trace = InferenceTrace(
                rule_id="allocation_inference", 
                rule_text="Process(?p) ∧ requiresResource(?p, ?r) ∧ isAvailable(?r, true) → canAllocateResource(?p, ?r)",
                triggered_by=["프로세스 자원 요구사항 및 자원 가용성"],
                inferred_facts=inferred_facts,
                timestamp=timestamp,
                confidence=0.88
            )
            traces.append(trace)
        
        return traces
    
    def _calculate_node_confidence(self, process: Dict[str, Any], 
                                 inference_metadata: Dict[str, Any]) -> float:
        """노드 신뢰도 계산"""
        base_confidence = 0.8
        
        # 실행 가능성에 따른 보정
        if process.get("is_executable", False):
            base_confidence += 0.1
        
        # 스케줄링 가능성에 따른 보정
        if process.get("is_schedulable", False):
            base_confidence += 0.05
        
        # 일관성 검사 결과에 따른 보정
        if inference_metadata.get("consistency_check", False):
            base_confidence += 0.05
        
        return min(base_confidence, 1.0)
    
    def _calculate_workflow_confidence(self, workflow_nodes: List[LogicalWorkflowNode],
                                     logical_sequences: List[Tuple[str, str]],
                                     inference_traces: List[InferenceTrace]) -> float:
        """전체 워크플로우 신뢰도 계산"""
        if not workflow_nodes:
            return 0.0
        
        # 노드 평균 신뢰도
        node_confidence = sum(node.confidence_score for node in workflow_nodes) / len(workflow_nodes)
        
        # 시퀀스 검증률
        total_possible_sequences = len(workflow_nodes) * (len(workflow_nodes) - 1)
        sequence_validation_rate = len(logical_sequences) / max(total_possible_sequences, 1) if total_possible_sequences > 0 else 1.0
        
        # 추론 추적 신뢰도
        trace_confidence = sum(trace.confidence for trace in inference_traces) / len(inference_traces) if inference_traces else 0.8
        
        # 가중 평균 계산
        total_confidence = (
            node_confidence * 0.5 + 
            sequence_validation_rate * 0.3 + 
            trace_confidence * 0.2
        )
        
        return min(total_confidence, 1.0)
    
    def export_workflow_analysis(self, workflow: ValidatedWorkflow, output_file: str):
        """워크플로우 분석 결과 내보내기"""
        analysis_data = {
            "workflow_id": workflow.workflow_id,
            "target_product": workflow.target_product,
            "generation_timestamp": workflow.generation_metadata.get("timestamp", ""),
            "consistency_verified": workflow.consistency_verified,
            "total_confidence": workflow.total_confidence,
            "generation_metadata": workflow.generation_metadata,
            
            "workflow_nodes": [
                {
                    "node_id": node.node_id,
                    "node_type": node.node_type,
                    "process_info": node.process_info,
                    "logical_dependencies": node.logical_dependencies,
                    "inference_basis": node.inference_basis,
                    "confidence_score": node.confidence_score
                }
                for node in workflow.workflow_nodes
            ],
            
            "logical_sequences": [
                {"predecessor": pred, "successor": succ}
                for pred, succ in workflow.logical_sequences
            ],
            
            "inference_traces": [
                {
                    "rule_id": trace.rule_id,
                    "rule_text": trace.rule_text,
                    "triggered_by": trace.triggered_by,
                    "inferred_facts": trace.inferred_facts,
                    "timestamp": trace.timestamp,
                    "confidence": trace.confidence
                }
                for trace in workflow.inference_traces
            ]
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(analysis_data, f, ensure_ascii=False, indent=2)
        
        print(f"워크플로우 분석 결과 저장 완료: {output_file}")
    
    def get_generator_statistics(self) -> Dict[str, Any]:
        """생성기 통계 정보"""
        return {
            "total_workflows_generated": len(self.generated_workflows),
            "total_inference_traces": len(self.inference_traces),
            "average_workflow_confidence": sum(w.total_confidence for w in self.generated_workflows) / len(self.generated_workflows) if self.generated_workflows else 0,
            "consistency_success_rate": sum(1 for w in self.generated_workflows if w.consistency_verified) / len(self.generated_workflows) if self.generated_workflows else 0,
            "average_generation_time": sum(w.generation_metadata.get("generation_time", 0) for w in self.generated_workflows) / len(self.generated_workflows) if self.generated_workflows else 0
        }


def create_inference_based_generator(swrl_engine: EnhancedSWRLInferenceEngine) -> InferenceBasedWorkflowGenerator:
    """추론 기반 워크플로우 생성기 생성"""
    generator = InferenceBasedWorkflowGenerator(swrl_engine)
    
    print("추론 기반 워크플로우 생성기 준비 완료")
    return generator


# 모듈 테스트용 메인 함수
if __name__ == "__main__":
    print("=== 추론 기반 워크플로우 생성기 테스트 ===")
    
    try:
        # 필요한 모듈들 import
        from src.onto.ontology import create_generalized_manufacturing_ontology
        from src.onto.swrl_engine import create_enhanced_swrl_engine
        
        # 온톨로지 및 SWRL 엔진 생성
        ont_manager = create_generalized_manufacturing_ontology()
        swrl_engine = create_enhanced_swrl_engine(ont_manager)
        
        # 추론 기반 워크플로우 생성기 생성
        workflow_generator = create_inference_based_generator(swrl_engine)
        
        # 테스트 워크플로우 생성
        print("\n=== 테스트 워크플로우 생성 ===")
        test_resources = ["cnc_machine_1", "assembly_robot_1", "quality_inspector_1", "transport_agv_1"]
        test_constraints = {"max_time": 180, "min_quality": 0.95}
        
        validated_workflow = workflow_generator.generate_logically_validated_workflow(
            target_product="test_product_inference",
            available_resources=test_resources,
            constraints=test_constraints
        )
        
        # 결과 출력
        print(f"\n생성된 워크플로우:")
        print(f"  ID: {validated_workflow.workflow_id}")
        print(f"  노드 수: {len(validated_workflow.workflow_nodes)}")
        print(f"  시퀀스 수: {len(validated_workflow.logical_sequences)}")
        print(f"  추론 추적 수: {len(validated_workflow.inference_traces)}")
        print(f"  일관성 검증: {validated_workflow.consistency_verified}")
        print(f"  전체 신뢰도: {validated_workflow.total_confidence:.2%}")
        
        # 워크플로우 분석 결과 내보내기
        analysis_file = f"workflow_analysis_{validated_workflow.workflow_id}.json"
        workflow_generator.export_workflow_analysis(validated_workflow, analysis_file)
        
        # 생성기 통계 출력
        print(f"\n생성기 통계:")
        stats = workflow_generator.get_generator_statistics()
        for key, value in stats.items():
            if isinstance(value, float):
                print(f"  {key}: {value:.3f}")
            else:
                print(f"  {key}: {value}")
        
        # 정리
        ont_manager.cleanup()
        print("\n테스트 완료")
        
    except Exception as e:
        print(f"테스트 중 오류 발생: {e}")
        import traceback
        traceback.print_exc()