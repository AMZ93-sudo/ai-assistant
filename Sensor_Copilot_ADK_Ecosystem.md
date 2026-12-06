# Sensor Copilot — Google ADK Ecosystem

> Project: Sensor Measurement Analyzer | AI Engineering portfolio | Google Agentic Architect certification

## Project objective

Build an engineering assistant that analyzes ultrasonic sensor measurements, validates alarm thresholds, investigates false alarms, retrieves technical knowledge, and produces evidence-based reports.

Use Google ADK as the main agent framework, Gemini as the LLM, and integrate other technologies only when they provide a useful capability. All learning experiments should run locally using free-tier services where possible.

## Overall architecture

```mermaid
flowchart TD
    U[Engineer] --> A[Sensor Copilot: ADK + Gemini]
    A <--> B[A2A: Remote height classification agent]
    A <--> C[MCP: Sensor data and configuration]
    A <--> D[LangChain: Document processing tools]
    A <--> E[LangGraph: Diagnostic workflow]
    A <--> F[CrewAI: Validation team]
    A <--> G[LlamaIndex: Technical RAG]
    A --> H[Engineering analysis report]
```

ADK is responsible for orchestration, tool calling and session state. The other integrations are optional learning modules, not mandatory production dependencies.

**Code convention:** The Python snippets are illustrative integration examples, not complete tested programs. `Agent` refers to `google.adk.agents.Agent`, `MODEL` is a supported Gemini model available to your API key, and referenced tools, services and workflows must be implemented separately. Verify imports against the installed ADK version.

## 1. A2A — Agent-to-Agent communication

**Purpose:** Communicate with independently running agents, potentially built using different frameworks or languages.

### Sensor Copilot use case

A separate engineering team builds an ML-based Height Classification Agent. It accepts ultrasonic distance, peak amplitude and amplitude ratio, then returns a classification such as curb, high obstacle or unknown. Sensor Copilot delegates classification to this agent without importing its source code.

```mermaid
flowchart LR
    A[Sensor Copilot: ADK] -->|A2A task: sensor features| B[Remote height classifier]
    B -->|Classification result| A
```

### ADK integration

ADK provides `RemoteA2aAgent` to represent a remote A2A-compatible agent. It also provides `to_a2a()` to expose an ADK agent as an A2A service.

```python
from google.adk.agents import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

height_agent = RemoteA2aAgent(
    name="height_classifier",
    description="Classifies ultrasonic obstacles",
    agent_card="http://localhost:8001/.well-known/agent-card.json",
)

root_agent = Agent(
    name="sensor_copilot",
    model=MODEL,
    sub_agents=[height_agent],
)
```

The endpoint must match the remote service's actual Agent Card URL. The remote classifier must implement an A2A service, not just a normal Python function.

**Benefit:** Independent deployment, framework interoperability and reuse of another team's capabilities.

