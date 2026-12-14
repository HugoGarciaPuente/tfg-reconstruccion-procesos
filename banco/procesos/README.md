# Procesos del banco

Los procesos de la simulación (ADR-005) y su BPMN de referencia (ADR-008). Desde ADR-013, el banco principal usará los procesos de las sesiones humanas que proporcione el tutor; aún no se sabe si coinciden con P1, P2 y P4. Cada carpeta tiene:

- `proceso.json`, `datos/` y `trazas/`: las variantes, los datos de cada caso y las trazas del reproductor (ADR-006);
- `referencia.bpmn`: el diagrama de referencia, que se abre en Camunda Modeler o en [demo.bpmn.io](https://demo.bpmn.io);
- `referencia.json`: los datos de las condiciones, el camino de cada variante y las fricciones;
- `referencia.png`: imagen del diagrama, para verlo sin modelador.

## P1 · Registro de facturas de proveedor

![BPMN de referencia de P1](p1-facturas/referencia.png)

## P2 · Tramitación de pedidos de cliente

![BPMN de referencia de P2](p2-pedidos/referencia.png)

## P4 · Reclamaciones y devoluciones de clientes

![BPMN de referencia de P4](p4-reclamaciones/referencia.png)

## Regenerar las imágenes

Las imágenes salen del `.bpmn` y hay que regenerarlas al cambiarlo (desde la raíz del repositorio, con Node 24 o posterior):

```powershell
foreach ($p in "p1-facturas", "p2-pedidos", "p4-reclamaciones") { npx -y @miragon/bpmn-cli@0.10.0 render "banco/procesos/$p/referencia.bpmn" -o "banco/procesos/$p/referencia.png" }
```
