# SafeDrop IA — Diagrama eléctrico de baja tensión

**Equipo 09 · Sistemas Programables · ISC TecNM León · agosto-diciembre 2026**  
**Firmware:** ESP32 control V3.6 y ESP32-S3 visión V3.7.  
**Estado:** pines verificados en el código publicado; alimentación de periféricos y algunos detalles físicos pendientes de confirmación del equipo. El montaje funcional fue reportado el 28/11/2026. No es un certificado eléctrico.

## 1. Alimentación y señales

```mermaid
flowchart LR
  subgraph P["Fuentes USB independientes (5 V nominales)"]
    F1["Cargador negro<br/>5 V / 2 A"]
    F2["Samsung EP-TA200<br/>5 V / 2 A"]
    F3["Samsung EP-TA800<br/>5 V / 3 A"]
  end
  subgraph C["Control · ESP32 V3.6"]
    ESP["ESP32<br/>USB · 3V3 · GND"]
    V5["Ramal 5 V de sensores<br/>origen por confirmar"]
    V3["3V3"]
    G["GND común de control y servo"]
    PIR["PIR HC-SR501"]
    LDR["LDR LM393"]
    US["HC-SR04"]
    DIV["Divisor resistivo ECHO<br/>valores físicos por confirmar"]
    R["Relé canal 1<br/>activo LOW"]
    B["Buzzer"]
    HX["HX711"]
    CEL["Celda de carga 5 kg"]
  end
  subgraph V["Visión independiente"]
    CAM["ESP32-S3 V3.7"]
    OV["OV3660 · RGB565 320 × 240"]
  end
  subgraph S["Seguro"]
    SER["SG90"]
  end
  F1 ==>|USB 5 V| ESP
  F2 ==>|USB 5 V| CAM
  F3 ==>|5 V verificados, adaptador USB-C a A| SER
  ESP ==>|3V3| V3
  ESP --- G
  V5 -.-> PIR
  V5 -.-> US
  V5 -.-> R
  V3 --> LDR
  V3 --> HX
  PIR -->|OUT · GPIO27| ESP
  LDR -->|AO · GPIO34| ESP
  ESP -->|TRIG · GPIO18| US
  US -->|ECHO| DIV
  DIV -->|GPIO19| ESP
  ESP -->|IN1 · GPIO26| R
  ESP -->|GPIO25| B
  ESP -->|PWM GPIO23| SER
  HX -->|DT · GPIO32| ESP
  ESP -->|SCK · GPIO33| HX
  CEL <-->|E+/E-/A+/A-| HX
  G --- SER
  CAM <--> OV
  R -.-> LUZ["Iluminación<br/>circuito de potencia separado"]
  classDef supply fill:#fff1df,stroke:#b97519,color:#292929
  classDef logic fill:#e0f2fe,stroke:#287aaa,color:#13283b
  classDef pending fill:#fff8e1,stroke:#ad7600,stroke-dasharray:5 3,color:#292929
  class F1,F2,F3 supply
  class ESP,CAM logic
  class V5,DIV,LUZ pending
```

Las líneas gruesas representan la alimentación USB o del servo; las flechas de señal muestran la dirección funcional. Cada sensor de control y el divisor ECHO llevan GND al GND común de control; se omiten estas líneas repetidas para mantener legible el esquema. La ESP32-S3 no requiere conexiones GPIO ni GND hacia la ESP32 estándar: se comunica por Wi-Fi. Los positivos de fuentes independientes no se unen. No conectar una fuente de 5 V al riel 3V3 ni a los GPIO.

La distribución de cargadores dibujada es la acordada durante las pruebas; confirmar que coincide con la instalación actual. Verificar una salida de 5 V, no 9 V de carga rápida, en el adaptador del servo.

## 2. Tabla de conexiones

