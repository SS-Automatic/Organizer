
import PyInstaller.__main__
import os


script_path = os.path.join(os.path.dirname(__file__), "Organizer.py")
icon_path = os.path.join(os.path.dirname(__file__), "icon.ico")  


args = [
    script_path,
    "--onefile",  
    "--console",  
    "--name=ManualSorter",  
    "--icon=" + icon_path,  
    "--add-data=Структура.txt;.",    
    "--hidden-import=os",
    "--hidden-import=shutil",
    "--hidden-import=re",
    "--hidden-import=sys",
    "--hidden-import=io",
    "--hidden-import=datetime",
]

PyInstaller.__main__.run(args)