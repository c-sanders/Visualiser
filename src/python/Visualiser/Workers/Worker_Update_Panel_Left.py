import sys
import logging
import time

from   Workers.Worker_UpdatePanels \
import (
        Worker_UpdatePanels
       )


class Worker_Update_Panel_Left(Worker_UpdatePanels):

    SUFFIX                       = "Left"
    USE_LEFT_PANEL               = True

    INDEX_FILENAME_INTENDED      = 0
    INDEX_FILE_TYPE              = 1
    INDEX_DURATION               = 2

    NAME_LOGGER  = "Worker_Update_Panel_" + SUFFIX
    NAME_LOGFILE = "./logs/Worker_Update_Panel_" + SUFFIX + ".log"


    def __init__(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.setup_logger(self.NAME_LOGGER, self.NAME_LOGFILE)

        self.logger.info(nameMethod + " : Enter")

        super().__init__()

        self.logger.info(nameMethod + " : Exit")
