# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import json
from datetime import datetime
from io import BytesIO

import qrcode
from jinja2.filters import do_filesizeformat

from .extras import is_nested_type
from .models import File
from .schemas import FileSchema
from .schemas import RecordSchema
from kadi.lib.format import pretty_type_name
from kadi.lib.pdf import PDF
from kadi.lib.web import url_for


class RecordPDF(PDF):
    """Record PDF generation class.

    :param record: The record to generate a PDF from.
    """

    def __init__(self, record):
        self.record = record
        super().__init__(title=self.record.title)

        self.render_header_section()
        self.render_basic_metadata()
        self.render_extras()
        self.render_file_list()

    def render_header_section(self):
        """Render the header section of the record.

        The header sections contains the title, identifier and type of the record in the
        top left and a QR code pointing to the record in the top right, including a link
        pointing to the same location.
        """

        # Top right content.
        image_size = 20
        view_record_url = url_for(
            "records.view_record", id=self.record.id, _external=True
        )
        image = qrcode.make(view_record_url)

        cursor_y = self.get_y() - 2
        self.image(
            image.get_image(),
            self.w - self.r_margin - image_size,
            cursor_y,
            image_size,
            image_size,
            link=view_record_url,
        )
        self.rect(self.w - self.r_margin - image_size, cursor_y, image_size, image_size)

        # Top left content.
        cell_width = self.epw * 0.85

        self.set_text_color(r=0, g=0, b=0)
        self.set_font(style="B", size=15)
        self.truncated_cell(cell_width, txt=self.record.title)
        self.set_font(style="", size=13)
        self.ln(6)

        self.truncated_cell(cell_width, txt=f"@{self.record.identifier}")
        self.ln(11)

        self.set_font(style="B", size=11)
        self.truncated_cell(cell_width, txt=f"Type: {self.record.type or '-'}")
        self.set_font(style="")
        self.ln(10)

    def render_basic_metadata(self):
        """Render the basic metadata of the record."""
        line_height = 5

        self.set_text_color(r=0, g=0, b=0)
        self.set_font(style="", size=11)

        # Description.
        if self.record.description:
            self.write(line_height, txt=self.record.description)
        else:
            self.set_font(style="I")
            self.write(line_height, txt="No description.")
            self.set_font(style="")

        self.ln(13)

        # Creator.
        displayname = self.record.creator.identity.displayname

        self.write(line_height, "Created by")
        self.set_font(style="B")
        self.write(line_height, f" {displayname}")
        self.set_font(style="")
        self.link(
            self.get_x() - self.get_string_width(displayname),
            self.get_y(),
            self.get_string_width(displayname),
            line_height,
            link=url_for(
                "accounts.view_user", id=self.record.creator.id, _external=True
            ),
        )

        # Creation date.
        self.ln(line_height + 1)
        self.write(
            line_height, txt=f"Created at {self.format_date(self.record.created_at)}"
        )
        self.section(top=line_height * 2, bottom=line_height)

        # License and tags.
        if self.record.license or self.record.tags.count() > 0:
            if self.record.license:
                title = self.record.license.title

                self.set_font(style="B")
                self.write(line_height, "License: ")
                self.set_font(style="")
                self.write(line_height, title)
                self.link(
                    self.get_x() - self.get_string_width(title),
                    self.get_y(),
                    self.get_string_width(title),
                    line_height,
                    link=self.record.license.url,
                )
                self.ln(line_height)

            if self.record.tags.count() > 0:
                self.ln(1)
                self.set_font(style="B")
                self.write(line_height, "Tags: ")
                self.set_font(style="")
                self.write(
                    line_height, "; ".join([tag.name for tag in self.record.tags])
                )
                self.ln(line_height)

            self.section(top=line_height, bottom=line_height)

    def render_extras(self):
        """Render the extra metadata of the record."""
        self.set_draw_color(r=200, g=200, b=200)
        self.set_text_color(r=0, g=0, b=0)
        self.set_font(size=11, style="B")

        self.write(5, "Extra metadata")
        self.set_font(style="")
        self.ln(10)

        if self.record.extras:
            self._render_extras(self.record.extras)
        else:
            self.set_font(style="I")
            self.write(5, txt="No extras.")
            self.set_font(style="")
            self.ln(3)

        self.section(top=7, bottom=5)

    def _render_extras(self, extras, depth=0):
        for index, extra in enumerate(extras):
            if is_nested_type(extra["type"]):
                self._render_extra(index, extra, depth)
                self._render_extras(extra["value"], depth=depth + 1)
            else:
                self._render_extra(index, extra, depth)

    def _get_num_nested_values(self, extra):
        num = 1

        for _extra in extra["value"]:
            if is_nested_type(_extra["type"]):
                num += self._get_num_nested_values(_extra)
            else:
                num += 1

        return num

    def _render_extra(self, index, extra, depth):
        cell_height = 8
        margin_left = 5 * depth
        column_width = (self.epw - margin_left) / 10

        if depth % 2 == 1:
            self.set_fill_color(r=245, g=245, b=245)
        else:
            self.set_fill_color(r=256, g=256, b=256)

        self.set_x(self.get_x() + margin_left)
        cursor_x = self.get_x()

        if is_nested_type(extra["type"]):
            self.cell(
                self.epw - margin_left,
                h=self._get_num_nested_values(extra) * cell_height,
                border="LRTB",
                fill=True,
            )
            self.set_font(style="B")
            value_border = "LT"
        else:
            value_border = "LTB"

        self.set_x(cursor_x)

        cell_width = column_width * 5
        self.cell(
            cell_width,
            h=cell_height,
            border=value_border,
            fill=True,
            txt=self.truncate_string(extra.get("key", f"({index + 1})"), cell_width),
        )
        self.set_font(style="")

        if extra["type"] == "date":
            date_time = datetime.strptime(extra["value"], "%Y-%m-%dT%H:%M:%S+00:00")
            value = self.format_date(date_time)
        elif not is_nested_type(extra["type"]):
            value = str(extra["value"] if extra["value"] is not None else "-")
        else:
            value = ""

        if extra.get("unit"):
            value += f"  {extra['unit']}"

        cell_width = column_width * 4
        self.cell(
            cell_width,
            h=cell_height,
            border="TB",
            fill=True,
            txt=self.truncate_string(value, cell_width),
        )

        self.set_text_color(r=150, g=150, b=150)
        self.set_font(size=9)
        self.cell(
            column_width,
            h=cell_height,
            border="RTB",
            fill=True,
            align="R",
            txt=pretty_type_name(extra["type"]).capitalize(),
        )
        self.set_text_color(r=0, g=0, b=0)
        self.set_font(size=11)
        self.ln()

    def render_file_list(self):
        """Render the file list of the record."""
        self.set_text_color(r=0, g=0, b=0)
        self.set_font(size=11, style="B")

        self.write(5, "Files")
        self.set_font(style="")
        self.ln(10)

        if self.record.active_files.count() > 0:
            for file in self.record.active_files.order_by(File.created_at):
                width = self.epw * 0.85

                self.set_text_color(r=0, g=0, b=0)
                self.set_font(size=11)
                self.cell(
                    width,
                    txt=self.truncate_string(file.name, width),
                    link=url_for(
                        "records.view_file",
                        record_id=self.record.id,
                        file_id=file.id,
                        _external=True,
                    ),
                )
                self.set_text_color(r=150, g=150, b=150)
                self.set_font(size=9)
                self.cell(self.epw * 0.15, txt=do_filesizeformat(file.size), align="R")
                self.ln(8)
        else:
            self.set_font(style="I")
            self.write(5, txt="No files.")
            self.set_font(style="")
            self.ln(10)


def get_export_data(record, export_type):
    """Export a record in a given format.

    :param record: The record to export.
    :param export_type: The export format, one of ``"dict"``, ``"json"`` ``"pdf"`` or
        ``"qr"``.
    :return: The exported record data, depending on the given export type, or ``None``
        if an unknown export type was given.
    """
    if export_type in ["dict", "json"]:
        schema = RecordSchema(exclude=["_actions", "_links", "creator._links"])
        data = schema.dump(record)

        schema = FileSchema(many=True, exclude=["_actions", "_links", "creator._links"])
        data["files"] = schema.dump(
            record.active_files.order_by(File.last_modified.desc())
        )

        if export_type == "json":
            return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)

        return data

    if export_type == "qr":
        image = qrcode.make(
            url_for("records.view_record", id=record.id, _external=True)
        )

        data = BytesIO()
        image.save(data, format="PNG")
        data.seek(0)

        return data

    if export_type == "pdf":
        pdf = RecordPDF(record)

        data = BytesIO()
        pdf.output(data)
        data.seek(0)

        return data

    return None
