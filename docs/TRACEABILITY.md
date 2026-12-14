# Trazabilidad RC04
19 requisitos, 22 historias, 22 casos QA, 8 gates. SOURCE = código incorporado; PARTIAL = incompleto; PLANNED = diseño. Evidencia por revisión en 12_QA.md; NOT_RUN del registro no afirma que ningún test de código haya corrido. Checker estructural no valida física.

| Requisito | Historia | Caso | Gate | Fuente | Estado |
|---|---|---|---|---|---|
| R01 | US01 | T01 | G1 | src-tauri/src/gguf.rs | SOURCE |
| R02 | US02 | T02 | G5 | src-tauri/src/main.rs | SOURCE |
| R03 | US03 | T03 | G2 | src-tauri/src/gguf.rs | SOURCE |
| R04 | US04, US21 | T04, T21 | G1 | frontend/stream.js | SOURCE |
| R05 | US05 | T05 | G2 | src-tauri/src/engine.rs | SOURCE |
| R06 | US06, US20 | T06, T20 | G4 | frontend/app.js | SOURCE |
| R07 | US07, US22 | T07, T22 | G4 | src-tauri/src/storage.rs | SOURCE |
| R08 | US08 | T08 | G6 | src-tauri/src/engine.rs | PARTIAL |
| R09 | US09 | T09 | G3 | scripts/build_engine.ps1 | PARTIAL |
| R10 | US10 | T10 | G4 | frontend/index.html | SOURCE |
| R11 | US11 | T11 | G3 | src-tauri/src/resources.rs | PARTIAL |
| R12 | US12 | T12 | G6 | tools/verify_runtime.py | SOURCE |
| R13 | US13 | T13 | G4 | frontend/app.js | SOURCE |
| R14 | US14 | T14 | G3 | src-tauri/src/engine.rs | PARTIAL |
| R15 | US15 | T15 | G6 | scripts/build_windows.ps1 | PARTIAL |
| R16 | US16 | T16 | G4 | frontend/app.js | PLANNED |
| R17 | US17 | T17 | G5 | src-tauri/src/process.rs | PARTIAL |
| R18 | US18 | T18 | G6 | src-tauri/src/runtime_integrity.rs | PARTIAL |
| R19 | US19 | T19 | G3 | tools/capacity.py | SOURCE |
