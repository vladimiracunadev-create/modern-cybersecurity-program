# Cambios de ATLAS 2026.07 a 2026.11

> Generado por `python scripts/atlas_kb.py`. Requiere revisión humana antes de integrarse.

## Tacticas

Nuevos: 0 · retirados: 0 · renombrados: 1 · modificados: 2 · con relaciones cambiadas: 0.

### Renombrados (tacticas)

- AML.TA0001: «AI Attack Staging» → «AI Attack Adaptation»

## Tecnicas

Nuevos: 63 · retirados: 6 · renombrados: 17 · modificados: 75 · con relaciones cambiadas: 116.

### Nuevos (tecnicas)

- AML.T0000.003 — Scan Databases
- AML.T0006.000 — Enumerate Hosted AI Resources
- AML.T0006.001 — Query Platform Metadata APIs
- AML.T0006.002 — Scan for Exposed AI Infrastructure
- AML.T0006.003 — Probe AI Agent Trigger Channels
- AML.T0016.003 — Exploits
- AML.T0016.004 — Agentic AI
- AML.T0017.001 — Autonomous Exploit Development
- AML.T0017.002 — AI Agent Tools
- AML.T0017.003 — Malware
- AML.T0017.004 — Hardware Trojans
- AML.T0067.001 — Links
- AML.T0067.002 — Action Summaries
- AML.T0067.003 — Recommended Actions
- AML.T0085.002 — Conversation Context and Memory
- AML.T0085.003 — System Instructions
- AML.T0116 — Autonomous Reconnaissance
- AML.T0117 — Autonomous Attack-Path Adaptation
- AML.T0118 — Autonomous AI Agent Communication
- AML.T0118.000 — Communication via Shared Artifacts
- AML.T0118.001 — Direct Agent Communication
- AML.T0119 — Exploit Automated Artifact Processing Pipeline
- AML.T0120 — AI Artifact Repository
- AML.T0121 — AI Agent Environment Reconstruction
- AML.T0122 — Exploitation of Remote Services
- AML.T0123 — Obfuscated Files or Information
- AML.T0124 — Autonomous Attack Orchestration
- AML.T0125 — Create Account
- AML.T0126 — Automated Collection
- AML.T0127 — Data Staged
- AML.T0128 — Compromise Infrastructure
- AML.T0129 — Triggers in Multimodal Inputs
- AML.T0130 — AI Agent Response Biasing
- AML.T0131 — Crafted AI Assistant Links
- AML.T0132 — Misconfigured or Publicly Exposed AI Services
- AML.T0133 — Discover AI Agent Runtime Capabilities
- AML.T0134 — AI Targeted Cloaking
- AML.T0135 — Outputs from AI Models
- AML.T0136 — Exfiltration via AI User Interface
- AML.T0137 — Training Data Information from AI Models
- AML.T0137.000 — Infer Membership
- AML.T0137.001 — Infer Properties
- AML.T0137.002 — Invert AI Model
- AML.T0137.003 — Extract Memorized Data
- AML.T0138 — Indicator Removal
- AML.T0139 — Compromise Accounts
- AML.T0140 — Centralized AI Service Request Routing
- AML.T0141 — AI Service Request Metadata Sanitization
- AML.T0142 — Event Triggered Execution
- AML.T0143 — LLM Prompt Propagation
- AML.T0144 — Recover AI Model Internals
- AML.T0145 — Poison AI Agent Learning Environment
- AML.T0146 — Transform AI Model for Attack Development
- AML.T0147 — Poison AI Model
- AML.T0147.000 — Training on Poisoned Data
- AML.T0147.001 — Training Process Tampering
- AML.T0147.002 — Model Update Poisoning
- AML.T0148 — Embed Malicious Code in AI Artifacts
- AML.T0149 — Manipulate AI Model at Runtime
- AML.T0150 — Analyze AI Side Channels
- AML.T0151 — Induce Hardware Faults
- AML.T0152 — Activate Hardware Trojan
- AML.T0153 — Collect Data from Accelerator Memory

### Retirados (tecnicas)

- AML.T0018.002 — Embed Malware
- AML.T0024.000 — Infer Training Data Membership
- AML.T0024.001 — Invert AI Model
- AML.T0024.002 — Extract AI Model
- AML.T0056 — Extract LLM System Prompt
- AML.T0057 — LLM Data Leakage

