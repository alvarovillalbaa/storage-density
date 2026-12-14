"""Run the first complete matrix with corrected source admission."""
import runpy

import record


if __name__ == '__main__':
    runpy.run_path(str(record.SCIENCE/'run.py'), run_name='__main__')
