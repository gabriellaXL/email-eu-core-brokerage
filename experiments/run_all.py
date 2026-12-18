import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import base, homophily, community, brokers, compare
if __name__=='__main__':
    base.audit()
    homophily.run()
    community.run()
    compare.run(brokers.run())
    import ego
    ego.run()
