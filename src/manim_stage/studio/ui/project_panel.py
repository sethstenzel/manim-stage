"""Project panel: the project theme and the variables scenes read (spec F07).

- **Style** (ADR-0015): pick a style template (built-in, the user's or the project's)
  and press **Use**. Its palette, font roles, texture and code style become the theme's
  base. **Save as style…** turns the current theme into a reusable style file in
  ``.manim-stage/styles/``; **Import…** copies one in.
- Theme colours (semantic names; Manim's colour constants or the style's as defaults),
  Text font, code font and code style.
- One typed editor per project variable the current scene read via
  ``project.var(...)`` (the explicit opt-in the spec asks for).

**Apply** writes ``.manim-stage/project.json`` (validated, atomic, undoable) and
re-renders.
"""

from __future__ import annotations

import copy
import json
from typing import Any

from PySide6.QtCore import Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from ... import project as pj
from ... import styles as st

SWATCH_KEYS = ("background", "text", "primary", "secondary", "accent", "success", "error")


class ColorButton(QPushButton):
    changed = Signal(str)

    def __init__(self, value: str, name: str) -> None:
        super().__init__()
        self.setAccessibleName(name)
        self.set_value(value)
        self.clicked.connect(self._pick)

    def set_value(self, value: str) -> None:
        self.value = value
        self.setText(value.upper())
        fg = "#000000" if QColor(value).lightness() > 128 else "#ffffff"
        self.setStyleSheet(
            f"background:{value}; color:{fg}; border:1px solid #777; padding:2px 8px"
        )

    def _pick(self) -> None:
        c = QColorDialog.getColor(QColor(self.value), self, self.accessibleName())
        if c.isValid():
            self.set_value(c.name())
            self.changed.emit(self.value)


