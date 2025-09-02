# pipeline_scenario

**실행 시간**: 2025-09-02 08:56:48

## 메타데이터

- **시나리오파일**: scenario.py

## 로그 내용

```
### 파이프라인 기반 냉장고 제조공정 시뮬레이션 시작 ###
### 파이프라인 기반 냉장고 제조공정 시뮬레이션 초기화 ###
[시간 0.0] 고급 자원 등록 (우선순위 지원): transport (용량: 10, 타입: abcd)
기존 Unit별 프로세스 생성 중...
[자재보충관리자] 공정 초기화 완료 - 작업자: supply_manager_worker
[자재보충관리자] 한번 실행당 생산량: 1개
[자재보충관리자] 자동 출력 버퍼 생성: 자재보충관리자_buffer (용량: 1)
[자재보충관리자] 자동 출력 버퍼 비활성화 (MaterialSupplyManager는 불필요)
[시간 0.0] ReportManager 초기화 완료
[창고→사이드팰릿보충운송] 공정 초기화 완료 - 기계: AGV_WH_SIDE
[창고→사이드팰릿보충운송] 한번 실행당 생산량: 1개
[창고→사이드팰릿보충운송] 입력자원 생성: {}
[창고→사이드팰릿보충운송] 출력자원 생성: {}
[창고→사이드팰릿보충운송] 자동 출력 버퍼 생성: 창고→사이드팰릿보충운송_buffer (용량: 1)
[창고→사이드팰릿보충운송] 자동 출력 버퍼 비활성화 (TransportProcess는 불필요)
[창고→백시트팰릿보충운송] 공정 초기화 완료 - 기계: AGV_WH_BACK
[창고→백시트팰릿보충운송] 한번 실행당 생산량: 1개
[창고→백시트팰릿보충운송] 입력자원 생성: {}
[창고→백시트팰릿보충운송] 출력자원 생성: {}
[창고→백시트팰릿보충운송] 자동 출력 버퍼 생성: 창고→백시트팰릿보충운송_buffer (용량: 1)
[창고→백시트팰릿보충운송] 자동 출력 버퍼 비활성화 (TransportProcess는 불필요)
[창고→탑커버팰릿보충운송] 공정 초기화 완료 - 기계: AGV_WH_TOP
[창고→탑커버팰릿보충운송] 한번 실행당 생산량: 1개
[창고→탑커버팰릿보충운송] 입력자원 생성: {}
[창고→탑커버팰릿보충운송] 출력자원 생성: {}
[창고→탑커버팰릿보충운송] 자동 출력 버퍼 생성: 창고→탑커버팰릿보충운송_buffer (용량: 1)
[창고→탑커버팰릿보충운송] 자동 출력 버퍼 비활성화 (TransportProcess는 불필요)
[창고→로워커버팰릿보충운송] 공정 초기화 완료 - 기계: AGV_WH_LOWER
[창고→로워커버팰릿보충운송] 한번 실행당 생산량: 1개
[창고→로워커버팰릿보충운송] 입력자원 생성: {}
[창고→로워커버팰릿보충운송] 출력자원 생성: {}
[창고→로워커버팰릿보충운송] 자동 출력 버퍼 생성: 창고→로워커버팰릿보충운송_buffer (용량: 1)
[창고→로워커버팰릿보충운송] 자동 출력 버퍼 비활성화 (TransportProcess는 불필요)
[ResourceStateTracker] 리소스 추적 등록: PALLET_SIDE
[ResourceStateTracker] 리소스 추적 등록: PALLET_BACK
[ResourceStateTracker] 리소스 추적 등록: PALLET_TOP
[ResourceStateTracker] 리소스 추적 등록: PALLET_LOWER
[자재보충관리자] 임계값 기반 모니터링 - ReportManager AlertSystem 활용
[자재보충관리자] 자재 보충 모니터링 시작 (전략: threshold)
[자재보충관리자] 초기 재고 설정 시작
[초기화] Side_Panel_Pallet_Stack 재고 30개 설정 완료
[초기화] Back_Sheet_Pallet_Stack 재고 30개 설정 완료
[초기화] Top_Cover_Pallet_Stack 재고 30개 설정 완료
[초기화] Lower_Cover_Pallet_Stack 재고 30개 설정 완료
[자재보충관리자] 초기 재고 설정 완료
[SidePanel-Blanking] 공정 초기화 완료 - 기계: PRESS_M0
[SidePanel-Blanking] 한번 실행당 생산량: 1개
[SidePanel-Blanking] 입력자원 생성: {'SidePanelSheet': 1}
[SidePanel-Blanking] 출력자원 생성: {'SidePanel': 1}
[SidePanel-Blanking] 자동 출력 버퍼 생성: SidePanel-Blanking_buffer (용량: 1)
[SidePanel-Blanking] Transport 설정 - 자동 운송: 활성화
[SidePanel-Blanking] 물리적 자원 체크: 활성화
[SidePanel-Drawing] 공정 초기화 완료 - 기계: PRESS_M0
[SidePanel-Drawing] 한번 실행당 생산량: 1개
[SidePanel-Drawing] 입력자원 생성: {'SidePanel': 1}
[SidePanel-Drawing] 출력자원 생성: {'SidePanel': 1}
[SidePanel-Drawing] 자동 출력 버퍼 생성: SidePanel-Drawing_buffer (용량: 1)
[SidePanel-Drawing] Transport 설정 - 자동 운송: 활성화
[SidePanel-Drawing] 물리적 자원 체크: 활성화
[SidePanel-Piercing] 공정 초기화 완료 - 기계: PRESS_M0
[SidePanel-Piercing] 한번 실행당 생산량: 1개
[SidePanel-Piercing] 입력자원 생성: {'SidePanel': 1}
[SidePanel-Piercing] 출력자원 생성: {'SidePanel': 1}
[SidePanel-Piercing] 자동 출력 버퍼 생성: SidePanel-Piercing_buffer (용량: 1)
[SidePanel-Piercing] Transport 설정 - 자동 운송: 활성화
[SidePanel-Piercing] 물리적 자원 체크: 활성화
[SidePanel 라인 0] piercing 자동 출력 버퍼: SidePanel-Piercing_buffer
[BackSheet-Blanking] 공정 초기화 완료 - 기계: PRESS_M1
[BackSheet-Blanking] 한번 실행당 생산량: 1개
[BackSheet-Blanking] 입력자원 생성: {'BackSheet': 1}
[BackSheet-Blanking] 출력자원 생성: {'BackPanel': 1}
[BackSheet-Blanking] 자동 출력 버퍼 생성: BackSheet-Blanking_buffer (용량: 1)
[BackSheet-Blanking] Transport 설정 - 자동 운송: 활성화
[BackSheet-Blanking] 물리적 자원 체크: 활성화
[BackSheet-Drawing] 공정 초기화 완료 - 기계: PRESS_M1
[BackSheet-Drawing] 한번 실행당 생산량: 1개
[BackSheet-Drawing] 입력자원 생성: {'BackPanel': 1}
[BackSheet-Drawing] 출력자원 생성: {'BackPanel': 1}
[BackSheet-Drawing] 자동 출력 버퍼 생성: BackSheet-Drawing_buffer (용량: 1)
[BackSheet-Drawing] Transport 설정 - 자동 운송: 활성화
[BackSheet-Drawing] 물리적 자원 체크: 활성화
[BackSheet-Piercing] 공정 초기화 완료 - 기계: PRESS_M1
[BackSheet-Piercing] 한번 실행당 생산량: 1개
[BackSheet-Piercing] 입력자원 생성: {'BackPanel': 1}
[BackSheet-Piercing] 출력자원 생성: {'BackPanel': 1}
[BackSheet-Piercing] 자동 출력 버퍼 생성: BackSheet-Piercing_buffer (용량: 1)
[BackSheet-Piercing] Transport 설정 - 자동 운송: 활성화
[BackSheet-Piercing] 물리적 자원 체크: 활성화
[BackSheet 라인 1] piercing 자동 출력 버퍼: BackSheet-Piercing_buffer
[TopCover-Blanking] 공정 초기화 완료 - 기계: PRESS_M2
[TopCover-Blanking] 한번 실행당 생산량: 1개
[TopCover-Blanking] 입력자원 생성: {'TopCoverSheet': 1}
[TopCover-Blanking] 출력자원 생성: {'TopCover': 1}
[TopCover-Blanking] 자동 출력 버퍼 생성: TopCover-Blanking_buffer (용량: 1)
[TopCover-Blanking] Transport 설정 - 자동 운송: 활성화
[TopCover-Blanking] 물리적 자원 체크: 활성화
[TopCover-Drawing] 공정 초기화 완료 - 기계: PRESS_M2
[TopCover-Drawing] 한번 실행당 생산량: 1개
[TopCover-Drawing] 입력자원 생성: {'TopCover': 1}
[TopCover-Drawing] 출력자원 생성: {'TopCover': 1}
[TopCover-Drawing] 자동 출력 버퍼 생성: TopCover-Drawing_buffer (용량: 1)
[TopCover-Drawing] Transport 설정 - 자동 운송: 활성화
[TopCover-Drawing] 물리적 자원 체크: 활성화
[TopCover-Piercing] 공정 초기화 완료 - 기계: PRESS_M2
[TopCover-Piercing] 한번 실행당 생산량: 1개
[TopCover-Piercing] 입력자원 생성: {'TopCover': 1}
[TopCover-Piercing] 출력자원 생성: {'TopCover': 1}
[TopCover-Piercing] 자동 출력 버퍼 생성: TopCover-Piercing_buffer (용량: 1)
[TopCover-Piercing] Transport 설정 - 자동 운송: 활성화
[TopCover-Piercing] 물리적 자원 체크: 활성화
[TopCover 라인 2] piercing 자동 출력 버퍼: TopCover-Piercing_buffer
[TopSupport-Blanking] 공정 초기화 완료 - 기계: PRESS_M3
[TopSupport-Blanking] 한번 실행당 생산량: 1개
[TopSupport-Blanking] 입력자원 생성: {'TopPanelSupportSheet': 1}
[TopSupport-Blanking] 출력자원 생성: {'TopPanelSupport': 1}
[TopSupport-Blanking] 자동 출력 버퍼 생성: TopSupport-Blanking_buffer (용량: 1)
[TopSupport-Blanking] Transport 설정 - 자동 운송: 활성화
[TopSupport-Blanking] 물리적 자원 체크: 활성화
[TopSupport-Drawing] 공정 초기화 완료 - 기계: PRESS_M3
[TopSupport-Drawing] 한번 실행당 생산량: 1개
[TopSupport-Drawing] 입력자원 생성: {'TopPanelSupport': 1}
[TopSupport-Drawing] 출력자원 생성: {'TopPanelSupport': 1}
[TopSupport-Drawing] 자동 출력 버퍼 생성: TopSupport-Drawing_buffer (용량: 1)
[TopSupport-Drawing] Transport 설정 - 자동 운송: 활성화
[TopSupport-Drawing] 물리적 자원 체크: 활성화
[TopSupport-Piercing] 공정 초기화 완료 - 기계: PRESS_M3
[TopSupport-Piercing] 한번 실행당 생산량: 1개
[TopSupport-Piercing] 입력자원 생성: {'TopPanelSupport': 1}
[TopSupport-Piercing] 출력자원 생성: {'TopPanelSupport': 1}
[TopSupport-Piercing] 자동 출력 버퍼 생성: TopSupport-Piercing_buffer (용량: 1)
[TopSupport-Piercing] Transport 설정 - 자동 운송: 활성화
[TopSupport-Piercing] 물리적 자원 체크: 활성화
[TopSupport 라인 3] piercing 자동 출력 버퍼: TopSupport-Piercing_buffer
[도어쉘조립0] 공정 초기화 완료 - 기계: ASSEMBLY_R0
[도어쉘조립0] 한번 실행당 생산량: 1개
[도어쉘조립0] 입력자원 생성: {'SidePanel': 1, 'BackPanel': 1, 'TopCover': 1, 'TopPanelSupport': 1}
[도어쉘조립0] 출력자원 생성: {'DoorShellAssembly': 1}
[도어쉘조립0] 자동 출력 버퍼 생성: 도어쉘조립0_buffer (용량: 1)
[도어쉘조립0] Transport 설정 - 자동 운송: 활성화
[도어쉘조립0] 입력 자원 매핑 추가: ResourceMapping(SidePanel -> BUFFER1_L0: 1개)
[도어쉘조립0] 입력 자원 매핑 추가: ResourceMapping(BackPanel -> BUFFER1_L1: 1개)
[도어쉘조립0] 입력 자원 매핑 추가: ResourceMapping(TopCover -> BUFFER1_L2: 1개)
[도어쉘조립0] 입력 자원 매핑 추가: ResourceMapping(TopPanelSupport -> BUFFER1_L3: 1개)
[도어쉘조립0] 물리적 자원 체크: 활성화
[라인 0] door_assembly 자동 출력 버퍼: 도어쉘조립0_buffer
[발포충진0] 공정 초기화 완료 - 기계: FILLING_M0
[발포충진0] 한번 실행당 생산량: 1개
[발포충진0] 입력자원 생성: {'DoorShellAssembly': 1}
[발포충진0] 출력자원 생성: {'FoamedDoorShell': 1}
[발포충진0] 자동 출력 버퍼 생성: 발포충진0_buffer (용량: 1)
[발포충진0] Transport 설정 - 자동 운송: 활성화
[발포충진0] 입력 자원 매핑 추가: ResourceMapping(DoorShellAssembly -> BUFFER2_L0: 1개)
[발포충진0] 물리적 자원 체크: 활성화
[라인 0] foam_filling 자동 출력 버퍼: 발포충진0_buffer
[도어쉘조립1] 공정 초기화 완료 - 기계: ASSEMBLY_R1
[도어쉘조립1] 한번 실행당 생산량: 1개
[도어쉘조립1] 입력자원 생성: {'SidePanel': 1, 'BackPanel': 1, 'TopCover': 1, 'TopPanelSupport': 1}
[도어쉘조립1] 출력자원 생성: {'DoorShellAssembly': 1}
[도어쉘조립1] 자동 출력 버퍼 생성: 도어쉘조립1_buffer (용량: 1)
[도어쉘조립1] Transport 설정 - 자동 운송: 활성화
[도어쉘조립1] 입력 자원 매핑 추가: ResourceMapping(SidePanel -> BUFFER1_L0: 1개)
[도어쉘조립1] 입력 자원 매핑 추가: ResourceMapping(BackPanel -> BUFFER1_L1: 1개)
[도어쉘조립1] 입력 자원 매핑 추가: ResourceMapping(TopCover -> BUFFER1_L2: 1개)
[도어쉘조립1] 입력 자원 매핑 추가: ResourceMapping(TopPanelSupport -> BUFFER1_L3: 1개)
[도어쉘조립1] 물리적 자원 체크: 활성화
[라인 1] door_assembly 자동 출력 버퍼: 도어쉘조립1_buffer
[발포충진1] 공정 초기화 완료 - 기계: FILLING_M1
[발포충진1] 한번 실행당 생산량: 1개
[발포충진1] 입력자원 생성: {'DoorShellAssembly': 1}
[발포충진1] 출력자원 생성: {'FoamedDoorShell': 1}
[발포충진1] 자동 출력 버퍼 생성: 발포충진1_buffer (용량: 1)
[발포충진1] Transport 설정 - 자동 운송: 활성화
[발포충진1] 입력 자원 매핑 추가: ResourceMapping(DoorShellAssembly -> BUFFER2_L1: 1개)
[발포충진1] 물리적 자원 체크: 활성화
[라인 1] foam_filling 자동 출력 버퍼: 발포충진1_buffer
[도어쉘조립2] 공정 초기화 완료 - 기계: ASSEMBLY_R2
[도어쉘조립2] 한번 실행당 생산량: 1개
[도어쉘조립2] 입력자원 생성: {'SidePanel': 1, 'BackPanel': 1, 'TopCover': 1, 'TopPanelSupport': 1}
[도어쉘조립2] 출력자원 생성: {'DoorShellAssembly': 1}
[도어쉘조립2] 자동 출력 버퍼 생성: 도어쉘조립2_buffer (용량: 1)
[도어쉘조립2] Transport 설정 - 자동 운송: 활성화
[도어쉘조립2] 입력 자원 매핑 추가: ResourceMapping(SidePanel -> BUFFER1_L0: 1개)
[도어쉘조립2] 입력 자원 매핑 추가: ResourceMapping(BackPanel -> BUFFER1_L1: 1개)
[도어쉘조립2] 입력 자원 매핑 추가: ResourceMapping(TopCover -> BUFFER1_L2: 1개)
[도어쉘조립2] 입력 자원 매핑 추가: ResourceMapping(TopPanelSupport -> BUFFER1_L3: 1개)
[도어쉘조립2] 물리적 자원 체크: 활성화
[라인 2] door_assembly 자동 출력 버퍼: 도어쉘조립2_buffer
[발포충진2] 공정 초기화 완료 - 기계: FILLING_M2
[발포충진2] 한번 실행당 생산량: 1개
[발포충진2] 입력자원 생성: {'DoorShellAssembly': 1}
[발포충진2] 출력자원 생성: {'FoamedDoorShell': 1}
[발포충진2] 자동 출력 버퍼 생성: 발포충진2_buffer (용량: 1)
[발포충진2] Transport 설정 - 자동 운송: 활성화
[발포충진2] 입력 자원 매핑 추가: ResourceMapping(DoorShellAssembly -> BUFFER2_L2: 1개)
[발포충진2] 물리적 자원 체크: 활성화
[라인 2] foam_filling 자동 출력 버퍼: 발포충진2_buffer
[도어쉘조립3] 공정 초기화 완료 - 기계: ASSEMBLY_R3
[도어쉘조립3] 한번 실행당 생산량: 1개
[도어쉘조립3] 입력자원 생성: {'SidePanel': 1, 'BackPanel': 1, 'TopCover': 1, 'TopPanelSupport': 1}
[도어쉘조립3] 출력자원 생성: {'DoorShellAssembly': 1}
[도어쉘조립3] 자동 출력 버퍼 생성: 도어쉘조립3_buffer (용량: 1)
[도어쉘조립3] Transport 설정 - 자동 운송: 활성화
[도어쉘조립3] 입력 자원 매핑 추가: ResourceMapping(SidePanel -> BUFFER1_L0: 1개)
[도어쉘조립3] 입력 자원 매핑 추가: ResourceMapping(BackPanel -> BUFFER1_L1: 1개)
[도어쉘조립3] 입력 자원 매핑 추가: ResourceMapping(TopCover -> BUFFER1_L2: 1개)
[도어쉘조립3] 입력 자원 매핑 추가: ResourceMapping(TopPanelSupport -> BUFFER1_L3: 1개)
[도어쉘조립3] 물리적 자원 체크: 활성화
[라인 3] door_assembly 자동 출력 버퍼: 도어쉘조립3_buffer
[발포충진3] 공정 초기화 완료 - 기계: FILLING_M3
[발포충진3] 한번 실행당 생산량: 1개
[발포충진3] 입력자원 생성: {'DoorShellAssembly': 1}
[발포충진3] 출력자원 생성: {'FoamedDoorShell': 1}
[발포충진3] 자동 출력 버퍼 생성: 발포충진3_buffer (용량: 1)
[발포충진3] Transport 설정 - 자동 운송: 활성화
[발포충진3] 입력 자원 매핑 추가: ResourceMapping(DoorShellAssembly -> BUFFER2_L3: 1개)
[발포충진3] 물리적 자원 체크: 활성화
[라인 3] foam_filling 자동 출력 버퍼: 발포충진3_buffer


## 오류 발생

**오류 타입**: KeyError

**오류 메시지**: 'main_body'

**스택 트레이스**:
```
Traceback (most recent call last):
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\src\utils\log_util.py", line 200, in wrapper
    return func(*args, **kwargs)
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario.py", line 92, in main
    scenario_data = create_pipeline_refrigerator_scenario()
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario.py", line 62, in create_pipeline_refrigerator_scenario
    pipeline_components = create_pipeline_scenario_components(
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario_processes.py", line 542, in create_pipeline_scenario_components
    final_lines = create_unit3_processes(env, all_resources, resource_manager)
  File "C:\Users\waati\Desktop\capstone\sim\manufacturing-simulation-framework\scenario\scenario_processes.py", line 379, in create_unit3_processes
    main_body = products['semi_finished']['main_body']
KeyError: 'main_body'

```

```
