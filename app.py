"""Streamlit Community Cloud entry point for the packaged fictional demo."""
from pathlib import Path
import hashlib
import os
import runpy
import stat
import sys
import tempfile
from zipfile import ZipFile

import streamlit as st

SOURCE_ZIP = Path(__file__).resolve().with_name("demo_source.zip")


@st.cache_resource(show_spinner=False)
def unpack_bundle(zip_path: str, fingerprint: str) -> Path:
    target = Path(tempfile.mkdtemp(prefix="prescription-auditor-demo-"))
    with ZipFile(zip_path) as archive:
        entries = archive.infolist()
        if sum(e.file_size for e in entries) > 10_000_000 or len(entries) > 150:
            raise ValueError("Unexpected demo bundle size")
        for entry in entries:
            relative = Path(entry.filename)
            if (relative.is_absolute() or ".." in relative.parts or "\\" in entry.filename
                    or not relative.parts or relative.parts[0] != "AI_Prescription_Auditor"
                    or stat.S_ISLNK(entry.external_attr >> 16)):
                raise ValueError("Unexpected file in the demo bundle")
        archive.extractall(target)
    return target / "AI_Prescription_Auditor"


# This hosted entry point cannot be switched into the local patient-entry mode.
os.environ["AUDITOR_MODE"] = "demo"
source = unpack_bundle(str(SOURCE_ZIP), hashlib.sha256(SOURCE_ZIP.read_bytes()).hexdigest())
if str(source) not in sys.path:
    sys.path.insert(0, str(source))
runpy.run_path(str(source / "app.py"), run_name="__main__")
