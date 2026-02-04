class BaseTool:
    def __init__(self, service: str):
        self.service = service

    def count(self, items):
        return {"type": "count", "value": len(items)}

    def list_items(self, items):
        return {"type": "list", "value": items}

    def detail(self, data: dict):
        return {"type": "detail", "value": data}

    def not_found(self):
        return {"type": "not_found"}

    def error(self, msg: str):
        return {"type": "error", "value": msg}
