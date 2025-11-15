class ID_Card_Error(Exception):
    def __init__(self, message,flag):
        super().__init__(message)
        self.flag = flag

