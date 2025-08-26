# Ontology-based Manufacturing Simulation Framework
모든 대답은 한국어로 해.
> 🎯 **Core Development Goal**: Ontology & SWRL-based Automatic Simulation Generation

An innovative framework for implementing intelligent manufacturing systems, providing the following core features:

- **Manufacturing Ontology**: Systematic representation of expert knowledge
- **SWRL Rules**: Semantic Web Rule Language for automated reasoning
- **Automatic Simulation Generation**: Scenario auto-generation based on inference results
- **SimPy Integration**: Perfect integration with existing discrete-event simulation framework

This enables complete elimination of manual process definition and realizes knowledge-based manufacturing automation.

---

## 🏗️ Core Architecture

### Knowledge-based Automatic Simulation Generation

**Main Components**:

- **Manufacturing Ontology**: Domain knowledge representation based on SWRL rules PDF specifications
- **SWRL Engine**: Rule parsing and inference system utilizing PDF rule definitions
- **Ontology-based Generator**: Automatic simulation generation based on PDF framework
- **Integrated Scenario System**: Fully automated execution utilizing PDF scenarios

### Knowledge-based Workflow

```
Manufacturing Ontology
    ↓ SWRL Rules (Semantic Web Rule Language)
    ↓ Inference Engine
    ↓ Automated Reasoning
    ↓ Dynamic Process Generation
    ↓ SimPy Simulation Execution (4-line pipeline)
```

**★ Innovative Feature**: Converts experts' tacit knowledge into explicit and machine-readable ontologies to automatically generate optimized production systems.

---

## 🔧 Development Commands

### Main Ontology-based System Commands

#### 🎯 Complete Ontology-based Simulation (Main Execution)
```bash
python onto_scenario/onto_scenario.py
```
**Purpose**: Fully automated system execution utilizing SWRL PDF specifications
**Result**: Automatic workflow generation through ontology inference

#### 📋 SWRL Rule Engine Testing
```bash
python src/onto/swrl_engine.py
```
**Purpose**: Rule engine validation utilizing PDF rule definitions
**Result**: SWRL rule parsing and inference testing

#### 🧠 Ontology Framework Testing
```bash
python src/onto/manufacturing_ontology.py
```
**Purpose**: PDF-based manufacturing domain knowledge manipulation and validation
**Result**: Ontology structure and relationship verification

#### ✅ Scenario Validation
```bash
python src/onto/process_validator.py
```
**Purpose**: Performance comparison utilizing PDF benchmarks (automated vs manual)
**Result**: Efficiency verification of ontology-based system

### Legacy System for Comparative Analysis

#### Traditional Manual System
```bash
python scenario/scenario.py
```
**Purpose**: Performance comparison with existing manual system

#### Ontology-based Approach
```bash
python onto_scenario/onto_scenario.py
```
**Purpose**: Complete ontology utilization system

---

## 📚 SWRL-based Intelligent Manufacturing

### Ontology Entity Structure (PDF Specification-based)

#### Core Classes
- **Process**: Manufacturing processes (machining, assembly, transport, inspection)
- **Resource**: Manufacturing resources (machines, workers, tools)
- **Product**: Products (raw materials, intermediates, finished goods)
- **Material**: Materials (metals, plastics, composites)
- **Machine**: Processing equipment (CNC, press, welding machines)
- **Worker**: Workers (classified by skill level)

#### Object Properties
- **hasInput**: Process input relationship definition
- **hasOutput**: Process output relationship definition
- **hasResource**: Resource allocation relationship
- **precedes**: Process sequence relationship
- **requiresResource**: Resource requirements

#### Data Properties
- **processingTime**: Processing time
- **capacity**: Processing capacity
- **quality**: Quality level
- **isAvailable**: Availability status

### SWRL Rule Examples (PDF-based)

#### Process Chaining Rule
```swrl
hasInput(?process, steel_sheet) ∧ hasType(?process, "PressProcess") 
→ hasOutput(?process, steel_panel)
```
**Meaning**: A press process with steel sheet as input produces a steel panel as output.

#### Process Sequence Inference
```swrl
hasOutput(?p1, ?intermediate) ∧ hasInput(?p2, ?intermediate) 
→ precedes(?p1, ?p2)
```
**Meaning**: If one process's output is another process's input, a sequence relationship is established.

#### Resource Allocation Inference
```swrl
requiresResource(?process, ?machine) ∧ isAvailable(?machine, true) 
→ canExecute(?process)
```
**Meaning**: If required resources are available, the process can be executed.

### Rule-based Process Generation

**Input**: Target product + Available resources + SWRL rules
**Processing**: Ontology inference + Rule inference
**Output**: Automatically generated SimPy process chain

---

## 🛠️ System Requirements and Architecture

### Technology Stack

- **Python 3.6+**: SimPy discrete-event simulation
- **Owlready2**: Python library for ontology-oriented programming and OWL manipulation
- **Ontology Management**: OWL-based knowledge representation
- **SWRL Engine**: Horn clause reasoning for manufacturing logic
- **Korean Integration**: All outputs and logs provided in Korean

### Modular Architecture

- **Knowledge Layer**: Ontology + SWRL rules (single source of truth)
- **Inference Layer**: Automated inference engine
- **Generation Layer**: Dynamic SimPy process generation
- **Execution Layer**: Pipeline manufacturing simulation

---

## ✅ Key Achievements and Validation

### Proven Results

- ✅ **Complete Automation**: Zero manual process definition - fully knowledge-based
- ✅ **Concurrent Processing**: Complete pipeline manufacturing and parallel processing
- ✅ **Knowledge Amplification**: Mass inference fact generation from ontology entities
- ✅ **Automated Workflow**: SWRL rule-based automated workflow

### Educational Value

This framework demonstrates Industry 4.0 principles by converting experts' tacit manufacturing knowledge into explicit and machine-readable ontologies to automatically generate optimized production systems.

**Innovative Approach**: Shows a revolutionary approach to manufacturing simulation where expert knowledge becomes the single source of truth for automatic system generation.

---

## 🚀 Getting Started

### Quick Execution
```bash
# Execute main ontology-based simulation
python onto_scenario/onto_scenario.py
```

### Development and Testing
```bash
# Test SWRL rule engine
python src/onto/swrl_engine.py

# Verify ontology structure
python src/onto/manufacturing_ontology.py

# Performance validation
python src/onto/process_validator.py
```

This system provides next-generation technology for digital transformation in manufacturing and presents a new paradigm for manufacturing simulation through ontology-based automation.

---

## 💻 Development Rules and Guidelines

### Absolute Path Import Configuration (Required)

**The following code must be included at the beginning of all scenario files and scripts:**

```python
# Project root path setup and absolute path import activation (required)
import os
import sys
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Absolute path import usage example
from src.core.simulation_engine import SimulationEngine
from src.Processes.manufacturing_process import ManufacturingProcess
```

**★ Important**: This configuration allows consistent importing of all modules within the project and prevents import errors caused by relative paths.

### Import Rules

1. **Use Absolute Paths**: All internal module imports start with `src.` prefix
2. **Project Root Base**: All paths are set based on project root
3. **Maintain Consistency**: Apply the same import pattern in all files