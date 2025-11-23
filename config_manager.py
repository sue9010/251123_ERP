import json
import os

class ConfigManager:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.default_config = {
            "company_path": "",
            "quote_path": "",
            "order_path": "",
            "shipment_path": "",
            "rma_path": ""
        }
        self.config = self.load_config()

    def load_config(self):
        """설정 파일 로드"""
        if not os.path.exists(self.config_file):
            return self.default_config.copy()
        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[설정 로드 오류] {e}")
            return self.default_config.copy()

    def save_config(self, new_config):
        """설정 파일 저장"""
        self.config = new_config
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"[설정 저장 오류] {e}")