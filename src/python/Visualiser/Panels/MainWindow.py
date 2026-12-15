from typing import cast

import sys
import os
import subprocess
import json
import time
import shutil
from   pathlib import Path
import logging

import shiboken6

from   PySide6.QtCore \
import (
        Qt,
        QSettings,
        QThread,
        QTimer,
        Signal,
        Slot
       )
from   PySide6.QtGui \
import (
        QFont
       )
from   PySide6.QtWidgets \
import (
        QMainWindow,
        QFrame,
        QHBoxLayout,
        QVBoxLayout,
        QGroupBox,
        QLineEdit,
        QLabel,
        QPlainTextEdit,
        QDockWidget,
        QListWidget,
       )
from   PySide6.QtNetwork \
import (
        QHostAddress
       )
from   PySide6.QtGui \
import (
        QPixmap
       )

from   pyside6_qtermwidget \
import (
        QTermWidget
       )
from   pyside6_scintilla \
import (
        ScintillaEdit
       )


from PIL import Image

import Config.ObjectDirectory
import Config.SettingsConfig

import Workers.Worker_Update_Panel_Left
import Workers.Worker_Update_Panel_Right
import Workers.Worker_PortListen
import Workers.Worker_GenerateFrames_QuaternionRotation

from   Panels.PanelData_Slide        import PanelData_Slide
from   Panels.PanelData_Plot         import PanelData_Plot
from   Panels.PanelFrameTerminal     import PanelFrameTerminal
from   Panels.PanelFrame             import PanelFrame
from   Panels.PanelSettings          import PanelSettings
from   Panels.PanelRunScript         import PanelRunScript
from   Panels.MenuBar_MainWindow     import MenuBar_MainWindow
from   Panels.PanelTerminal          import PanelTerminal

import Diagnostics.Diagnostics


logging.basicConfig(
    filename="./logs/MainWindow.log",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
)

logger_a = logging.getLogger("MainWindow_logger_a")
logger_b = logging.getLogger("MainWindow_logger_b")
logger_slot_configure_for_slide = logging.getLogger("MainWindow_Slot_configure_for_slide")

logger_a.setLevel(logging.INFO)
logger_b.setLevel(logging.INFO)
logger_slot_configure_for_slide.setLevel(logging.INFO)

formatter_logger = logging.Formatter(
    fmt="%(asctime)s - %(message)s",
    datefmt="%d-%b-%Y %H:%M:%S"
)

handler_logger_a = logging.FileHandler("./logs/log_a.txt")
handler_logger_b = logging.FileHandler("./logs/log_b.txt")
handler_logger_slot_configure_for_slide = logging.FileHandler("./logs/log_slot_configure_for_slide.txt")

handler_logger_a.setLevel(logging.INFO)
handler_logger_b.setLevel(logging.INFO)
handler_logger_slot_configure_for_slide.setLevel(logging.INFO)

handler_logger_a.setFormatter(formatter_logger)
handler_logger_b.setFormatter(formatter_logger)
handler_logger_slot_configure_for_slide.setFormatter(formatter_logger)

# Attach handlers to their respective loggers.

logger_a.addHandler(handler_logger_a)
logger_b.addHandler(handler_logger_b)
logger_slot_configure_for_slide.addHandler(handler_logger_slot_configure_for_slide)


