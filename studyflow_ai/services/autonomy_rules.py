from __future__ import annotations


class AutonomyRules:
    MANUAL = "manual"
    ASSISTED = "assistido"
    AUTOMATIC = "automatico"

    LIGHT_ACTIONS = {
        "create_daily_mission",
        "create_revision",
        "update_priority",
        "create_reminder",
        "create_alert",
        "suggest_focus",
        "generate_quiz",
        "reduce_load_suggestion",
    }
    CONFIRMATION_REQUIRED = {
        "delete_subject",
        "delete_exam",
        "reorganize_full_schedule",
        "send_important_email",
        "reset_progress",
    }

    MODE_LABELS = {
        MANUAL: "Manual",
        ASSISTED: "Assistido",
        AUTOMATIC: "Automático",
    }

    def normalize_mode(self, value: str | None) -> str:
        value = (value or self.ASSISTED).strip().lower()
        aliases = {
            "manual": self.MANUAL,
            "assistido": self.ASSISTED,
            "assisted": self.ASSISTED,
            "automático": self.AUTOMATIC,
            "automatico": self.AUTOMATIC,
            "automatic": self.AUTOMATIC,
        }
        return aliases.get(value, self.ASSISTED)

    def requires_confirmation(self, action_type: str) -> bool:
        return action_type in self.CONFIRMATION_REQUIRED

    def is_light_action(self, action_type: str) -> bool:
        return action_type in self.LIGHT_ACTIONS

    def should_execute(self, mode: str, action_type: str) -> bool:
        mode = self.normalize_mode(mode)
        if self.requires_confirmation(action_type):
            return False
        return mode == self.AUTOMATIC and self.is_light_action(action_type)

    def should_create_confirmation(self, mode: str, action_type: str) -> bool:
        mode = self.normalize_mode(mode)
        return mode in {self.ASSISTED, self.AUTOMATIC} and self.requires_confirmation(action_type)

    def should_only_suggest(self, mode: str, action_type: str) -> bool:
        mode = self.normalize_mode(mode)
        return mode == self.MANUAL or (mode == self.ASSISTED and not self.requires_confirmation(action_type))
