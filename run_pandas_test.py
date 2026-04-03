import sys, time
print('sys.version:', sys.version)
start=time.time()
try:
    import pandas as pd
    print('pandas', pd.__version__, 'loaded in', time.time()-start)
except Exception as e:
    print('IMPORT ERROR:', type(e).__name__, e)
    import traceback
    traceback.print_exc()
    print('elapsed', time.time()-start)
    raise
