# Config.yaml 요소 정리

이 문서는 `config.yaml` 파일에 정의된 시뮬레이션 요소들의 이름, 갯수, 유형을 정리한 요약입니다.

## 1. 메타데이터 및 글로벌 설정

| 요소 | 값 |
|------|-----|
| 이름 | 냉장고 제조공정 |
| 버전 | 1.0 |
| 설명 | 4라인 파이프라인 기반 냉장고 제조 시뮬레이션 |
| 저자 | 시뮬레이션 자동생성 시스템 |
| 생성일 | 2025-01-30 |
| 시뮬레이션 시간 | 1000 |
| 랜덤 시드 | 42 |
| 로그 레벨 | INFO |

## 2. 제품 자원 (Products)

### 2.1 원자재 (Raw Materials)
| ID | 이름 | 유형 | 갯수 |
|----|------|------|------|
| R_SIDE_S | SidePanelSheet | RAW_MATERIAL | 1 |
| R_BACK_S | BackSheet | RAW_MATERIAL | 1 |
| R_TOP_S | TopCoverSheet | RAW_MATERIAL | 1 |
| R_SUPPORT_S | TopPanelSupportSheet | RAW_MATERIAL | 1 |
| **합계** | | | **4** |

### 2.2 반제품 (Semi-finished)
| ID | 이름 | 유형 | 갯수 |
|----|------|------|------|
| R_SIDE_P | SidePanel | SEMI_FINISHED | 1 |
| R_BACK_P | BackPanel | SEMI_FINISHED | 1 |
| R_TOP_P | TopCover | SEMI_FINISHED | 1 |
| R_SUPPORT_P | TopPanelSupport | SEMI_FINISHED | 1 |
| R_DOOR_SHELL | DoorShellAssembly | SEMI_FINISHED | 1 |
| R_MAIN_BODY | RefrigeratorMainBody | SEMI_FINISHED | 1 |
| R_HINGE | Hinge | SEMI_FINISHED | 1 |
| R_FUNC_PART | FunctionalPart | SEMI_FINISHED | 1 |
| R_FOAMED_DOOR_SHELL | FoamedDoorShell | SEMI_FINISHED | 1 |
| R_ASSEMBLED_BODY | AssembledBody | SEMI_FINISHED | 1 |
| R_HINGE_ATTACHED | HingeAttachedBody | SEMI_FINISHED | 1 |
| R_DOOR_ATTACHED | DoorAttachedBody | SEMI_FINISHED | 1 |
| R_FUNCTIONAL_BODY | FunctionalBody | SEMI_FINISHED | 1 |
| **합계** | | | **13** |

### 2.3 완제품 (Finished Products)
| ID | 이름 | 유형 | 갯수 |
|----|------|------|------|
| R_FINAL | FinishedRefrigerator | FINISHED_PRODUCT | 1 |
| R_FINISHED | FinishedRefrigerator | FINISHED_PRODUCT | 1 |
| **합계** | | | **2** |

**제품 자원 총합계: 19개**

## 3. 기계 자원 (Machines)

| ID | 이름 | 용량 | 처리시간 | 유형 | 갯수 |
|----|------|------|----------|------|------|
| PRESS_M1-M4 | 프레스기계1-4 | 1 | 1.0 | 프레스 기계 | 4 |
| ASSEMBLY_R1-R4 | 도어조립로봇1-4 | 1 | 25.0 | 조립 로봇 | 4 |
| FILLING_M1-M4 | 발포충진기1-4 | 1 | 50.0 | 발포 충진기 | 4 |
| FINAL_R1-R4 | 최종조립로봇1-4 | 1 | 20.0 | 최종 조립 로봇 | 4 |
| INSPECT_M1-M4 | 품질검사기1-4 | 1 | 15.0 | 품질 검사기 | 4 |
| WAREHOUSE_M1 | 자재창고장비 | 1 | 2.0 | 창고 장비 | 1 |
| **합계** | | | | | **21** |

## 4. 작업자 자원 (Workers)

| ID | 이름 | 스킬 | 작업 속도 | 갯수 |
|----|------|------|----------|------|
| INSPECT_W1-W4 | 품질검사작업자1-4 | quality_inspection | 1.0 | 4 |
| **합계** | | | | **4** |

## 5. 운송 자원 (Transports)

### 5.1 창고 AGV
| ID | 이름 | 용량 | 속도 | 유형 | 갯수 |
|----|------|------|------|------|------|
| AGV_WH_SIDE/BACK/TOP/LOWER | 창고→팰릿-AGV | 5 | 2.0 | AGV | 4 |

### 5.2 팰릿→Unit1 컨베이어
| ID | 이름 | 용량 | 속도 | 유형 | 갯수 |
|----|------|------|------|------|------|
| CONV_PALLET_SIDE/BACK/TOP/LOWER | 팰릿→Unit1-컨베이어 | 10 | 1.5 | CONVEYOR | 4 |

### 5.3 Unit1 내부 컨베이어
| ID | 이름 | 용량 | 속도 | 유형 | 갯수 |
|----|------|------|------|------|------|
| CONV_U1_L0_1-2, L1_1-2, L2_1-2, L3_1-2 | Unit1-컨베이어 | 10 | 1.5 | CONVEYOR | 8 |

### 5.4 Unit3 내부 컨베이어
| ID | 이름 | 용량 | 속도 | 유형 | 갯수 |
|----|------|------|------|------|------|
| CONV_U3_L0_1-5, L1_1-5, L2_1-5, L3_1-5 | Unit3-컨베이어 | 8 | 1.2 | CONVEYOR | 20 |

