import sys


class ObjectDirectory:

    def __init__(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : Enter")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")

        dock_terminal        = None
        dock_terminal_new    = None

        settings_config      = None

        # Short convenient aliases for popular widgets.

        # main_window          = None  # self
        panel_frame_terminal = None  # self.panel_frame_terminal
        terminal             = None  # self.panel_frame_terminal.panel_terminal.terminal

        panel_run_script     = None

        print(nameMethod + " : Type                             = " + str(type(self)))
        print(nameMethod + " : ID                               = " + str(id(self)))
        print(nameMethod + " : Address                          = " + str(self))
        print(nameMethod + " : hasattr(self, \"main_window\")   = " + str(hasattr(self, "main_window")))
        print(nameMethod + " : hasattr(self, \"terminal\")      = " + str(hasattr(self, "terminal")))
        print(nameMethod + " : hasattr(self, \"dock_terminal\") = " + str(hasattr(self, "dock_terminal")))
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : Attributes are listed below")
        print(nameMethod + " : ---------------------------")

        for name, value in vars(self).items():

            print(f"{nameMethod} : {name} \t= {value}")

        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")
        print(nameMethod + " : ========================================")


# Create one shared global instance of this object.

object_directory = ObjectDirectory()