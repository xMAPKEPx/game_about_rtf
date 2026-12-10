from game.application import Application


def main() -> None:
    """Создаёт приложение и запускает игровой цикл."""
    application = Application()
    application.run()


if __name__ == "__main__":
    main()
