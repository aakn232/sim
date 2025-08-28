graph TD
    subgraph "1. Input Layer"
        A[Input Source: JSON/YAML] --> B(Input Handler);
    end

    subgraph "2. Knowledge & Reasoning Layer"
        B -- "Ontology Instantiation" --> C{Manufacturing Ontology};
        D[SWRL Rule Set] --> E[SWRL Inference Engine];
        C -- "Facts" --> E;
    end

    subgraph "3. Simulation Object Generation Layer"
        E -- "Inferred Facts" --> F(Simulation Object Generator);
        F --> G[Process Mapper];
        F --> H[Resource Mapper];
        F --> I[Workflow Mapper];
        G --> J[SimPy Process Instances];
        H --> K[SimPy Resource Instances];
        I --> L[SimPy Flow Structure];
    end

    subgraph "4. Direct Simulation Execution Layer"
        J --> M[SimPy Simulation Engine];
        K --> M;
        L --> M;
        M --> N[Simulation Results & Logs];
    end

    subgraph "5. Validation & Analysis Layer"
        N --> O[Result Comparator];
        N --> P[Performance Analyzer];
        O --> Q[Consistency Checker];
        P --> Q;
        Q --> R[Final Validation Report];
    end