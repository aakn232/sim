graph TD
    subgraph "1. Input Layer"
        A[Input Source: JSON/YAML] --> B(Input Handler);
    end

    subgraph "2. Knowledge & Reasoning Layer"
        B -- "Ontology Instantiation" --> C{Manufacturing Ontology};
        D[SWRL Rule Set] --> E[SWRL Inference Engine];
        C -- "Facts" --> E;
    end

    subgraph "3. Generation & Execution Layer"
        E -- "Inferred Facts" --> F(Scenario Code Generator);
        F -- "Python Code" --> G[SimPy Process Instances & Workflow];
        G --> H(Simulation Engine);
        H --> I[Simulation Results & Logs];
    end