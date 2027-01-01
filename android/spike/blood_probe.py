"""Throwaway: what a Blood library does when the app's Python calls it."""
import ctypes
import json
import os
import platform


def run():
    """Each finding on a line of the log that begins BLOOD-PROBE."""
    def say(what, value):
        print(f'BLOOD-PROBE {what}: {value}', flush=True)

    say('machine', f'{platform.machine()} python {platform.python_version()}')
    library = ctypes.CDLL(os.environ.get('BLOOD_PROBE', 'libbgc_probe.so'))
    size = ctypes.c_size_t
    ask, trap = library.bgc_probe, library.bgc_probe_trap
    ask.argtypes = [ctypes.c_char_p, size, ctypes.c_char_p, size]
    ask.restype = ctypes.c_uint64
    trap.argtypes, trap.restype = [ctypes.c_uint64], ctypes.c_uint64
    message = library.blood_last_trap_msg
    message.restype = ctypes.c_char_p

    def asked(text):
        needed = ask(text, len(text), None, 0)
        out = ctypes.create_string_buffer(needed)
        ask(text, len(text), out, needed)
        return json.loads(out.raw)

    say('answer', asked(b'int main(void)\n{\n}'))
    say('trap', f'{trap(0)} code {library.blood_last_trap_code()} '
                f'{message().decode()}')
    say('after the trap', f'{trap(2)} {asked(b"still here")}')
    say('done', 'ok')


if __name__ == '__main__':
    run()
