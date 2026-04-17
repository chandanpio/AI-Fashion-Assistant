class DecisionTrace:
    def __init__(self):
        self.steps = []

    def add(self, step: str):
        self.steps.append(step)

    def to_ui_block(self):
        return {
            "type": "reasoning",
            "steps": self.steps
        }
