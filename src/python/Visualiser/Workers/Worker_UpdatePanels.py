import sys
import time
from   pathlib import Path
import os
import csv
import logging

from   abc \
import (
        ABCMeta,
        abstractmethod
       )

from   PySide6.QtCore \
import (
        QThread,
        Signal
       )

import Config.SettingsConfig


class QABCMeta(type(QThread), ABCMeta):

    pass


# This class is used by MainWindow.startWorkerThreads

class Worker_UpdatePanels(QThread, metaclass=QABCMeta):

    # Define the signals that this class can emit.
    #
    # bool : If true then operate on the left panel, else operate on the right panel.

    processing_new_file = Signal(str, str)

    configure_for_slide = Signal(str, str, str)
    configure_for_plot  = Signal(str, str, str)
    configure_for_code  = Signal(str, str, str)
    configure_for_html  = Signal(str, str, str)


    def __init__(self, parent=None):

        super().__init__(parent)

        self.parent = parent

        self._setup_logger()

        self.filename_intended = None
        self.file_type         = None
        self.duration          = None


    def test_base(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.logger.info(nameMethod + " : Enter")
        self.logger.info(nameMethod + " : Exit")


    def _setup_logger(self):

        self.logger         = logging.getLogger("Worker_UpdatePanels")
        self.logger_entries = logging.getLogger("Worker_UpdatePanels_entries")

        self.logger.setLevel(logging.INFO)
        self.logger_entries.setLevel(logging.INFO)

        formatter_logger = logging.Formatter(
            fmt="%(asctime)s - %(message)s",
            datefmt="%d-%b-%Y %H:%M:%S"
        )

        handler_logger = logging.FileHandler("./logs/Worker_UpdatePanels.log")
        handler_logger.setFormatter(formatter_logger)
        handler_logger.setLevel(logging.INFO)

        handler_logger_entries = logging.FileHandler("./logs/Worker_UpdatePanels_entries.log")
        handler_logger_entries.setFormatter(formatter_logger)
        handler_logger_entries.setLevel(logging.INFO)

        # Attach handlers to their respective loggers.

        self.logger.addHandler(handler_logger)
        self.logger_entries.addHandler(handler_logger_entries)


    def run(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.logger.info(nameMethod + " : Enter")

        index = 0

        # Open the file which contains the list of files.

        with open("./conf/file_list.txt", "r") as file:

            reader = csv.reader(file)

            self.logger.info(nameMethod + " : Have read the CSV file")
            # print("Number of entries in the CSV file = " + len(reader))

            mode_block_comment = False

            # Process all the lines in the CSV file, one at a time.

            line_number = 0

            for row in reader:

                line_number = line_number + 1

                if mode_block_comment:

                    self.logger_entries.info(f"Line {line_number:03d} : " + "Entry is part of a block comment.")

                    if ((len(row)) >= 1) and (row[0].lstrip().startswith("*/")):

                        mode_block_comment = False

                        self.logger_entries.info("         - Block comment has ended.")

                    continue

                self.logger.info("# " + str(len(row)) + " # " + str(row))

                if len(row) == 0:

                    # The current line appears to be empty.
                    #
                    # As a result, we should just ignore it and read the next line from the file.

                    self.logger_entries.info(f"Line {line_number:03d} : " + "Entry is empty.")

                    continue

                if (len(row) >= 1):

                    if (row[0].lstrip().startswith("/*")):

                        self.logger_entries.info(f"Line {line_number:03d} : " + "Entry is part of a block comment.")

                        mode_block_comment = True

                        self.logger_entries.info("         - Block comment has started.")

                        continue

                    if (row[0].lstrip().startswith("#")):

                        self.logger_entries.info(f"Line {line_number:03d} : " + "Entry is a line comment.")

                        continue

                if (len(row) == 6):

                    # self.process

                    # self._set_values(row)

                    print("### CSV entry : " + str(self.filename_intended) + " : " + str(self.file_type) + " : " + str(self.duration))

                    self.logger_entries.info(f"Line {line_number:03d} : " + str(row[0]).strip() + " : " + str(row[3]).strip())

                    self.logger.info(nameMethod + " : About to invoke self._process_entry_for_panel for the left panel")

                    self._process_entry_for_panel( \

                        "left",
                        str(row[0]).strip(),
                        str(row[1]).strip(),
                        str(row[2]).strip()
                    )

                    self.logger.info(nameMethod + " : About to invoke self._process_entry_for_panel for the right panel")

                    self._process_entry_for_panel( \

                        "right",
                        str(row[3]).strip() ,
                        str(row[4]).strip(),
                        str(row[5]).strip()
                    )

                    panel_left_duration  = -1
                    panel_right_duration = -1

                    try:

                        panel_left_duration  = float(row[2])

                    except (ValueError, TypeError):

                        pass

                    try:

                        panel_right_duration = float(row[5])

                    except (ValueError, TypeError):

                        pass

                    if (
                        (panel_left_duration  == -1) and
                        (panel_right_duration == -1)
                       ):

                            panel_duration = 1

                    if (panel_left_duration == -1):

                            duration = panel_right_duration

                    else:

                        if (panel_right_duration == -1):

                            duration = panel_left_duration

                        else:

                            duration = max(panel_left_duration, panel_right_duration)

                    # panel_right_duration = float((row[5]).strip())

                    self.logger.info(nameMethod + " : duration = " + str(duration))

                    self.logger.info(nameMethod + " : About to sleep for " + str(float(duration)) + " seconds")
                    time.sleep(duration)

                # End : if (len(row) == 6):

        self.logger.info(nameMethod + " : Exit")


    def _process_entry_for_panel(self,

        panel_target,
        filename_intended,
        file_type,
        duration,
        ):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : filename_intended = ", filename_intended)
        print(nameMethod + " : file_type         = ", file_type)
        print(nameMethod + " : duration          = ", duration)

        # self.logger.info("==============================")
        # self.logger.info("filename_intended = " + self.filename_intended)
        # self.logger.info("file_type         = " + self.file_type)
        # self.logger.info("duration          = " + self.duration)

        file_path = Path(filename_intended)

        if (file_path.is_file()) and (os.access(file_path, os.R_OK)):

            filename_actual = filename_intended

            print(nameMethod + " : File success = " + filename_intended)

            # logger.info("File success : " + self.filename_intended)

        else:

            # Either the file doesn't exist, or we seem to be having trouble accessing it.

            logging.info("File FAILURE : " + filename_intended)

            filename_actual = "./images/slides/png/slide_file_not_found.png"

            # if Config.SettingsConfig.settings.raise_exception_file_error:

            # raise Exception("Cannot access the file : " + file_path.name)

        print("filename_actual    = " + filename_actual)
        self.logger.info("filename_actual   = " + filename_actual)

        self.processing_new_file.emit(panel_target, filename_intended)

        self._process_entry(panel_target,

            filename_actual,
            filename_intended,
            file_type,
        )

        self.logger.info(nameMethod + " : Exit")


    def setup_logger(self,
                     name_logger,
                     name_logfile
                    ):

        self.logger = logging.getLogger(name_logger)

        self.logger.setLevel(logging.INFO)

        formatter_logger = logging.Formatter(
            fmt="%(asctime)s - %(message)s",
            datefmt="%d-%b-%Y %H:%M:%S"
        )

        handler_logger = logging.FileHandler(name_logfile)

        handler_logger.setLevel(logging.INFO)

        handler_logger.setFormatter(formatter_logger)

        # Attach handlers to their respective loggers.

        self.logger.addHandler(handler_logger)


    # def run(self):

        # nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # logger.info(nameMethod + " : Enter")

        # super().run()

        # logger.info(nameMethod + " : Exit")


    def _set_values(self, row):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        self.panel_left_filename_intended = str(row[0]).strip()
        self.panel_left_file_type         = str(row[1]).strip()
        self.panel_left_duration          = str(row[2]).strip()

        self.panel_right_filename_intended = str(row[3]).strip()
        self.panel_right_file_type         = str(row[4]).strip()
        self.panel_right_duration          = str(row[5]).strip()

        logger.info(nameMethod + " : self.panel_left_filename_intended = " + self.panel_left_filename_intended)
        logger.info(nameMethod + " : self.panel_left_file_type         = " + self.panel_left_file_type)
        logger.info(nameMethod + " : self.panel_left_duration          = " + self.panel_left_duration)

        logger.info(nameMethod + " : self.panel_right_filename_intended = " + self.panel_left_filename_intended)
        logger.info(nameMethod + " : self.panel_right_file_type         = " + self.panel_left_file_type)
        logger.info(nameMethod + " : self.panel_right_duration          = " + self.panel_left_duration)

        print(nameMethod + " : Exit")


    def _process_entry(self,

        panel_target,
        filename_actual,
        filename_intended,
        file_type,
        ):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # self.logger.info(nameMethod + " : Enter")
        # self.logger.info(nameMethod + " : File type = " + str(self.file_type))

        # Ascertain what type of content the file contains, that is;
        #
        #   - slide
        #   - plot
        #   - code
        #   - html
        #
        # How can we do this? We could use the metadata from the file_list.txt file, or we could use the JSON
        # encoded metadata which is stored inside the file.

        match file_type.lower():

            case "slide":

                # Instruct PanelDisplay to configure itself to display slides, if it isn't doing so already.
                #
                # Recommended practice is to use signals and slots to interact with the GUI.

                self.logger.info(nameMethod + " : About to emit signal : configure_for_slide")
                self.configure_for_slide.emit(panel_target, filename_actual, filename_intended)
                self.logger.info(nameMethod + " : Have emitted signal : configure_for_slide")

            case "plot":

                # Instruct PanelDisplay to configure itself to display plots, if it isn't doing so already.

                # self.logger.info(nameMethod + " : About to emit signal : configure_for_plot")
                self.configure_for_plot.emit(panel_target, filename_actual, filename_intended)

            case "code":

                # Instruct PanelDisplay to configure itself to display code, if it isn't doing so already.

                self.logger.info("About to emit signal : configure_for_code")
                self.configure_for_code.emit(panel_target, filename_intended)
#
            case "html":

                self.logger.info("About to emit signal : configure_for_html")
                self.configure_for_html.emit(panel_target, filename_intended)

            case _:

                self.logger.info("Unspecified or Unknown file type.")

        self.logger.info(nameMethod + " : Exit")