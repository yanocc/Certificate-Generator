from datetime import datetime
from pathlib import Path
import time

from config import (
    LOGS_DIR,
    NAMES_FILE,
    OUTPUT_DIR,
    TEMPLATE_FILE,
    TEMP_DIR,
)
from src.filename_generator import generate_pdf_filenames
from src.pdf_generator import create_personalized_pdf
from src.word_reader import read_names


def ensure_directories() -> None:
    """Create all required project directories."""
    for directory in (OUTPUT_DIR, TEMP_DIR, LOGS_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def create_log_file() -> Path:
    """Create a uniquely named log file for the current run."""
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return LOGS_DIR / f"generation_{timestamp}.log"


def write_log(log_file: Path, message: str) -> None:
    """Append one message to the generation log."""
    with log_file.open("a", encoding="utf-8") as file_handle:
        file_handle.write(message + "\n")


def format_duration(seconds: float) -> str:
    """Convert elapsed seconds into HH:MM:SS format."""
    total_seconds = int(seconds)

    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    return f"{hours:02}:{minutes:02}:{seconds:02}"


def validate_required_files() -> None:
    """Check that the Word list and PDF template exist."""
    missing_files = []

    if not NAMES_FILE.exists():
        missing_files.append(str(NAMES_FILE))

    if not TEMPLATE_FILE.exists():
        missing_files.append(str(TEMPLATE_FILE))

    if missing_files:
        missing_text = "\n".join(f"- {path}" for path in missing_files)

        raise FileNotFoundError(
            "The following required files are missing:\n"
            f"{missing_text}"
        )


def main() -> None:
    ensure_directories()

    print()
    print("=" * 68)
    print("CERTIFICATE GENERATOR")
    print("=" * 68)

    try:
        validate_required_files()
    except FileNotFoundError as error:
        print()
        print("STARTUP ERROR")
        print("-" * 68)
        print(error)
        return

    print("\nReading recipient names...")

    try:
        names = read_names(NAMES_FILE)
        filenames = generate_pdf_filenames(names)
    except Exception as error:
        print()
        print("NAME PROCESSING FAILED")
        print("-" * 68)
        print(error)
        return

    if not names:
        print("No recipient names were found in names.docx.")
        return

    if len(names) != len(filenames):
        print(
            "Internal error: the number of generated filenames does not "
            "match the number of recipient names."
        )
        return

    total_recipients = len(names)
    log_file = create_log_file()

    write_log(log_file, "CERTIFICATE GENERATION LOG")
    write_log(log_file, "=" * 68)
    write_log(
        log_file,
        f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    )
    write_log(log_file, f"Recipients: {total_recipients}")
    write_log(log_file, f"Template: {TEMPLATE_FILE}")
    write_log(log_file, f"Names file: {NAMES_FILE}")
    write_log(log_file, "")

    print(f"OK: {total_recipients} recipients loaded")
    print(f"Template: {TEMPLATE_FILE.name}")
    print(f"Output:   {OUTPUT_DIR}")
    print()
    print("Generating certificates...")
    print("-" * 68)

    success_count = 0
    failure_count = 0
    failed_recipients: list[tuple[str, str]] = []

    start_time = time.perf_counter()

    for index, (recipient_name, pdf_filename) in enumerate(
        zip(names, filenames),
        start=1,
    ):
        output_file = OUTPUT_DIR / pdf_filename
        progress = f"[{index:03}/{total_recipients:03}]"

        try:
            if output_file.exists():
                output_file.unlink()

            create_personalized_pdf(
                template_file=TEMPLATE_FILE,
                output_file=output_file,
                recipient_name=recipient_name,
            )

            success_count += 1

            console_message = (
                f"{progress} OK  {pdf_filename}"
            )

            print(console_message)

            write_log(
                log_file,
                f"SUCCESS | {recipient_name} | {pdf_filename}",
            )

        except PermissionError:
            failure_count += 1

            error_message = (
                "The output PDF is open in another program. "
                "Close it and run the generator again."
            )

            failed_recipients.append(
                (recipient_name, error_message)
            )

            print(f"{progress} FAILED  {pdf_filename}")
            print(f"         {error_message}")

            write_log(
                log_file,
                f"FAILED | {recipient_name} | "
                f"{pdf_filename} | {error_message}",
            )

        except Exception as error:
            failure_count += 1
            error_message = str(error)

            failed_recipients.append(
                (recipient_name, error_message)
            )

            print(f"{progress} FAILED  {pdf_filename}")
            print(f"         {error_message}")

            write_log(
                log_file,
                f"FAILED | {recipient_name} | "
                f"{pdf_filename} | {error_message}",
            )

    elapsed_time = time.perf_counter() - start_time
    formatted_duration = format_duration(elapsed_time)

    write_log(log_file, "")
    write_log(log_file, "=" * 68)
    write_log(
        log_file,
        f"Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    )
    write_log(log_file, f"Successful: {success_count}")
    write_log(log_file, f"Failed: {failure_count}")
    write_log(log_file, f"Duration: {formatted_duration}")

    print()
    print("=" * 68)
    print("GENERATION COMPLETE")
    print("=" * 68)
    print(f"Recipients : {total_recipients}")
    print(f"Generated  : {success_count}")
    print(f"Failed     : {failure_count}")
    print(f"Time taken : {formatted_duration}")
    print(f"Output     : {OUTPUT_DIR}")
    print(f"Log file   : {log_file}")

    if failed_recipients:
        print()
        print("FAILED RECIPIENTS")
        print("-" * 68)

        for recipient_name, error_message in failed_recipients:
            print(f"- {recipient_name}")
            print(f"  {error_message}")

        print()
        print(
            "The successful certificates were kept. Fix the reported "
            "issues, then run the generator again."
        )
    else:
        print()
        print("All certificates were generated successfully.")


if __name__ == "__main__":
    main()