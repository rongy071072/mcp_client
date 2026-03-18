import json
import os
from typing import Dict, List, Optional, Union
from pydantic import BaseModel

class ServerConfig(BaseModel):
    name: str
    type: str  # "stdio" or "sse"
    command: Optional[str] = None
    args: Optional[List[str]] = None
    env: Optional[Dict[str, str]] = None
    url: Optional[str] = None

class ConfigManager:
    def __init__(self, config_file: str = "servers.json"):
        self.config_file = config_file
        self.configs: Dict[str, ServerConfig] = {}
        self.load()

    def load(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    data = json.load(f)
                    for item in data:
                        config = ServerConfig(**item)
                        self.configs[config.name] = config
            except Exception as e:
                print(f"Error loading config: {e}")

    def save(self):
        try:
            data = [config.dict() for config in self.configs.values()]
            with open(self.config_file, "w") as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")

    def add_config(self, config: ServerConfig):
        self.configs[config.name] = config
        self.save()

    def remove_config(self, name: str):
        if name in self.configs:
            del self.configs[name]
            self.save()

    def get_configs(self) -> List[ServerConfig]:
        return list(self.configs.values())
