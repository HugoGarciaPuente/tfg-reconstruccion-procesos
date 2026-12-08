# shu2025semantichallu · When Semantics Mislead Vision: Mitigating Large Multimodal Models Hallucinations in Scene Text Spotting and Understanding

**Referencia:** Shu, Y., Lin, H., Liu, Y., Zhang, Y., Zeng, G., Li, Y., Zhou, Y., Lim, S.-N., Yang, H. y Sebe, N. (2025). When Semantics Mislead Vision: Mitigating Large Multimodal Models Hallucinations in Scene Text Spotting and Understanding. arXiv:2506.05551. Código: https://github.com/shuyansy/MLLM-Semantic-Hallucination
**Tipo:** artículo (preprint)
**Fases del proyecto:** 3

## Resumen
Ante texto ambiguo o sin significado, los modelos multimodales suelen dar respuestas plausibles por su significado pero que no coinciden con lo que se ve: lo llaman «alucinación semántica». Observan que las capas que atienden más a la zona del texto alucinan menos. Proponen un método sin entrenamiento que localiza el texto y corrige la decodificación con esas capas, y un benchmark (TextHalu-Bench, 1.740 muestras).

## Ideas clave para el TFG
- **Alucinación semántica:** con texto visualmente ambiguo o sin significado, el modelo genera respuestas plausibles por su significado pero visualmente incorrectas (p. 1).
- **Relación con la atención:** las capas con más atención en la zona del texto producen menos alucinaciones (p. 1).
- **Benchmark con casos con y sin significado:** TextHalu-Bench separa texto con significado y sin él (p. 1).

## Páginas o secciones relevantes
- Resumen e introducción (pp. 1–3).

## Citas breves
- "frequently generating semantically plausible yet visually incorrect answers, which we refer to as semantic hallucination" (p. 1).

## Cómo lo usaríamos
Da nombre a los errores del VLM en #29: «Consular stock», «Bandera de entrada» y «Constructores Atlántico» son palabras reales y plausibles que no son lo que pone. Justifica que en la configuración 2a (#31) el texto lo ponga el OCR y el modelo solo elija.
