"""Мини-экзамен после сбора учебных материалов."""

import pygame

from game.settings import BACKGROUND_COLOR, MUTED_TEXT_COLOR, PANEL_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.states.base_state import BaseState


class ExamState(BaseState):
    """Небольшой тест с выбором одного из четырёх вариантов ответа."""

    QUESTION_TIME = 15.0
    FEEDBACK_DURATION = 0.9

    QUESTIONS = (
        {
            "text": "Что выведет print(2 + 3 * 4) в Python?",
            "answers": ("20", "14", "24", "Ошибка"),
            "correct": 1,
        },
        {
            "text": "Какой тип данных хранит значения True и False?",
            "answers": ("str", "int", "bool", "list"),
            "correct": 2,
        },
        {
            "text": "Как добавить элемент в конец списка items?",
            "answers": (
                "items.add(x)",
                "items.append(x)",
                "items.push(x)",
                "append(items, x)",
            ),
            "correct": 1,
        },
        {
            "text": "Что вернёт len([10, 20, 30])?",
            "answers": ("2", "3", "30", "Ошибка"),
            "correct": 1,
        },
    )

    def __init__(self, application) -> None:
        super().__init__(application)
        self.question_index = 0
        self.score = 0
        self.time_left = self.QUESTION_TIME
        self.feedback_timer = 0.0
        self.feedback_text = ""
        self.feedback_color = (130, 220, 155)
        self.answer_rects = [
            pygame.Rect(120, 255 + index * 58, 720, 48)
            for index in range(4)
        ]

        self.title_font = pygame.font.SysFont("arial", 28, bold=True)
        self.question_font = pygame.font.SysFont("arial", 29, bold=True)
        self.answer_font = pygame.font.SysFont("arial", 23)
        self.info_font = pygame.font.SysFont("arial", 19)
        self.feedback_font = pygame.font.SysFont("arial", 22, bold=True)

    @property
    def current_question(self) -> dict:
        return self.QUESTIONS[self.question_index]

    def handle_events(self, events: list[pygame.event.Event]) -> None:
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.application.change_state("menu")
                    return
                if self.feedback_timer > 0:
                    continue
                if pygame.K_1 <= event.key <= pygame.K_4:
                    self._answer(event.key - pygame.K_1)
                    return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.feedback_timer > 0:
                    continue
                for index, rect in enumerate(self.answer_rects):
                    if rect.collidepoint(event.pos):
                        self._answer(index)
                        return

    def _answer(self, answer_index: int) -> None:
        if self.feedback_timer > 0:
            return

        is_correct = answer_index == self.current_question["correct"]
        if is_correct:
            self.score += 1
            self.feedback_text = "Верно! Хороший ответ."
            self.feedback_color = (135, 225, 160)
        else:
            correct_number = self.current_question["correct"] + 1
            self.feedback_text = f"Неверно. Правильный ответ: {correct_number}."
            self.feedback_color = (245, 155, 135)

        self.feedback_timer = self.FEEDBACK_DURATION

    def update(self, dt: float) -> None:
        if self.feedback_timer > 0:
            self.feedback_timer = max(0.0, self.feedback_timer - dt)
            if self.feedback_timer == 0.0:
                self._next_question()
            return

        self.time_left = max(0.0, self.time_left - dt)
        if self.time_left == 0.0:
            self.feedback_text = "Время вышло. Переходим к следующему вопросу."
            self.feedback_color = (245, 190, 120)
            self.feedback_timer = self.FEEDBACK_DURATION

    def _next_question(self) -> None:
        self.question_index += 1
        if self.question_index >= len(self.QUESTIONS):
            self.application.result_data = {
                "kind": "exam",
                "score": self.score,
                "total": len(self.QUESTIONS),
            }
            self.application.change_state("result")
            return

        self.time_left = self.QUESTION_TIME
        self.feedback_text = ""

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WINDOW_WIDTH, 66))

        title = self.title_font.render(
            f"Зачёт — вопрос {self.question_index + 1}/{len(self.QUESTIONS)}",
            True,
            TEXT_COLOR,
        )
        timer_color = (255, 190, 120) if self.time_left <= 5 else TEXT_COLOR
        timer = self.title_font.render(
            f"Осталось: {int(self.time_left + 0.999)} сек.",
            True,
            timer_color,
        )
        screen.blit(title, (24, 15))
        screen.blit(timer, timer.get_rect(midright=(WINDOW_WIDTH - 24, 33)))

        score_label = self.info_font.render(
            f"Правильных ответов: {self.score}",
            True,
            MUTED_TEXT_COLOR,
        )
        screen.blit(score_label, (24, 82))

        question_panel = pygame.Rect(90, 118, 780, 112)
        pygame.draw.rect(screen, PANEL_COLOR, question_panel, border_radius=12)
        question_surface = self.question_font.render(self.current_question["text"], True, TEXT_COLOR)
        screen.blit(question_surface, question_surface.get_rect(center=question_panel.center))

        if self.feedback_text:
            feedback = self.feedback_font.render(self.feedback_text, True, self.feedback_color)
            screen.blit(feedback, feedback.get_rect(center=(WINDOW_WIDTH // 2, 244)))
        else:
            instruction = self.info_font.render(
                "Выбери вариант мышью или нажми клавишу 1, 2, 3 или 4",
                True,
                MUTED_TEXT_COLOR,
            )
            screen.blit(instruction, instruction.get_rect(center=(WINDOW_WIDTH // 2, 244)))

        for index, rect in enumerate(self.answer_rects):
            hovered = rect.collidepoint(pygame.mouse.get_pos())
            color = (87, 105, 145) if hovered else (59, 68, 96)
            pygame.draw.rect(screen, color, rect, border_radius=9)
            pygame.draw.rect(screen, (135, 148, 180), rect, width=1, border_radius=9)
            label = self.answer_font.render(
                f"{index + 1}.  {self.current_question['answers'][index]}",
                True,
                TEXT_COLOR,
            )
            screen.blit(label, (rect.x + 18, rect.y + (rect.height - label.get_height()) // 2))

        footer = self.info_font.render(
            "ESC — выйти в главное меню",
            True,
            MUTED_TEXT_COLOR,
        )
        screen.blit(footer, footer.get_rect(center=(WINDOW_WIDTH // 2, 520)))
