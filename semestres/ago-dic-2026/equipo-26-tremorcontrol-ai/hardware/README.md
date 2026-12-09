# Hardware — Cuchara estabilizadora, Equipo 26

- [Arquitectura Sprint 3](arquitectura_sprint3.svg)
- [Mapa de conexiones de señal](conexiones_sprint3.svg)
- [Esquemático de alimentación y protecciones](esquematico_final.svg)

El MPU-6050 se trasladó de la ESP32 de los ensayos del Sprint 1 (SDA 32/SCL 33) a la ESP32-CAM (SDA 13/SCL 14). UART: U0T/GPIO1 de la CAM hacia GPIO16 (RX2) de la DevKit, con tierra común. GPIO14 y GPIO13 de la DevKit controlan los servos X e Y, respectivamente.

Según el equipo, la alimentación es USB y los servos reciben energía de las placas. Los valores medidos de tensión, el pin exacto de alimentación y los valores de resistencias LED/ECHO no se distinguen en las evidencias; el esquemático los señala como pendientes de comprobar. No es un plano de fabricación ni una certificación de seguridad. Las resistencias se representan de acuerdo con su función de protección reportada. Evitar alimentar servos desde GPIO y verificar la capacidad de la fuente antes de ensayar.