class \
MainWindow \
(
 QMainWindow
):

    def __init__(self, parent=None):

        if Config.ObjectDirectory.object_directory is None:

            raise RuntimeError("The service objects directory doesn't appear to exist.")

        super().__init__(parent)

        Config.ObjectDirectory.object_directory.main_window = self

        self.diagnostics = Diagnostics.Diagnostics.Diagnostics()

        self.settings = QSettings("GravitasToolWorks", "Quaternion_rotation_visualiser")

        self._import_settings()

        self._read_settings_from_config_file()

        self._create_gui_components()
        self._configure_gui_components()

        self._configure_terminal()

        # self.diagnostics.set_terminal(self.panel_frame_terminal.panel_terminal.terminal)

        if self.run_diagnostic_code:

            self.diagnostics.run_diagnostics()

        self.worker_thread_update_left_panel  = None
        self.worker_thread_update_right_panel = None
        self.worker_thread_port_listen        = None

        # TODO : Fix up the following when I get a chance.

        if False:

            QTimer.singleShot(0, lambda:
            self.setFocus(Qt.FocusPolicy.NoFocus)
            )


    def startup(self):

        print("Quaternion_rotation_visualiser::startup : Enter")

        self.panel_frame_terminal.panel_terminal.terminal.setFocus()

        print("Quaternion_rotation_visualiser::startup : Exit")


    def _configure_terminal(self):

        font         = Config.ObjectDirectory.object_directory.settings_config.font_size
        color_scheme = Config.ObjectDirectory.object_directory.settings_config.color_scheme

        self.panel_frame_terminal.panel_terminal.terminal.setTerminalFont(QFont("Monospace", font))
        self.panel_frame_terminal.panel_terminal.terminal.setColorScheme(color_scheme)


    def closeEvent(self, event):

        nameMethod = self.__class__.__name__


        print(nameMethod + " : Enter")

        print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print("save_settings_on_exit                                = " + str(self.settings.value("save_settings_on_exit", True, type=bool)))
        print("font_size                                            = " + str(self.settings.value("font_size", 14, type=int)))
        print("color_scheme                                         = " + str(self.settings.value("color_scheme", "Linux", type=str)))
        print("----------------------------------------")
        print("Config.ObjectDirectory.object_directory.settings_config.save_settings_on_exit = " + str(Config.ObjectDirectory.object_directory.settings_config.save_settings_on_exit))
        print("Config.ObjectDirectory.object_directory.settings_config.font_size             = " + str(Config.ObjectDirectory.object_directory.settings_config.font_size))
        print("Config.ObjectDirectory.object_directory.settings_config.color_scheme          = " + str(Config.ObjectDirectory.object_directory.settings_config.color_scheme))
        print("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")

        self.settings.setValue("save_settings_on_exit", Config.ObjectDirectory.object_directory.settings_config.save_settings_on_exit)
        self.settings.setValue("font_size",             Config.ObjectDirectory.object_directory.settings_config.font_size)
        self.settings.setValue("color_scheme",          Config.ObjectDirectory.object_directory.settings_config.color_scheme)

        self.settings.sync()

        print(nameMethod + " : Exit")

        # Accept the close event.

        event.accept()


    def _import_settings(self) :

        self.ip_address          = "127.0.0.1"
        self.tcp_port            = 5000

        self.run_diagnostic_code = True

        self.json_config_file    = "./settings.json"
        self.title_window        = "My custom terminal (Implemented using Python and PySide)"
        self.dimensions_window   = (1024, 768)


    def _read_settings_from_config_file(self):

        Config.ObjectDirectory.object_directory.settings_config = Config.SettingsConfig.SettingsConfig()


        print("MainWindow::_read_settings_from_config_file : Enter")

        Config.ObjectDirectory.object_directory.settings_config.save_settings_on_exit = str(self.settings.value("save_settings_on_exit", True, type=bool))
        Config.ObjectDirectory.object_directory.settings_config.font_size             = int(self.settings.value("font_size", 14, type=int))
        Config.ObjectDirectory.object_directory.settings_config.color_scheme          = str(self.settings.value("color_scheme", "Linux", type=str))

        print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print("save_settings_on_exit                                = " + str(self.settings.value("save_settings_on_exit", True, type=bool)))
        print("font_size                                            = " + str(self.settings.value("font_size", 14, type=int)))
        print("color_scheme                                         = " + str(self.settings.value("color_scheme", "Linux", type=str)))
        print("----------------------------------------")
        print("Config.ObjectDirectory.object_directory.settings_config.save_settings_on_exit = " + str(Config.ObjectDirectory.object_directory.settings_config.save_settings_on_exit))
        print("Config.ObjectDirectory.object_directory.settings_config.font_size             = " + str(Config.ObjectDirectory.object_directory.settings_config.font_size))
        print("Config.ObjectDirectory.object_directory.settings_config.color_scheme          = " + str(Config.ObjectDirectory.object_directory.settings_config.color_scheme))
        print("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")


    def _create_gui_components(self):

        self.menu_builder = MenuBar_MainWindow()
        # self.menu_builder.set_parent(self)

        self.frame_top = QFrame(self)
        self.layout_top = QVBoxLayout(self.frame_top)

        self.layout    = QHBoxLayout()

        self.groupbox_file_current = QGroupBox()
        self.layout_file_current = QHBoxLayout()
        self.groupbox_file_current.setLayout(self.layout_file_current)
        self.label_file_current          = QLabel("Current frame file actual :")
        self.label_file_current_intended = QLabel("Current frame file intended :")
        self.file_current          = QLineEdit()
        self.file_current_intended = QLineEdit()
        self.file_current.setReadOnly(True)
        self.file_current_intended.setReadOnly(True)
        # self.file_current.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.layout_file_current.addWidget(self.label_file_current)
        self.layout_file_current.addWidget(self.file_current, stretch=1)
        self.layout_file_current.addWidget(self.label_file_current_intended)
        self.layout_file_current.addWidget(self.file_current_intended, stretch=1)

        pixmap = QPixmap("./images/slides/png/slide_2_1920_1080.png")
        label  = QLabel()
        # label.setPixmap(pixmap)

        label.setPixmap(
            pixmap.scaled(
                label.contentsRect().size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

        panelFrame = PanelFrame()
        panelFrame.load_image_into_panel("./images/slides/png/slide_2_1920_1080.png")

        self.layout_top.addLayout(self.layout)
        self.layout_top.addWidget(self.groupbox_file_current)
        # self.layout_top.addWidget(label)

        self.panel_display_data_slide = PanelData_Slide()
        self.panel_display_data_plot  = PanelData_Plot()
        self.panel_frame_terminal     = PanelFrameTerminal()
        self.panel_display_code       = ScintillaEdit()

        Config.ObjectDirectory.object_directory.panel_frame_terminal = self.panel_frame_terminal
        Config.ObjectDirectory.object_directory.terminal             = self.panel_frame_terminal.panel_terminal.terminal

        # Populate the editor with some Python code.
        self.panel_display_code.setText(
            'import sys\n\n'
            'def main():\n'
            '    print("Hello, Scintilla!")\n\n'
            'if __name__ == "__main__":\n'
            '    main()\n'
        )

        self.panel_run_script = PanelRunScript(self)

        self.menu_builder.create_menu_bar()

        self.panel_settings   = PanelSettings(self)


    def _configure_gui_components(self):

        self.setCentralWidget(self.frame_top)

        self.frame_top.setLayout(self.layout)

        self.layout.addWidget(self.panel_display_data_slide, 1)
        self.layout.addWidget(self.panel_frame_terminal,   5)

        self._frame_type_current = "Slide"


    def get_host(self):

        return self.ip_address


    # Invoked by function : main

    def startWorkerThreads(self, raise_exception_on_error):

        # Check to make sure that the worker thread which handles the following tasks, is not already running.
        #
        #   - updating the left frame display panel.

        if (
            (self.worker_thread_update_left_panel is not None) and
            (self.worker_thread_update_left_panel.isRunning())
           ):

            if raise_exception_on_error:

                raise Exception("An instance of the worker thread already appears to be running.")

            else:

                logger_a.info(nameMethod + " : An instance of the worker thread already appears to be running.")

        else:

            self.start_worker_thread_update_left_panel()

        # Check to make sure that the worker thread which handles the following tasks, is not already running.
        #
        #   - updating the right frame display panel.

        if (
            (self.worker_thread_update_right_panel is not None) and
            (self.worker_thread_update_right_panel.isRunning())
           ):

            if raise_exception_on_error:

                raise Exception("An instance of the worker thread already appears to be running.")

        else:

            self.start_worker_thread_update_right_panel()

        # Check to make sure that the worker thread which handles the following tasks, is not already running.
        #
        #   - listening .

        if (
            (self.worker_thread_port_listen is not None) and
            (self.worker_thread_port_listen.isRunning())
           ):

            if raise_exception_on_error:

                raise Exception("An instance of the worker thread already appears to be running.")

        else:

            self.start_worker_thread_port_listener()


    def start_worker_thread_update_left_panel(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + ": Enter")
        logger_a.info(nameMethod + " : Enter")

        self.worker_thread_update_panel_left = Workers.Worker_Update_Panel_Left.Worker_Update_Panel_Left()

        # logger_a.info(nameMethod + " : self.worker_thread_update_panel_left = " + str(self.worker_thread_update_panel_left))
        # logger_a.info(nameMethod + " : Type of self.worker_thread_update_panel_left = " + str(type(self.worker_thread_update_panel_left)))

        # self.worker_thread_update_panel_left.test()
        # self.worker_thread_update_panel_left.test_base()

        # logger_a.info(nameMethod + " : Worker object valid : " + str(shiboken6.isValid(self.worker_thread_update_panel_left)))

        # self.worker_thread_update_panel_left.processing_new_file()
        # self.worker_thread_update_panel_left.processing_new_file.emit()

        # Connect the appropriate signals to the appropriate slots.

        self.worker_thread_update_panel_left.processing_new_file.connect \
        (
         self._display_filename_in_field
        )

        self.worker_thread_update_panel_left.configure_for_slide.connect \
        (
         self._configure_for_slide
        )

        self.worker_thread_update_panel_left.configure_for_plot.connect \
        (
         self._configure_for_plot
        )

        if False:

            # Update the panel which displays the plot, i.e. PanelPlot.

            self.worker_update_left_panel.update_panel_display.connect \
            (
                self.panel_frame_terminal.panel_display.update_plot
            )

            # Update the side panel which displays the data associated with the plot, i.e. PanelDisplayData.

            self.worker_update_left_panel.update_panel_display_data.connect \
            (
                    self._update_panel_display_data
            )

            self.worker_update_left_panel.update_panel_display_slide.connect \
            (
                self.panel_display_data_slide.update_panel
            )

        # self.worker_update_left_panel.update_angle.connect(
        #     lambda value:
        #     self.panel_display_data.angle_rotation.setText(value)
        # )

        logger_a.info(nameMethod + " : About to start the thread running.")

        self.worker_thread_update_panel_left.start()


        logger_a.info(nameMethod + " : Exit")


    def start_worker_thread_update_right_panel(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + ": Enter")
        logger_b.info(nameMethod + " : Enter")

        self.worker_thread_update_panel_right = Workers.Worker_Update_Panel_Right.Worker_Update_Panel_Right()

        # Connect the appropriate signals to the appropriate slots.

        self.worker_thread_update_panel_right.processing_new_file.connect \
        (
         self._display_filename_in_field
        )

        self.worker_thread_update_panel_right.configure_for_slide.connect \
        (
         self._configure_for_slide
        )

        self.worker_thread_update_panel_right.configure_for_plot.connect \
        (
         self._configure_for_plot
        )

        self.worker_thread_update_panel_right.start()

        print(nameMethod + ": Exit")
        logger_b.info(nameMethod + " : Exit")



    def start_worker_thread_port_listener(self):

        self.worker_thread_port_listen = Workers.Worker_PortListen.Worker_PortListen(self.ip_address, self.tcp_port, self)

        self.worker_thread_port_listen.processing_new_file.connect \
        (
            # self.panel_frame_terminal.panel_display.update_plot
            self._display_filename_in_field
        )

        self.worker_thread_port_listen.processing_new_file.connect \
        (
            # self.panel_frame_terminal.panel_display.update_plot
            self._configure_for_plot
        )

        self.worker_thread_port_listen.start()


    @Slot()
    def panel_settings_display(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        # Create the appropriate panel and display it.

        if self.panel_settings is None:

            self.panel_settings = PanelSettings(self)
            # self.panel_settings.set_main_window(self)

        print("Quaternion_rotation_visualiser::_panel_settings_display : About to show panel.")

        self.panel_settings.show()
        self.panel_settings.raise_()
        self.panel_settings.activateWindow()

        print(nameMethod + " : Exit")


    @Slot()
    def build_frames_quaternion_rotation(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Exit")

        self.generate_frames_quaternion_rotation()

        print(nameMethod + " : Exit")


    @Slot()
    def panel_run_script_display(self):

        print("Quaternion_rotation_visualiser::_panel_settings_display : Enter")

        # Create the appropriate panel and display it.

        if self.panel_run_script is None:

            self.panel_run_script = PanelRunScript(self)
            # self.panel_settings.set_main_window(self)

        print("Quaternion_rotation_visualiser::_panel_settings_display : About to show panel.")

        self.panel_run_script.show()
        self.panel_run_script.raise_()
        self.panel_run_script.activateWindow()

        print("Quaternion_rotation_visualiser::_panel_settings_display : Exit")


    @Slot(str)
    def _display_filename_in_field(self, target_panel_left, filename_actual, filename_intended):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name) + " (Slot)"


        logging.info(nameMethod + " : Enter")
        print(nameMethod + " : >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print(nameMethod + " : >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print(nameMethod + " : >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print(nameMethod + " : Enter")
        print(nameMethod + " : >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print(nameMethod + " : >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        print(nameMethod + " : >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")

        print(nameMethod + " : target_panel_left = " + str(target_panel_left))
        print(nameMethod + " : filename_actual   = " + filename_actual)
        print(nameMethod + " : filename_intended = " + filename_intended)

        if filename_actual == filename_intended:

            self.file_current.setText(filename_actual)
            self.file_current_intended.setText("")

        else:

            # self.panel_display_terminal.panel_terminal.terminal.sendText("date +\"%H:%M:%S\" && echo \"Next file = " + filename + "\"\n")
            # self.panel_frame_terminal.panel_terminal.terminal.sendText(filename + " &> /dev/null\n")
            self.file_current.setText(filename_actual)
            self.file_current_intended.setText(filename_intended)
            # self.file_current.setText("Test message")

        print(nameMethod + " : self.file_current = " + self.file_current.text())

        print(nameMethod + " : <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")
        print(nameMethod + " : <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")
        print(nameMethod + " : <<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")

        logging.info(nameMethod + " : Exit")


    def _configure_for_slide(self, target_panel_left, filename_actual, filename_intended):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name) + " (Slot)"


        logger_slot_configure_for_slide.info(nameMethod + " : Enter")

        logger_slot_configure_for_slide.info(nameMethod + " : target_panel_left = " + str(target_panel_left))
        logger_slot_configure_for_slide.info(nameMethod + " : filename_actual = " + filename_actual)
        logger_slot_configure_for_slide.info(nameMethod + " : filename_intended = " + filename_intended)

        # Inform the following panels that the signal has been received;
        #
        #   - PanelDisplayData_Slide
        #   - PanelDisplayTerminal / PanelDisplay

        self.panel_display_data_slide.update_panel(filename_intended)
        self.panel_frame_terminal.update_panel(target_panel_left, filename_actual)

        logging.info(nameMethod + " : Exit")


    def _configure_for_plot(self, target_panel_left, filename):

        nameMethod = "MainWindow::_configure_for_plot"


        # print(nameMethod + " : Enter")

        if target_panel_left:

            logger_slot_configure_for_slide.info(nameMethod + " : Left  -> " + filename)

        else:

            logger_slot_configure_for_slide.info(nameMethod + " : Right -> " + filename)

        # Inform the following panels that the signal has been received;
        #
        #   - PanelDisplayData_Slide
        #   - PanelDisplayTerminal / PanelDisplay

        self.panel_display_data_plot.update_panel(filename)
        self.panel_frame_terminal.update_panel(target_panel_left, filename)

        self.layout.replaceWidget(self.panel_display_data_slide, self.panel_display_data_plot)

        self.panel_display_data_slide.hide()

        # logger_slot_configure_for_slide.info(nameMethod + " : Exit")


    # @Slot()
    def build_latex_slides(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        print(nameMethod + " : Config.SettingsConfig.SettingsConfig.command_build_latex_slides = " + str(Config.ObjectDirectory.object_directory.settings_config.command_build_latex_slides))

        Config.ObjectDirectory.object_directory.terminal.sendText(

            Config.ObjectDirectory.object_directory.settings_config.command_build_latex_slides
        )

        print(nameMethod + " : Exit")


    @Slot()
    def create_dock_terminal(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        # Check if a dock terminal already exists.
        #
        # If it doesn't, then create one.

        dock = QDockWidget("Dock terminal :", self)

        Config.ObjectDirectory.object_directory.dock_terminal = dock

        print(nameMethod + " : Type                             = " + str(type(Config.ObjectDirectory.object_directory)))
        print(nameMethod + " : ID                               = " + str(id(Config.ObjectDirectory.object_directory)))
        print(nameMethod + " : Address                          = " + str(Config.ObjectDirectory.object_directory))
        print(nameMethod + " : hasattr(Config.ObjectDirectory.object_directory, \"main_window\")   = " + str(hasattr(Config.ObjectDirectory.object_directory, "main_window")))
        print(nameMethod + " : hasattr(Config.ObjectDirectory.object_directory, \"terminal\")      = " + str(hasattr(Config.ObjectDirectory.object_directory, "terminal")))
        print(nameMethod + " : hasattr(Config.ObjectDirectory.object_directory, \"dock_terminal\") = " + str(hasattr(Config.ObjectDirectory.object_directory, "dock_terminal")))

        for name, value in vars(Config.ObjectDirectory.object_directory).items():

            print(f"{nameMethod} : {name} \t= {value}")

        if Config.ObjectDirectory.object_directory.dock_terminal is None:

            print(nameMethod + " : Config.ObjectDirectory.object_directory.dock_terminal is None")

            dock = QDockWidget("Dock terminal :", self)
            dock.setWidget(PanelTerminal(self))
            dock.setAllowedAreas(Qt.LeftDockWidgetArea)
            dock.setMinimumSize(400, 400)

            self.addDockWidget(Qt.LeftDockWidgetArea, dock)

            Config.ObjectDirectory.object_directory.dock_terminal = dock

        print(nameMethod + " : Exit")


    def build_uml_class_diagrams(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        excludes = [
            "./src/python/Visualiser/Visualiser.py",
            "./src/python/PlotGenerators/QuaternionRotation/docs/conf.py",
            "./src/python/PlotGenerators/QuaternionRotation/python/quaternion_rotation_over_unit_sphere.py",
            "./src/python/PlotGenerators/QuaternionRotation/python/Utils.py",
        ]

        command = [
            "find", "./",
            "-type", "d", "-path", "./src/python/Visualiser/old", "-prune",
            "-o",
            "-type", "f", "-name", "*.py",
        ]
        for path in excludes:

            command += ["!", "-path", path]

        # command.append("-print0")

        print(nameMethod + " : command = " + str(command))

        result = subprocess.run(command, capture_output=True, text=True, check=True)

        print("result = " + str(result.stdout))

        for filename in result.stdout.strip().split("\n"):

            print(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
            print(nameMethod + " : filename = " + filename)

            if "SubPlotAgent_UnitSphere.py" in filename:

                print("========================================")
                print("Not processing file : " + filename)
                print("========================================")

            else:

                print(nameMethod + " : About to invoke the shell script for file : " + filename)

                # filename = "\"" + filename + "\""

                result = subprocess.run(
                    [
                        "./scripts/generate_uml_class_diagram_for_python_file.sh", filename
                        # "./test.sh", filename
                    ],
                    capture_output=True,
                    text=True
                )

                print("result = " + str(result.stdout))
                print("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<")

        if False:

            command = "pyreverse \
                       -c Visualiser \
                       -a 1 \
                       -s 1 \
                       -f ALL \
                       -o html \
                       src/python/Visualiser"

            # result = subprocess.run(
            #     [
            #      "pyreverse",
            #      "-c", "Visualiser",
            #      "-a", "1",
            #      "-s", "1",
            #      "-f", "ALL",
            #      "-o", "html",
            #      "src/python/Visualiser",
            #     ],
            #     capture_output=True,
            #     text=True
            # )

            print(nameMethod + " : sys.executable = " + str(sys.executable))
            print(nameMethod + " : pyreverse      = " + str(shutil.which("pyreverse")))
            print(nameMethod + " : python         = " + str(shutil.which("python")))
            print(nameMethod + " : pyreverse      = " + str(shutil.which("pyreverse")))

            result = subprocess.run(
                [
                 "pyreverse",
                 "-o", "html",
                 "src/python/Visualiser/Visualiser.py",
                ],
                capture_output=True,
                text=True
            )

            print(nameMethod + " : cwd = " + str(os.getcwd()))

            print("result = " + str(result.stdout))

        if False:

            files = [
                "./src/python/Visualiser/Widgets/ColorBar.py",
                "./src/python/Visualiser/Config/ObjectDirectory.py",
                "./src/python/Visualiser/Config/SettingsConfig.py",
                "./src/python/Visualiser/Logging/RootLoggerConfig.py",
                "./src/python/Visualiser/Logging/Filter_ModuleNameEndsWith.py",
                "./src/python/Visualiser/Logging/Filter_ModuleNameEquals.py",
                "./src/python/Visualiser/Logging/Filter_LogLevel.py",
                "./src/python/Visualiser/Workers/Worker_GenerateFrames_QuaternionRotation.py",
                "./src/python/Visualiser/Workers/Worker_PortListen.py",
                "./src/python/Visualiser/Workers/Worker_UpdatePanels.py",
                "./src/python/Visualiser/Diagnostics/Diagnostics.py",
                "./src/python/Visualiser/Panels/PanelRunScript.py",
                "./src/python/Visualiser/Panels/MainWindow.py",
                "./src/python/Visualiser/Panels/PanelData_Slide.py",
                "./src/python/Visualiser/Panels/PanelTerminal.py",
                "./src/python/Visualiser/Panels/PanelData_Plot.py",
                "./src/python/Visualiser/Panels/PanelFrameTerminal.py",
                "./src/python/Visualiser/Panels/MenuBar_MainWindow.py",
                "./src/python/Visualiser/Panels/PanelSettings.py",
                "./src/python/Visualiser/Panels/PanelFrame.py",
                     ]

            # "pyreverse",
            # "--verbose",
            # "--source-roots=./src/python/Visualiser",
            # "-c Visualiser",
            # "-a 1",
            # "-s 1",
            # "-f ALL",
            # "src/python/Visualiser"

            # "pyreverse",
            # "-o svg",
            # "-c MenuBar_MainWindow",
            # "./src/python/Visualiser/Panels/MenuBar_MainWindow.py"

            for filename in files:

                print(nameMethod + " : filename = " + filename)

                class_name = Path(filename).stem

                print(nameMethod + " : Class name = " + class_name)

                result = subprocess.run(
                    [
                        "pyreverse",
                        "-o", "html",
                        "-c", class_name,
                        "--output-directory=./images/UML_class_diagrams",
                        filename
                    ],
                    capture_output=True,
                    text=True
                )

                print(nameMethod + " : result stdout = " + str(result.stdout))
                print(nameMethod + " : result stderr = " + str(result.stderr))

        print(nameMethod + " : Exit")


    def build_uml_sequence_diagrams(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        print(nameMethod + " : Exit")


    #

    def generate_frames_quaternion_rotation(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        thread_current = QThread.currentThread()
        print(nameMethod + " : Current thread = " + str(thread_current))
        print(nameMethod + " : Current thread = " + thread_current.objectName())

        # self.panel_frame_terminal.panel_terminal.terminal.sendText("echo \"In method : MainWindow::generate_frames_quaternion_rotation\"")

        # Create a worker thread for this task and then start it running.

        self.worker_thread = Workers.Worker_GenerateFrames_QuaternionRotation.Worker_GenerateFrames_QuaternionRotation()
        self.worker_thread.start()

        print(nameMethod + " : Exit")
