
import re


def _is_heading(line: str) -> bool:
    """Heuristically identify common standalone PDF heading formats."""

    if len(line) > 80 or re.search(r"[.!?;]$", line):
        return False

    normalized = re.sub(
        r"^(?:section\s+\d+(?:\.\d+)*\s*[:.)-]?\s*|"
        r"\d+(?:\.\d+)*[.)]?\s+)",
        "",
        line,
        flags=re.IGNORECASE,
    )

    words = re.findall(r"[A-Za-z][A-Za-z'’&-]*", normalized)

    if not words or len(words) > 10:
        return False

    if normalized.isupper():
        return True

    if len(words) > 5:
        return False

    small_words = {"and", "or", "of", "the", "in", "for", "to", "&"}

    return all(
        word[0].isupper() or word.lower() in small_words
        for word in words
    )


def split_text_into_chunks(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[str]:
    """Split text into overlapping chunks while preserving section headings."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if overlap < 0:
        raise ValueError("overlap cannot be negative")

    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    text = text.strip()

    if not text:
        return []

    lines = [line.rstrip() for line in text.splitlines() if line.strip()]

    sections = []
    current_section = []

    for line in lines:
        if _is_heading(line) and current_section:
            sections.append("\n".join(current_section))
            current_section = [line]
        else:
            current_section.append(line)

    if current_section:
        sections.append("\n".join(current_section))

    chunks = []
    current_chunk = ""

    for section in sections:
        # Split long sections while repeating their heading in every chunk.
        if len(section) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            first_line, separator, remaining_text = section.partition("\n")

            if separator and _is_heading(first_line):
                heading = first_line
                body = remaining_text
                prefix = heading + "\n"
            else:
                body = section
                prefix = ""

            body_chunk_size = chunk_size - len(prefix)

            if body_chunk_size <= 0:
                prefix = ""
                body = section
                body_chunk_size = chunk_size

            # Keep complete bullet-list items together when splitting.
            body_lines = body.splitlines()
            is_bullet_list = any(
                line.lstrip().startswith(("-", "*", "•"))
                or re.match(r"^\d+[.)]\s+", line.lstrip())
                for line in body_lines
            )

            if is_bullet_list and all(
                len(line) <= body_chunk_size for line in body_lines
            ):
                current_lines = []

                for line in body_lines:
                    candidate = "\n".join(current_lines + [line])

                    if current_lines and len(candidate) > body_chunk_size:
                        chunks.append(prefix + "\n".join(current_lines))

                        # Retain complete previous lines within the overlap.
                        overlap_lines = []
                        overlap_length = 0

                        for previous_line in reversed(current_lines):
                            extra = len(previous_line) + (
                                1 if overlap_lines else 0
                            )

                            if overlap_length + extra > overlap:
                                break

                            overlap_lines.insert(0, previous_line)
                            overlap_length += extra

                        current_lines = overlap_lines

                        if (
                            current_lines
                            and len("\n".join(current_lines + [line]))
                            > body_chunk_size
                        ):
                            current_lines = []

                    current_lines.append(line)

                if current_lines:
                    chunks.append(prefix + "\n".join(current_lines))

                continue

            start = 0

            while start < len(body):
                end = min(start + body_chunk_size, len(body))

                if end < len(body):
                    boundary = body.rfind(" ", start, end)
                    if boundary > start:
                        end = boundary

                piece = body[start:end].strip()

                if piece:
                    chunks.append(prefix + piece)

                if end >= len(body):
                    break

                start = max(start + 1, end - overlap)

                while start < len(body) and not body[start].isspace():
                    start += 1

                while start < len(body) and body[start].isspace():
                    start += 1

            continue

        if current_chunk:
            chunks.append(current_chunk)
            current_chunk = ""

        chunks.append(section)

    if current_chunk:
        chunks.append(current_chunk)

    return chunks
