# Entrega final de los tres sprints — Equipo 26

**Cuchara estabilizadora** (antes TremorControl AI)  
Jorge Juan Antonio Flores Rodríguez (23241113) · Brandon Imanol Ramírez López (23241111)

## Avances incorporados al PR #19

- Sprint 1: HAL y pruebas históricas de estabilización X/Y, MPU en GPIO32/33.
- Sprint 2: integración de dos ESP32, cambio de pines y comunicación UART.
- Sprint 3: MPU en ESP32-CAM (SDA13/SCL14), U0T/GPIO1 → GPIO16 de DevKit, control local de servos, rango PWM 1200–1800 µs, estados y corte de PWM ante pérdida de comunicación.
- Servidor Python, IA facial YuNet/SFace, puente USB serial, tablero web y Firebase; configuración de ejemplo sin credenciales.
- Justificación de UART como excepción de diseño aceptada por la docente.
- Alcance académico, sin afirmaciones clínicas. Protección de datos, consentimiento, explicación Base64 y archivo de reglas de seguridad de cliente.
- [Esquemas](../hardware/), [reporte PDF (versión previa)](Reporte_Cuchara_Estabilizadora.pdf), conclusiones individuales, [fotografías del prototipo](../media/README.md).
- El equipo confirmó la verificación física de resistencias, la sustitución del soporte por MDF, la colocación de una tapa y que cuenta con evidencia del montaje final. Las fotos anteriores se conservan como evidencia histórica. Los valores nominales de resistencias y pin V+ de servos no quedaron registrados.
- El equipo confirma que las reglas de seguridad de Firebase se encuentran activas. La política publicada restringe el acceso directo de clientes; la identidad facial y la autenticación de Firebase son mecanismos distintos.

## Evidencia de funcionamiento

El 9 de diciembre de 2026 se documentó ESP32 conectada, gráfica X/Y, detección facial, acceso permitido, PWM activo a 50 Hz, registro de estado, histórico y almacenamiento de fotografías en Firebase. Se incorporaron nueve [capturas protegidas](../media/README.md) con datos personales ocultos. La versión definitiva del reporte se encuentra en revisión por el equipo. No prueban una medición de estabilización clínica, latencia, recorrido mecánico ni sonido de buzzer.

## Video demostrativo

[Ver video del Equipo 26 en YouTube](https://www.youtube.com/watch?v=PGnnj_3bqhI).

## Pendientes para cerrar la entrega

- Publicar el PDF definitivo tras la aprobación del equipo.

- Se cotejó el ZIP entregado: firmware e interfaz coinciden salvo documentación, nombre y credenciales; servidor actualizado con los archivos fuente de ese ZIP. Falta comprobar nuevamente en hardware la copia publicada.
- Registrar valores nominales de las resistencias y pin de alimentación para la reproducibilidad del montaje.

PR: https://github.com/vetapia/SistemasProgramables/pull/19
