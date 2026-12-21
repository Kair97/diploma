"""Converts thesis/output/Thesis.docx to Thesis.pdf with LibreOffice, filling in the table of contents.

Must be run with the Python interpreter that ships with LibreOffice, e.g.
    "C:\\Program Files\\LibreOffice\\program\\python.exe" thesis/make_pdf.py
(Microsoft Word users do not need this script: open the .docx, let Word update the fields, and export to PDF.)
"""
import os
import sys

import officehelper
import uno
from com.sun.star.beans import PropertyValue


def prop(name, value):
    p = PropertyValue()
    p.Name, p.Value = name, value
    return p


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "output")
    src = uno.systemPathToFileUrl(os.path.join(out, "Thesis.docx"))
    dst = uno.systemPathToFileUrl(os.path.join(out, "Thesis.pdf"))
    ctx = officehelper.bootstrap()
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    doc = desktop.loadComponentFromURL(src, "_blank", 0, (prop("Hidden", True),))
    try:
        indexes = doc.getDocumentIndexes()
        for i in range(indexes.getCount()):
            indexes.getByIndex(i).update()
        doc.refresh()
        for i in range(indexes.getCount()):  # second pass: page numbers may shift after the first update
            indexes.getByIndex(i).update()
        pages = doc.getCurrentController().getPropertyValue("PageCount")
        doc.storeToURL(dst, (prop("FilterName", "writer_pdf_Export"),))
        print("indexes updated:", indexes.getCount(), "pages:", pages)
        for page in sys.argv[2:]:  # optional: single pages as separate PDFs (for visual checks)
            data = uno.Any("[]com.sun.star.beans.PropertyValue", (prop("PageRange", page),))
            one = uno.systemPathToFileUrl(os.path.join(out, "preview", f"p{page}.pdf"))
            doc.storeToURL(one, (prop("FilterName", "writer_pdf_Export"), prop("FilterData", data)))
        # page on which every top-level heading starts (for checking the page budget)
        cursor = doc.getText().createTextCursor()
        view = doc.getCurrentController().getViewCursor()
        enum = doc.getText().createEnumeration()
        while enum.hasMoreElements():
            par = enum.nextElement()
            if par.supportsService("com.sun.star.text.Paragraph") and par.ParaStyleName in ("Heading 1",):
                view.gotoRange(par.getStart(), False)
                print(f"  p.{view.getPage():>3}  {par.getString()[:70]}")
    finally:
        doc.close(True)
        desktop.terminate()


if __name__ == "__main__":
    main()
