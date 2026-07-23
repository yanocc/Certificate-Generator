import shutil
import subprocess
from pathlib import Path


COMMON_LIBREOFFICE_PATHS = (
    Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
    Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
)


def find_libreoffice() -> Path:
    """
    Find the LibreOffice command-line executable.

    It first checks the system PATH, then checks common Windows
    installation directories.
    """
    commands = ("soffice", "libreoffice")

    for command in commands:
        executable = shutil.which(command)

        if executable:
            return Path(executable)

    for executable_path in COMMON_LIBREOFFICE_PATHS:
        if executable_path.exists():
            return executable_path

    raise FileNotFoundError(
        "LibreOffice could not be found.\n\n"
        "Install LibreOffice, then try again.\n"
        "Expected installation path:\n"
        r"C:\Program Files\LibreOffice\program\soffice.exe"
    )


def convert_pptx_to_pdf(
    pptx_file: Path,
    output_directory: Path,
    timeout_seconds: int = 120,
) -> Path:
    """
    Convert one PowerPoint file to PDF using LibreOffice.

    Returns:
        The path of the generated PDF.
    """
    if not pptx_file.exists():
        raise FileNotFoundError(
            f"Temporary PowerPoint file not found: {pptx_file}"
        )

    output_directory.mkdir(parents=True, exist_ok=True)

    libreoffice = find_libreoffice()

    command = [
        str(libreoffice),
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_directory),
        str(pptx_file),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise TimeoutError(
            f"LibreOffice conversion timed out after "
            f"{timeout_seconds} seconds."
        ) from error

    generated_pdf = output_directory / f"{pptx_file.stem}.pdf"

    if result.returncode != 0:
        error_message = result.stderr.strip() or result.stdout.strip()

        raise RuntimeError(
            "LibreOffice failed to convert the PowerPoint file.\n\n"
            f"Command: {' '.join(command)}\n"
            f"Exit code: {result.returncode}\n"
            f"Details: {error_message or 'No details were provided.'}"
        )

    if not generated_pdf.exists():
        converter_output = result.stdout.strip() or result.stderr.strip()

        raise RuntimeError(
            "LibreOffice finished without creating the expected PDF.\n\n"
            f"Expected file: {generated_pdf}\n"
            f"LibreOffice output: "
            f"{converter_output or 'No output was provided.'}"
        )

    return generated_pdf