class ProjectPanel(QWidget):
    applyRequested = Signal(object)  # ProjectEdit

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAccessibleName("Project theme and variables")
        self.path = None
        self.saved: dict[str, Any] = {}
        self.used: list[dict[str, Any]] = []
        self.color_buttons: dict[str, ColorButton] = {}
        self.var_editors: dict[str, Any] = {}
        self.style_name: str | None = None  # the style the edited theme starts from
        self.base: dict[str, Any] = pj.style_base(None, None)
        self.styles: dict[str, st.Style] = {}
        self._texture_raw: Any = None
        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)
        self.note = QLabel("")
        self.note.setWordWrap(True)
        outer.addWidget(self.note)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        outer.addWidget(self.scroll, 1)
        row = QHBoxLayout()
        self.apply_btn = QPushButton("Apply")
        self.apply_btn.setAccessibleName("Save the project theme and variables")
        self.revert_btn = QPushButton("Revert")
        self.revert_btn.setAccessibleName("Discard unsaved project changes")
        row.addStretch(1)
        row.addWidget(self.revert_btn)
        row.addWidget(self.apply_btn)
        outer.addLayout(row)
        self.apply_btn.clicked.connect(self._apply)
        self.revert_btn.clicked.connect(self.reload)

    # -- data -------------------------------------------------------------------------

    def set_project(self, path: Any, used_variables: list[dict[str, Any]] | None = None) -> None:
        self.path = path
        if used_variables is not None:
            self.used = used_variables
        self.reload()

    def reload(self) -> None:
        if self.path is None:
            return
        try:
            proj = pj.load(self.path)
        except pj.ProjectError as e:
            self.note.setText(f"⚠ {e}")
            return
        self.saved = proj.to_dict()
        self.note.setText(f"{self.path.parent.parent.name}/.manim-stage/project.json"
                          + ("" if self.path.exists() else " (not created yet)"))  # fmt: skip
        self._build(proj)

    @property
    def root(self) -> Any:
        return self.path.parent.parent if self.path is not None else None

    def _build(self, proj: pj.Project, raw_theme: dict[str, Any] | None = None) -> None:
        body = QWidget()
        form = QFormLayout(body)
        self.style_name = proj.theme.style
        self.base = proj.theme.inherited or pj.style_base(None, None)
        raw = self.saved.get("theme", {}) if raw_theme is None else raw_theme
        self._texture_raw = copy.deepcopy(raw.get("texture"))
        self._build_style(form, proj.theme)
        form.addRow(QLabel("<b>Theme colours</b>"))
        self.color_buttons = {}
        for name, value in proj.theme.colors.items():
            b = ColorButton(value, f"Theme colour {name}")
            self.color_buttons[name] = b
            form.addRow(name, b)
        self.font_edit = QLineEdit(proj.theme.font or "")
        self.font_edit.setPlaceholderText("Manim default")
        self.font_edit.setAccessibleName("Text font")
        form.addRow("Text font", self.font_edit)
        self.code_font_edit = QLineEdit(proj.theme.code_font or "")
        self.code_font_edit.setPlaceholderText("JetBrains Mono (bundled)")
        self.code_font_edit.setAccessibleName("Code font")
        form.addRow("Code font", self.code_font_edit)
        self.code_style = QComboBox()
        self.code_style.setAccessibleName("Code style")
        self.code_style.addItem("(monokai)", "")
        from pygments.styles import get_all_styles

        for pyg in sorted(get_all_styles()):
            self.code_style.addItem(pyg, pyg)
        idx = self.code_style.findData(proj.theme.code_style or "")
        self.code_style.setCurrentIndex(max(idx, 0))
        form.addRow("Code style", self.code_style)
        self.tex_template = QComboBox()
        self.tex_template.setAccessibleName("TeX template")
        self.tex_template.addItem("(Manim default)", "")
        from ...typography import tex_templates

        for name in tex_templates():
            self.tex_template.addItem(name, name)
        idx = self.tex_template.findData(proj.theme.tex_template or "")
        self.tex_template.setCurrentIndex(max(idx, 0))
        form.addRow("TeX template", self.tex_template)
        roles = ", ".join(f"{r}: {proj.theme.font_for(r) or 'default'}" for r in st.FONT_ROLES)
        self.roles_label = QLabel(roles)
        self.roles_label.setWordWrap(True)
        self.roles_label.setAccessibleName("Font roles and the installed fonts they use")
        form.addRow("Font roles", self.roles_label)

        form.addRow(QLabel("<b>Variables</b>"))
        self.var_editors = {}
        known = {v["name"]: v for v in self.used}
        for name, v in proj.variables.items():
            known.setdefault(name, {"name": name, **v.to_dict()})
        if not known:
            form.addRow(QLabel('None yet. Read one in a scene with project.var("name", default).'))
        for name in sorted(known):
            info = dict(known[name])
            stored = proj.variables.get(name)
            if stored is not None and stored.value is not None:
                info["value"] = stored.value
            editor = self._editor(name, info)
            self.var_editors[name] = (editor, info)
            label = name + (f" — {info['description']}" if info.get("description") else "")
            form.addRow(label, editor)
        self.scroll.setWidget(body)

    # -- style templates ---------------------------------------------------------------

    def _build_style(self, form: QFormLayout, theme: pj.Theme) -> None:
        form.addRow(QLabel("<b>Style</b>"))
        self.style_box = QComboBox()
        self.style_box.setAccessibleName("Style template")
        self.style_box.addItem("(none: Manim defaults)", "")
        self.styles = st.available(self.root)
        for name, style in self.styles.items():
            self.style_box.addItem(f"{style.title or name}  ({style.origin})", name)
        if self.style_name and self.style_box.findData(self.style_name) < 0:
            self.style_box.addItem(f"{self.style_name}  (missing)", self.style_name)
        self.style_box.setCurrentIndex(max(self.style_box.findData(self.style_name or ""), 0))
        self.use_style_btn = QPushButton("Use")
        self.use_style_btn.setAccessibleName("Use the chosen style for this project")
        self.use_style_btn.setToolTip(
            "Start the theme from this style: its colours, fonts, texture and code style"
        )
        form.addRow("Style", _row(self.style_box, self.use_style_btn, stretch_first=True))
        self.style_info = QLabel("")
        self.style_info.setWordWrap(True)
        form.addRow(self.style_info)
        self.swatches = QLabel("")
        self.swatches.setAccessibleName("Style colours")
        form.addRow(self.swatches)
        self.texture_check = QCheckBox("Style texture over every frame")
        self.texture_check.setAccessibleName("Lay the style texture over every frame")
        self.texture_check.setChecked(bool(theme.texture))
        self.texture_check.setEnabled(bool(self.base.get("texture")))
        form.addRow(self.texture_check)
        self.save_style_btn = QPushButton("Save as style…")
        self.save_style_btn.setAccessibleName("Save the current theme as a reusable style")
        self.import_style_btn = QPushButton("Import…")
        self.import_style_btn.setAccessibleName("Import a style file into this project")
        form.addRow(_row(None, self.import_style_btn, self.save_style_btn))
        self.style_box.currentIndexChanged.connect(self._show_style)
        self.use_style_btn.clicked.connect(lambda: self.use_style(self.style_box.currentData()))
        self.save_style_btn.clicked.connect(lambda: self.save_style())
        self.import_style_btn.clicked.connect(lambda: self.import_style())
        self._show_style()

    def _show_style(self) -> None:
        name = self.style_box.currentData() or ""
        style = self.styles.get(name)
        if not name:
            colors = dict(pj.DEFAULT_COLORS)
            info = "Manim's own colours and fonts."
        elif style is None:
            colors, info = {}, f"⚠ Style {name!r} was not found."
        else:
            colors = {**pj.DEFAULT_COLORS, **style.colors}
            where = f" ({style.path})" if style.origin != "builtin" and style.path else ""
            info = (style.description or style.title or name) + where
        if name != (self.style_name or ""):
            info += "  Press Use to switch."
        self.style_info.setText(info)
        cells = "".join(
            f'<td style="background:{colors[k]}" width="22" height="16"></td>'
            for k in SWATCH_KEYS
            if k in colors
        )
        self.swatches.setText(f"<table cellspacing='2'><tr>{cells}</tr></table>")
        self.swatches.setToolTip(", ".join(f"{k} {colors[k]}" for k in SWATCH_KEYS if k in colors))

    def use_style(self, name: str | None) -> None:
        """Start the edited theme from style ``name`` (``None`` or "" = none).

        Colour, font, texture and code-style overrides are dropped; colours the style
        doesn't define (a scene's own names) are kept. Nothing is saved until Apply."""
        d = self.collected()
        theme = d.setdefault("theme", {})
        try:
            base = pj.style_base(name or None, self.root)
        except pj.ProjectError as e:
            self.style_info.setText(f"⚠ {e}")
            return
        own = {k: v for k, v in theme.get("colors", {}).items() if k not in base["colors"]}
        # no style: store the full palette, as projects did before styles existed
        theme["colors"] = own if name else {**base["colors"], **own}
        for k in ("style", "font", "fonts", "code_font", "code_style", "tex_template", "texture"):
            theme.pop(k, None)
        if name:
            theme["style"] = name
        try:
            proj = pj.from_dict(d, self.path)
        except pj.ProjectError as e:
            self.style_info.setText(f"⚠ {e}")
            return
        self._build(proj, theme)

    def save_style(self, name: str | None = None, title: str | None = None) -> Any:
        """Save the theme as edited (whole palette, font roles, texture, code style) as a
        style file in ``.manim-stage/styles/`` and switch the theme to it. Returns the
        file's path (``None`` if cancelled)."""
        if self.path is None:
            return None
        ask = name is None
        if ask:
            title, ok = QInputDialog.getText(self, "Save as style", "Style name:")
            if not ok or not title.strip():
                return None
            name = st.slug(title)
        try:
            theme = pj.from_dict(self.collected(), self.path).theme
        except pj.ProjectError as e:
            self.style_info.setText(f"⚠ {e}")
            return None
        target = st.project_dir(self.root) / f"{name}.json"
        if ask and target.exists():
            ans = QMessageBox.question(self, "Save as style", f"Replace the style {name!r}?")
            if ans != QMessageBox.StandardButton.Yes:
                return None
        style = st.from_theme(theme, name, title=title or name)
        if theme.style:
            style.description = f"Made from a theme based on the {theme.style!r} style."
        try:
            st.write_file(target, style)
        except (st.StyleError, OSError) as e:
            self.style_info.setText(f"⚠ Could not save the style: {e}")
            return None
        self.use_style(name)
        return target

    def import_style(self, source: Any = None) -> Any:
        """Copy a style file into ``.manim-stage/styles/`` and select it (then press Use).
        Returns the copy's path (``None`` if cancelled or invalid)."""
        if self.path is None:
            return None
        if source is None:
            source, _ = QFileDialog.getOpenFileName(
                self, "Import style", "", "Style files (*.json)"
            )
            if not source:
                return None
        try:
            style = st.load_file(source)
            target = st.write_file(st.project_dir(self.root) / f"{style.name}.json", style)
        except (st.StyleError, OSError) as e:
            self.style_info.setText(f"⚠ {e}")
            return None
        self.styles = st.available(self.root)
        idx = self.style_box.findData(style.name)
        if idx < 0:
            self.style_box.addItem(f"{style.title or style.name}  (project)", style.name)
            idx = self.style_box.count() - 1
        self.style_box.setCurrentIndex(idx)
        self._show_style()
        return target

    def _editor(self, name: str, info: dict[str, Any]) -> QWidget:
        kind, value = info.get("type"), info.get("value", info.get("default"))
        if kind == "number":
            w = QDoubleSpinBox()
            w.setDecimals(3)
            w.setRange(info.get("min") if info.get("min") is not None else -1e9,
                       info.get("max") if info.get("max") is not None else 1e9)  # fmt: skip
            w.setValue(float(value or 0))
        elif kind == "integer":
            w = QSpinBox()
            w.setRange(int(info.get("min") if info.get("min") is not None else -10**9),
                       int(info.get("max") if info.get("max") is not None else 10**9))  # fmt: skip
            w.setValue(int(value or 0))
        elif kind == "boolean":
            w = QCheckBox()
            w.setChecked(bool(value))
        elif kind == "color":
            w = ColorButton(str(value or "#ffffff"), f"Variable {name}")
        elif kind == "enum":
            w = QComboBox()
            for opt in info.get("options") or []:
                w.addItem(str(opt), opt)
            w.setCurrentIndex(max(w.findData(value), 0))
        else:
            w = QLineEdit(str(value or ""))
        w.setAccessibleName(f"Variable {name}")
        return w

    # -- apply ------------------------------------------------------------------------

    def collected(self) -> dict[str, Any]:
        """The project document as edited in the panel."""
        d = copy.deepcopy(self.saved) or {"schema": pj.SCHEMA, "version": pj.VERSION}
        theme = d.setdefault("theme", {})
        colors = {n: b.value for n, b in self.color_buttons.items()}
        if self.style_name:  # with a style, store only what differs from it
            theme["style"] = self.style_name
            base = self.base.get("colors", {})
            colors = {n: v for n, v in colors.items() if base.get(n, "").lower() != v.lower()}
        else:
            theme.pop("style", None)
        theme["colors"] = colors
        if self.base.get("texture") and not self.texture_check.isChecked():
            theme["texture"] = False
        elif isinstance(self._texture_raw, dict):
            theme["texture"] = self._texture_raw
        else:
            theme.pop("texture", None)
        values = {
            "font": self.font_edit.text().strip(),
            "code_font": self.code_font_edit.text().strip(),
            "tex_template": self.tex_template.currentData(),
            "code_style": self.code_style.currentData(),
        }
        for key, value in values.items():
            if value and value != self.base.get(key):
                theme[key] = value
            else:
                theme.pop(key, None)
        variables = d.setdefault("variables", {})
        for name, (w, info) in self.var_editors.items():
            kind = info.get("type")
            if kind in ("number", "integer"):
                value: Any = w.value()
            elif kind == "boolean":
                value = w.isChecked()
            elif kind == "color":
                value = w.value
            elif kind == "enum":
                value = w.currentData()
            else:
                value = w.text()
            entry = {k: v for k, v in info.items() if k not in ("name", "value") and v is not None}
            entry["value"] = value
            variables[name] = entry
        if not variables:
            d.pop("variables", None)
        return d

    def has_changes(self) -> bool:
        return json.dumps(self.collected(), sort_keys=True) != json.dumps(
            self.saved, sort_keys=True
        )

    def _apply(self) -> None:
        if self.path is None or not self.has_changes():
            return
        self.applyRequested.emit(
            pj.ProjectEdit(self.saved, self.collected(), "Edit project theme/variables")
        )


def _row(*widgets: Any, stretch_first: bool = False) -> QWidget:
    """Widgets side by side (``None`` = a stretch) in one form row."""
    holder = QWidget()
    row = QHBoxLayout(holder)
    row.setContentsMargins(0, 0, 0, 0)
    for i, w in enumerate(widgets):
        if w is None:
            row.addStretch(1)
        else:
            row.addWidget(w, 1 if stretch_first and i == 0 else 0)
    return holder
