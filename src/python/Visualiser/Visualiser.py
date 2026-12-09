import sys
from   pathlib import Path

from   PySide6.QtWidgets \
import (
        QApplication
       )

import Config.SettingsConfig
import Panels.MainWindow


def main():

    display_path_settings()

    configure_environment()

    return_code = start_program(sys.argv)

    sys.exit(return_code)


def display_path_settings():

    # Display on the screen, all the entries in the path.

    for path in sys.path:

        print(path)


def configure_environment():

    # Save the following settings in a global location so that the QTermWidget has access to them.

    Config.SettingsConfig.settings.stdout = sys.stdout
    Config.SettingsConfig.settings.stdin  = sys.stdin
    Config.SettingsConfig.settings.stderr = sys.stderr


def start_program(args):

    # Start the program running.

    app = QApplication(args)

    if False:

        app.setStyle("Fusion")

        stylesheet_path = Path(__file__).with_name("classic.qss")

        print("Stylesheet = " + str(stylesheet_path))

        app.setStyleSheet(
           str(stylesheet_path.read_text(encoding="utf-8"))
        )

    # Create a main window object, display it, and then start it running.

    window = Panels.MainWindow.MainWindow()
    window.showMaximized()

    window.startWorkerThreads(Config.SettingsConfig.settings.raise_exception_on_error)

    window.startup()

    return_code = app.exec()

    # The GUI has finished executing. Run through the program exit procedure.

    print(
        "About to exit with a return code of "
        + str(return_code)
    )

    return return_code
