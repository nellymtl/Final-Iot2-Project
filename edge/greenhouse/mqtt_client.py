import json
from typing import Any
import paho.mqtt.client as mqtt
 
 
class TelemetryPublisher:
    def __init__(
        self,
        device_id: str,
        endpoint: str | None,
        cert_path: str | None,
        key_path: str | None,
        root_ca_path: str | None,
        port: int = 8883,
        topic_prefix: str = "greenhouse",
    ) -> None:
        self.device_id = device_id
        self.topic_prefix = topic_prefix
        self.client: mqtt.Client | None = None
 
        if all([endpoint, cert_path, key_path, root_ca_path]):
            client = mqtt.Client(client_id=device_id)
            client.tls_set(
                ca_certs=root_ca_path,
                certfile=cert_path,
                keyfile=key_path,
            )
            client.connect(endpoint, port, keepalive=60)
            client.loop_start()
            self.client = client
            print("Connected to AWS IoT Core")
        else:
            print("AWS settings missing. Running locally.")
 
    def publish_telemetry(self, payload: dict[str, Any]) -> None:
        if not self.client:
            return
        topic = f"{self.topic_prefix}/{self.device_id}/telemetry"
        self.client.publish(topic, json.dumps(payload), qos=1)
 
    def close(self) -> None:
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()