# Virtual.TC-CNC

# VIRTUAL CNC – BATLIBOI EDITION

## FANUC Series 0i Mate-TD Turning Simulator

A browser-based educational CNC turning simulator developed using Python and Streamlit.

### Machine Configuration

- Manufacturer: BATLIBOI
- Controller: FANUC Series 0i Mate-TD
- Machine: CNC Turning Centre

### Technologies

- Python
- Streamlit
- Plotly
- NumPy
- Pandas

### Features

- CNC G-code program editor
- NC program upload
- FANUC command reference
- Modal G-code interpreter
- X/Z coordinate tracking
- Spindle speed calculation
- Coolant simulation
- Tool library
- Virtual machine controller
- Toolpath generation
- Browser-based 3D viewport
- Program block execution
- Simulation diagnostics

### Supported Command Families

Motion:
G00, G01

Units:
G20, G21

Reference:
G28

Compensation:
G40, G41, G42 (reference database only)

Coordinates:
G54-G59, G90, G91

Turning cycles:
G70, G71, G72, G73, G74, G75, G90, G94

Threading:
G32, G76, G92

Spindle:
G50, G96, G97

Feed:
G94, G98, G99

M codes:
M00, M01, M02, M03, M04, M05, M07, M08, M09, M30

Implementation status must be checked in database/g_codes.json and database/m_codes.json.

### Repository Structure

```text
Virtual-TC-CNC/
│
├── app.py
├── requirements.txt
├── packages.txt
├── README.md
│
├── core/
│   ├── parser.py
│   ├── interpreter.py
│   ├── modal_groups.py
│   ├── coordinate_system.py
│   ├── canned_cycles.py
│   └── validation.py
│
├── database/
│   ├── g_codes.json
│   ├── m_codes.json
│   └── machine_settings.json
│
├── machine/
│   ├── batliboi.py
│   ├── controller.py
│   ├── spindle.py
│   └── tools.py
│
├── visualization/
│   ├── controller_ui.py
│   ├── scene.py
│   └── toolpath.py
│
└── examples/
```

### Deployment

1. Upload the repository to GitHub.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account.
4. Select Virtual-TC-CNC.
5. Select the main branch.
6. Set the main application file to app.py.
7. Deploy.

### Safety

This is an educational virtual simulator.

It does not connect to or control an industrial CNC machine.

Machine-specific functions must be verified against the actual machine documentation.
