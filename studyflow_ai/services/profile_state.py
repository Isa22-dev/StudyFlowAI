from __future__ import annotations

from dataclasses import dataclass


AVATARS = {
    "panda": ("Panda", "🐼"),
    "rabbit": ("Coelho", "🐰"),
    "cat": ("Gatinho", "🐱"),
    "dog": ("Cachorrinho", "🐶"),
    "study": ("Coala Study", "🐨"),
}

SUBJECTS_BY_CATEGORY = {
    "Ensino Médio": [
        "Matemática",
        "Português",
        "História",
        "Geografia",
        "Biologia",
        "Física",
        "Química",
        "Inglês",
        "Filosofia",
        "Sociologia",
        "Redação",
    ],
    "Ensino Superior": [
        "Algoritmos",
        "Programação",
        "Banco de Dados",
        "Engenharia de Software",
        "Inteligência Artificial",
        "Redes de Computadores",
        "Sistemas Operacionais",
        "Estatística",
        "Cálculo",
        "Gestão de Projetos",
        "UX/UI Design",
        "Segurança da Informação",
    ],
}


@dataclass(frozen=True)
class SubjectProgress:
    level: int
    xp: int
    percent: float


class ProfileState:
    def __init__(self):
        self.selected_avatar = "study"
        self.selected_subjects = ["Matemática", "Programação", "Redação"]
        self.subject_plans = {
            "Matemática": "Funções, equações e exercícios",
            "Programação": "Algoritmos e prática em Python",
            "Redação": "Estrutura, repertório e tese",
        }
        self.subject_levels = {
            "Matemática": "Ensino Médio",
            "Programação": "Ensino Superior",
            "Redação": "Ensino Médio",
        }
        self.weekly_availability = {
            "Segunda": "Disponível",
            "Terça": "Disponível",
            "Quarta": "Disponível",
            "Quinta": "Disponível",
            "Sexta": "Disponível",
            "Sábado": "Folga",
            "Domingo": "Indisponível",
        }
        self.normal_study_time = "1 hora"
        self.day_off_study_time = "2 horas"
        self.subject_progress = self._build_progress()

    def set_avatar(self, avatar_id: str) -> None:
        if avatar_id in AVATARS:
            self.selected_avatar = avatar_id

    def set_subjects(self, subjects: list[str]) -> None:
        self.selected_subjects = subjects
        for subject in subjects:
            self.subject_progress.setdefault(subject, self._fallback_progress(subject))

    def add_subject(self, subject: str, plan: str, level: str) -> None:
        clean_subject = subject.strip()
        if not clean_subject:
            return
        if clean_subject not in self.selected_subjects:
            self.selected_subjects.append(clean_subject)
        self.subject_plans[clean_subject] = plan.strip()
        self.subject_levels[clean_subject] = level
        self.subject_progress.setdefault(clean_subject, self._fallback_progress(clean_subject))

    def cycle_day_status(self, day: str) -> None:
        statuses = ["Disponível", "Folga", "Indisponível"]
        current = self.weekly_availability.get(day, "Disponível")
        self.weekly_availability[day] = statuses[(statuses.index(current) + 1) % len(statuses)]

    def set_study_times(self, normal_time: str, day_off_time: str) -> None:
        self.normal_study_time = normal_time
        self.day_off_study_time = day_off_time

    def get_schedule_preferences(self) -> dict:
        return {
            "avatar": self.selected_avatar,
            "subjects": self.selected_subjects,
            "subject_plans": self.subject_plans,
            "subject_levels": self.subject_levels,
            "weekly_availability": self.weekly_availability,
            "normal_study_time": self.normal_study_time,
            "day_off_study_time": self.day_off_study_time,
        }

    def get_subject_progress(self, subject: str) -> SubjectProgress:
        return self.subject_progress.get(subject, self._fallback_progress(subject))

    def _build_progress(self) -> dict[str, SubjectProgress]:
        all_subjects = [subject for subjects in SUBJECTS_BY_CATEGORY.values() for subject in subjects]
        return {subject: self._fallback_progress(subject) for subject in all_subjects}

    def _fallback_progress(self, subject: str) -> SubjectProgress:
        seed = sum(ord(char) for char in subject)
        percent = 0.35 + (seed % 55) / 100
        return SubjectProgress(
            level=1 + seed % 7,
            xp=180 + seed % 620,
            percent=min(percent, 0.92),
        )
