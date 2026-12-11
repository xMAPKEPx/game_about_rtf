"""Мини-экзамен после сбора учебных материалов."""

import pygame

from game.settings import BACKGROUND_COLOR, MUTED_TEXT_COLOR, PANEL_COLOR, TEXT_COLOR, WINDOW_WIDTH
from game.states.base_state import BaseState


class ExamState(BaseState):
    """Небольшой тест с выбором одного из четырёх вариантов ответа."""

    QUESTION_TIME = 15.0
    FEEDBACK_DURATION = 0.9

    def __init__(self, application) -> None:
        super().__init__(application)
        self.questions = self.application.level_manager.current_definition.exam_questions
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
        self.answer_font = pygame.font.SysFont("arial", 23)
        self.info_font = pygame.font.SysFont("arial", 19)
        self.feedback_font = pygame.font.SysFont("arial", 22, bold=True)

        # Подбираем размер и переносы один раз: не пересчитываем их каждый кадр.
        self.question_panel = pygame.Rect(90, 118, 780, 112)
        self.question_layouts = [
            self._build_question_layout(question["text"])
            for question in self.questions
        ]

    @property
    def current_question(self) -> dict:
        return self.questions[self.question_index]

    @staticmethod
    def _wrap_text(text: str, font: pygame.font.Font, max_width: int) -> list[str]:
        """Переносит текст по словам, разбивая только слишком длинные слова."""
        lines: list[str] = []
        current_line = ""

        for word in str(text).split():
            # Обычные слова переносим целиком, чтобы не ломать чтение.
            if font.size(word)[0] <= max_width:
                candidate = f"{current_line} {word}" if current_line else word
                if font.size(candidate)[0] <= max_width:
                    current_line = candidate
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
                continue

            # Защита на случай очень длинного идентификатора или слова без пробелов.
            if current_line:
                lines.append(current_line)
                current_line = ""

            fragment = ""
            for character in word:
                candidate = fragment + character
                if fragment and font.size(candidate)[0] > max_width:
                    lines.append(fragment)
                    fragment = character
                else:
                    fragment = candidate
            current_line = fragment

        if current_line:
            lines.append(current_line)

        return lines or [""]

    def _build_question_layout(self, text: str) -> tuple[pygame.font.Font, list[str], int]:
        """Подбирает самый крупный шрифт, при котором вопрос помещается в блок."""
        horizontal_padding = 30
        vertical_padding = 16
        max_width = self.question_panel.width - horizontal_padding * 2
        max_height = self.question_panel.height - vertical_padding * 2

        # 29 px — прежний размер. Уменьшаем его только при необходимости.
        for font_size in range(29, 11, -1):
            font = pygame.font.SysFont("arial", font_size, bold=True)
            lines = self._wrap_text(text, font, max_width)
            line_height = max(font.get_linesize(), font.get_height() + 2)
            if len(lines) * line_height <= max_height:
                return font, lines, line_height

        # Крайний резерв для необычно длинного текста.
        font = pygame.font.SysFont("arial", 12, bold=True)
        lines = self._wrap_text(text, font, max_width)
        line_height = max(font.get_linesize(), font.get_height() + 1)
        return font, lines, line_height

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
            self.application.audio_manager.play_sfx("correct")
            self.score += 1
            self.feedback_text = "Верно! Хороший ответ."
            self.feedback_color = (135, 225, 160)
        else:
            self.application.audio_manager.play_sfx("wrong")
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
            self.application.audio_manager.play_sfx("timeout")
            self.feedback_text = "Время вышло. Переходим к следующему вопросу."
            self.feedback_color = (245, 190, 120)
            self.feedback_timer = self.FEEDBACK_DURATION

    def _next_question(self) -> None:
        self.question_index += 1
        if self.question_index >= len(self.questions):
            passed = self.score >= 3
            self.application.audio_manager.play_sfx("exam_pass" if passed else "exam_fail")
            self.application.save_manager.record_exam(
                self.application.level_manager.current_level_number,
                self.score,
                passed,
            )
            self.application.result_data = {
                "kind": "exam",
                "score": self.score,
                "total": len(self.questions),
                "level_number": self.application.level_manager.current_level_number,
            }
            self.application.change_state("result")
            return

        self.time_left = self.QUESTION_TIME
        self.feedback_text = ""

    def draw(self, screen: pygame.Surface) -> None:
        screen.fill(BACKGROUND_COLOR)
        pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WINDOW_WIDTH, 66))

        title = self.title_font.render(
            f"Зачёт — вопрос {self.question_index + 1}/{len(self.questions)}",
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

        pygame.draw.rect(screen, PANEL_COLOR, self.question_panel, border_radius=12)
        question_font, question_lines, line_height = self.question_layouts[self.question_index]
        total_text_height = len(question_lines) * line_height
        text_top = self.question_panel.centery - total_text_height // 2
        for line_index, line in enumerate(question_lines):
            question_surface = question_font.render(line, True, TEXT_COLOR)
            line_rect = question_surface.get_rect(
                center=(
                    self.question_panel.centerx,
                    text_top + line_index * line_height + line_height // 2,
                )
            )
            screen.blit(question_surface, line_rect)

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
            "ESC — меню   M — звук",
            True,
            MUTED_TEXT_COLOR,
        )
        screen.blit(footer, footer.get_rect(center=(WINDOW_WIDTH // 2, 520)))
