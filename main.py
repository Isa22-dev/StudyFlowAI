import flet as ft

from studyflow_ai.app import StudyFlowApp


def main(page: ft.Page):
    app = StudyFlowApp(page)
    app.bootstrap()


if __name__ == "__main__":
    ft.run(main)
