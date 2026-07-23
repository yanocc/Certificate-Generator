from pathlib import Path
from pptx.enum.text import MSO_AUTO_SIZE
from pptx import Presentation


def find_recipient_shapes(
    presentation: Presentation,
    placeholder_name: str,
) -> list[tuple[int, object]]:
    """
    Find all PowerPoint shapes whose Selection Pane name matches
    the configured recipient placeholder name.

    Returns:
        A list containing (slide_number, shape) tuples.
    """
    matches: list[tuple[int, object]] = []

    for slide_number, slide in enumerate(presentation.slides, start=1):
        for shape in slide.shapes:
            if shape.name.strip().casefold() == placeholder_name.casefold():
                matches.append((slide_number, shape))

    return matches


from pptx.enum.text import MSO_AUTO_SIZE


def replace_shape_text(shape: object, recipient_name: str) -> None:
    """
    Replace only the existing recipient-name run while keeping the
    original textbox position and dimensions fixed.
    """
    if not getattr(shape, "has_text_frame", False):
        raise ValueError(
            f'The shape "{shape.name}" does not contain editable text.'
        )

    text_frame = shape.text_frame

    if not text_frame.paragraphs:
        raise ValueError(
            f'The shape "{shape.name}" has no editable paragraph.'
        )

    first_paragraph = text_frame.paragraphs[0]

    if not first_paragraph.runs:
        raise ValueError(
            f'The shape "{shape.name}" has no editable text run.'
        )

    # Preserve the original shape size and position.
    original_left = shape.left
    original_top = shape.top
    original_width = shape.width
    original_height = shape.height

    # Replace only the characters in the existing formatted run.
    first_paragraph.runs[0].text = recipient_name

    # Prevent the textbox from resizing itself after the name changes.
    text_frame.auto_size = MSO_AUTO_SIZE.NONE

    # Restore the original geometry explicitly.
    shape.left = original_left
    shape.top = original_top
    shape.width = original_width
    shape.height = original_height


def create_personalized_presentation(
    template_file: Path,
    output_file: Path,
    recipient_name: str,
    placeholder_name: str = "RecipientName",
    expected_matches: int = 2,
) -> Path:
    """
    Create a personalized copy of the certificate presentation.

    The original template is never modified.
    """
    if not template_file.exists():
        raise FileNotFoundError(
            f"PowerPoint template not found: {template_file}"
        )

    presentation = Presentation(template_file)
    matches = find_recipient_shapes(presentation, placeholder_name)

    if len(matches) != expected_matches:
        found_details = []

        for slide_number, slide in enumerate(presentation.slides, start=1):
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False):
                    visible_text = shape.text.strip().replace("\n", " ")
                    if visible_text:
                        found_details.append(
                            f'Slide {slide_number}: '
                            f'"{shape.name}" → "{visible_text[:70]}"'
                        )

        details = "\n".join(found_details)

        raise ValueError(
            f'Expected {expected_matches} shapes named '
            f'"{placeholder_name}", but found {len(matches)}.\n\n'
            "Check the PowerPoint Selection Pane and rename the recipient "
            "textbox on both slides.\n\n"
            f"Editable text shapes found:\n{details}"
        )

    for slide_number, shape in matches:
        replace_shape_text(shape, recipient_name)
        print(
            f'  Slide {slide_number}: replaced "{placeholder_name}" '
            f'with "{recipient_name}"'
        )

    output_file.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(output_file)

    return output_file