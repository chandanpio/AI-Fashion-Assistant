"""
Mermaid Diagram Generator

Generates Mermaid diagram syntax for various system architectures and flows.
Used when visual intent is detected to create diagrams instead of just text.
"""

def generate_rag_diagram() -> str:
    """Generate Mermaid flowchart for RAG (Retrieval Augmented Generation) system"""
    return """graph TD
    A[User Query] -->|Input| B[Query Embedder]
    B -->|Embed| C[Vector Database]
    C -->|Retrieve Top-K| D[Retrieved Documents]
    D -->|Rerank| E[Reranked Passages]
    E -->|Assemble| F[Context Window]
    F -->|Combine with Query| G[Final Prompt]
    G -->|Input| H[LLM Generator]
    H -->|Generate| I[Response]
    I -->|Output| J[User]
    H -->|Confidence Score| K[Confidence Checker]
    K -->|High Confidence| L[Return Answer]
    K -->|Low Confidence| M[Feedback Loop]
    M -->|Update Embeddings| C
    M -->|Retrain Retriever| B
    
    style A fill:#e1f5ff
    style H fill:#fff3e0
    style I fill:#e8f5e9
    style J fill:#f3e5f5"""


def generate_microservices_diagram() -> str:
    """Generate Mermaid architecture diagram for microservices"""
    return """graph TD
    A[Client] -->|HTTP Request| B[API Gateway]
    B -->|Route| C[Auth Service]
    B -->|Route| D[User Service]
    B -->|Route| E[Product Service]
    B -->|Route| F[Order Service]
    
    C -->|Query| G[(Auth DB)]
    D -->|Query| H[(User DB)]
    E -->|Query| I[(Product DB)]
    F -->|Query| J[(Order DB)]
    
    C -->|Publish Events| K[Message Queue]
    D -->|Publish Events| K
    E -->|Publish Events| K
    F -->|Publish Events| K
    
    K -->|Subscribe| L[Analytics Service]
    K -->|Subscribe| M[Notification Service]
    
    L -->|Log| N[(Analytics DB)]
    M -->|Send| O[Email/SMS]
    
    style A fill:#e1f5ff
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#f3e5f5
    style O fill:#e8f5e9"""


def generate_ml_pipeline_diagram() -> str:
    """Generate Mermaid diagram for ML training pipeline"""
    return """graph TD
    A[Raw Data] -->|Collection| B[Data Storage]
    B -->|Sampling| C[Training Data]
    B -->|Sampling| D[Validation Data]
    B -->|Sampling| E[Test Data]
    
    C -->|Preprocessing| F[Feature Engineering]
    F -->|Transform| G[Feature Store]
    
    G -->|Input| H[Model Training]
    H -->|Iterate| I{Performance OK?}
    I -->|No| J[Hyperparameter Tuning]
    J -->|Adjust| H
    I -->|Yes| K[Model Versioning]
    
    K -->|Evaluate| L[Model Evaluation]
    D -->|Evaluate| L
    L -->|Check| M{Metrics Good?}
    M -->|Yes| N[Deploy to Prod]
    M -->|No| J
    
    E -->|Test| N
    N -->|Monitor| O[Monitoring Service]
    O -->|Detect Drift| P[Retrain Signal]
    P -->|Trigger| H
    
    style A fill:#e1f5ff
    style H fill:#fff3e0
    style N fill:#e8f5e9
    style O fill:#f3e5f5"""


def generate_request_flow_diagram() -> str:
    """Generate Mermaid sequence diagram for HTTP request flow"""
    return """graph LR
    A[Request Start] -->|DNS Lookup| B[Domain Resolution]
    B -->|TCP Connection| C[Establish Connection]
    C -->|HTTPS Handshake| D[Secure Connection]
    D -->|Send Request| E[Web Server]
    E -->|Process| F[Backend Processing]
    F -->|Query| G[Database]
    G -->|Return Data| F
    F -->|Render Response| H[Response Creation]
    H -->|Send| I[Browser]
    I -->|Parse| J[HTML/CSS/JS]
    J -->|Render| K[DOM Tree]
    K -->|Paint| L[Visual Rendering]
    L -->|Complete| M[Page Display]
    
    style A fill:#e1f5ff
    style E fill:#fff3e0
    style M fill:#e8f5e9"""


def generate_database_schema_diagram() -> str:
    """Generate Mermaid ER diagram for database schema"""
    return """graph TD
    A[Users] -->|1:N| B[Orders]
    A -->|1:N| C[Profile]
    B -->|N:M| D[Products]
    B -->|1:N| E[Payments]
    D -->|1:N| F[Inventory]
    D -->|1:N| G[Reviews]
    A -->|1:N| G
    C -->|0:1| H[Preferences]
    E -->|1:1| I[Transactions]
    B -->|1:N| J[ShippingAddress]
    
    style A fill:#e1f5ff
    style D fill:#fff3e0
    style E fill:#f3e5f5
    style F fill:#e8f5e9"""


def generate_ci_cd_pipeline_diagram() -> str:
    """Generate Mermaid diagram for CI/CD pipeline"""
    return """graph LR
    A[Git Commit] -->|Trigger| B[Build]
    B -->|Success| C[Unit Tests]
    B -->|Fail| Z[Notify Dev]
    C -->|Success| D[Integration Tests]
    C -->|Fail| Z
    D -->|Success| E[Code Quality Check]
    D -->|Fail| Z
    E -->|Success| F[Security Scan]
    E -->|Fail| Z
    F -->|Success| G[Build Artifact]
    F -->|Fail| Z
    G -->|Deploy| H[Staging Env]
    H -->|Smoke Tests| I{All Pass?}
    I -->|Yes| J[Deploy to Prod]
    I -->|No| Z
    J -->|Monitor| K[Production]
    K -->|Rollback if Issues| H
    
    style A fill:#e1f5ff
    style B fill:#fff3e0
    style K fill:#e8f5e9
    style Z fill:#ffebee"""


def get_diagram_by_type(diagram_type: str) -> str:
    """
    Get mermaid diagram code by type
    
    Args:
        diagram_type: Type of diagram (rag, microservices, ml_pipeline, etc.)
        
    Returns:
        Mermaid diagram syntax
    """
    diagrams = {
        "rag": generate_rag_diagram,
        "retrieval": generate_rag_diagram,
        "retrieval_augmented_generation": generate_rag_diagram,
        "microservices": generate_microservices_diagram,
        "ml_pipeline": generate_ml_pipeline_diagram,
        "machine_learning": generate_ml_pipeline_diagram,
        "request_flow": generate_request_flow_diagram,
        "http_flow": generate_request_flow_diagram,
        "database_schema": generate_database_schema_diagram,
        "schema": generate_database_schema_diagram,
        "ci_cd": generate_ci_cd_pipeline_diagram,
        "pipeline": generate_ci_cd_pipeline_diagram,
    }
    
    func = diagrams.get(diagram_type.lower().replace(" ", "_"))
    return func() if func else generate_rag_diagram()
