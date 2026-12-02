"""نرمالسازی فارسی. نسخه: 1"""
import re
import unicodedata

from .common import BaseNormalizer, collapse_ws, strip_bidi

# ي عربی/ى مقصوره → ی ؛ ك عربی → ک ؛ ۀ و ة → ه
_AR2FA = str.maketrans({"ي": "ی", "ى": "ی", "ك": "ک", "ۀ": "ه", "ة": "ه"})
# اعراب، تنوین، شدّه، سکون، الف مقصورهٔ بالا، کشیده
_HARAKAT = re.compile(r"[\u064b-\u0652\u0670\u0640]")
_ALEF = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
_ZWNJ = "\u200c"


class PersianNormalizer(BaseNormalizer):
    lang = "fa"

    def display(self, s: str) -> str:
        s = unicodedata.normalize("NFC", s)
        s = strip_bidi(s)
        s = _HARAKAT.sub("", s)
        s = s.translate(_AR2FA)
        s = s.replace(_ZWNJ, _ZWNJ)  # ZWNJ در نمایش حفظ میشود
        return collapse_ws(s)

    def search(self, s: str) -> str:
        s = self.display(s)
        s = s.translate(_ALEF)
        s = s.translate(_DIGITS)
        s = s.replace(_ZWNJ, " ")
        return collapse_ws(s)
