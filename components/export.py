
"""
Export Component

Handles exporting a generated Matplotlib
chart as a PNG or PDF file.
"""

from io import BytesIO


class ExportError(Exception):
    """Error raised when a chart cannot be exported."""
    pass


def export_chart(figure, file_format):
    """
    Convert a Matplotlib figure into a
    downloadable PNG or PDF file.
    """

    if figure is None:
        raise ExportError(
            "There is no chart available to export."
        )

    file_format = file_format.lower()

    if file_format not in ["png", "pdf"]:
        raise ExportError(
            "Unsupported export format. "
            "Please select PNG or PDF."
        )

    try:
        buffer = BytesIO()

        figure.savefig(
            buffer,
            format=file_format,
            dpi=300,
            bbox_inches="tight",
            facecolor="white"
        )

        buffer.seek(0)

        return buffer.getvalue()

    except Exception as error:
        raise ExportError(
            "Unable to export the chart."
        ) from error
