# -*- coding: utf-8 -*-
"""
SimPy 코드 생성기

추론 엔진에서 생성된 지시사항을 기반으로 실행 가능한 SimPy 시뮬레이션 코드를 생성합니다.
"""

from typing import Dict, List, Any, Optional, Tuple
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

class SimPyCodeGeneratorError(Exception):
    """코드 생성기 에러"""
    pass

class SimPyCodeGenerator:
    """SimPy 시뮬레이션 코드 자동 생성기"""
    
    def __init__(self, ontology, instances):
        """
        Args:
            ontology: ManufacturingOntology 인스턴스
            instances: 온톨로지 인스턴스 딕셔너리
        """
        self.ontology = ontology
        self.instances = instances
        self.generated_code = {}
        self.imports = set()
        
    def generate_simulation_code(self, instructions: Dict[str, Any], 
                               output_path: Optional[str] = None) -> str:
        """
        추론 지시사항을 기반으로 완전한 SimPy 시뮬레이션 코드를 생성합니다.
        
        Args:
            instructions: 추론 엔진에서 생성한 지시사항
            output_path: 생성된 코드를 저장할 파일 경로 (선택사항)
            
        Returns:
            생성된 SimPy 코드 문자열
        """
        try:
            logger.info("SimPy 시뮬레이션 코드 생성 시작")
            
            # 필수 import 설정
            self._setup_imports()
            
            # 코드 섹션별로 생성
            code_sections = {
                "imports": self._generate_imports(),
                "resources": self._generate_resources(instructions),
                "processes": self._generate_processes(instructions),
                "workflows": self._generate_workflows(instructions),
                "main": self._generate_main_function(instructions)
            }
            
            # 전체 코드 조합
            full_code = self._assemble_full_code(code_sections)
            
            # 파일로 저장 (선택사항)
            if output_path:
                self._save_code_to_file(full_code, output_path)
            
            logger.info("SimPy 시뮬레이션 코드 생성 완료")
            return full_code
            
        except Exception as e:
            logger.error(f"SimPy 코드 생성 실패: {e}")
            raise SimPyCodeGeneratorError(f"SimPy 코드 생성 실패: {e}")
    
    def _setup_imports(self):
        """필요한 import 구문들을 설정합니다."""
        required_imports = {
            "import simpy",
            "import sys",
            "from pathlib import Path",
            "from typing import Dict, List, Any",
            
            # 프레임워크 import
            "from src.core.simulation_engine import SimulationEngine",
            "from src.core.resource_manager import AdvancedResourceManager", 
            "from src.core.material_supply_manager import MaterialSupplyManager",
            "from src.core.report_manager import ReportManager",
            
            # 자원 import
            "from src.Resource.machine import Machine",
            "from src.Resource.buffer import Buffer",
            "from src.Resource.product import Product, RawMaterial, SemiFinishedGood, FinishedGood",
            "from src.Resource.worker import Worker",
            "from src.Resource.transport import AGV, ConveyorBelt",
            
            # 공정 import
            "from src.Processes.manufacturing_process import ManufacturingProcess",
            "from src.Processes.assembly_process import AssemblyProcess",
            "from src.Processes.transport_process import TransportProcess",
            "from src.Processes.quality_control_process import QualityControlProcess",
            
            # 워크플로우 import
            "from src.Flow.process_chain import ProcessChain",
            "from src.Flow.multi_group_flow import MultiGroupFlow"
        }
        self.imports.update(required_imports)
    
    def _generate_imports(self) -> str:
        """import 구문들을 생성합니다."""
        imports_list = sorted(list(self.imports))
        return "\n".join(imports_list)
    
    def _generate_resources(self, instructions: Dict[str, Any]) -> str:
        """자원 정의 코드를 생성합니다."""
        code_lines = []
        code_lines.append("def create_resources(env) -> Dict[str, Any]:")
        code_lines.append('    """제조 자원들을 생성합니다."""')
        code_lines.append("    resources = {}")
        code_lines.append("")
        
        # 기계 생성
        code_lines.append("    # 제조 기계들")
        machines = self.instances.get("machines", {})
        for machine_id, machine_instance in machines.items():
            machine_name = getattr(machine_instance, 'hasKoreanName', [machine_id])[0]
            capacity = getattr(machine_instance, 'hasCapacity', [1])[0]
            
            code_lines.append(f'    resources["{machine_id}"] = Machine(')
            code_lines.append(f'        env=env,')
            code_lines.append(f'        machine_id="{machine_id}",')
            code_lines.append(f'        machine_name="{machine_name}",')
            code_lines.append(f'        capacity={capacity},')
            code_lines.append(f'        failure_rate=0.05,')
            code_lines.append(f'        repair_time=30.0')
            code_lines.append(f'    )')
        
        code_lines.append("")
        
        # 버퍼 생성
        code_lines.append("    # 중간 버퍼들")
        buffers = self.instances.get("buffers", {})
        for buffer_id, buffer_instance in buffers.items():
            buffer_name = getattr(buffer_instance, 'hasKoreanName', [buffer_id])[0]
            capacity = getattr(buffer_instance, 'hasCapacity', [100])[0]
            
            code_lines.append(f'    resources["{buffer_id}"] = Buffer(')
            code_lines.append(f'        env=env,')
            code_lines.append(f'        buffer_id="{buffer_id}",')
            code_lines.append(f'        buffer_name="{buffer_name}",')
            code_lines.append(f'        capacity={capacity},')
            code_lines.append(f'        policy="FIFO"')
            code_lines.append(f'    )')
        
        code_lines.append("")
        
        # 제품 생성
        code_lines.append("    # 제품 정의들")
        products = self.instances.get("products", {})
        for product_id, product_instance in products.items():
            product_name = getattr(product_instance, 'hasKoreanName', [product_id])[0]
            product_type = type(product_instance).__name__
            
            if product_type == "RawMaterial":
                class_name = "RawMaterial"
            elif product_type == "SemiFinishedGood":
                class_name = "SemiFinishedGood"
            elif product_type == "FinishedGood":
                class_name = "FinishedGood"
            else:
                class_name = "Product"
            
            code_lines.append(f'    resources["{product_id}"] = {class_name}(')
            code_lines.append(f'        product_id="{product_id}",')
            code_lines.append(f'        product_name="{product_name}",')
            code_lines.append(f'        unit_cost=10.0,')
            code_lines.append(f'        processing_time=1.0')
            code_lines.append(f'    )')
        
        code_lines.append("")
        code_lines.append("    return resources")
        code_lines.append("")
        
        return "\n".join(code_lines)
    
    def _generate_processes(self, instructions: Dict[str, Any]) -> str:
        """공정 정의 코드를 생성합니다."""
        code_lines = []
        code_lines.append("def create_processes(env, resources) -> Dict[str, Any]:")
        code_lines.append('    """제조 공정들을 생성합니다."""')
        code_lines.append("    processes = {}")
        code_lines.append("")
        
        # 자원 할당 지시사항 처리
        resource_assignments = instructions.get("resource_assignments", [])
        process_machine_map = {}
        
        for assignment in resource_assignments:
            process_id = assignment.get("process_id")
            machine_id = assignment.get("machine_id")
            if process_id and machine_id:
                if process_id not in process_machine_map:
                    process_machine_map[process_id] = []
                process_machine_map[process_id].append(machine_id)
        
        # 공정 인스턴스들을 기반으로 코드 생성
        processes = self.instances.get("processes", {})
        for process_id, process_instance in processes.items():
            process_name = getattr(process_instance, 'hasKoreanName', [process_id])[0]
            processing_time = getattr(process_instance, 'hasProcessingTime', [10.0])[0]
            
            # 입력/출력 자원 추출
            input_resources = self._extract_process_resources(process_instance, "hasInput")
            output_resources = self._extract_process_resources(process_instance, "hasOutput")
            
            # 할당된 기계들 추출
            assigned_machines = process_machine_map.get(process_id, [])
            machines_str = f'[{", ".join([f"resources[\\"{m}\\"]" for m in assigned_machines])}]'
            
            # 공정 타입 결정
            process_type = type(process_instance).__name__
            if process_type == "AssemblyProcess":
                class_name = "AssemblyProcess"
            elif process_type == "QualityControlProcess":
                class_name = "QualityControlProcess"
            else:
                class_name = "ManufacturingProcess"
            
            code_lines.append(f'    processes["{process_id}"] = {class_name}(')
            code_lines.append(f'        env=env,')
            code_lines.append(f'        process_id="{process_id}",')
            code_lines.append(f'        process_name="{process_name}",')
            code_lines.append(f'        machines={machines_str},')
            code_lines.append(f'        processing_time={processing_time},')
            code_lines.append(f'        input_resources={input_resources},')
            code_lines.append(f'        output_resources={output_resources}')
            code_lines.append(f'    )')
            code_lines.append("")
        
        code_lines.append("    return processes")
        code_lines.append("")
        
        return "\n".join(code_lines)
    
    def _generate_workflows(self, instructions: Dict[str, Any]) -> str:
        """워크플로우 정의 코드를 생성합니다."""
        code_lines = []
        code_lines.append("def create_workflows(processes) -> Dict[str, ProcessChain]:")
        code_lines.append('    """공정 체인들을 생성합니다."""')
        code_lines.append("    workflows = {}")
        code_lines.append("")
        
        # 워크플로우 체인 지시사항 처리
        workflow_chains = instructions.get("workflow_chains", [])
        
        for chain_info in workflow_chains:
            line_id = chain_info.get("line_id")
            sequences = chain_info.get("sequences", [])
            
            if sequences:
                # 공정 순서 체인 생성
                process_chain = []
                processed_pairs = set()
                
                # 시작 공정 찾기
                predecessors = {seq["successor"] for seq in sequences}
                successors = {seq["predecessor"] for seq in sequences}
                start_processes = successors - predecessors
                
                if start_processes:
                    current_process = list(start_processes)[0]
                    process_chain.append(current_process)
                    
                    # 체인 구성
                    while True:
                        next_process = None
                        for seq in sequences:
                            if seq["predecessor"] == current_process:
                                pair = (seq["predecessor"], seq["successor"])
                                if pair not in processed_pairs:
                                    next_process = seq["successor"]
                                    processed_pairs.add(pair)
                                    break
                        
                        if next_process and next_process not in process_chain:
                            process_chain.append(next_process)
                            current_process = next_process
                        else:
                            break
                
                # 체인 코드 생성
                if len(process_chain) >= 2:
                    chain_elements = " >> ".join([f'processes["{p}"]' for p in process_chain])
                    code_lines.append(f'    workflows["line_{line_id}"] = {chain_elements}')
                    code_lines.append("")
        
        code_lines.append("    return workflows")
        code_lines.append("")
        
        return "\n".join(code_lines)
    
    def _generate_main_function(self, instructions: Dict[str, Any]) -> str:
        """메인 시뮬레이션 실행 함수를 생성합니다."""
        code_lines = []
        code_lines.append("def run_refrigerator_simulation():")
        code_lines.append('    """자동 생성된 냉장고 제조 시뮬레이션을 실행합니다."""')
        code_lines.append('    print("=== 자동 생성된 냉장고 제조 시뮬레이션 ===\\n")')
        code_lines.append("")
        
        code_lines.append("    # 시뮬레이션 환경 초기화")
        code_lines.append("    env = simpy.Environment()")
        code_lines.append("")
        
        code_lines.append("    # 자원 생성")
        code_lines.append("    resources = create_resources(env)")
        code_lines.append("")
        
        code_lines.append("    # 공정 생성") 
        code_lines.append("    processes = create_processes(env, resources)")
        code_lines.append("")
        
        code_lines.append("    # 워크플로우 생성")
        code_lines.append("    workflows = create_workflows(processes)")
        code_lines.append("")
        
        code_lines.append("    # 시뮬레이션 엔진 초기화")
        code_lines.append("    engine = SimulationEngine(env)")
        code_lines.append("    resource_manager = AdvancedResourceManager(env)")
        code_lines.append("    supply_manager = MaterialSupplyManager(env)")
        code_lines.append("    report_manager = ReportManager()")
        code_lines.append("")
        
        code_lines.append("    # 자원 등록")
        code_lines.append("    for resource_id, resource in resources.items():")
        code_lines.append("        resource_manager.register_resource(resource_id, resource)")
        code_lines.append("")
        
        code_lines.append("    # 워크플로우 실행")
        code_lines.append("    for workflow_id, workflow in workflows.items():")
        code_lines.append("        print(f'워크플로우 {workflow_id} 시작')")
        code_lines.append("        engine.run_workflow(workflow, initial_quantity=5)")
        code_lines.append("")
        
        code_lines.append("    # 시뮬레이션 실행")
        code_lines.append("    print('시뮬레이션 실행 중...')")
        code_lines.append("    env.run(until=480)  # 8시간 시뮬레이션")
        code_lines.append("")
        
        code_lines.append("    # 결과 리포트")
        code_lines.append("    report_manager.generate_comprehensive_report(")
        code_lines.append("        resources=list(resources.values()),")
        code_lines.append("        processes=list(processes.values())")
        code_lines.append("    )")
        code_lines.append("")
        code_lines.append('    print("\\n=== 시뮬레이션 완료 ===")')
        code_lines.append("")
        
        code_lines.append('if __name__ == "__main__":')
        code_lines.append("    # 프로젝트 루트를 파이썬 모듈 검색 경로에 추가")
        code_lines.append("    project_root = Path(__file__).parent.parent.parent")
        code_lines.append("    sys.path.insert(0, str(project_root))")
        code_lines.append("")
        code_lines.append("    run_refrigerator_simulation()")
        
        return "\n".join(code_lines)
    
    def _extract_process_resources(self, process_instance, property_name: str) -> Dict[str, float]:
        """공정의 입력/출력 자원을 추출합니다."""
        resources = {}
        
        if hasattr(process_instance, property_name):
            property_values = getattr(process_instance, property_name)
            for resource in property_values:
                if hasattr(resource, 'name'):
                    resource_id = resource.name
                    resources[resource_id] = 1.0  # 기본 수량
        
        return resources
    
    def _assemble_full_code(self, code_sections: Dict[str, str]) -> str:
        """전체 코드를 조합합니다."""
        header = f'''# -*- coding: utf-8 -*-
"""
자동 생성된 냉장고 제조 시뮬레이션
온톨로지 기반 SWRL 추론을 통해 자동 생성됨

생성 시각: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

'''
        
        full_code_parts = [
            header,
            code_sections["imports"],
            "\n\n",
            code_sections["resources"], 
            "\n",
            code_sections["processes"],
            "\n", 
            code_sections["workflows"],
            "\n",
            code_sections["main"]
        ]
        
        return "".join(full_code_parts)
    
    def _save_code_to_file(self, code: str, file_path: str):
        """생성된 코드를 파일로 저장합니다."""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(code)
            logger.info(f"코드 파일 저장 완료: {file_path}")
        except Exception as e:
            logger.error(f"코드 파일 저장 실패: {e}")
            raise SimPyCodeGeneratorError(f"코드 파일 저장 실패: {e}")
    
    def generate_code_summary(self, instructions: Dict[str, Any]) -> Dict[str, Any]:
        """생성될 코드의 요약 정보를 반환합니다."""
        summary = {
            "total_resources": len(self.instances.get("machines", {})) + 
                             len(self.instances.get("buffers", {})) + 
                             len(self.instances.get("products", {})),
            "total_processes": len(self.instances.get("processes", {})),
            "workflow_chains": len(instructions.get("workflow_chains", [])),
            "resource_assignments": len(instructions.get("resource_assignments", [])),
            "buffer_configurations": len(instructions.get("buffer_configurations", [])),
            "transport_processes": len(instructions.get("transport_processes", [])),
            "validation_checks": len(instructions.get("validation_checks", []))
        }
        
        return summary