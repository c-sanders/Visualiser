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

logger_b = logging.getLogger("MainWindow_logger_b")


class Worker_Update_Panel_Right(Worker_UpdatePanels):

    def run(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        logger_b.info(nameMethod + " : Enter")

        super().run(logger_b)

        logger_b.info(nameMethod + " : Exit")


    def _set_values(self, row):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")

        self.filename_intended = str(row[3]).strip()
        self.file_type         = str(row[4]).strip()
        self.duration          = str(row[5]).strip()

        print(nameMethod + " : self.filename_intended = " + self.filename_intended)
        print(nameMethod + " : self.file_type         = " + self.file_type)
        print(nameMethod + " : self.duration          = " + self.duration)

        logging.info(nameMethod + " : self.filename_intended = " + self.filename_intended)
        logging.info(nameMethod + " : self.file_type         = " + self.file_type)
        logging.info(nameMethod + " : self.duration          = " + self.duration)

        print(nameMethod + " : Exit")


    def _process_entry(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : @-@-@")
        print(nameMethod + " : Enter")
        print(nameMethod + " : File type = " + str(self.file_type))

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

                print(nameMethod + " : About to emit signal : configure_for_slide")
                self.configure_for_slide.emit(self.filename_actual, self.filename_intended)
                print(nameMethod + " : Have emitted signal : configure_for_slide")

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

        logging.info("About to sleep for " + str(float(self.duration)) + " seconds")
        time.sleep(float(self.duration))