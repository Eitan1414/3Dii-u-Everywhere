#!/usr/bin/env python3
# Run from native-link-objects; GCC/G++ >= 14 and static libc/zlib development
# libraries are required. Shared-library paths can be used by editing links.json.
import json,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
for name,args in json.loads((root/'links.json').read_text()).items():
 subprocess.run([sys.argv[1] if len(sys.argv)>1 else 'g++',*args,'-o',name],cwd=root,check=True)