### 5.5 Unit 간 AGV
| ID | 이름 | 용량 | 속도 | 유형 | 갯수 |
|----|------|------|------|------|------|
| AGV_U1_B1_L1-4 | Unit1→Buffer1-AGV | 3 | 2.0 | AGV | 4 |
| AGV_B1_ASSY_L1-4 | Buffer1→조립-AGV | 3 | 2.0 | AGV | 4 |
| AGV_ASSY_B2_L1-4 | 조립→Buffer2-AGV | 3 | 2.0 | AGV | 4 |
| AGV_B2_FILL_L1-4 | Buffer2→충진-AGV | 3 | 2.0 | AGV | 4 |
| AGV_FILL_B3_L1-4 | 충진→Buffer3-AGV | 3 | 2.0 | AGV | 4 |
| AGV_B3_U3_L1-4 | Buffer3→Unit3-AGV | 3 | 2.0 | AGV | 4 |

**운송 자원 총합계: 60개**

## 6. 버퍼 자원 (Buffers)

### 6.1 팔레트 버퍼
| ID | 이름 | 용량 | 유형 | 갯수 |
|----|------|------|------|------|
| PALLET_SIDE/BACK/TOP/LOWER | Side/Back/Top/Lower_Pallet_Stack | 50 | RAW_MATERIAL | 4 |

### 6.2 중간 버퍼
| ID | 이름 | 용량 | 유형 | 갯수 |
|----|------|------|------|------|
| BUFFER1_L1-4 | Unit1_To_Unit2_Buffer | 25 | INTERMEDIATE | 4 |
| BUFFER2_L1-4 | Unit2_Buffer | 25 | INTERMEDIATE | 4 |
| BUFFER3_L1-4 | Unit2_To_Unit3_Buffer | 25 | INTERMEDIATE | 4 |

**버퍼 자원 총합계: 16개**

## 7. 제조 공정 및 관련 공정 (Manufacturing and Related Processes)

### 7.1 제조/가공 공정 (Manufacturing/Processing)
| ID | 이름 | 유형 | 기계 | 처리시간 | 배치크기 | 갯수 |
|----|------|------|------|----------|----------|------|
| P_BLANK_0-3 | BlankingProcess | MANUFACTURING | PRESS_M1-4 | 10.0 | 1 | 4 |
| P_DRAW_0-3 | DrawingProcess | MANUFACTURING | PRESS_M1-4 | 15.0 | 1 | 4 |
| P_PIERCE_0-3 | PiercingProcess | MANUFACTURING | PRESS_M1-4 | 8.0 | 1 | 4 |
| P_FOAM_0-3 | FoamFilling | MANUFACTURING | FILLING_M1-4 | 50.0 | 1 | 4 |
| P_HINGE_0-3 | HingeInstall | MANUFACTURING | FINAL_R1-4 | 15.0 | 1 | 4 |
| P_DOOR_INST_0-3 | DoorInstall | MANUFACTURING | FINAL_R1-4 | 15.0 | 1 | 4 |
| P_FUNC_0-3 | FunctionalInstall | MANUFACTURING | FINAL_R1-4 | 20.0 | 1 | 4 |
| P_FINISH_0-3 | Finishing | MANUFACTURING | FINAL_R1-4 | 10.0 | 1 | 4 |

### 7.2 조립 공정 (Assembly)
| ID | 이름 | 유형 | 기계 | 처리시간 | 배치크기 | 갯수 |
|----|------|------|------|----------|----------|------|
| P_DOOR_ASSY_0-3 | DoorAssembly | ASSEMBLY | ASSEMBLY_R1-4 | 25.0 | 1 | 4 |
| P_MAIN_ASSY_0-3 | MainAssembly | ASSEMBLY | FINAL_R1-4 | 20.0 | 1 | 4 |

### 7.3 품질 관리 공정 (Quality Control)
| ID | 이름 | 유형 | 기계 | 처리시간 | 배치크기 | 갯수 |
|----|------|------|------|----------|----------|------|
| P_INSPECT_0-3 | Inspect | QUALITY_CONTROL | INSPECT_M1-4 | 20.0 | 1 | 4 |

**제조 공정 총합계: 44개**

## 8. 운송 공정 (Transport Processes)

| 유형 | 설명 | 갯수 |
|------|------|------|
| 자재 보충 운송 | 창고→생산라인 | 4 |
| Unit1 내부 운송 | 블랭킹→드로잉→피어싱 | 8 |
| Unit 간 운송 | Unit1→Buffer1→조립→Buffer2→충진→Buffer3→Unit3 | 24 |
| Unit3 내부 운송 | 메인조립→힌지→도어→기능→마무리→검사 | 20 |

**운송 공정 총합계: 56개**

## 9. 워크플로우 (Workflows)

| ID | 이름 | 유형 | 공정 수 | 갯수 |
|----|------|------|--------|------|
| WF_LINE_1-4 | PipelineWorkflow_Line1-4 | PIPELINE | 11 | 4 |

**워크플로우 총합계: 4개**

## 10. 공급 시스템 (Supply System)

| 요소 | 설명 | 갯수 |
|------|------|------|
| 공급 전략 | 자재별 공급 규칙 | 4 |
| 공급 경로 | 자재→버퍼→운송 | 4 |

**공급 시스템 요소 총합계: 8개**

## 전체 요약

| 카테고리 | 총 갯수 |
|----------|---------|
| 제품 자원 | 19 |
| 기계 자원 | 21 |
| 작업자 자원 | 4 |
| 운송 자원 | 48 |
| 버퍼 자원 | 12 |
| 제조 공정 | 44 |
| 운송 공정 | 56 |
| 워크플로우 | 4 |
| 공급 시스템 | 8 |
| **전체 요소** | **216** |

이 설정 파일은 4라인 파이프라인 기반 냉장고 제조공정을 시뮬레이션하기 위한 포괄적인 구성을 제공합니다.
