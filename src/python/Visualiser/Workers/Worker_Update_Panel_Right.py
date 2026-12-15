import sys
import logging
import time

from   Workers.Worker_UpdatePanels \
import (
        Worker_UpdatePanels
       )


SUFFIX                  = "Right"
USE_LEFT_PANEL          = False

INDEX_FILENAME_INTENDED = 3
INDEX_FILE_TYPE         = 4
INDEX_DURATION          = 5

name_logger    = "Worker_Update_Panel_" + SUFFIX
name_logfile   = "./logs/Worker_Update_Panel_" + SUFFIX + ".log"


class Worker_Update_Panel_Right(Worker_UpdatePanels):

    logger = logging.getLogger(name_logger)

    logger.setLevel(logging.INFO)

    formatter_logger = logging.Formatter(
        fmt="%(asctime)s - %(message)s",
        datefmt="%d-%b-%Y %H:%M:%S"
    )

    handler_logger = logging.FileHandler(name_logfile)

    handler_logger.setLevel(logging.INFO)

    handler_logger.setFormatter(formatter_logger)

    # Attach handlers to their respective loggers.

    logger.addHandler(handler_logger)


    def __init__(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.logger.info(nameMethod + " : Enter")

        super().__init__()

        self.logger.info(nameMethod + " : Exit")


    def test(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.logger.info(nameMethod + " : Enter")
        self.logger.info(nameMethod + " : Exit")


    # def run(self):

        # nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # logger.info(nameMethod + " : Enter")

        # super().run()

        # logger.info(nameMethod + " : Exit")


    def _set_values(self, row):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        self.filename_intended = str(row[INDEX_FILENAME_INTENDED]).strip()
        self.file_type         = str(row[INDEX_FILE_TYPE]).strip()
        self.duration          = str(row[INDEX_DURATION]).strip()

        print(nameMethod + " : self.filename_intended = " + self.filename_intended)
        print(nameMethod + " : self.file_type         = " + self.file_type)
        print(nameMethod + " : self.duration          = " + self.duration)

        logging.info(nameMethod + " : self.filename_intended = " + self.filename_intended)
        logging.info(nameMethod + " : self.file_type         = " + self.file_type)
        logging.info(nameMethod + " : self.duration          = " + self.duration)

        print(nameMethod + " : Exit")


    def _process_entry(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.logger.info(nameMethod + " : Enter")
        self.logger.info(nameMethod + " : File type = " + str(self.file_type))

        # Ascertain what type of content the file contains, that is;
        #
        #   - slide
        #   - plot
        #   - code
        #   - html
        #
        # How can we do this? We could use the metadata from the file_list.txt file, or we could use the JSON
        # encoded metadata which is stored inside the file.

        match self.file_type.lower():

            case "slide":

                # Instruct PanelDisplay to configure itself to display slides, if it isn't doing so already.
                #
                # It is recommended practice to use signals and slots to interact with the GUI.

                self.logger.info(nameMethod + " : About to emit signal : configure_for_slide")
                self.configure_for_slide.emit(USE_LEFT_PANEL, self.filename_actual, self.filename_intended)
                self.logger.info(nameMethod + " : Have emitted signal : configure_for_slide")

            case "plot":

                # Instruct PanelDisplay to configure itself to display plots, if it isn't doing so already.

                self.logger.info(nameMethod + " : About to emit signal : configure_for_plot")
                self.configure_for_plot.emit(USE_LEFT_PANEL, self.filename_actual, self.filename_intended)

            case "code":

                # Instruct PanelDisplay to configure itself to display code, if it isn't doing so already.

                self.logger.info("About to emit signal : configure_for_code")
                self.configure_for_code.emit(filename_actual, filename_intended)

            case "html":

                self.logger.info("About to emit signal : configure_for_html")
                self.configure_for_html.emit(filename_actual, filename_intended)

            case _:

                self.logger.info("Unknown file type.")

        self.logger.info(nameMethod + " : About to sleep for " + str(float(self.duration)) + " seconds")
        time.sleep(float(self.duration))