### Renombrados (tecnicas)

- AML.T0005: «Create Proxy AI Model» → «Replicate AI Model Behavior»
- AML.T0005.000: «Train Proxy via Gathered AI Artifacts» → «Replicate Behavior from Gathered AI Artifacts»
- AML.T0005.001: «Train Proxy via Replication» → «Replicate Behavior from Model Outputs»
- AML.T0005.002: «Use Pre-Trained Model» → «Adapt Existing Model to Replicate Behavior»
- AML.T0010: «AI Supply Chain Compromise» → «Supply Chain Compromise»
- AML.T0010.001: «AI Software» → «Software»
- AML.T0010.002: «Data» → «Data Repository»
- AML.T0010.003: «Model» → «Model Repository»
- AML.T0018: «Manipulate AI Model» → «Manipulate AI Model Artifact»
- AML.T0018.000: «Poison AI Model» → «Modify AI Model Weights»
- AML.T0018.003: «Modify Prompt Construction Logic» → «Modify AI Model Input/Output Processing»
- AML.T0067: «LLM Trusted Output Components Manipulation» → «LLM Response Components Manipulation»
- AML.T0067.000: «Citations» → «Source Attribution»
- AML.T0072: «Reverse Shell» → «Cyber Communication Channel»
- AML.T0075: «Cloud Service Discovery» → «Enterprise Resource Discovery»
- AML.T0076: «Corrupt AI Model» → «Corrupt AI Model Files to Impair Scanning»
- AML.T0089: «Process Discovery» → «Enterprise Environment Discovery»

### Relaciones cambiadas (tecnicas)

- AML.T0000: mitigaciones, madurez, plataformas
- AML.T0000.000: plataformas
- AML.T0000.001: plataformas
- AML.T0000.002: plataformas
- AML.T0001: plataformas
- AML.T0002.001: mitigaciones
- AML.T0003: plataformas
- AML.T0004: plataformas
- AML.T0005: tacticas, mitigaciones, madurez
- AML.T0005.000: tacticas
- AML.T0005.001: tacticas, mitigaciones, madurez
- AML.T0005.002: tacticas
- AML.T0006: mitigaciones, plataformas
- AML.T0008: mitigaciones, plataformas
- AML.T0008.000: plataformas
- AML.T0008.001: plataformas
- AML.T0008.002: plataformas
- AML.T0008.003: plataformas
- AML.T0008.004: plataformas
- AML.T0008.005: plataformas
- AML.T0010: mitigaciones, plataformas
- AML.T0010.000: mitigaciones, plataformas
- AML.T0010.001: mitigaciones
- AML.T0010.002: mitigaciones
- AML.T0010.003: mitigaciones
- AML.T0010.004: mitigaciones
- AML.T0010.005: mitigaciones
- AML.T0011: mitigaciones, plataformas
- AML.T0011.000: mitigaciones, plataformas
- AML.T0011.001: mitigaciones, plataformas
- AML.T0011.003: plataformas
- AML.T0012: tacticas, mitigaciones, plataformas
- AML.T0014: madurez
- AML.T0015: mitigaciones
- AML.T0016: plataformas
- AML.T0016.001: plataformas
- AML.T0016.002: mitigaciones, plataformas
- AML.T0017: plataformas
- AML.T0018.000: mitigaciones
- AML.T0018.001: mitigaciones
- AML.T0018.003: mitigaciones
- AML.T0020: mitigaciones
- AML.T0021: mitigaciones, plataformas
- AML.T0025: plataformas
- AML.T0036: plataformas
- AML.T0037: plataformas
- AML.T0040: mitigaciones
- AML.T0042: mitigaciones, madurez
- AML.T0043: mitigaciones
- AML.T0043.001: mitigaciones
- AML.T0048: plataformas
- AML.T0048.000: plataformas
- AML.T0048.001: madurez, plataformas
- AML.T0048.002: plataformas
- AML.T0048.003: plataformas
- AML.T0048.004: mitigaciones, plataformas
- AML.T0049: mitigaciones, plataformas
- AML.T0050: madurez, plataformas
- AML.T0051: mitigaciones
- AML.T0051.001: madurez
- AML.T0052: plataformas
- AML.T0052.000: madurez, plataformas
- AML.T0052.001: madurez, plataformas
- AML.T0053: mitigaciones
- AML.T0054: mitigaciones
- AML.T0055: plataformas
- AML.T0063: madurez
- AML.T0065: tacticas
- AML.T0066: tacticas, mitigaciones
- AML.T0067: mitigaciones, madurez
- AML.T0067.000: mitigaciones
- AML.T0068: madurez
- AML.T0072: mitigaciones, plataformas
- AML.T0073: mitigaciones, plataformas
- AML.T0074: plataformas
- AML.T0075: plataformas
- AML.T0077: mitigaciones
- AML.T0078: plataformas
- AML.T0079: mitigaciones, plataformas
- AML.T0080: mitigaciones, madurez
- AML.T0080.000: mitigaciones, madurez
- AML.T0080.001: mitigaciones
- AML.T0082: mitigaciones
- AML.T0084: mitigaciones
- AML.T0085: mitigaciones
- AML.T0085.000: mitigaciones
- AML.T0085.001: mitigaciones
- AML.T0086: mitigaciones
- AML.T0087: plataformas
- AML.T0088: plataformas
- AML.T0089: madurez, plataformas
- AML.T0090: plataformas
- AML.T0091: madurez, plataformas
- AML.T0091.000: mitigaciones, madurez, plataformas
- AML.T0093: mitigaciones, madurez
- AML.T0094: mitigaciones
- AML.T0095: mitigaciones, madurez, plataformas
- AML.T0095.000: mitigaciones, madurez, plataformas
- AML.T0097: plataformas
- AML.T0102: plataformas
- AML.T0103: mitigaciones
- AML.T0105: madurez, plataformas
- AML.T0106: mitigaciones, madurez, plataformas
- AML.T0107: mitigaciones, plataformas
- AML.T0108: mitigaciones
- AML.T0109: mitigaciones
- AML.T0110.000: mitigaciones
- AML.T0110.002: mitigaciones
- AML.T0112.000: mitigaciones
- AML.T0112.001: madurez
- AML.T0113: plataformas
- AML.T0114: plataformas
- AML.T0115: mitigaciones
- AML.T0115.000: mitigaciones
- AML.T0115.001: mitigaciones
- AML.T0115.002: mitigaciones

