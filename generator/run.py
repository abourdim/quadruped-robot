import sys, runpy
variant, script = sys.argv[1], sys.argv[2]
sys.path.insert(0, variant)
sys.argv = [script] + sys.argv[3:]
runpy.run_path(script, run_name='__main__')
