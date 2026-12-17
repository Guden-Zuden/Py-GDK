"""Experimental."""

from typing import Optional as _Optional

from ..base import *
from .. import profile as _profile
from .label import Label as _Label
from .. import colors as _colors
from .base import GAnimator


class TextInput(_Label):
    def __init__(
        self,
        u: float,
        v: float,
        text: str,
        *,
        textAttributes: TextAttributes | None = None,
        padding: Padding | None = None,
        wrap_width: int = 0,
        border: Border | None = None,
        animator: GAnimator | None = None,
        feedback_option: FeedbackOption | None = None,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        if textAttributes is None:
            textAttributes = _profile.default_textAttributes
        if padding is None:
            padding = _profile.default_padding
        if border is None:
            border = _profile.default_border
        super().__init__(
            u,
            v,
            text,
            textAttributes=textAttributes,
            padding=padding,
            wrap_width=wrap_width,
            border=border,
            animator=animator,
            feedback_option=feedback_option,
            anchor=anchor,
        )