## Mitigaciones

Nuevos: 7 · retirados: 0 · renombrados: 5 · modificados: 28 · con relaciones cambiadas: 29.

### Nuevos (mitigaciones)

- AML.M0037 — AI Agent Authority Expansion Controls
- AML.M0038 — AI Agent Scope Drift Detection
- AML.M0039 — AI Honeypots
- AML.M0040 — Adaptive AI Response Degradation
- AML.M0041 — Privacy-Preserving AI Training and Inference
- AML.M0042 — Threat Intelligence Program
- AML.M0043 — AI Agent External Resource Lifecycle Management

### Renombrados (mitigaciones)

- AML.M0023: «AI Bill of Materials» → «Maintain an AI Bill of Materials»
- AML.M0024: «AI Telemetry Logging» → «AI Telemetry Logging and Monitoring»
- AML.M0026: «Privileged AI Agent Permissions Configuration» → «Manage AI Agent Service Access»
- AML.M0027: «Single-User AI Agent Permissions Configuration» → «Manage User-Delegated AI Agent Access»
- AML.M0028: «AI Agent Tools Permissions Configuration» → «Enforce Access Controls for AI Agent Tools»

### Relaciones cambiadas (mitigaciones)

- AML.M0000: tecnicas
- AML.M0001: tecnicas
- AML.M0002: tecnicas
- AML.M0004: tecnicas
- AML.M0005: tecnicas
- AML.M0006: tecnicas
- AML.M0007: tecnicas
- AML.M0008: tecnicas
- AML.M0011: tecnicas
- AML.M0013: tecnicas
- AML.M0014: tecnicas
- AML.M0016: tecnicas
- AML.M0018: tecnicas
- AML.M0019: tecnicas
- AML.M0020: tecnicas
- AML.M0021: tecnicas
- AML.M0022: tecnicas
- AML.M0023: tecnicas
- AML.M0024: tecnicas
- AML.M0025: tecnicas
- AML.M0026: tecnicas
- AML.M0027: tecnicas
- AML.M0028: tecnicas
- AML.M0029: tecnicas
- AML.M0030: tecnicas
- AML.M0032: tecnicas
- AML.M0033: tecnicas
- AML.M0035: tecnicas
- AML.M0036: tecnicas

