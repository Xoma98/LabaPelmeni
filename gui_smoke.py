"""Смоук-тест GUI: создаём окно без mainloop, дёргаем логику, снимаем скриншот.

Запуск: python gui_smoke.py [путь_к_png]
"""

import sys

import tkinter as tk

from gui import App


def main() -> int:
    png = sys.argv[1] if len(sys.argv) > 1 else "gui_screenshot.png"

    root = tk.Tk()
    root.geometry("600x680+80+40")
    app = App(root)
    root.update()

    # дефолтный прогон уже сделан в конструкторе — проверим значения
    assert app.result_labels["n_pa"].cget("text") == "1 шт", app.result_labels["n_pa"].cget("text")
    assert app.result_labels["P_tlp"].cget("text") == "0.125 т/ч"
    def note_text() -> str:
        return "\n".join(w.cget("text") for w in app.note_frame.winfo_children())

    assert "Запас" in note_text()

    # вводим мусор — должны получить сообщение, а не трейсбек
    errors = []
    import tkinter.messagebox as mb
    mb.showerror = lambda title, msg: errors.append((title, msg))

    app.vars["Q_sut"].set("abc")
    app.calculate()
    assert errors, "ошибка ввода не была поймана"

    app.vars["Q_sut"].set("40")
    app.calculate()
    assert app.result_labels["n_pa"].cget("text") == "5 шт", app.result_labels["n_pa"].cget("text")
    assert "⚠" in note_text()

    # возвращаем дефолт для скриншота
    app.reset()
    root.update()
    root.update_idletasks()

    # снимаем окно через системный PrintWindow (Windows)
    try:
        import ctypes
        from ctypes import wintypes

        user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
        hwnd = int(root.wm_frame(), 16)
        rect = wintypes.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w, h = rect.right - rect.left, rect.bottom - rect.top

        hdc = user32.GetWindowDC(hwnd)
        memdc = gdi32.CreateCompatibleDC(hdc)
        bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
        gdi32.SelectObject(memdc, bmp)
        user32.PrintWindow(hwnd, memdc, 2)

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [
                ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD),
            ]

        bi = BITMAPINFOHEADER()
        bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bi.biWidth, bi.biHeight = w, -h
        bi.biPlanes, bi.biBitCount = 1, 32
        buf = ctypes.create_string_buffer(w * h * 4)
        gdi32.GetDIBits(memdc, bmp, 0, h, buf, ctypes.byref(bi), 0)

        from PIL import Image

        img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
        img.save(png)
        print(f"screenshot saved: {png}")
        gdi32.DeleteObject(bmp)
        gdi32.DeleteDC(memdc)
        user32.ReleaseDC(hwnd, hdc)
    except Exception as e:  # скриншот — не критичен
        print(f"screenshot skipped: {e!r}")

    root.destroy()
    print("GUI smoke test OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
