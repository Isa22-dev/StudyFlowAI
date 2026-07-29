from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

from studyflow_ai.services.ai_service import AIConfigurationError, AIRequestError, AIService
from studyflow_ai.services.adaptive_difficulty_service import AdaptiveDifficultyService
from studyflow_ai.services.assessment_organizer_service import AssessmentOrganizerService
from studyflow_ai.services.context_manager import ContextManager
from studyflow_ai.services.emotion_service import EmotionService
from studyflow_ai.services.exam_planner_service import ExamPlannerService
from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.email_service import EmailService
from studyflow_ai.services.memory_service import MemoryService
from studyflow_ai.services.motivation_service import MotivationService
from studyflow_ai.services.revision_service import RevisionService
from studyflow_ai.services.schedule_service import ScheduleService
from studyflow_ai.services.teaching_service import TeachingService


@dataclass
class AgentResult:
    response: str
    intent: str
    action: str | None = None
    updated_data: dict[str, Any] | None = None
    requires_confirmation: bool = False
    pending_action: dict[str, Any] | None = None


class AgentService:
    INTENTS = {
        "add_subject",
        "remove_subject",
        "update_schedule",
        "create_schedule",
        "add_exam",
        "add_assignment",
        "remove_exam",
        "update_exam",
        "send_email",
        "create_notification",
        "create_quiz",
        "create_flashcards",
        "create_revision",
        "explain_content",
        "summarize_content",
        "change_difficulty",
        "motivational_support",
        "study_now",
        "teach_mode",
        "solve_with_me",
        "general_chat",
    }

    WEEKDAYS = {
        "segunda": 0,
        "terca": 1,
        "terça": 1,
        "quarta": 2,
        "quinta": 3,
        "sexta": 4,
        "sabado": 5,
        "sábado": 5,
        "domingo": 6,
    }

    def __init__(self, db, profile_state=None):
        self.db = db
        self.profile_state = profile_state
        self.ai = AIService(db)
        self.memory = MemoryService(db)
        self.emotion = EmotionService()
        self.motivation = MotivationService(db)
        self.context_manager = ContextManager(db, profile_state)
        self.adaptive = AdaptiveDifficultyService(db)
        self.preferred_mode = "simples"

    def process(self, message: str, pending_action: dict[str, Any] | None = None) -> AgentResult:
        text = message.strip()
        self.memory.remember_chat("user", text)
        self._capture_memory(text)
        if pending_action and self._is_confirmation(text):
            result = self._execute_pending(pending_action)
            self.memory.remember_chat("assistant", result.response)
            return result
        if pending_action and self._is_denial(text):
            result = AgentResult("Tudo bem, não excluí nada.", "general_chat", "cancel_pending", {"cancelled": True})
            self.memory.remember_chat("assistant", result.response)
            return result

        context = self.get_context()
        emotion = self.emotion.detect(text)
        intent = self.detect_intent(text)
        if emotion["emotion"] in {"cansaco", "ansiedade", "procrastinacao", "desanimo", "sobrecarga"} and intent == "general_chat":
            result = self._motivation_mode(emotion["emotion"], context)
            self.memory.remember_chat("assistant", result.response)
            return result
        if intent == "remove_subject":
            subject = self._extract_subject(text, remove=True)
            if subject:
                result = AgentResult(
                    f"Tem certeza que deseja excluir {subject} das suas matérias?",
                    intent,
                    "confirm_remove_subject",
                    requires_confirmation=True,
                    pending_action={"intent": intent, "subject": subject},
                )
                self.memory.remember_chat("assistant", result.response)
                return result
        if intent == "remove_exam":
            subject = self._extract_subject(text) or self._extract_after(text, "prova de")
            result = AgentResult(
                f"Tem certeza que deseja excluir a prova de {subject or 'essa matéria'}?",
                intent,
                "confirm_remove_exam",
                requires_confirmation=True,
                pending_action={"intent": intent, "subject": subject},
            )
            self.memory.remember_chat("assistant", result.response)
            return result

        try:
            result = self._execute_intent(intent, text, context)
        except (AIConfigurationError, AIRequestError) as exc:
            fallback = self._local_reply(intent, text, context)
            result = AgentResult(f"{fallback}\n\nObs.: não consegui chamar a IA agora: {exc}", intent, "local_fallback")
        self.memory.remember_chat("assistant", result.response)
        return result

    def get_context(self) -> dict[str, Any]:
        return self.context_manager.build()

    def detect_intent(self, message: str) -> str:
        lower = self._normalize(message)
        if any(word in lower for word in ["remova", "remover", "exclua", "excluir", "delete", "tire"]):
            return "remove_exam" if "prova" in lower else "remove_subject"
        if any(word in lower for word in ["trabalho", "atividade", "apresentacao", "apresentação"]):
            return "add_assignment"
        if ("notificacao" in lower or "notificação" in lower) and "prova" in lower:
            return "create_notification"
        if "prova" in lower and any(word in lower for word in ["mude", "altere", "troque", "atualize"]):
            return "update_exam"
        if "email" in lower or "e-mail" in lower or "lembrete" in lower:
            return "send_email"
        if "prova" in lower and any(word in lower for word in ["tenho", "adicione", "adicionar", "crie", "criar", "marque", "proxima", "próxima"]):
            return "add_exam"
        if lower.startswith("prova de"):
            return "add_exam"
        if any(phrase in lower for phrase in ["quero focar", "iniciar modo foco", "comecar pomodoro", "começar pomodoro", "estudar agora", "o que devo estudar", "estudo agora"]):
            return "study_now"
        if "resolva comigo" in lower or "resolve comigo" in lower:
            return "solve_with_me"
        if "me ensina" in lower or "ensine" in lower or "como professor" in lower:
            return "teach_mode"
        if any(word in lower for word in ["cronograma", "agenda", "semana"]):
            return "update_schedule" if any(word in lower for word in ["reorganize", "mude", "folga"]) else "create_schedule"
        if "quiz" in lower or "perguntas" in lower:
            return "create_quiz"
        if "flashcard" in lower or "cards" in lower:
            return "create_flashcards"
        if "revis" in lower:
            return "create_revision"
        if "missao" in lower or "missão" in lower:
            return "motivational_support" if "desanim" in lower else "create_revision"
        if any(word in lower for word in ["prioridade", "dificuldade"]):
            return "change_difficulty"
        if any(word in lower for word in ["resuma", "resumo", "resumir"]):
            return "summarize_content"
        if any(word in lower for word in ["explique", "explica", "o que e", "o que é", "como funciona"]):
            return "explain_content"
        if any(word in lower for word in ["adicione", "adicionar", "inclua", "coloque", "cadastre"]):
            return "add_subject"
        if any(word in lower for word in ["desanim", "ansioso", "ansiosa", "motiva", "motivacao", "motivação"]):
            return "motivational_support"
        return "general_chat"

    def _execute_intent(self, intent: str, message: str, context: dict[str, Any]) -> AgentResult:
        if intent == "add_subject":
            return self._add_subject(message)
        if intent == "add_exam":
            return self._add_exam(message)
        if intent == "update_exam":
            return self._update_exam(message)
        if intent == "add_assignment":
            return self._add_assignment(message)
        if intent == "send_email":
            return self._send_email_request(message, context)
        if intent == "create_notification":
            return self._create_exam_notification(message)
        if intent in {"create_schedule", "update_schedule"}:
            return self._create_schedule(message, context, intent)
        if intent == "create_revision":
            return self._create_revision(message)
        if intent == "create_quiz":
            return self._generate_material("quiz", message, context)
        if intent == "create_flashcards":
            return self._create_flashcards(message, context)
        if intent == "change_difficulty":
            return self._change_difficulty(message)
        if intent == "study_now":
            return self._study_now(context)
        if intent == "motivational_support":
            return self._motivation_mode(self.emotion.detect(message)["emotion"], context)
        if intent in {"teach_mode", "solve_with_me"}:
            return self._teaching_reply(intent, message, context)
        return self._ai_reply(intent, message, context)

    def _execute_pending(self, pending_action: dict[str, Any]) -> AgentResult:
        intent = pending_action.get("intent")
        if intent == "remove_subject":
            subject = pending_action.get("subject", "")
            self._remove_subject(subject)
            self._log_agent_history(
                "delete_subject",
                "confirmed_executed",
                f"Study removeu a matéria {subject} com confirmação.",
                "Exclusão solicitada no chat e confirmada pelo usuário.",
            )
            return AgentResult(f"Pronto! Excluí {subject} das suas matérias.", intent, "remove_subject", {"subject": subject})
        if intent == "remove_exam":
            subject = pending_action.get("subject")
            removed = self._remove_exam(subject)
            target = f" de {subject}" if subject else ""
            self._log_agent_history(
                "delete_exam",
                "confirmed_executed",
                f"Study removeu {removed} prova(s){target} com confirmação.",
                "Exclusão solicitada no chat e confirmada pelo usuário.",
            )
            return AgentResult(f"Pronto! Excluí {removed} prova(s){target}.", intent, "remove_exam", {"removed": removed})
        return AgentResult("Não encontrei a ação pendente. Pode pedir de novo?", "general_chat")

    def _add_subject(self, message: str) -> AgentResult:
        subject = self._extract_subject(message) or message.strip()
        subject = self._clean_subject(subject)
        if not subject or self._normalize(subject) in {"materia", "matérias", "materias"}:
            return AgentResult("Me diga o nome da matéria que você quer adicionar.", "add_subject")
        progress = self._subject_progress(subject)
        self._save_subject(subject, "", "Ensino Médio", progress["progress"], progress["xp"])
        return AgentResult(
            f"Pronto! Adicionei {subject} às suas matérias. Quer que eu crie um plano de estudo para ela?",
            "add_subject",
            "add_subject",
            {"subject": subject},
        )

    def _add_exam(self, message: str) -> AgentResult:
        subject = self._extract_after(message, "prova de") or self._extract_subject(message) or "Matéria"
        subject = self._clean_subject(re.split(r"\bdia\b|\bpara\b|\bem\b|\bpr[oó]xima\b", subject, flags=re.IGNORECASE)[0])
        exam_date = self._extract_date(message)
        result = AssessmentOrganizerService(self.db).add_exam(subject, exam_date)
        crisis = ExamPlannerService(self.db).crisis_level(exam_date)
        self._save_subject(subject, "", "Ensino Médio", 0.5, 0)
        crisis_text = f" Modo foco total ativado ({crisis}) para {subject}." if crisis else ""
        return AgentResult(
            f"{result['message']} {subject} ficou com {result['priority']['label']} e {len(result['plan'])} tarefa(s) foram criadas.{crisis_text}",
            "add_exam",
            "add_exam",
            {"subject": subject, "exam_date": exam_date, **result},
        )

    def _update_exam(self, message: str) -> AgentResult:
        subject = self._extract_after(message, "prova de") or self._extract_subject(message) or "Matéria"
        subject = self._clean_subject(re.split(r"\bdia\b|\bpara\b|\bem\b|\bsexta\b|\bterça\b|\bterca\b|\bpr[oó]xima\b", subject, flags=re.IGNORECASE)[0])
        exam_date = self._extract_date(message)
        result = AssessmentOrganizerService(self.db).update_exam(subject, exam_date)
        return AgentResult(
            f"{result['message']} Nova prioridade: {result['priority']['label']}.",
            "update_exam",
            "update_exam",
            {"subject": subject, "exam_date": exam_date, **result},
        )

    def _add_assignment(self, message: str) -> AgentResult:
        kind = "apresentação" if any(word in self._normalize(message) for word in ["apresentacao", "apresentação"]) else "atividade" if "atividade" in self._normalize(message) else "trabalho"
        subject = self._extract_after(message, f"{kind} de") or self._extract_after(message, "trabalho de") or self._extract_after(message, "atividade de") or self._extract_after(message, "apresentação de") or self._extract_after(message, "apresentacao de")
        if not subject:
            subject = self._clean_subject(re.sub(r"tenho|adicionar|adicione|trabalho|atividade|apresentação|apresentacao", "", message, flags=re.IGNORECASE))
        subject = self._clean_subject(re.split(r"\bdia\b|\bpara\b|\bem\b|\bsegunda\b|\bquarta\b|\bquinta\b|\bsexta\b|\bs[aá]bado\b|\bdomingo\b|\bterça\b|\bterca\b|\bpr[oó]xima\b", subject, flags=re.IGNORECASE)[0])
        if not subject or self._normalize(subject) in set(self.WEEKDAYS):
            subject = "Geral"
        due_date = self._extract_date(message)
        result = AssessmentOrganizerService(self.db).add_assignment(subject or "Geral", due_date, kind=kind)
        return AgentResult(
            result["message"],
            "add_assignment",
            "add_assignment",
            {"subject": subject, "due_date": due_date, **result},
        )

    def _create_schedule(self, message: str, context: dict[str, Any], intent: str) -> AgentResult:
        subjects = [item["name"] for item in context["materias"]] or ["Matemática", "Programação"]
        days = ["Segunda", "Quarta", "Sexta"]
        if "sabado" in self._normalize(message) or "sábado" in message.lower():
            days.append("Sábado")
        exams = [f"{exam['subject']}:{exam['exam_date']}" for exam in context["provas"]]
        tasks = ScheduleService(self.db).generate_weekly_schedule(
            {
                "subjects": ", ".join(subjects),
                "days": ", ".join(days),
                "free_hours": "19:00",
                "difficulty": "média",
                "exam_dates": ", ".join(exams),
                "block_minutes": 25,
            }
        )
        return AgentResult(
            f"Pronto! Criei um cronograma com {len(tasks)} blocos, priorizando provas próximas e matérias com menor desempenho.",
            intent,
            "create_schedule",
            {"tasks": tasks},
        )

    def _create_revision(self, message: str) -> AgentResult:
        subject = self._extract_after(message, "revisar") or self._extract_subject(message) or "IA"
        subject = self._clean_subject(subject)
        RevisionService(self.db).create_revision(subject)
        self._create_mission(f"Revisar {subject}", f"Faça uma revisão ativa de {subject}.")
        return AgentResult(
            f"Pronto! Criei uma revisão de {subject} e uma missão diária ligada a ela.",
            "create_revision",
            "create_revision",
            {"subject": subject},
        )

    def _generate_material(self, material_type: str, message: str, context: dict[str, Any]) -> AgentResult:
        prompt = self._context_prompt(message, context)
        if material_type == "quiz":
            content = self.ai.generate_quiz(prompt)
            return AgentResult(content, "create_quiz", "create_quiz", {"content": content})
        content = self.ai.generate_agent_reply(prompt)
        return AgentResult(content, "general_chat")

    def _create_flashcards(self, message: str, context: dict[str, Any]) -> AgentResult:
        topic = self._extract_after(message, "sobre") or self._extract_subject(message) or "conteúdo"
        topic = self._clean_subject(topic)
        with self.db._connect() as conn:
            conn.executemany(
                "INSERT INTO flashcards (subject, front, back, due_date, ease) VALUES (?, ?, ?, ?, 'médio')",
                [
                    (topic, f"O que é {topic}?", f"Explique {topic} com suas palavras e um exemplo.", date.today().isoformat()),
                    (topic, f"Quando usar {topic}?", f"Use {topic} quando ele resolver o problema central do estudo.", date.today().isoformat()),
                    (topic, f"Qual erro comum em {topic}?", f"Confundir definição com aplicação. Revise conceito e pratique.", date.today().isoformat()),
                ],
            )
            conn.commit()
        content = self.ai.generate_flashcards(self._context_prompt(message, context))
        return AgentResult(
            f"Pronto! Criei flashcards sobre {topic} e deixei um material gerado para estudar:\n\n{content}",
            "create_flashcards",
            "create_flashcards",
            {"subject": topic},
        )

    def _change_difficulty(self, message: str) -> AgentResult:
        subject = self._extract_after(message, "de") or self._extract_subject(message) or "Matéria"
        subject = self._clean_subject(subject)
        level = 3 if any(word in self._normalize(message) for word in ["aumente", "alta", "dificil"]) else 1
        with self.db._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO subject_stats (subject) VALUES (?)", (subject,))
            conn.execute("UPDATE subject_stats SET difficulty_level = ? WHERE subject = ?", (level, subject))
            conn.commit()
        label = "alta" if level == 3 else "baixa"
        return AgentResult(f"Pronto! Ajustei a dificuldade/prioridade de {subject} para {label}.", "change_difficulty", "change_difficulty", {"subject": subject, "level": level})

    def _send_email_request(self, message: str, context: dict[str, Any]) -> AgentResult:
        to = self._user_email()
        if "cronograma" in self._normalize(message) or "plano" in self._normalize(message):
            result = EmailService(self.db).send_schedule_summary(to, context.get("cronograma", []))
        else:
            notification = self._last_notification()
            if notification:
                result = EmailService(self.db).send_notification_email(to, notification)
            else:
                notification = self._create_internal_reminder()
                result = EmailService(self.db).send_notification_email(to, notification)
        response = "Pronto! O lembrete foi enviado." if result.ok else result.message
        return AgentResult(response, "send_email", "send_email", {"sent": result.ok, "message": result.message})

    def _create_exam_notification(self, message: str) -> AgentResult:
        from studyflow_ai.services.notification_service import NotificationService

        subject = self._extract_after(message, "prova de")
        exam = None
        with self.db._connect() as conn:
            if subject:
                exam = conn.execute(
                    "SELECT * FROM exams WHERE lower(subject) = lower(?) ORDER BY exam_date LIMIT 1",
                    (self._clean_subject(subject),),
                ).fetchone()
            if not exam:
                exam = conn.execute("SELECT * FROM exams ORDER BY exam_date LIMIT 1").fetchone()
        if not exam:
            return AgentResult("Ainda não encontrei uma prova cadastrada para criar notificação.", "create_notification")
        exam = dict(exam)
        result = NotificationService(self.db).create_notification(
            f"Lembrete de prova: {exam['subject']}",
            f"Sua prova está marcada para {exam['exam_date']}. Study recomenda revisão e quiz.",
            "avaliação",
            "⚠️ Média prioridade",
            "/exams",
        )
        email_text = " Também enviei por e-mail." if result.get("email_sent") else f" {result.get('email_message', '')}"
        return AgentResult(
            f"Pronto! Criei a notificação da prova de {exam['subject']}.{email_text}",
            "create_notification",
            "create_notification",
            {"notification": result},
        )

    def _study_now(self, context: dict[str, Any]) -> AgentResult:
        subject = self.adaptive.best_next_subject(context["provas"], context["revisoes"])
        weak = next((item for item in context.get("materias_fracas", []) if item["subject"] == subject), None)
        reason = "revisão pendente" if context["revisoes"] else "prova próxima" if context["provas"] else "desempenho mais fraco" if weak else "bom equilíbrio da rotina"
        task = {
            "day": "Hoje",
            "time": "Agora",
            "subject": subject,
            "task": f"Foco de 25 min: revisão + 3 questões de {subject}",
            "task_type": "foco guiado",
            "xp_reward": 20,
        }
        self.db.replace_schedule([task] + self.db.get_schedule_tasks())
        return AgentResult(
            f"Agora eu escolheria {subject}. Motivo: {reason}. Vou abrir o Modo Foco para você começar com cronômetro e salvar XP no final.",
            "study_now",
            "open_focus_mode",
            {"task": task},
        )

    def _motivation_mode(self, emotion: str, context: dict[str, Any]) -> AgentResult:
        subject = self.adaptive.best_next_subject(context["provas"], context["revisoes"])
        mission = self.motivation.create_micro_mission(subject)
        return AgentResult(
            f"{self.motivation.support_message(emotion)}\n\nCriei uma micro missão: {mission['title']} (+{mission['reward_xp']} XP).",
            "motivational_support",
            "micro_mission",
            {"emotion": emotion, "mission": mission},
        )

    def _teaching_reply(self, intent: str, message: str, context: dict[str, Any]) -> AgentResult:
        mode = "resolva comigo, uma etapa por vez" if intent == "solve_with_me" else self._response_mode(message)
        prompt = TeachingService().build_prompt(message, mode, context)
        content = self.ai.generate_agent_reply(prompt)
        return AgentResult(content, intent, intent, {"mode": mode})

    def _ai_reply(self, intent: str, message: str, context: dict[str, Any]) -> AgentResult:
        prompt = self._context_prompt(message, context)
        content = self.ai.generate_agent_reply(prompt)
        return AgentResult(content, intent)

    def _local_reply(self, intent: str, message: str, context: dict[str, Any]) -> str:
        if intent == "summarize_content":
            return f"Resumo rápido: {message}. Foque em conceito central, exemplo e uma pergunta de fixação."
        if intent == "explain_content":
            return f"Explicação simples: {message}. Pense no conceito, veja um exemplo e pratique em uma questão curta."
        if intent == "motivational_support":
            return "Respira. Vamos fazer pequeno: 10 minutos de foco, uma questão fácil e uma revisão curta. Consistência vence intensidade."
        if intent == "study_now":
            return "Estude agora a matéria com prova mais próxima ou revisão pendente. Faça 25 minutos de foco e 3 questões."
        if intent in {"teach_mode", "solve_with_me"}:
            return "Vamos passo a passo: me mande o exercício ou conteúdo, eu explico a primeira etapa e espero sua resposta."
        return "Entendi. Posso explicar, resumir, criar quiz, flashcards, cronograma ou mexer nas suas matérias."

    def _context_prompt(self, message: str, context: dict[str, Any]) -> str:
        mode = self._response_mode(message)
        return (
            f"Modo solicitado: {mode}.\n"
            f"Dados do aluno: {context}\n\n"
            f"Pedido do usuário: {message}"
        )

    def _response_mode(self, message: str) -> str:
        lower = self._normalize(message)
        if "tecnico" in lower or "detalhe" in lower:
            return "técnico e detalhado"
        if "simples" in lower or "resuma" in lower or "resumo" in lower:
            return "simples, curto e claro"
        if "professor" in lower or "passo a passo" in lower:
            return "didático, como professor, passo a passo"
        if "exemplo" in lower:
            return "com exemplos práticos"
        if self.preferred_mode == "técnico":
            return "técnico e detalhado"
        return "simples, curto e claro" if self.preferred_mode == "simples" else "natural, amigável e objetivo"

    def _load_subjects(self) -> list[dict[str, Any]]:
        with self.db._connect() as conn:
            self._ensure_profile_subjects_table(conn)
            rows = conn.execute("SELECT name, plan, level, progress, xp FROM profile_subjects ORDER BY name").fetchall()
            if rows:
                return [dict(row) for row in rows]
            rows = conn.execute("SELECT name, level, xp, performance FROM subjects ORDER BY name").fetchall()
        subjects = [{"name": row["name"], "plan": "", "level": "Ensino Médio", "progress": row["performance"], "xp": row["xp"]} for row in rows]
        if not subjects and self.profile_state:
            for name in self.profile_state.selected_subjects:
                progress = self.profile_state.get_subject_progress(name)
                subjects.append({"name": name, "plan": self.profile_state.subject_plans.get(name, ""), "level": self.profile_state.subject_levels.get(name, "Ensino Médio"), "progress": progress.percent, "xp": progress.xp})
        return subjects

    def _save_subject(self, name: str, plan: str, level: str, progress: float, xp: int) -> None:
        with self.db._connect() as conn:
            self._ensure_profile_subjects_table(conn)
            conn.execute(
                """
                INSERT INTO profile_subjects (name, plan, level, progress, xp)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET plan = excluded.plan, level = excluded.level, progress = excluded.progress, xp = excluded.xp
                """,
                (name, plan, level, progress, xp),
            )
            conn.execute("INSERT OR IGNORE INTO subjects (name, xp, level, performance) VALUES (?, ?, 1, ?)", (name, xp, progress))
            conn.execute("INSERT OR IGNORE INTO subject_stats (subject) VALUES (?)", (name,))
            conn.commit()
        if self.profile_state:
            self.profile_state.add_subject(name, plan, level)

    def _remove_subject(self, name: str) -> None:
        with self.db._connect() as conn:
            self._ensure_profile_subjects_table(conn)
            conn.execute("DELETE FROM profile_subjects WHERE name = ?", (name,))
            conn.execute("DELETE FROM subjects WHERE name = ?", (name,))
            conn.commit()
        if self.profile_state and name in self.profile_state.selected_subjects:
            self.profile_state.selected_subjects.remove(name)
            self.profile_state.subject_plans.pop(name, None)
            self.profile_state.subject_levels.pop(name, None)

    def _remove_exam(self, subject: str | None) -> int:
        return AssessmentOrganizerService(self.db).remove_exam(subject, confirmed=True)

    def _log_agent_history(self, action_type: str, status: str, summary: str, reason: str) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO agent_action_history (action_type, status, summary, reason, payload, created_at)
                VALUES (?, ?, ?, ?, '{}', datetime('now'))
                """,
                (action_type, status, summary, reason),
            )
            conn.commit()

    def _create_mission(self, title: str, description: str) -> None:
        with self.db._connect() as conn:
            conn.execute(
                "INSERT INTO missions (mission_date, title, description, reward_xp, target) VALUES (?, ?, ?, ?, ?)",
                (date.today().isoformat(), title, description, 35, 1),
            )
            conn.commit()

    def _ensure_profile_subjects_table(self, conn) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS profile_subjects (
                name TEXT PRIMARY KEY,
                plan TEXT NOT NULL DEFAULT '',
                level TEXT NOT NULL DEFAULT 'Ensino Médio',
                progress REAL NOT NULL DEFAULT 0,
                xp INTEGER NOT NULL DEFAULT 0
            )
            """
        )

    def _subject_progress(self, subject: str) -> dict[str, Any]:
        if self.profile_state:
            progress = self.profile_state.get_subject_progress(subject)
            return {"progress": progress.percent, "xp": progress.xp}
        return {"progress": 0.5, "xp": 0}

    def _get_goals(self) -> list[dict]:
        with self.db._connect() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM goals ORDER BY id").fetchall()]

    def _user_email(self) -> str:
        with self.db._connect() as conn:
            row = conn.execute("SELECT email FROM user_settings WHERE user_id = 1").fetchone()
        return row["email"] if row else ""

    def _last_notification(self) -> dict | None:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM notifications ORDER BY id DESC LIMIT 1").fetchone()
        return dict(row) if row else None

    def _create_internal_reminder(self) -> dict:
        title = "Lembrete do Study"
        message = "Aqui é o Study: seu lembrete de estudos foi criado com sucesso."
        with self.db._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO notifications (title, message, category, priority, route, created_at)
                VALUES (?, ?, 'study_reminder', '⚠️ Média prioridade', '/dashboard', ?)
                """,
                (title, message, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        return {
            "id": cursor.lastrowid,
            "title": title,
            "message": message,
            "category": "study_reminder",
            "priority": "⚠️ Média prioridade",
            "route": "/dashboard",
        }

    def _extract_subject(self, message: str, remove: bool = False) -> str:
        verbs = r"remova|remover|exclua|excluir|delete|tire" if remove else r"adicione|adicionar|inclua|coloque|cadastre|gere|crie|criar"
        match = re.search(rf"(?:{verbs})\s+(?:a matéria\s+|materia\s+|matéria\s+)?(.+)", message, flags=re.IGNORECASE)
        if match:
            return re.split(r"\s+(?:nas|das|dos|para|dia|sobre|pr[oó]xima)\b", match.group(1), flags=re.IGNORECASE)[0]
        return ""

    def _extract_after(self, message: str, marker: str) -> str:
        match = re.search(re.escape(marker) + r"\s+(.+)", message, flags=re.IGNORECASE)
        if not match:
            return ""
        return re.split(r"\s+(?:dia|para|em|com|porque|pr[oó]xima)\b", match.group(1), flags=re.IGNORECASE)[0]

    def _extract_date(self, message: str) -> str:
        iso = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", message)
        if iso:
            return iso.group(1)
        day = re.search(r"\bdia\s+(\d{1,2})\b", message, flags=re.IGNORECASE)
        if day:
            today = date.today()
            target = date(today.year, today.month, int(day.group(1)))
            if target < today:
                month = today.month + 1
                year = today.year + (1 if month == 13 else 0)
                month = 1 if month == 13 else month
                target = date(year, month, int(day.group(1)))
            return target.isoformat()
        normalized = self._normalize(message)
        if "proxima semana" in normalized or "próxima semana" in message.lower():
            return (date.today() + timedelta(days=7)).isoformat()
        if "amanha" in normalized or "amanhã" in message.lower():
            return (date.today() + timedelta(days=1)).isoformat()
        for label, weekday in self.WEEKDAYS.items():
            if label in normalized:
                today = date.today()
                delta = (weekday - today.weekday()) % 7 or 7
                return (today + timedelta(days=delta)).isoformat()
        return (date.today() + timedelta(days=7)).isoformat()

    def _clean_subject(self, value: str) -> str:
        value = re.sub(r"\b(minhas|materias|matérias|prova|quiz|flashcards?|sobre)\b", "", value, flags=re.IGNORECASE)
        return self._title_subject(" ".join(value.strip(" .,!?:;").split()))

    def _title_subject(self, value: str) -> str:
        small_words = {"de", "da", "do", "das", "dos", "e"}
        words = []
        for index, word in enumerate(value.split()):
            lower = word.lower()
            words.append(lower if index > 0 and lower in small_words else word[:1].upper() + word[1:])
        return " ".join(words)

    def _normalize(self, value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value.lower())
        return "".join(char for char in normalized if not unicodedata.combining(char))

    def _is_confirmation(self, message: str) -> bool:
        normalized = self._normalize(message).splitlines()[0].strip()
        return normalized in {"sim", "pode", "confirmo", "confirmar", "ok", "isso", "pode excluir"}

    def _is_denial(self, message: str) -> bool:
        normalized = self._normalize(message).splitlines()[0].strip()
        return normalized in {"nao", "não", "cancela", "cancelar", "deixa", "melhor nao"}

    def _safe(self, func, default):
        try:
            return func()
        except Exception:
            return default

    def _capture_memory(self, text: str) -> None:
        normalized = self._normalize(text)
        if "noite" in normalized:
            self.memory.remember_fact("horario_preferido", "noite")
        if "manha" in normalized:
            self.memory.remember_fact("horario_preferido", "manhã")
        if "procrastin" in normalized or "enrolando" in normalized:
            self.memory.remember_fact("padrao_procrastinacao", "relatou dificuldade para começar")
        emotion = self.emotion.detect(text)
        if emotion["emotion"] != "neutro":
            self.memory.remember_fact("estado_emocional_recente", emotion["emotion"])