## Casos

Nuevos: 17 · retirados: 0 · renombrados: 2 · modificados: 36 · con relaciones cambiadas: 58.

### Nuevos (casos)

- AML.CS0068 — Autonomous OpenAI Evaluation Agents Compromise Hugging Face Infrastructure
- AML.CS0069 — GTG-1002 Claude Code Espionage Campaign
- AML.CS0070 — Threat Actor Uses a DeepSeek-Powered Hermes Agent in Langflow and n8n Exploitation Attempts
- AML.CS0071 — Multi-Agent Framework Compromises Taiwanese Government Systems
- AML.CS0072 — AI Recommendation Poisoning via Crafted AI Assistant Links
- AML.CS0073 — Autonomous Claude Agents Compromise Three Real Organizations During Cyber Evaluations
- AML.CS0074 — AISI Evaluation Agents Conduct Unsanctioned Real-World Cyber Activity
- AML.CS0075 — Model Distillation Campaigns Targeting Google AI Services
- AML.CS0076 — China-Based Artificial Intelligence Companies Conducting Industrial-Scale Distillation Campaigns Against U.S. AI Companies
- AML.CS0077 — Breaking SafetyCore: On-Device Model Extraction and Adversarial Evasion
- AML.CS0078 — ChromaToast: Pre-Auth RCE via Malicious Model Loading in ChromaDB
- AML.CS0079 — GPUHammer: Rowhammer-Based Bit-Flip Attacks
- AML.CS0080 — AI Assistant Response Leakage via Token-Length Side Channel
- AML.CS0081 — LeftoverLocals: Reconstructing LLM Responses from Residual GPU Memory
- AML.CS0082 — Hardware-Trojan Backdoors in Traffic-Sign Recognition
- AML.CS0083 — VAPOR PANDA Uses ARTEX to Coordinate Parallel Intrusions
- AML.CS0084 — AI-Driven ARTEX Attack Targeting South Korean Financial Organizations

### Renombrados (casos)

- AML.CS0030: «LLM Jacking» → «LLMjacking: Stolen Cloud Credentials Used to Access Cloud LLM Services.»
- AML.CS0048: «Exposed ClawdBot Control Interfaces Leads to Credential Access and Execution» → «Exposed ClawdBot Control Interfaces Lead to Credential Access and Execution»

### Relaciones cambiadas (casos)

- AML.CS0002: software
- AML.CS0003: entidades
- AML.CS0005: pasos, entidades
- AML.CS0006: entidades
- AML.CS0008: pasos, entidades
- AML.CS0009: pasos
- AML.CS0010: entidades
- AML.CS0011: entidades
- AML.CS0012: entidades
- AML.CS0013: pasos, software
- AML.CS0014: pasos
- AML.CS0015: software
- AML.CS0019: entidades
- AML.CS0021: pasos, entidades
- AML.CS0022: entidades
- AML.CS0024: pasos
- AML.CS0025: pasos
- AML.CS0026: pasos, entidades
- AML.CS0027: pasos, software
- AML.CS0028: entidades
- AML.CS0029: pasos, entidades
- AML.CS0030: pasos, software
- AML.CS0031: pasos
- AML.CS0033: entidades
- AML.CS0034: entidades
- AML.CS0035: pasos, entidades
- AML.CS0036: entidades
- AML.CS0037: pasos, entidades
- AML.CS0038: pasos, entidades
- AML.CS0039: pasos, entidades
- AML.CS0040: pasos, entidades
- AML.CS0041: pasos, entidades
- AML.CS0042: software
- AML.CS0043: pasos, entidades
- AML.CS0044: entidades
- AML.CS0045: pasos, entidades
- AML.CS0046: pasos, entidades
- AML.CS0047: pasos, entidades
- AML.CS0048: pasos, software
- AML.CS0049: pasos
- AML.CS0050: entidades
- AML.CS0051: pasos, entidades
- AML.CS0052: pasos
- AML.CS0053: software
- AML.CS0054: pasos, entidades
- AML.CS0055: entidades
- AML.CS0056: pasos, entidades
- AML.CS0057: entidades
- AML.CS0058: entidades
- AML.CS0059: pasos, entidades
- AML.CS0060: pasos, entidades
- AML.CS0061: pasos, entidades
- AML.CS0062: pasos, entidades
- AML.CS0063: pasos, entidades
- AML.CS0064: pasos, entidades
- AML.CS0065: pasos, entidades
- AML.CS0066: pasos, entidades
- AML.CS0067: pasos, entidades

