
import PySimpleGUI as sg
import threading
import os
from pathlib import Path
from converter import convert_jar

def run_conversion(jar_path, out_folder, target_version, max_placeholders, window):
    try:
        out_zip, report = convert_jar(Path(jar_path), Path(out_folder), target_version=target_version, max_placeholders=int(max_placeholders))
        window.write_event_value('-DONE-', (str(out_zip), report))
    except Exception as e:
        window.write_event_value('-ERROR-', str(e))

layout = [
    [sg.Text('Java → Bedrock Converter (Windows)'), sg.Text('', key='-STATUS-')],
    [sg.Text('Mod (.jar):'), sg.Input(key='-JAR-'), sg.FileBrowse(file_types=(("Java JAR","*.jar"),))],
    [sg.Text('Output folder:'), sg.Input(key='-OUT-'), sg.FolderBrowse()],
    [sg.Text('Target Bedrock version:'), sg.Combo(['1.14.0','1.16.0','1.18.12','1.20.81'], default_value='1.14.0', key='-VER-')],
    [sg.Text('Max placeholders:'), sg.Input('60', size=(6,1), key='-MAX-'), sg.Checkbox('Create spawn eggs', default=True, key='-EGGS-')],
    [sg.Button('Convert', key='-CONVERT-'), sg.Button('Open Output', key='-OPEN-'), sg.Button('Exit')],
    [sg.Multiline('', size=(80,20), key='-LOG-')]
]

window = sg.Window('Java→Bedrock Converter', layout)

while True:
    event, values = window.read()
    if event in (sg.WIN_CLOSED, 'Exit'):
        break
    if event == '-CONVERT-':
        jar = values['-JAR-']
        out = values['-OUT-'] or os.path.join(os.getcwd(), 'output')
        ver = values['-VER-']
        maxp = values['-MAX-']
        if not jar:
            sg.popup_error('Please choose a .jar file first')
            continue
        window['-LOG-'].update('Starting conversion...\n')
        threading.Thread(target=run_conversion, args=(jar,out,ver,maxp,window), daemon=True).start()
    if event == '-OPEN-':
        out = values['-OUT-'] or os.path.join(os.getcwd(), 'output')
        try:
            os.startfile(out)
        except Exception as e:
            sg.popup_error('Cannot open folder: ' + str(e))
    if event == '-DONE-':
        out_zip, report = values['-DONE-']
        window['-LOG-'].update(window['-LOG-'].get() + f"Done. Output: {out_zip}\nReport:\n{report}\n")
        sg.popup('Conversion complete', f'Output: {out_zip}')
    if event == '-ERROR-':
        window['-LOG-'].update(window['-LOG-'].get() + 'Error: ' + values['-ERROR-'] + '\n')
        sg.popup_error('Error during conversion', values['-ERROR-'])

window.close()
