# Third-party notices — reviewed RC07 license blockers

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Patrones RRF y PageRank revisados en THUNDERSTORM (MIT, Javier Ivan Moya Perez) y NEBULA (MIT, JIMP8989); implementación Rust propia, sin binarios donantes. Qwen3 embedding/reranker Apache-2.0 y mDeBERTa NLI MIT son candidatos externos, no se distribuyen los pesos ni se alteran locks. Referencias y commits en TRACEABILITY.


The MINI CHAT FULL application license does not replace third-party licenses.
The following exact versions are used unmodified from crates.io, as resolved by Cargo.

| Crate | Version | License | Source form (exact published crate) |
|---|---|---|---|
| cssparser | 0.38.0 | MPL-2.0 | https://static.crates.io/crates/cssparser/cssparser-0.38.0.crate |
| cssparser-macros | 0.7.1 | MPL-2.0 | https://static.crates.io/crates/cssparser-macros/cssparser-macros-0.7.1.crate |
| dtoa-short | 0.3.5 | MPL-2.0 | https://static.crates.io/crates/dtoa-short/dtoa-short-0.3.5.crate |
| option-ext | 0.2.0 | MPL-2.0 | https://static.crates.io/crates/option-ext/option-ext-0.2.0.crate |
| selectors | 0.41.0 | MPL-2.0 | https://static.crates.io/crates/selectors/selectors-0.41.0.crate |
| webpki-roots | 1.0.12 | CDLA-Permissive-2.0 | https://static.crates.io/crates/webpki-roots/webpki-roots-1.0.12.crate |

MPL-2.0: source form for the listed covered software is available in the exact published crate archives above. The license text is available at https://www.mozilla.org/en-US/MPL/2.0/ . Preserve upstream notices and make corresponding covered source available to recipients without additional restrictions. If covered files are modified, provide those modified files under MPL-2.0. See section 3 of the license.

CDLA-Permissive-2.0: webpki-roots contains data covered by this agreement. The agreement text is available at https://cdla.dev/permissive-2-0/ . Preserve access to the agreement with redistributed data.

Scope: these notices address the six specific failures observed in the RC07 audit. They do not certify the complete dependency graph, runtime redistribution, or a commercial release. Review the SBOM, all other applicable notices and source availability before distributing a certified product. No security advisory is ignored.

## MCF-KCP-003 — fuentes de ingeniería reutilizadas

Las fuentes bajo `tools/certification/vendor/` son utilidades de LAB, no componentes del runtime distribuido. [Manifiesto exacto](../tools/certification/vendor/manifest.json) y licencias junto a cada grupo. KoboldCpp v1.126.2 (`bc74893ef2ea394273bdc0a43bb4368a85d13151`): el comparador SPEED-Bench, el archivo del que se extrajeron dos funciones puras de formato, gguf_hash y gguf_dump se verificaron por blob idéntico en llama.cpp MIT `88405c1afe4557e6e90e078650d94d61a3a568aa`; se conservan MIT de llama.cpp y MIT de gguf-py. No se incorpora código exclusivo AGPL de KoboldCpp. Lemonade `117c724c2f43240e6834b31c65a7c99d09b664b7`: checker GPU original Apache-2.0, licencia completa incluida; Chimera `26d82129498dd61182855be75005eb0bfcd825f8`: comparador original MIT, licencia incluida. La extracción de funciones de formato queda explícita en el manifiesto y no arrastra requests/datasets/tqdm. No se altera la licencia MIT del producto; no se distribuyen las utilidades de LAB con el ejecutable. No se presume licencia por nombre del repositorio.

### MCF-KCP-004

Funciones puras de Lemonade del blob `35649ee7dc764301c5d11d2abffe1a37391261fa` (Apache-2.0) y writer de fixture de llama.cpp del blob `e6564ed7d592911c19dd815afb64d90ede5d9afc` (MIT) extraídos sin modificar sus cuerpos. Se mantienen los avisos y licencias contiguos; ver el manifiesto. Uso exclusivo de LAB, no binario distribuido.