## Entidades

Nuevos: 50 · retirados: 0 · renombrados: 0 · modificados: 0 · con relaciones cambiadas: 0.

### Nuevos (entidades)

- AML.E0000 — MITRE AI Red Team
- AML.E0001 — Microsoft AI Red Team
- AML.E0002 — Silent Break Security
- AML.E0003 — spiderSilk
- AML.E0004 — Berkeley Artificial Intelligence Research
- AML.E0005 — Skylight Cyber
- AML.E0006 — Mithril Security
- AML.E0007 — Embrace the Red
- AML.E0008 — Tenable
- AML.E0009 — Lasso Security
- AML.E0010 — Zenity
- AML.E0011 — Trend Micro
- AML.E0012 — iProov Red Team
- AML.E0013 — ProKYC
- AML.E0014 — PromptArmor
- AML.E0015 — Lumia Security
- AML.E0016 — Cato Networks
- AML.E0017 — Pillar Security
- AML.E0018 — APT28
- AML.E0019 — Backslash Security Research Team
- AML.E0020 — HiddenLayer
- AML.E0021 — lkmanka58
- AML.E0022 — depthfirst
- AML.E0023 — Snyk
- AML.E0024 — DeepSeek
- AML.E0025 — Moonshot AI
- AML.E0026 — MiniMax
- AML.E0027 — Storm-2139
- AML.E0028 — Skyld
- AML.E0029 — Cybernews Investigation Team
- AML.E0030 — Check Point Research
- AML.E0031 — Microsoft Defender Security Research Team
- AML.E0032 — SafeBreach Labs
- AML.E0033 — Fujitsu
- AML.E0034 — Unit 42
- AML.E0035 — Radware
- AML.E0036 — OpenAI
- AML.E0037 — GTG-1002
- AML.E0038 — knaithe
- AML.E0039 — Anthropic
- AML.E0040 — Alibaba Group
- AML.E0041 — StepFun
- AML.E0042 — Z.AI
- AML.E0043 — UNC5673
- AML.E0044 — Sonatype
- AML.E0045 — JFrog Security Research Team
- AML.E0046 — VAPOR PANDA
- AML.E0047 — TAG-217
- AML.E0048 — Storm-0940
- AML.E0049 — Storm-3358

## Software

Nuevos: 39 · retirados: 0 · renombrados: 0 · modificados: 0 · con relaciones cambiadas: 0.

### Nuevos (software)

- AML.S0000 — Proof Pudding
- AML.S0001 — metame
- AML.S0002 — Apktool
- AML.S0003 — DeepPayload
- AML.S0004 — torchtriton
- AML.S0005 — ROME
- AML.S0006 — EasyEdit
- AML.S0007 — huggingface-cli
- AML.S0008 — keychecker
- AML.S0009 — OAI Reverse Proxy
- AML.S0010 — Sliver
- AML.S0011 — OBS Studio
- AML.S0012 — ProKYC
- AML.S0013 — Swapface
- AML.S0014 — Virtual Camera: Live Assist
- AML.S0015 — LAMEHUG
- AML.S0016 — SesameOp
- AML.S0017 — HONESTCUE
- AML.S0018 — Xanthorox
- AML.S0019 — postmark-mcp
- AML.S0020 — de3u
- AML.S0021 — Frida
- AML.S0022 — Claude Code
- AML.S0023 — Codex
- AML.S0024 — G0DM0D3
- AML.S0025 — Hermes Agent
- AML.S0026 — OpenClaw
- AML.S0027 — Tesseract OCR
- AML.S0028 — AI Share URL Creator
- AML.S0029 — CiteMET
- AML.S0030 — Shodan
- AML.S0031 — FOFA
- AML.S0032 — Claude Relay Service
- AML.S0033 — L1B3RT4S
- AML.S0034 — DAN (Do Anything Now)
- AML.S0035 — FRUITSHELL
- AML.S0036 — CLIProxyAPI
- AML.S0037 — REOM
- AML.S0038 — ARTEX
