# Inteligencia artificial

La implementación del servidor integrado está en [servidor_safedrop_ia.py](servidor_safedrop_ia.py). Se inicia desde `servidor/servidor_safedrop_ia.py` o `servidor/mqtt_bridge.py`, nunca ambos. El arranque automático usa la primera ruta. YOLO11n preentrenado (clase person, confianza 0.25), CPU, OpenCV. El peso `yolo11n.pt` se descarga localmente y no se versiona. Las evidencias se guardan en `servidor/resultados_ia_local/`. La autorización QR sigue siendo independiente de IA.
