# Interfaz SafeDrop IA — V5.0

Código actual: [dashboard_safedrop_v3.py](dashboard_safedrop_v3.py). El nombre histórico del archivo se mantiene por compatibilidad. Arrancar desde el CMD en servidor, opción 5 para V5 integrada o 1/2 para validación sin apertura. Puerto local 8083.

Apartados: Inicio, Visitas y evidencias, Actividad (filtros y CSV), Pases QR, Cámara QR (vista previa), Diagnóstico (buzzer y lecturas). El resumen consulta hasta diez visitas y diez depósitos recientes, no totales históricos. Las imágenes normales se consultan en Firestore; la foto de QR autorizado se conserva fuera de Git localmente. La vista previa es efímera. La posición física del seguro no se mide.

[Manual de integración](../docs/integracion_v50.md) · [Cierre documental](../docs/cierre_v51.md). El dashboard V2 es histórico (puerto 8080).
