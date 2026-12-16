# Regenerate (from the repo root):
#   bash docs/assets/src/regenerate.sh
# Requires vhs 2.0.1, ttyd 1.7.7, ffmpeg, and Geist Mono on the fontconfig
# path. The summary command uses only the Python standard library and reads
# results/; it does not download the dataset.
# FontSize 26 at this width is an 80-column terminal under vhs 2.0.1
# (default letter spacing 1).
Output "docs/assets/summary.gif"

Set Shell "bash"
Set FontFamily "Geist Mono"
Set FontSize 26
Set Width 1380
Set Height 1180
Set Padding 36
Set Framerate 20
Set TypingSpeed 70ms
Set CursorBlink false
Set WindowBar "Colorful"
Set WindowBarSize 44
Set Theme { "name": "mad-science-light", "background": "#f7f9fa", "foreground": "#1b2a31", "cursor": "#0d7480", "selection": "#d6e6e8", "black": "#1b2a31", "red": "#9a3412", "green": "#0d7480", "yellow": "#8a5a00", "blue": "#0d7480", "magenta": "#556870", "cyan": "#0d7480", "white": "#556870", "brightBlack": "#556870", "brightRed": "#9a3412", "brightGreen": "#0d7480", "brightYellow": "#8a5a00", "brightBlue": "#0d7480", "brightMagenta": "#556870", "brightCyan": "#0d7480", "brightWhite": "#1b2a31" }

Hide
Type "export PS1='$ ' COLUMNS=80 VIRTUAL_ENV_DISABLE_PROMPT=1"
Enter
Type "cd examples/parkinsons-group-leakage"
Enter
Type "clear"
Enter
Show

Sleep 800ms
Type "python run_experiment.py --summary-only"
Sleep 500ms
Enter
Sleep 3.5s
