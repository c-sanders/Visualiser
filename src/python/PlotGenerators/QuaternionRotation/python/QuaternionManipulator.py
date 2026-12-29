import sys
import os
import time
import socket
import math
import subprocess
import shutil
import logging

# Import the Numerical Python package, aka numpy, along with its definition of quaternion.

import numpy as np
import quaternion

from   PySide6.QtCore \
import (
        QSemaphore
       )

import GlobalSettings
from   PlottingAgent import PlottingAgent


# logging.basicConfig(level=logging.CRITICAL)
# logger = logging.getLogger(__name__)


# This class does not actually do much by way of real work. Instead, it is responsible for managing the following two
# main tasks;
#
#   - getting an external agent to compute the quaternion rotation results,
#   - getting an object of class PlottingAgent to generate a plot of these quaternion rotation results.
#
# At the heart of the class QuaternionManipulator, is a method named run.
#
#   QuaternionManipulator.run
#     |- QuaternionManipulator._generate_plots
#
# At its core is another method named _generate_plots.
#
# The _generate_plots method runs a loop. For each iteration of this loop, it;
#
#   - generates the fully qualified name of the file which the plot will be saved into,
#   - computes the quaternion rotation results,
#   - updates the PlottingAgent object with the new data,
#   - instructs the PlottingAgent object to generate a plot which incorporates the quaternion rotation results

