# qwen2025qwen3vl · Qwen3-VL Technical Report

**Referencia:** Qwen Team (2025). Qwen3-VL Technical Report. arXiv:2511.21631. https://github.com/QwenLM/Qwen3-VL
**Tipo:** informe técnico
**Fases del proyecto:** 3

## Resumen
Informe de la familia Qwen3-VL: modelos densos de 2B, 4B, 8B y 32B y dos de mezcla de expertos, cada uno en variante «instruct» y «thinking». Usan un codificador SigLIP-2 entrenado con resolución de entrada dinámica. Se evalúan en documentos, OCR, razonamiento, vídeo y agentes de interfaz.

## Ideas clave para el TFG
- **Resolución dinámica:** el codificador visual se entrena con resoluciones de entrada variables (p. 3).
- **Modelos pequeños competitivos en OCR:** los densos de 8B, 4B y 2B rinden de forma competitiva en lectura de documentos, preguntas visuales y suites generales (p. 17).
- **4B frente a 8B (instruct)**, según la tabla 4 (p. 18):
  - OCRBench: 881 frente a 896;
  - CC-OCR: 76,2 frente a 79,9;
  - InfoVQA: 80,3 frente a 83,1;
  - ScreenSpot Pro: 59,5 frente a 54,6. En localizar elementos de interfaz, el 4B supera al 8B.
- **Variante instruct frente a thinking:** en OCRBench, las instruct puntúan más que las thinking del mismo tamaño (p. 18, tabla 4).
- **Idiomas:** 39 idiomas, con más del 70 % de acierto en 32 de ellos según una prueba propia (p. 17).

## Páginas o secciones relevantes
- §2 Arquitectura (pp. 2–4).
- Tabla 4: modelos pequeños (p. 18).

## Citas breves
- "Even the compact dense models — Qwen3-VL-8B, Qwen3-VL-4B, and Qwen3-VL-2B — demonstrate remarkably competitive performance on OCR parsing" (p. 17).

## Cómo lo usaríamos
Justifica la elección de los modelos de #29 y #31 (4B y 8B instruct) y la hipótesis de partida: el 8B debería leer algo mejor el texto, pero no necesariamente localizar mejor el elemento. Las cifras del informe son de sus autores; las nuestras salen del banco.
