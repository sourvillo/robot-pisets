# Робот-Писец / Robot Pisets

**Turn plain text into the paths a pen would draw.** This offline prototype converts handwritten Cyrillic glyphs into an A4 SVG preview or an XY-only G-code trace for a simulator. The released renderer requires only Python 3.10+ and does not record, transmit, or print anything.

![Synthetic handwritten Russian sample](examples/hello.svg)

## Quick start

```sh
python3 robot_pisets.py examples/hello.txt hello.svg
python3 robot_pisets.py examples/hello.txt hello.gcode
python3 -m unittest discover -s tests -v
```

Open the SVG in a browser. For your own text, pass a UTF-8 file. Insert line breaks yourself to fit one A4 page. The hand-drawn glyph set is finite; the command stops on an unsupported symbol instead of dropping it. Stroke boundaries are preserved. The G-code reverses the preview's vertical axis to use a bottom-left origin.

**The G-code is for simulation only.** It has no real pen-lift commands, homing, travel limits, or machine calibration. Do not send it to a plotter. In the simulator, comments mark pen lifts and `G0` marks travel between strokes.

The original private prototype also included a macOS interface and an AirPrint bridge. Neither is part of this package; no printer, server, account, local configuration, or personal sample is bundled.

## По-русски

Из текста получается не картинка шрифта, а последовательность штрихов пера. SVG можно открыть в браузере, а G-code использовать **только в симуляторе**. Кириллица рисуется по геометрии букв, без скачивания шрифтов. Для первого запуска попробуйте готовый пример выше.

## License

Original project files: [MIT](LICENSE). Dependencies retain their own licenses.
