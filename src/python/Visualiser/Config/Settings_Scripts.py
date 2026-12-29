class Settings_Scripts:

    def __init__(self):

        self.file_generate_plot_frames    = "./src/python/PlotGenerators/QuaternionRotation/python/quaternion_rotation_over_unit_sphere.py"

        # self.command_run_script = "source /home/craig/local/source_code/python/sine_wave/venv/bin/activate && " + \
        #                           "python3 " + \
        #                           "./src/python/PlotGenerators/QuaternionRotation/python/quaternion_rotation_over_unit_sphere.py "

        self.command_generate_plot_frames = "source /home/craig/local/source_code/python/sine_wave/venv/bin/activate && " + \
                                            "python3 " + \
                                            self.file_generate_plot_frames + " "

        # Arg 1  : Operate in standalone mode.
        # Arg 2  : Operate in verbose mode.
        # Arg 3  : Operation type.
        # Arg 4  : Vector x value.
        # Arg 5  : Vector y value.
        # Arg 6  : Vector z value.
        # Arg 7  : Angle of rotation.
        # Arg 8  : Axis of rotation x value.
        # Arg 9  : Axis of rotation y value.
        # Arg 10 : Axis of rotation z value.

        self.arguments_generate_plot_frames = "False False rotation 0.577350 0.577350 0.577350 720 1 0 0"


settings_scripts = Settings_Scripts()