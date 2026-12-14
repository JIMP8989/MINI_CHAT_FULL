# Matriz de trazabilidad inicial
R01/US01 → engine::scan, selected → G1/G2
R02/US02 → main::load_model, Engine::stop → G5
R03/US03 → Profile::validate, /props → G1/G2
R04/US04 → engine::generate, Channel, frontend → G1/G4
R05/US05 → /apply-template, /tokenize → G1/G2
R06/US06 → AtomicBool, stop → G1/G5
R07/US07 → storage.rs, frontend → G4/G6
R08/US08 → CSP, no_proxy, loopback → G6
R09/US09 → profiles, build_engine.ps1 → G2/G3
R10/US10 → style.css/index.html/app.js → G4/G7
Estado: fuente implementada parcialmente, no gates aceptados. P0 antes de release: lockfiles, runtime pinned, Job Object, autenticidad del proceso, prueba real y E2E. 
