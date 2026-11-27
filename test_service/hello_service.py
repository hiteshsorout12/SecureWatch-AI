import win32serviceutil
import win32service
import win32event
import servicemanager
import time


class HelloService(win32serviceutil.ServiceFramework):

    _svc_name_ = "HelloPythonService"

    _svc_display_name_ = "Hello Python Service"

    _svc_description_ = "Simple test service"

    def __init__(self, args):

        super().__init__(args)

        self.stop_event = win32event.CreateEvent(
            None,
            0,
            0,
            None
        )

        self.running = True

    def SvcStop(self):

        self.ReportServiceStatus(
            win32service.SERVICE_STOP_PENDING
        )

        self.running = False

        win32event.SetEvent(
            self.stop_event
        )

    def SvcDoRun(self):

        servicemanager.LogInfoMsg(
            "Hello Service Started"
        )

        self.ReportServiceStatus(
            win32service.SERVICE_RUNNING
        )

        while self.running:

            time.sleep(1)


if __name__ == "__main__":

    win32serviceutil.HandleCommandLine(
        HelloService
    )