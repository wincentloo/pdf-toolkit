# Test report — PDF Toolkit MVP 0.1.0

Executed locally with Python unittest.

| Test | Result |
|---|---|
| Merge two PDFs and verify 3 output pages | PASS |
| Extract selected page and verify output | PASS |
| Parse page numbers/ranges and reject invalid pages | PASS |
| Optimise content streams and verify output PDF opens | PASS |
| Convert PNG image to PDF and verify output | PASS |

Command:

```powershell
python -m unittest discover -s tests -v
```

Result: 5 tests passed.

Not covered by automated tests: Windows packaging, Windows 10/11 visual rendering, very large PDFs, malformed PDFs, password-protected files, colour profiles, and image-heavy compression effectiveness. Perform manual Windows acceptance testing before commercial distribution.
