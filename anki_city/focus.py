import ctypes

dll = ctypes.windll.user32

#every second the add is on running we need to check which window the user is currently in to identify if they are compliying to the deep focus rules
def get_front_window_title():
    handle = dll.GetForegroundWindow()

    if handle != 0:
        buffer = ctypes.create_unicode_buffer(512)
        dll.GetWindowTextW(handle, buffer, 512) 
        return buffer.value
    else:
        return ""