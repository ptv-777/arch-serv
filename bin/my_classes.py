# my_classes.py

import re
from pathlib import Path
from typing import List
from my_function import fFileHash

class FileValidator:
    PATTERNS = {
        'validFIO': r'^[А-Яа-яЁё ]+ \([МЖ-], \d{4}\.\d{2}\.\d{2}\)$',
        'validStudyDate': r'(\d{4}\.\d{2}\.\d{2})$',
        'validStudyNum': r'^(\d+|-)$',
        'validStudyType': r'[\s\S]+',
        'validFileName': r'^IMG_\d{5}\.dcm$'
    }

    def __init__(self, relative_path: str):
        path_parts = list(Path(relative_path).parts)
        self.validFIO: bool = False
        self.validStudyDate: bool = False
        self.validStudyNum: bool = False
        self.validStudyType: bool = False
        self.validFileName: bool = False
        self._validate_components(path_parts)

    def _validate_components(self, components: List[str]):
        properties = ['validFIO', 'validStudyDate', 'validStudyNum', 'validStudyType', 'validFileName']
        for i, prop_name in enumerate(properties):
            if i < len(components):
                component = components[i]
                if prop_name == 'validStudyType':
                    setattr(self, prop_name, bool(component.strip()))
                else:
                    match = re.fullmatch(self.PATTERNS[prop_name], component)
                    setattr(self, prop_name, match is not None)
            else:
                setattr(self, prop_name, False)

    def __repr__(self):
        return (f"PathValidator(validFIO={self.validFIO}, validStudyDate={self.validStudyDate}, "
                f"validStudyNum={self.validStudyNum}, validStudyType={self.validStudyType}, "
                f"validFileName={self.validFileName})")

    def all_valid(self) -> bool:
        return all([
            self.validFIO,
            self.validStudyDate,
            self.validStudyNum,
            self.validStudyType,
            self.validFileName
        ])