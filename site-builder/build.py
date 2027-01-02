"""Build the public pages.

    pip install beautifulsoup4
    python site-builder/build.py

Reads the words, tables and pictures in source/, and the numbers in data/.
Writes the pages at the root, methods/, methods-food/ and methods-nrm/, and the made files in assets/site/.
Edit source/, never the built pages. Running it twice gives the same files.
"""
import contextlib,io,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
# The parts share one set of names, and run in this order.
from modes import turn,turn_page,write_modes
for part in('food_parts','pattern','food','mcp','words','nrm_themes','at_risk','pages','plan','overview','shell','films','write','document'):
    path=f'{HERE}/{part}.py'
    with contextlib.redirect_stdout(io.StringIO() if part!='write' else sys.stdout):
        exec(compile(open(path,encoding='utf-8').read(),path,'exec'))
