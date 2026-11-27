import subprocess

TASKS = [

    "SecureWatch Dashboard",

    "SecureWatch Tracker",

    "SecureWatch Detector"

]


def enable_startup():

    for task in TASKS:

        subprocess.run(

            [

                "schtasks",

                "/Change",

                "/TN",

                task,

                "/ENABLE"

            ]

        )

    return True


def disable_startup():

    for task in TASKS:

        subprocess.run(

            [

                "schtasks",

                "/Change",

                "/TN",

                task,

                "/DISABLE"

            ]

        )

    return True