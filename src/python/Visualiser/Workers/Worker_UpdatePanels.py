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


logging.basicConfig(
    filename="./logs/Worker_UpdatePanels.log",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
)


class QABCMeta(type(QThread), ABCMeta):

    pass


# This class is used by MainWindow.startWorkerThreads

class Worker_UpdatePanels(QThread, metaclass=QABCMeta):

    # Define the signals that this class can emit.
    #
    # bool : If true then operate on the left panel, else operate on the right panel.

    processing_new_file = Signal(bool, str, str)

    configure_for_slide = Signal(bool, str, str)
    configure_for_plot  = Signal(bool, str, str)
    configure_for_code  = Signal(bool, str, str)
    configure_for_html  = Signal(bool, str, str)


    def __init__(self, parent=None):

        super().__init__(parent)

        self.parent = parent

        self.logger            = None

        self.filename_intended = None
        self.file_type         = None
        self.duration          = None


    def test_base(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.logger.info(nameMethod + " : Enter")
        self.logger.info(nameMethod + " : Exit")


    def set_logger(self, logger):

        self.logger = logger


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

            # Process all of the lines in the CSV file, one at a time.

            for row in reader:

                if mode_block_comment:

                    if ((len(row)) >= 1) and (row[0].lstrip().startswith("*/")):

                        mode_block_comment = False

                    continue

                # print("{{{{{")
                self.logger.info(row)
                # print("{{{{{")
                self.logger.info("Num of entries in row = " + str(len(row)))
                # print("{{{{{")

                if len(row) == 0:

                    # The current line appears to be empty.
                    #
                    # As a result, we should just ignore it and read the next line from the file.

                    print("### CSV entry : This line appears to be empty.")

                    continue

                if ((len(row)) >= 1):

                    if (row[0].lstrip().startswith("/*")):

                        print("### CSV entry : Have found a block comment start sequence - /*")

                        mode_block_comment = True

                        continue

                    if (row[0].lstrip().startswith("#")):

                        print("### CSV entry : Have found a line comment start sequence - #")

                        continue

                self._set_values(row)

                print("### CSV entry : " + str(self.filename_intended) + " : " + str(self.file_type) + " : " + str(self.duration))

                print(nameMethod + " : filename_intended = ", self.filename_intended)
                print(nameMethod + " : file_type         = ", self.file_type)
                print(nameMethod + " : duration          = ", self.duration)

                self.logger.info("==============================")
                self.logger.info("filename_intended = " + self.filename_intended)
                self.logger.info("file_type         = " + self.file_type)
                self.logger.info("duration          = " + self.duration)

                file_path = Path(self.filename_intended)

                if (file_path.is_file()) and (os.access(file_path, os.R_OK)):

                    self.filename_actual = self.filename_intended

                    print(nameMethod + " : File success = " + self.filename_intended)

                    logging.info("File success : " + self.filename_intended)

                else:

                    # Either the file doesn't exist, or we seem to be having trouble accessing it.

                    logging.info("File FAILURE : " + self.filename_intended)

                    self.filename_actual = "./images/slides/png/slide_file_not_found.png"

                    # if Config.SettingsConfig.settings.raise_exception_file_error:

                    # raise Exception("Cannot access the file : " + file_path.name)

                print("filename_actual    = " + self.filename_actual)
                logging.info("filename_actual   = " + self.filename_actual)

                # TODO : Fix the following line of code.

                self.processing_new_file.emit(True, self.filename_actual, self.filename_intended)

                self._process_entry()


        logger.info(nameMethod + " : Exit")


    @abstractmethod
    def _set_values(self, row):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")
        print(nameMethod + " : Exit")

        pass


    @abstractmethod
    def _process_entry(self, file_path):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")
        print(nameMethod + " : Exit")

        pass
