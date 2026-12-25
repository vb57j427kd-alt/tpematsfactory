import subprocess, sys
cmds=[['python','-m','py_compile','generate.py'],['python','generate.py'],['python','..\\tools\\sweep_orphans.py']]
for c in cmds:
    print('RUN', ' '.join(c))
    p=subprocess.run(c)
    print('EXIT',p.returncode)
    if p.returncode:
        sys.exit(p.returncode)
