import sys
import logging
import time

from   Workers.Worker_UpdatePanels \
import (
        Worker_UpdatePanels
       )


# This class is essentially a thin subclass of the class Worker_UpdatePanels

class Worker_Update_Panel_Right(Worker_UpdatePanels):

    TARGET_PANEL = "Right"

    NAME_LOGGER  = "Worker_Update_Panel_" + TARGET_PANEL
    NAME_LOGFILE = "./logs/Worker_Update_Panel_" + TARGET_PANEL + ".log"


    def __init__(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self.setup_logger( \

          self.NAME_LOGGER,
          self.NAME_LOGFILE
        )

        self.logger.info(nameMethod + " : Enter")

        super().__init__()

        self.logger.info(nameMethod + " : Exit")
