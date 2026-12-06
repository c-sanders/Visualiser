import sys
import time
from   pathlib import Path
import os
import logging

from   PySide6.QtCore \
import (
        QThread,
        Signal
       )

import Config.SettingsConfig


logging.basicConfig(
    filename="./logs/Worker_UpdatePanels.log",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
)


class Worker_UpdatePanels(QThread):

    # Define the signals that this class can emit.

    processing_new_file = Signal(str, str)

    configure_for_slide = Signal(str, str)
    configure_for_plot  = Signal(str, str)
    configure_for_code  = Signal(str, str)
    configure_for_html  = Signal(str, str)


    def __init__(self, parent=None):

        super().__init__(parent)

        self.parent = parent


    def run(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        index = 0

        # Open the file which contains the list of files.

        with open("./conf/file_list.txt", "r") as file:

            for next_line in file:

                next_line = next_line.strip()

                if next_line.lstrip().startswith("#"):

                    # The current line appears to be a comment.
                    #
                    # As a result, we should just ignore it and read the next line from the file.

                    continue

                if not next_line.strip():

                    # The current line appears to be empty.
                    #
                    # As a result, we should just ignore it and read the next line from the file.

                    continue

                filename_intended, file_type, duration = next_line.split()

                print(nameMethod + " : filename_intended = ", filename_intended)
                print(nameMethod + " : file_type         = ", file_type)
                print(nameMethod + " : duration          = ", duration)

                logging.info("==============================")
                logging.info("filename_intended = " + filename_intended)
                logging.info("file_type         = " + file_type)
                logging.info("duration          = " + duration)

                file_path = Path(filename_intended)

                if (file_path.is_file()) and (os.access(file_path, os.R_OK)):

                    filename_actual = filename_intended

                    print(nameMethod + " : File success = " + filename_intended)

                    logging.info("File success : " + filename_intended)

                else:

                    # Either the file doesn't exist, or we seem to be having trouble accessing it.

                    logging.info("File FAILURE : " + filename_intended)

                    filename_actual = "./images/slides/png/slide_file_not_found.png"

                    # if Config.SettingsConfig.settings.raise_exception_file_error:

                        # raise Exception("Cannot access the file : " + file_path.name)

                print("filename_actual    = " + filename_actual)
                logging.info("filename_actual   = " + filename_actual)

                self.processing_new_file.emit(filename_actual, filename_intended)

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
                        # It is recommended practice to use signals and slots to interact with the GUI.

                        logging.info("About to emit signal : configure_for_slide")
                        self.configure_for_slide.emit(filename_actual, filename_intended)
                        logging.info("Have emitted signal : configure_for_slide")

                    case "plot":

                        # Instruct PanelDisplay to configure itself to display plots, if it isn't doing so already.

                        logging.info("About to emit signal : configure_for_plot")
                        self.configure_for_plot.emit(filename_actual, filename_intended)

                    case "code":

                        # Instruct PanelDisplay to configure itself to display code, if it isn't doing so already.

                        logging.info("About to emit signal : configure_for_code")
                        self.configure_for_code.emit(filename_actual, filename_intended)

                    case "html":

                        logging.info("About to emit signal : configure_for_html")
                        self.configure_for_html.emit(filename_actual, filename_intended)

                    case _:

                        logging.info("Unknown file type.")

                logging.info("About to sleep for " + str(float(duration)) + " seconds")
                time.sleep(float(duration))