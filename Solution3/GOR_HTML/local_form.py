"""Minimal stand-in for the Rostlab server's ``mycgi`` module.

``gor_cgi.py`` was written against ``mycgi.Form()``, which only exists on the
teaching server. This module provides the same interface so the CGI script can
also run locally. Python's own ``cgi`` module was removed in 3.13, so the
multipart body is parsed with ``email`` instead.

Interface used by gor_cgi.py:
    form.getvalue(name, default)  -> str for text fields, bytes for uploads
    name in form                  -> True when the field was submitted
    form[name]                    -> list of fields, each with .filename/.file
"""

import io
import os
import sys
from email.parser import BytesParser
from email.policy import default as default_policy
from urllib.parse import parse_qsl


class Field:
    """One submitted field. Mirrors the parts of cgi.FieldStorage we need."""

    def __init__(self, name, value, filename=None):
        self.name = name
        self.value = value
        self.filename = filename

    @property
    def file(self):
        data = self.value
        if isinstance(data, str):
            data = data.encode("utf-8")
        return io.BytesIO(data)


class Form:
    def __init__(self, body=None, content_type=None):
        if content_type is None:
            content_type = os.environ.get("CONTENT_TYPE", "")
        if body is None:
            body = self._read_body()

        self._fields = {}

        if content_type.startswith("multipart/form-data"):
            self._parse_multipart(body, content_type)
        else:
            query = body.decode("utf-8", "replace")
            if not query:
                query = os.environ.get("QUERY_STRING", "")
            for name, value in parse_qsl(query, keep_blank_values=True):
                self._add(Field(name, value))

    @staticmethod
    def _read_body():
        try:
            length = int(os.environ.get("CONTENT_LENGTH", "0"))
        except ValueError:
            length = 0
        if length <= 0:
            return b""
        return sys.stdin.buffer.read(length)

    def _parse_multipart(self, body, content_type):
        header = b"Content-Type: " + content_type.encode("utf-8") + b"\r\n\r\n"
        message = BytesParser(policy=default_policy).parsebytes(header + body)

        for part in message.iter_parts():
            disposition = part.get("Content-Disposition")
            if disposition is None:
                continue
            name = part.get_param("name", header="Content-Disposition")
            if name is None:
                continue
            filename = part.get_param("filename", header="Content-Disposition")
            payload = part.get_payload(decode=True) or b""

            if filename is not None:
                # A file input with nothing selected still submits an empty
                # part. Skip it, so that "field in form" stays false for
                # inputs the user left untouched.
                if not payload:
                    continue
                self._add(Field(name, payload, filename=filename))
            else:
                self._add(Field(name, payload.decode("utf-8", "replace")))

    def _add(self, field):
        self._fields.setdefault(field.name, []).append(field)

    def __contains__(self, name):
        return name in self._fields

    def __getitem__(self, name):
        # Always a list: the alignment upload is iterated over, and a single
        # uploaded file would otherwise not be iterable.
        return self._fields[name]

    def keys(self):
        return self._fields.keys()

    def getvalue(self, name, default=None):
        fields = self._fields.get(name)
        if not fields:
            return default
        if len(fields) == 1:
            return fields[0].value
        return [field.value for field in fields]