**Sources:** [Google A2A and MCP tutorial](https://codelabs.developers.google.com/getting-started-mcp-a2a-adk) · [A2A protocol](https://a2a-protocol.org/)

## 2. MCP — Model Context Protocol

**Purpose:** Provide standardized access to external tools and data.

### Sensor Copilot use case

Build an MCP server exposing operations such as `read_measurements`, `get_thresholds`, `get_historical_alarms` and `get_test_results`. Multiple agents can reuse these operations instead of implementing their own database and file access logic.

```mermaid
flowchart LR
    A[Sensor Copilot] <--> B[MCP server]
    B --> C[Measurement CSV files]
    B --> D[Sensor database]
    B --> E[Threshold configuration]
    B --> F[Test reports]
```

### ADK integration

ADK provides `McpToolset` to connect to an MCP server and discover its tools.

```python
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import (
    McpToolset,
    StreamableHTTPConnectionParams,
)

sensor_tools = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="http://localhost:8002/mcp"
    )
)

root_agent = Agent(
    name="sensor_copilot",
    model=MODEL,
    tools=[sensor_tools],
)
```

The MCP server must be built or installed separately. Start with read-only operations and validate file paths and arguments.

**Benefit:** Reusable, standardized access to sensor data and tools across frameworks.

**Sources:** [ADK MCP tools](https://google.github.io/adk-docs/tools-custom/mcp-tools/) · [MCP documentation](https://modelcontextprotocol.io/)

## 3. LangChain — Reusable tools

**Purpose:** Reuse existing LLM integrations, document loaders and data-processing capabilities.

### Sensor Copilot use case

Accept CSV recordings, PDF validation reports and text diagnostic logs. Use existing LangChain document loaders to extract information instead of implementing every file parser from scratch.

```mermaid
flowchart LR
    A[CSV / PDF / logs] --> B[LangChain loader]
    B --> C[Compatible LangChain tool]
    C --> D[ADK LangchainTool wrapper]
    D --> E[Sensor Copilot]
```

### ADK integration

Create a compatible LangChain tool around the document loader, then wrap it for ADK.

```python
from google.adk.agents import Agent
from google.adk.integrations.langchain import LangchainTool

sensor_log_tool = LangchainTool(tool=existing_langchain_tool)

root_agent = Agent(
    name="sensor_copilot",
    model=MODEL,
    tools=[sensor_log_tool],
)
```

**Benefit:** Reuse established libraries. For simple CSV processing, the existing Python CSV reader may already be sufficient.

**Sources:** [Google Codelab — Empowering ADK agents with tools](https://codelabs.developers.google.com/codelabs/cloud-run/tools-make-an-agent) · [LangChain documentation](https://docs.langchain.com/)

## 4. LangGraph — Advanced diagnostic workflows

**Purpose:** Build workflows containing conditional decisions, loops and state management.

### Sensor Copilot use case

Investigate a suspected false alarm by analyzing measurements, comparing alarm outputs against reference labels, checking peak ratios and thresholds, and returning likely causes. Without reference data, report a suspected rather than confirmed false alarm.

```mermaid
flowchart TD
    A[ADK calls diagnostic tool] --> B[Analyze measurements]
    B --> C{False alarm indicated?}
    C -->|Yes| D[Analyze peak ratios and thresholds]
    D --> E[Identify possible root causes]
    C -->|No| F[Report observed behavior]
    E --> G[Return results to ADK]
    F --> G
```

### ADK integration

Compile a LangGraph diagnostic workflow and expose its invocation through a Python function tool.

```python
from google.adk.agents import Agent

def diagnose_sensor(file_path: str) -> dict:
    """Investigate sensor false alarms."""
    return diagnostic_graph.invoke({"file_path": file_path})

root_agent = Agent(
    name="sensor_copilot",
    model=MODEL,
    tools=[diagnose_sensor],
)
```

`diagnostic_graph` is the separately constructed and compiled graph. LangGraph manages the internal diagnostic workflow; ADK manages the overall agent.

**Benefit:** Reuse an existing complex stateful workflow without rewriting it in ADK. ADK already provides its own sequential, parallel and loop orchestration, so LangGraph is optional.

**Sources:** [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview) · [ADK function tools](https://github.com/google/adk-docs/blob/main/docs/tools-custom/function-tools.md)

## 5. CrewAI — Specialized agent teams

**Purpose:** Organize multiple agents with specific roles, goals and tasks.

### Sensor Copilot use case

Delegate a complete sensor validation review to a CrewAI team:

- Data Engineer: analyzes measurements.
- Algorithm Expert: reviews thresholds and potential causes.
- Test Engineer: suggests validation test cases.

```mermaid
flowchart TD
    A[Sensor Copilot: ADK] <--> B[CrewAI validation team]
    B --> C[Data Engineer]
    B --> D[Algorithm Expert]
    B --> E[Test Engineer]
    C --> F[Validation report]
    D --> F
    E --> F
    F --> B
```

### ADK integration

Option A: use ADK's `CrewaiTool` integration to wrap a compatible individual CrewAI tool.

Option B: expose an entire configured crew through a Python function.

```python
from google.adk.agents import Agent

def perform_validation(file_path: str) -> str:
    """Run a complete sensor validation review."""
    result = validation_crew.kickoff(inputs={"file_path": file_path})
    return result.raw

root_agent = Agent(
    name="sensor_copilot",
    model=MODEL,
    tools=[perform_validation],
)
```

**Benefit:** Reuse an existing specialized team without rebuilding its agents. ADK itself also supports multi-agent teams, so this integration is mainly a learning and interoperability experiment.

**Analogy:** ADK is the overall Tech Lead; CrewAI is an external engineering team that receives a work package and delivers the result.

**Source:** [CrewAI documentation](https://docs.crewai.com/)

## 6. LlamaIndex — RAG and technical knowledge

**Purpose:** Retrieve relevant technical information from documents to ground the agent's responses.

### Sensor Copilot use case

An engineer asks, “Why are false alarms happening at 2.5 meters?” Sensor Copilot combines actual measurement analysis with retrieved passages from ultrasonic datasheets, algorithm specifications, diagnostic documentation, previous test reports and research papers.

```mermaid
flowchart TD
    A[Engineer question] --> B[Sensor Copilot]
    B <--> C[LlamaIndex RAG engine]
    C <--> D[Indexed technical documents]
    B <--> E[Measurement analysis tools]
    B --> F[Grounded report with sources]
```

### ADK integration

Build a document index and query engine using LlamaIndex. Wrap the query engine as an ADK tool.

```python
from google.adk.agents import Agent

def search_sensor_knowledge(question: str) -> str:
    """Search ultrasonic sensor documentation."""
    response = query_engine.query(question)
    return str(response)

root_agent = Agent(
    name="sensor_copilot",
    model=MODEL,
    tools=[search_sensor_knowledge],
)
```

`query_engine` must be created separately. For a portfolio-quality implementation, return source identifiers, page references and retrieved passages alongside the answer. Use synthetic or public documents unless company data is explicitly approved for the selected model and service.

**Benefit:** Build a domain-specific engineering assistant that uses relevant evidence rather than relying solely on the LLM's general knowledge.

**Source:** [LlamaIndex documentation](https://docs.llamaindex.ai/)

## 7. Technology comparison

| Technology | Category | Role in Sensor Copilot | ADK integration |
|---|---|---|---|
| ADK | Agent framework | Main agent and orchestrator | Core application |
| A2A | Protocol | Remote classification agent | `RemoteA2aAgent` |
| MCP | Protocol | External measurements and configuration | `McpToolset` |
| LangChain | Framework | Document processing and reusable tools | `LangchainTool` |
| LangGraph | Framework | Complex diagnostic workflow | Python function tool |
| CrewAI | Framework | Specialized validation team | `CrewaiTool` or Python function |
| LlamaIndex | Data/RAG framework | Technical knowledge retrieval | Python function tool |

ADK supports interoperability through both dedicated integration classes and generic function tools. Not every integration is required for the final architecture.

## 8. Implementation roadmap

| Phase | Technology | Deliverable | Priority |
|---|---|---|---|
| 1 | ADK + Gemini + Python | Reuse existing CSV reader, alarm counter and measurement analysis functions | Foundation |
| 2 | LlamaIndex + RAG | Retrieve technical specifications and sensor documentation with source references | High |
| 3 | MCP | Local server exposing measurements, configuration and historical results | High |
| 4 | A2A | Separately running ML-based height classification agent | High |
| 5 | LangChain | Experiment with reusable document-processing tools | Optional |
| 6 | LangGraph | Conditional false-alarm investigation workflow | Advanced |
| 7 | CrewAI | Delegate engineering reviews to an external agent team | Optional |

After the foundation is working, package the application using local Docker containers. Keep each integration independently testable and evaluate the correctness of both tool calls and final reports.

## 9. Free-tier implementation strategy

| Component | Free/local approach |
|---|---|
| LLM | Gemini API free tier, where supported and within quotas |
| ADK | Local Python installation |
| A2A | Two local services on different ports |
| MCP | Local MCP server |
| LangChain | Open-source libraries |
| LangGraph | Local workflow execution |
| CrewAI | Open-source framework using a compatible free-tier model |
| LlamaIndex | Local document index and local or eligible free embeddings |
| Deployment | Local Docker containers, subject to applicable licensing |

Open-source frameworks do not guarantee that all model calls, embeddings, hosted integrations or deployments are free. Configure providers explicitly, avoid paid defaults, track quotas and do not enable paid cloud services for these exercises. Multiple agents can consume model quotas faster than a single agent. Store API keys outside source code and Git.

[Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing) · [ADK documentation](https://google.github.io/adk-docs/) · [Docker documentation](https://docs.docker.com/)

## 10. Egyptian Arabic summary

الفكرة الأساسية إننا هنستخدم **ADK** كأساس للمشروع، وباقي التكنولوجيز هنضيفها حسب الوظيفة اللي محتاجينها.

| Technology | استخدامها في مشروعنا |
|---|---|
| A2A | التواصل مع Agent تاني شغال بشكل مستقل |
| MCP | الوصول لبيانات القياسات والإعدادات |
| LangChain | إعادة استخدام أدوات جاهزة لمعالجة الملفات |
| LangGraph | تنفيذ خطوات تشخيص معقدة فيها شروط وقرارات |
| CrewAI | تكوين فريق من الـ Agents المتخصصة |
| LlamaIndex | البحث في المستندات الهندسية باستخدام RAG |
| ADK | إدارة وتنظيم التطبيق بالكامل |

الخلاصة: مش لازم نستخدم كل الـ Frameworks علشان نبني Agent قوي. هنستخدمهم بالتدريج بهدف التعلم والتطبيق العملي، وفي نفس الوقت نتجنب تعقيد المشروع بدون داعي.

## Certification takeaway

**ADK is extensible and interoperable.** It allows developers to reuse external tools, workflows and agents instead of forcing them to rebuild everything inside the Google ecosystem.

This document is a proposed learning architecture adapted from the previous course discussion, not a completed or tested implementation. The original interactive diagrams have been converted into portable Mermaid diagrams; their rendering depends on your Markdown viewer. The API examples and provider quotas have not been revalidated for this export.
