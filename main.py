from logic import *


def main() -> None:
    """Create the application, show the window, and start the event loop."""
    application = QApplication([])
    window = Logic()
    window.show()
    application.exec()


if __name__ == '__main__':
    main()