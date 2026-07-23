# Certificate Generator

Sprint 1 reads names from `assets/names.docx` and generates safe PDF filenames.

## Filename rules

- A unique surname becomes `Surname.pdf`.
- A repeated surname becomes `Surname - First.pdf` for every person sharing it.
- An exact filename collision receives `(2)`, `(3)`, and so on.
- Compound surnames at the end, including `De Jesus`, `Dela Torre`, and `De Los Santos`, are preserved.

## Run Sprint 1

Open the project folder in Visual Studio Code, open a terminal, and run:

```powershell
py -m pip install -r requirements.txt
py generate.py
```

This version only previews filenames. It does not modify the PowerPoint or create PDFs yet.