| Componente | Alimentación prevista | Terminales de señal | Estado |
|---|---|---|---|
| PIR HC-SR501 | 5 V y GND común | OUT → GPIO27 | GPIO confirmado; fuente física por confirmar |
| LDR LM393 | 3V3 y GND | AO → GPIO34; DO libre | GPIO confirmado |
| HC-SR04 | 5 V y GND común | GPIO18 → TRIG; ECHO → divisor → GPIO19 | GPIO confirmado; divisor físico por confirmar |
| Relé 5 V, canal 1 | 5 V y GND común | GPIO26 → IN1; IN2 libre | LOW activo en firmware; verificar alimentación y etapa de potencia |
| Buzzer activo | GPIO25 y GND si corriente compatible | GPIO25 | GPIO confirmado; tipo/driver físico por confirmar |
| SG90 | 5 V independiente y GND común | Naranja → GPIO23 PWM, rojo → +5 V, marrón → GND | PWM 50 Hz; 1500 µs cerrado, 2200 µs abierto |
| HX711 | 3V3 si módulo compatible, GND | DT → GPIO32; GPIO33 → SCK | GPIO confirmado; alimentación física por confirmar |
| Celda de carga 5 kg | Excitación desde HX711 | E+, E-, A+, A- | Asignación de colores según kit: rojo E+, negro E-, blanco A-, verde A+; verificar etiquetas |
| ESP32-S3 + OV3660 | USB 5 V independiente | Conexión interna de cámara | V3.7 usa Camera() con RGB565 y QVGA; GPIO internos definidos por firmware de cámara, no por este script |

### Divisor de tensión del HC-SR04

```text
ECHO (5 V) ---- R1 ----+---- GPIO19
                       |
                       R2
                       |
                      GND
```

Se mencionaron resistencias de 2 kΩ y 3 kΩ durante la construcción. **No se ha confirmado su montaje físico.** Si R1 = 2 kΩ y R2 = 3 kΩ, el nodo teórico a 5 V es 3.0 V. No invertir las resistencias basándose en el color de los cables ni conectar ECHO directamente. La guía histórica menciona 2.2 kΩ/3.3 kΩ y otra alternativa 1 kΩ/2 kΩ; el diagrama final debe reflejar los valores realmente instalados. Verificar el nivel antes de conectar el GPIO.

## 3. Arquitectura de comunicación (no es cableado)

```mermaid
flowchart LR
  CTRL["ESP32 V3.6<br/>sensores y actuadores"] <-->|Wi-Fi / MQTT| M["Mosquitto PC · 1883"]
  CAM["ESP32-S3 V3.7<br/>OV3660"] <-->|Wi-Fi / MQTT| M
  CAM -->|HTTP · BMP| IA["Python · servidor QR + IA"]
  M <-->|eventos y órdenes| IA
  IA <-->|validar y consumir| QR[("SQLite · pases QR")]
  M --> MON["Monitor Firebase V3"]
  MON --> FS[("Cloud Firestore")]
  FS -->|lectura| D["Dashboard V2 · localhost:8080"]
  D -->|crear pase| QR
  IA --> JPG["Evidencias IA locales"]
  JPG --> D
```

El PIR inicia una captura IA independiente; YOLO11n detecta personas sin autorizar la apertura. El pase QR se consume en SQLite antes de publicar ABRIR. La ESP32 de control exige una referencia de peso reciente y estable; tras confirmar un depósito, el SG90 recibe la orden de bloqueo 10 s después del aviso. No existe confirmación electrónica de posición de la puerta. Las IP de la última prueba fueron PC 192.168.1.25, cámara 192.168.1.26 y control 192.168.1.27; pueden variar por DHCP.

## 4. Verificación del montaje físico

- Confirmar cuál cargador alimenta cada placa y el servo.
- Identificar origen del ramal de 5 V de PIR, HC-SR04 y relé, y verificar 3V3 del LDR/HX711.
- Confirmar valores y orden de R1/R2 del divisor ECHO.
- Confirmar si el buzzer utiliza etapa de transistor o conexión directa compatible con el GPIO.
- Confirmar tensión del foco y tipo de aislamiento del circuito de potencia; no se incluye cableado de red doméstica en este esquema.
- Confirmar montaje definitivo sin protoboard y documentarlo con fotos.

**Seguridad:** para una maqueta de cartón, preferir iluminación de baja tensión. No energizar cableado de 127 V expuesto ni colocar elementos calientes contra cartón. Si existe una instalación de red doméstica, debe revisarla personal calificado y permanecer protegida y separada del circuito de control. La prueba funcional no garantiza seguridad eléctrica. Ver [aviso de seguridad](../media/README.md).

## Fuentes internas

- [Firmware ESP32 V3.6](../firmware/esp32-control/safedrop_integrado.py)
- [Firmware ESP32-S3 V3.7](../firmware/esp32s3-vision/main.py)
- [Tabla HAL](tabla_hal.md) y [guía de construcción histórica](montaje_protoboard.md)
- [Evidencias de construcción y montaje](../media/evidencias_montaje/README.md)
- [Servidor y dashboard](../servidor/README.md)
