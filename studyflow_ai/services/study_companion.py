from __future__ import annotations


class StudyCompanionService:
    def dashboard_message(self, progress, metrics: dict, pending_revisions: int = 0, upcoming_exams: int = 0) -> str:
        if upcoming_exams:
            return "Prova chegando: vou priorizar essa matéria no seu fluxo de hoje."
        if pending_revisions:
            return "Tem revisão pendente. Cinco minutos agora podem salvar sua memória depois."
        if metrics.get("tasks_completed", 0) > 0:
            return "Você já moveu o ponteiro hoje. Bora manter o streak aceso."
        if progress.streak >= 5:
            return "Seu streak está bonito. Consistência é o seu superpoder."
        return "Me diga sua energia de hoje e eu ajusto o caminho para você estudar sem travar."

    def xp_message(self, amount: int) -> str:
        return f"+{amount} XP. Pequenas vitórias viram domínio."

    def mission_message(self) -> str:
        return "Missão concluída. Study está oficialmente orgulhoso."

    def quiz_message(self, correct: bool) -> str:
        return "Acertou! Essa foi limpa." if correct else "Erro útil detectado. Vou ajustar a dificuldade."

    def level_up_message(self) -> str:
        return "Level up! Seu cérebro acabou de desbloquear uma nova fase."
