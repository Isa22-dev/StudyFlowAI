from __future__ import annotations

import flet as ft

from studyflow_ai.screens.calendar_screen import CalendarScreen
from studyflow_ai.screens.achievements_screen import AchievementsScreen
from studyflow_ai.screens.chat_screen import ChatScreen
from studyflow_ai.screens.dashboard_screen import DashboardScreen
from studyflow_ai.screens.exams_screen import ExamsScreen
from studyflow_ai.screens.export_screen import ExportScreen
from studyflow_ai.screens.focus_screen import FocusScreen
from studyflow_ai.screens.goals_screen import GoalsScreen
from studyflow_ai.screens.guardian_screen import GuardianScreen
from studyflow_ai.screens.login_screen import LoginScreen
from studyflow_ai.screens.motivation_screen import MotivationScreen
from studyflow_ai.screens.notifications_screen import NotificationsScreen
from studyflow_ai.screens.onboarding_screen import OnboardingScreen
from studyflow_ai.screens.profile_screen import ProfileScreen
from studyflow_ai.screens.quiz_screen import QuizScreen
from studyflow_ai.screens.review_screen import ReviewScreen
from studyflow_ai.screens.settings_screen import SettingsScreen
from studyflow_ai.screens.splash_screen import SplashScreen
from studyflow_ai.screens.stats_screen import StatsScreen
from studyflow_ai.services.profile_state import ProfileState
from studyflow_ai.theme.colors import apply_theme


class AppRouter:
    def __init__(self, page: ft.Page, db):
        self.page = page
        self.db = db
        self.profile_state = ProfileState()
        self.flash_message = ""
        self.routes = {
            "/splash": SplashScreen,
            "/login": LoginScreen,
            "/notifications": NotificationsScreen,
            "/onboarding": OnboardingScreen,
            "/dashboard": DashboardScreen,
            "/focus": FocusScreen,
            "/achievements": AchievementsScreen,
            "/stats": StatsScreen,
            "/export": ExportScreen,
            "/goals": GoalsScreen,
            "/motivation": MotivationScreen,
            "/guardian": GuardianScreen,
            "/quiz": QuizScreen,
            "/review": ReviewScreen,
            "/chat": ChatScreen,
            "/calendar": CalendarScreen,
            "/exams": ExamsScreen,
            "/profile": ProfileScreen,
            "/settings": SettingsScreen,
        }

    def go(self, route: str):
        apply_theme(self.page, self._saved_theme(), update=False)
        screen_cls = self.routes.get(route, DashboardScreen)
        screen = screen_cls(page=self.page, router=self, db=self.db)
        self.page.views.clear()
        view = screen.build()
        self.page.views.append(view)
        self.page.update()
        self._animate_view_entry(view)
        screen.on_mount()

    def _animate_view_entry(self, view: ft.View) -> None:
        try:
            content_column = view.controls[0].content
            animated_body = content_column.controls[1]
            animated_body.opacity = 1
            animated_body.offset = ft.Offset(0, 0)
            animated_body.update()
        except (AttributeError, IndexError, RuntimeError):
            pass

    def _saved_theme(self) -> str:
        with self.db._connect() as conn:
            row = conn.execute("SELECT theme FROM user_settings WHERE user_id = 1").fetchone()
        return row["theme"] if row and row["theme"] else "dark_neon"
