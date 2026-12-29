import sys
import time
import logging

# from    ...Visualiser.Config     import SettingsConfig
import DisplayUsage
from   QuaternionManipulator      import QuaternionManipulator
# from   ..Logging.RootLoggerConfig import RootLoggerConfig


logger_root   = logging.getLogger()
logger_module = logging.getLogger(__name__)


# main
#   |- VectorManipulator::run
#        |- VectorManipulator::set_values_from_command_line_args
#        |- VectorManipulator::generate_plots
#           |- VectorManipulator::perform_quaternion_operations
#           |- VectorManipulator::update_plotting_agent
#           |- VectorManipulator::generate_plot
#                |- PlotAgent::generate_plot

# This main function is invoked in a QTermWidget from the following method;
#
#   Worker_GenerateFrames_QuaternionRotation::run
#
# using the following command;
#
#   Config.ObjectDirectory.object_directory.terminal.sendText(command)

def main() :

    nameMethod             = str(sys._getframe().f_code.co_name)
    quaternion_manipulator = QuaternionManipulator()

    try :

        logger = _setup_logger()
        # display_config_loggers()

        logger.info(nameMethod + " : Enter")
        logger.info(nameMethod + " : Python search path : ")

        for dirname in sys.path:

            logger_root.debug(nameMethod + " :    - " + dirname)

        logger.info(nameMethod + " : Number of arguments: " + str(len(sys.argv)))
        logger.info(nameMethod + " : Arguments = " + str(sys.argv))

        if len(sys.argv) != 12 :

            DisplayUsage.display_usage()

            raise ValueError("Exactly 12 arguments were not passed to this program from the command line.")

        # Configure the root logger.

        level_logging = int(sys.argv[1])

        # configure_loggers(level_logging)

        # logger_root.debug(nameMethod + " : About to sleep for 10 seconds - C")
        # time.sleep(10)

        quaternion_manipulator.set_logging_level(level_logging)

        logger.info(nameMethod + " : About to invoke : quaternion_manipulator.run")

        # def run(self, \
        #         standalone_operation,   1
        #         verbose_operation, \    2
        #         operation_type, \       3
        #         vector_x, \             4
        #         vector_y, \             5
        #         vector_z, \             6
        #         angle_rotation, \       7
        #         axis_x, \               8
        #         axis_y, \               9
        #         axis_z):               10

        print()
        print()

        quaternion_manipulator.run(

            sys.argv[2],
            sys.argv[3],
            sys.argv[4],
            sys.argv[5],
            sys.argv[6],
            sys.argv[7],
            sys.argv[8],
            sys.argv[9],
            sys.argv[10],
            sys.argv[11]
        )

    except Exception as e :

        DisplayUsage.display_exception(e)

    print("*** Finished computing all quaternion values ***")
    print()


def _setup_logger():

    logger = logging.getLogger("quaternion_rotation_over_unit_sphere")

    logger.setLevel(logging.INFO)

    formatter_logger = logging.Formatter(
        fmt="%(asctime)s - %(message)s",
        datefmt="%d-%b-%Y %H:%M:%S"
    )

    handler_logger = logging.FileHandler("./logs/quaternion_rotation_over_unit_sphere.log")
    handler_logger.setFormatter(formatter_logger)
    handler_logger.setLevel(logging.INFO)

    # Attach handlers to their respective loggers.

    logger.addHandler(handler_logger)


    return logger


def setup_loggers() :

    nameMethod = str(sys._getframe().f_code.co_name)


    # Set up the root logger and the module logger for this module/file.

    # handler = logging.FileHandler(Config.SettingsConfig.settings.stdout)

    handler_file = logging.FileHandler(
        filename="application.log",
        mode="a",
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        fmt="%(asctime)s : %(name)s : %(levelname)s : %(message)s",
        datefmt="%H:%M:%S"
    )

    handler_file.setLevel(logging.DEBUG)
    handler_file.setFormatter(formatter)

    logging.basicConfig(
        level=logging.DEBUG,
        handlers=[handler_file],
        # format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        format="%(asctime)s :  %(message)s",
        datefmt="%H:%M:%S",
        force=True
    )


def display_config_loggers() :

    nameMethod = str(sys._getframe().f_code.co_name)


    print(nameMethod + " : Root logger level             = %s", logger_root.level)
    print(nameMethod + " : Module logger level           = %s", logger_module.level)

    print(nameMethod + " : Root logger effective level   = %s", str(logger_root.getEffectiveLevel()))
    print(nameMethod + " : Module logger effective level = %s", str(logger_module.getEffectiveLevel()))


def configure_loggers(level_logging) :

    nameMethod = "::" + str(sys._getframe().f_code.co_name)


    logger_root.setLevel(level_logging)

    level_logging = logger_root.getEffectiveLevel()

    print(nameMethod + " : New root logger logging level = " + str(level_logging))


if __name__ == "__main__":

    main()