class QuaternionManipulator :

    def __init__(self) :

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # level_logging = logger.getEffectiveLevel()

        self._setup_logger()

        self._semaphore = QSemaphore(0)

        self._logger.info(nameMethod + " : Enter")

        self.title_plots  = "Rotating a vector (v) around a quaternion (q)."

        self.counter_loop = 0

        # Rotation parameters.
        # --------------------

        self.angle_rotation_full      = 0
        self.angle_rotation_start     = 0
        self.angle_rotation_increment = 5
        self.angle_rotation           = self.angle_rotation_start

        #

        self.quaternion_axis_rotation = np.quaternion(0, 0, 0, 0)
        self.quaternion_to_rotate     = np.quaternion(0, 0, 0, 0)
        self.quaternion_pre_multiply  = np.quaternion(0, 0, 0, 0)
        self.quaternion_rotated       = np.quaternion(0, 0, 0, 0)

        # View parameters.
        # ----------------

        # Azimuth

        self.azimuth_view_start       = 280
        self.azimuth_view_increment   = 2.5

        self.azimuth_view             = self.azimuth_view_start

        # Elevation

        self.elevation_view_start     = 28
        self.elevation_view_increment = 0

        self.elevation_view           = self.elevation_view_start

        self.plottingAgent            = PlottingAgent(self.title_plots)


    def _setup_logger(self):

        self._logger                      = logging.getLogger("Quaternion_Manipulator")
        self._logger_list_generated_files = logging.getLogger("Quaternion_Manipulator_List_Generated_Files")

        self._logger.setLevel(logging.INFO)
        self._logger_list_generated_files.setLevel(logging.INFO)

        formatter_logger = logging.Formatter(
            fmt="%(asctime)s - %(message)s",
            datefmt="%d-%b-%Y %H:%M:%S"
        )

        handler_logger = logging.FileHandler("./logs/Quaternion_Manipulator.log")
        handler_logger.setFormatter(formatter_logger)
        handler_logger.setLevel(logging.INFO)

        handler_logger_list_generated_files = logging.FileHandler("./logs/Quaternion_Manipulator_List_Generated_Files.log")
        handler_logger_list_generated_files.setFormatter(formatter_logger)
        handler_logger_list_generated_files.setLevel(logging.INFO)

        # Attach handlers to their respective loggers.

        self._logger.addHandler(handler_logger)
        self._logger_list_generated_files.addHandler(handler_logger_list_generated_files)


    def set_terminal(self, terminal=None):

        self.terminal = terminal


    def run(self, \
            standalone_operation,
            verbose_operation, \
            operation_type, \
            vector_x, \
            vector_y, \
            vector_z, \
            angle_rotation, \
            axis_x, \
            axis_y, \
            axis_z):

        nameMethod  = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self._logger.info(nameMethod + " : Standalone operation  = " + str(standalone_operation))
        # self._logger.info(nameMethod + " : Current logging level = " + str(logger.getEffectiveLevel()))
        self._logger.info(nameMethod + " : @-@-@-@-@-@-@-@-@-@-@-@-@-@-@-@-@-@-@-@-")

        time.sleep(5)

        self._logger.info(nameMethod + " : Enter")

        if standalone_operation.lower() == "true":

            self._standalone_operation = True

        elif standalone_operation.lower() == "false":

            self._standalone_operation = False

        else:

            raise Exception("Invalid value for method argument : standalone_operation")

        run_from_command_line = False

        if run_from_command_line:

            self._set_values_from_method_args()

        else:

            self._setup_values_from_method_args(
                verbose_operation,
                operation_type,
                vector_x,
                vector_y,
                vector_z,
                angle_rotation,
                axis_x,
                axis_y,
                axis_z
            )

        self._generate_plots()

        self._logger.info(nameMethod + " : Exit")


    def set_logging_level(self, level):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self._logger.info(nameMethod + " : Enter")

        self._logger.setLevel(level)

        self._logger.info(nameMethod + " : Logging level = " + str(self._logger.getEffectiveLevel()))

        self._logger.info(nameMethod + " : Exit")


    def _set_values_from_command_line_args(self) :

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # Set values based on the arguments which were passed in from the command line.

        self.verbose_operation   = sys.argv[1]
        self.operation_type      = sys.argv[2]
        self.axis_x              = float(sys.argv[3])
        self.axis_y              = float(sys.argv[4])
        self.axis_z              = float(sys.argv[5])
        self.angle_rotation_full = float(sys.argv[6])
        self.vector_x            = float(sys.argv[7])
        self.vector_y            = float(sys.argv[8])
        self.vector_z            = float(sys.argv[9])

        # Set up the appropriate values for the rotation.

        self.quaternion_axis_rotation = np.quaternion(0, self.axis_x,   self.axis_y,   self.axis_z)
        self.quaternion_to_rotate     = np.quaternion(0, self.vector_x, self.vector_y, self.vector_z)


    def _setup_values_from_method_args(self, \
                                       verbose_operation, \
                                       operation_type, \
                                       vector_x, \
                                       vector_y, \
                                       vector_z, \
                                       angle_rotation, \
                                       axis_x, \
                                       axis_y, \
                                       axis_z):

        self.verbose_operation   = verbose_operation
        self.operation_type      = operation_type
        self.axis_x              = float(vector_x)
        self.axis_y              = float(vector_y)
        self.axis_z              = float(vector_z)
        self.angle_rotation_full = float(angle_rotation)
        self.vector_x            = float(axis_x)
        self.vector_y            = float(axis_y)
        self.vector_z            = float(axis_z)

        # Set up the appropriate values for the rotation.

        self.quaternion_axis_rotation = np.quaternion(0, self.axis_x,   self.axis_y,   self.axis_z)
        self.quaternion_to_rotate     = np.quaternion(0, self.vector_x, self.vector_y, self.vector_z)


    def _preMultiplyVectorUsingQuaternion(self) :

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)

        operation_type = "partial_multiplication"


        # TODOprocess

        result = subprocess.run(
            [
             GlobalSettings.utility_quaternion_rotation,
             str(self.verbose_operation),
             operation_type,
             str(self.quaternion_to_rotate.x),
             str(self.quaternion_to_rotate.y),
             str(self.quaternion_to_rotate.z),
             str(math.radians(self.angle_rotation)),
             str(self.quaternion_axis_rotation.x),
             str(self.quaternion_axis_rotation.y),
             str(self.quaternion_axis_rotation.z)
            ],
            capture_output=True,
            text=True
        )

        # Convert the string into a list of strings, breaking the original string at "," symbols.

        string_quaternion = (result.stdout).split(",")

        self.quaternion_pre_multiply.w = float(string_quaternion[0])
        self.quaternion_pre_multiply.x = float(string_quaternion[1])
        self.quaternion_pre_multiply.y = float(string_quaternion[2])
        self.quaternion_pre_multiply.z = float(string_quaternion[3])

        # self._logger.info(result.stdout)
        # self._logger.info(result.stderr)
        # self._logger.info(result.returncode)

        return self.quaternion_pre_multiply


    def _rotateVectorUsingQuaternion(self) :

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)

        operation_type = "rotation"


        self._logger.info(nameMethod + " : Enter")

        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : About to run the Haskell code.")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")

        result = subprocess.run(
            [
             GlobalSettings.utility_quaternion_rotation,
             str(self.verbose_operation),
             operation_type,
             str(self.quaternion_to_rotate.x),
             str(self.quaternion_to_rotate.y),
             str(self.quaternion_to_rotate.z),
             str(math.radians(self.angle_rotation)),
             str(self.quaternion_axis_rotation.x),
             str(self.quaternion_axis_rotation.y),
             str(self.quaternion_axis_rotation.z)
            ],
            capture_output=True,
            text=True
        )

        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : Have run the Haskell code.")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")
        self._logger.info(nameMethod + " : ========================================")

        # Convert the string into a list of strings, breaking the original string at "," symbols.

        string_quaternion = (result.stdout).split(",")

        self.quaternion_rotated.w = float(string_quaternion[0])
        self.quaternion_rotated.x = float(string_quaternion[1])
        self.quaternion_rotated.y = float(string_quaternion[2])
        self.quaternion_rotated.z = float(string_quaternion[3])

        # self._logger.info(result.stdout)
        # self._logger.info(result.stderr)
        # self._logger.info(result.returncode)

        self._logger.info(nameMethod + " : Exit")


        return self.quaternion_rotated


    def _perform_quaternion_operations(self) :

        qv  = self._preMultiplyVectorUsingQuaternion()
        qvq = self._rotateVectorUsingQuaternion()

        print(f"Angle = {(self.angle_rotation):.3f} degrees")
        print("========================================")
        print("qv    = " + str(qv.w)  + " + " + str(qv.x)  + " + " + str(qv.y)  + " + " + str(qv.z))
        print("qvq*  = " + str(qvq.w) + " + " + str(qvq.x) + " + " + str(qvq.y) + " + " + str(qvq.z))
        print("----------------------------------------")
        print()

    # Invoked by : _generate_plots

    def _update_plotting_agent(self) :

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        # Pass the necessary data to the plotting agent.

        self._logger.info(nameMethod + " : self.angle_rotation = " + str(self.angle_rotation))
        self._logger.info(nameMethod + " : About to invoke : plottigAgent.set_angle_rotation")

        self.plottingAgent.set_angle_rotation(self.angle_rotation)

        self.plottingAgent.set_quaternion_values(

            self.quaternion_axis_rotation,
            self.quaternion_to_rotate,
            self.quaternion_pre_multiply,
            self.quaternion_rotated
        )
        # self.plottingAgent.set_radius_for_unit_sphere(1 - (self.quaternion_pre_multiply.w ** 2))
        self.plottingAgent.set_view(

            self.azimuth_view,
            self.elevation_view
        )


    # Invoked by : _generate_plots

    def _update_loop_parameters(self) :

        self.counter_loop   += 1
        angle_rotation_next  = (self.counter_loop * self.angle_rotation_increment) + self.angle_rotation_start

        # The quaternionic rotation might stop, but the view can still keep spinning around.
        #
        # Check for this.

        if angle_rotation_next <= self.angle_rotation_full :

            self.angle_rotation = angle_rotation_next

        self.azimuth_view = (self.counter_loop * self.azimuth_view_increment) + self.azimuth_view_start


    def _generate_plots_display_diagnostics(self) :

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self._logger.info(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        self._logger.info(nameMethod + f" : self.counter_loop = {self.counter_loop:d}")
        self._logger.info(">>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>")
        self._logger.info(f"Azimuth view = {self.azimuth_view:f}")


    # Invoked by : run

    def _generate_plots(self):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        self._logger.info(nameMethod + " : Enter")

        self.plottingAgent.set_view_initial(self.azimuth_view, self.elevation_view)

        self._logger.info(nameMethod + " : self._standalone_operation = " + str(self._standalone_operation))

        time.sleep(5)

        #with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if True:

            # s.connect(("127.0.0.1", 5000))

            while self.azimuth_view <= 720:
            # while self.azimuth_view <= (self.azimuth_view_start + 25):

                # if not self._standalone_operation:

                    # Check if we can get permission to proceed.

                    # self._semaphore.acquire()

                    # We have acquired the semaphore.
                    #
                    # Now relinquish it, and instruct the other thread to acquire it.

                self._generate_plots_display_diagnostics()

                # - Generate the fully qualified name of the file that the plot will be saved into.

                filename             = f"rotation-{self.counter_loop:04d}.png"
                filename_synchronise = "synchronisation_file.png"

                # filename = f"{os.getcwd()}{GlobalSettings.sub_dir_slides_png:s}/rotation-{self.counter_loop:04d}.png"
                filename_fq = os.path.join(
                                           os.getcwd(),
                                           GlobalSettings.sub_dir_slides_png,
                                           filename
                                          )

                filename_synchronise_fq = os.path.join(
                                                       os.getcwd(),
                                                       GlobalSettings.sub_dir_slides_png,
                                                       filename_synchronise
                                                      )

                # print("\r\033[K... Generating frame file : " + filename + " ", end="", flush=True)

                # Perform the next batch of quaternion operations.

                # self._logger.info(nameMethod + " : About to perform the quaternion operations")

                self._perform_quaternion_operations()

                # Update the Plotting agent with the results of this quaternion rotation.

                # self._logger.info(nameMethod + " : About to update the plotting agent")

                self._update_plotting_agent()

                # Instruct the Plotting agent to generate the new plot.

                self._logger.info(nameMethod + " : About to generate the frame file : " + filename_fq)

                self.plottingAgent.generate_plot(filename_fq)

                print("Have generated the frame file : " + filename_fq)
                self._logger.info(nameMethod + " : Have generated the frame file : " + filename_fq)

                # print("\r\033[K... Generating frame file : " + filename + " ... Done ", end="", flush=True)
                # print("")

                self._logger_list_generated_files.info(nameMethod + " : " + filename)

                print(f"Value: {self._standalone_operation}")
                print(f"Type:  {type(self._standalone_operation)}")
                print("self._standalone_operation = " + str(self._standalone_operation))

                if not self._standalone_operation:

                    self._wait_on_synchronisation_file(filename_synchronise_fq)

                # s.sendall(filename.encode("utf-8"))

                # time.sleep(2)

                self._update_loop_parameters()

            # Send a message to the GUI, informing it that this method has finished generating the plots.

            # s.sendall(b"complete")

        self._logger.info(nameMethod + " : Exit")


    def _wait_on_synchronisation_file(self, filename_synchronise_fq ):

        nameMethod = str(self.__class__.__name__) + "::" + str(sys._getframe().f_code.co_name)


        print(nameMethod + " : Enter")
        self._logger.info(nameMethod + " : Enter")

        time.sleep(5)

        # How can we inform the GUI that the new plot file has been generated?
        #
        #   - Should we send a message to the GUI, informing it that the new plot file has been generated? If
        #     so, how would we know when the GUI has finished processing the new plot file, so that we can
        #     proceed on and generate the next plot file?

        if os.path.exists(filename_synchronise_fq):

            os.remove(filename_synchronise_fq)

            print("Have deleted the currently existing synchronisation file")

        # Copy the new plot file so that it becomes the synchronisation file

        shutil.copy(filename_fq, filename_synchronise_fq)

        print("Have created the synchronisation file")

        # Wait for the GUI to delete the synchronisation file before we proceed.

        print("Waiting for the synchronisation file to be deleted.")

        while os.path.exists(filename_synchronise_fq):

            time.sleep(0.5)

        self._logger.info(nameMethod + " : Exit")