# Labs & Workshops — University Course Materials

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25427998.svg)](https://doi.org/10.5281/zenodo.25427998)

> **Note:** All course materials, lab guides, and workshop documents in this repository are written in **Spanish**, as they are designed for Spanish-speaking university students.

This repository contains laboratory and workshop materials for university courses taught by Omar Francisco Velazquez Juarez. The content covers engineering topics including embedded systems, IoT communications, event-driven programming, data structures, compiler design, computer vision, and natural language processing.

---

## Repository Structure

```
laboratorios-y-talleres/
├── embeded-systems/                  # Embedded systems labs (ESP32, Arduino IDE, Wokwi)
├── iot-and-communications/           # IoT & communications labs (LoRaWAN, ChirpStack, MQTT)
├── POE/                              # Event-driven programming labs (React, Tkinter)
│   └── proyecto_final-control-mision-poc/  # Final project: Mission Control Dashboard
├── data-structures_etcompilers/      # Data structures & compiler design labs (MiniGUs)
├── computer-vision/                  # Computer vision notebooks (MRI tumor classification)
├── NLP/                              # Natural language processing (BERT, Orange)
├── EngageAI/                         # Embodied AI workshop (PDDL planner web app + PyBullet demo)
├── sdd-for-claude-code/              # Software design documentation templates
├── Systems_architecture/             # Systems architecture (in progress)
├── LICENSE                           # CC BY 4.0 License
└── README.md                         # This file
```

---

## Courses & Topics

### Embedded Systems (`embeded-systems/`)
**Course:** Programación II — Ingeniería en TICs
Hands-on labs using ESP32-S3, Arduino IDE 2, and the Wokwi simulator. Topics include:
- Week 1 — Functions: non-blocking LED control with `millis()`
- Week 2 — Finite State Machines (FSM): debouncing and state-based logic
- Week 3 — Cooperative Schedulers: multi-task non-blocking architecture
- Week 4 — Libraries: Telemetry v1 library design for BMP280 and DHT sensors

### IoT & Communications (`iot-and-communications/`)
**Course:** Comunicaciones e IoT
Labs covering digital/analog signals, modulation, wireless protocols, and LoRaWAN deployment. Topics include:
- Weeks 1–3 — PWM, modulation fundamentals, wave analysis
- Week 4 — FSK modulation (Python)
- Week 5 — Binary encoding and network traffic observation (Wireshark)
- Week 6 — Error correction and detection; LoRaWAN device connection to ChirpStack
- Week 7 — TTGO LoRa32 registration with ChirpStack (OTAA)
- Week 8 — Ultrasonic sensor + LoRaWAN IoT system
- LoRaWAN Practice Weeks — ChirpStack API REST, codec decoders, Node-RED integration, webhooks

LoRaWAN credentials in the sketches and guides (DevEUI, JoinEUI/AppEUI, AppKey) are placeholders (`0x00…` / `XXXX…`): replace them with the ones of your own device registered in your network server.

### Event-Driven Programming (`POE/`)
**Course:** Programación II — Ingeniería en TICs
Full-stack application development with UI event handling. Two supported routes:
- **Route A:** Node.js + React (TypeScript optional) with Vite
- **Route B:** Python + Tkinter

Topics include:
- Week 1 — Environment setup and first UI event
- Week 2 — Event programming with VS Code debugging
- Week 3 — Modular architecture: objects, controls, and components
- Week 4 — Application structure with logging, error handling, and assertions
- **Final Project** (`proyecto_final-control-mision-poc/`) — Mission Control Dashboard: full-stack app with React (TypeScript) + FastAPI + SQLite, documented via SRS

### Data Structures & Compiler Design (`data-structures_etcompilers/`)
**Course:** Estructuras de Datos y Compiladores
Hands-on labs building a didactic compiler (MiniGUs) in Python, incrementally adding stages from lexer to code generation. Topics include:
- EXP0 — Lexer: tokenization and lexical analysis (Python, NASM, Docker)
- EXP1 — Parser: recursive descent parser for arithmetic expressions
- EXP2 — Arrays and matrices (Jupyter notebooks)
- EXP3 — AST and hash tables applied to flight control simulation
- EXP4 — Linked lists and symbol tables
- EXP5 — Terminal text editor in C (`guT`) using `ncurses`; lab guide for WSL/GCC
- EXP9 — Process queue simulator
- EXP1010 — Advanced lexer analysis lab
- EXP1011 — Symbol tables, nested scopes, and shadowing in MiniGUS

### Computer Vision (`computer-vision/`)
Jupyter notebook for brain tumor MRI classification using machine learning (CNN/deep learning).

### Natural Language Processing (`NLP/`)
NLP experiments including BERT model implementation and Orange Data Mining workflows.

### Embodied AI Workshop (`EngageAI/`)
**Event:** Recruitment workshop — AI Engineering program, Global University
A 60-minute hands-on workshop that introduces prospective students to Embodied AI (intelligence that perceives and acts in the physical world). Includes two self-contained software components plus full documentation (SRS per component, architecture/contracts, QA report, exercise guide, presentation plan, and a student-facing briefing on how close simulation is to reality):
- **Component A (`app_pddl/`)** — Web app (FastAPI + vanilla JS/Canvas) to edit PDDL, solve it with the Fast Downward planner (`unified-planning` + `up-fast-downward`, no Java required) and animate the resulting plan on a 4×4 warehouse grid. Dockerized on port 8003 for classroom LAN access.
- **Component B (`demo_gato/`)** — PyBullet physics simulation of two KUKA iiwa robotic arms playing tic-tac-toe via inverse kinematics, with pure-Python minimax game logic.

### Software Design Documentation (`sdd-for-claude-code/`)
FDR (Functional Design Record) templates and examples for structured software design documentation, intended for use with AI-assisted development tools.

---

## Teaching Methodology

All labs follow a consistent structure:
- **Incremental development:** step-by-step code progression with validation at each stage
- **Evidence-based learning:** students document execution screenshots, logs, and outputs
- **AI integration:** explicit documentation of AI tool usage (Claude, ChatGPT, Copilot)
- **Reproducibility:** exact commands, version numbers, and procedures provided

Each lab requires a student report including: header (name, ID, group, date), evidence of each stage, mandatory questions, AI usage declaration, and APA references.

---

## License

This work is licensed under the **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

[![CC BY 4.0](https://licensebuttons.net/l/by/4.0/88x31.png)](https://creativecommons.org/licenses/by/4.0/)

You are free to share and adapt this material for any purpose, even commercially, as long as you give appropriate credit to the author. See the [LICENSE](LICENSE) file for full details.

---

## Author & Tutoring

**Omar Francisco Velazquez Juarez**
University instructor — Embedded Systems, IoT, and Software Engineering
[ovelazquezj@gmail.com](mailto:ovelazquezj@gmail.com)

For questions, tutoring, or academic support, contact the instructor directly by email.
