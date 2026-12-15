import sys
import logging
import time

from   Workers.Worker_UpdatePanels \
import (
        Worker_UpdatePanels
       )


logging.basicConfig(
    filename="./logs/Worker_UpdatePanels_Slides.log",
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
)

# Worker_Update_Panel_Right


logger_a = logging.getLogger("MainWindow_logger_a")


class Worker_Update_Panel_Left(Worker_UpdatePanels):

    def __init__(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        logger_a.info(nameMethod + " : Enter")

        super().__init__()
        self.set_logger(logger_a)

        logger_a.info(nameMethod + " : Exit")


    def test(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        logger_a.info(nameMethod + " : Enter")
        logger_a.info(nameMethod + " : Exit")


    # def run(self):

        # nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # logger_a.info(nameMethod + " : Enter")

        # super().run()

        # logger_a.info(nameMethod + " : Exit")


    def _set_values(self, row):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        self.filename_intended = str(row[0]).strip()
        self.file_type         = str(row[1]).strip()
        self.duration          = str(row[2]).strip()

        print(nameMethod + " : self.filename_intended = " + self.filename_intended)
        print(nameMethod + " : self.file_type         = " + self.file_type)
        print(nameMethod + " : self.duration          = " + self.duration)

        logging.info(nameMethod + " : self.filename_intended = " + self.filename_intended)
        logging.info(nameMethod + " : self.file_type         = " + self.file_type)
        logging.info(nameMethod + " : self.duration          = " + self.duration)

        print(nameMethod + " : Exit")


    def _process_entry(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        logger_a.info(nameMethod + " : @-@-@")
        logger_a.info(nameMethod + " : Enter")
        logger_a.info(nameMethod + " : File type = " + str(self.file_type))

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

                logger_a.info(nameMethod + " : About to emit signal : configure_for_slide")
                self.configure_for_slide.emit(True, self.filename_actual, self.filename_intended)
                logger_a.info(nameMethod + " : Have emitted signal : configure_for_slide")

            case "plot":

                # Instruct PanelDisplay to configure itself to display plots, if it isn't doing so already.

                logger_a.info(nameMethod + " : About to emit signal : configure_for_plot")
                self.configure_for_plot.emit(True, self.filename_actual, self.filename_intended)

            case "code":

                # Instruct PanelDisplay to configure itself to display code, if it isn't doing so already.

                logging.info("About to emit signal : configure_for_code")
                self.configure_for_code.emit(filename_actual, filename_intended)

            case "html":

                logging.info("About to emit signal : configure_for_html")
                self.configure_for_html.emit(filename_actual, filename_intended)

            case _:

                logging.info("Unknown file type.")

        logging.info("About to sleep for " + str(float(self.duration)) + " seconds")
        time.sleep(float(self.duration))