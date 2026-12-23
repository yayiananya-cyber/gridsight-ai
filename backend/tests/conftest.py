import os,tempfile
from pathlib import Path
_test_dir=tempfile.TemporaryDirectory()
os.environ["GRIDSIGHT_DATABASE_URL"]="sqlite:///"+str(Path(_test_dir.name)/"test.db").replace("\\","/")
os.environ["GRIDSIGHT_DATA_DIR"]=str(Path(_test_dir.name)/"images")

