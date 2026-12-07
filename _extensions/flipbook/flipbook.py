"""Prepare a Reveal.js flipbook from a trusted local Python script."""
import ast
import base64
import contextlib
import copy
import html
import io
import json
import math
import re
import sys
from pathlib import Path

from IPython.display import HTML, Markdown


def _chain(node):
    """Split a method chain while keeping the arguments of each call together."""
    stages = []
    while isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        stages.append(node)
        node = node.func.value
    return [node, *reversed(stages)]


def _output(value, printed, table_max_rows, table_max_cols):
    plt = sys.modules.get("matplotlib.pyplot")
    if plt and plt.get_fignums():
        figure = plt.gcf()
        if figure.stale and figure.axes:
            image = io.BytesIO()
            figure.savefig(image, format="png", bbox_inches="tight")
            figure.stale = False
            data = base64.b64encode(image.getvalue()).decode()
            return f'<img alt="Python plot" src="data:image/png;base64,{data}">'
    pandas = sys.modules.get("pandas")
    polars = sys.modules.get("polars")
    if pandas and isinstance(value, pandas.DataFrame):
        preview = value.iloc[:table_max_rows, :table_max_cols]
        table = preview.to_html(escape=True, notebook=False)
    elif polars and isinstance(value, polars.DataFrame):
        preview = value.select(value.columns[:table_max_cols]).head(table_max_rows)
        with polars.Config(tbl_rows=table_max_rows, tbl_cols=table_max_cols, tbl_hide_dataframe_shape=True):
            table = preview._repr_html_()
    else:
        table = None
    if table is not None:
        rows, cols = value.shape
        summary = f"{rows:,} rows × {cols:,} columns"
        if rows > table_max_rows or cols > table_max_cols:
            summary += f" · showing {min(rows, table_max_rows)} × {min(cols, table_max_cols)}"
        log = f"<pre>{html.escape(printed)}</pre>" if printed else ""
        return f'{log}<div class="fb-table"><small>{summary}</small>{table}</div>'
    if hasattr(value, "_repr_html_"):
        rich = value._repr_html_()
        if isinstance(rich, str):
            return rich
    text = printed + (repr(value) if value is not None else "")
    return f"<pre>{html.escape(text)}</pre>" if text else None


def _render(path, code_title, output_title, codewindow, ratio, steps, code_size, number_lines,
            code_mode, table_max_rows, table_max_cols, output_wrap):
    if not isinstance(output_wrap, bool):
        raise ValueError("output_wrap must be True or False.")
    if code_mode not in ("cumulative", "full"):
        raise ValueError('code_mode must be "cumulative" or "full".')
    if any(type(n) is not int or n <= 0 for n in (table_max_rows, table_max_cols)):
        raise ValueError("table_max_rows and table_max_cols must be positive integers.")
    if code_size is not None and (isinstance(code_size, bool) or not isinstance(code_size, (int, float))
                                  or not math.isfinite(code_size) or code_size <= 0):
        raise ValueError("code_size must be a positive, finite size in pixels.")
    style = "" if code_size is None else f' style="--flipbook-code-size:{code_size:g}px"'
    path = Path(path)
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    namespace = {"__name__": "__main__", "__file__": str(path)}
    events, outputs = [], []
    last_output = None
    cursor = 0
    for statement in ast.parse(source, filename=str(path)).body:
        stages = _chain(statement.value) if isinstance(statement, ast.Expr) else [statement]
        # Treat a single method invocation (including library constructors) as one step.
        if len(stages) == 2:
            stages = [statement.value]
        for index, node in enumerate(stages):
            end = statement if index == len(stages) - 1 else node
            line = lines[end.end_lineno - 1]
            column = len(line.encode()[:end.end_col_offset].decode())
            stop = offsets[end.end_lineno - 1] + column
            code = source[cursor:stop]
            cursor = stop
            task = copy.deepcopy(node)
            if index:
                task.func.value = ast.copy_location(ast.Name("_flipbook_value", ast.Load()), task.func.value)
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                if isinstance(task, ast.expr):
                    value = eval(compile(ast.Expression(task), str(path), "eval"), namespace)
                    namespace["_flipbook_value"] = value
                else:
                    exec(compile(ast.Module([task], []), str(path), "exec"), namespace)
                    value = None
            result = _output(value, printed.getvalue(), table_max_rows, table_max_cols)
            if result is not None:
                last_output = len(outputs)
                outputs.append(result)
            events.append({"code": code, "output": last_output})
    if not events:
        raise ValueError("The script contains no statements.")
    events[-1]["code"] += source[cursor:]
    if steps is not None:
        if any(not group for group in steps) or [i for group in steps for i in group] != list(range(1, len(events) + 1)):
            raise ValueError("steps must group every stage once, in source order (starting at 1).")
        events = [{"code": "".join(events[i-1]["code"] for i in group),
                   "output": events[group[-1]-1]["output"]} for group in steps]
    if len(ratio) != 2 or not all(math.isfinite(x) and x > 0 for x in ratio):
        raise ValueError("ratio must contain two positive finite numbers.")
    book = dict(language="python", code_mode=code_mode, code_title=code_title or path.name, output_title=output_title,
                codewindow=codewindow, ratio=ratio, steps=events, outputs=outputs)
    payload = html.escape(json.dumps(book), quote=True)
    classes = "flipbook fb-wrap-output" if output_wrap else "flipbook"
    markup = f'<div class="{classes}"{style} data-book="{payload}"></div>'

    if not number_lines:
        return HTML(markup)

    # Send cumulative blocks through Pandoc, as the R helper does.
    fence = "`" * max(3, 1 + max((len(run) for run in re.findall(r"`+", source)), default=0))
    blocks = []
    prefix = ""
    for event in ([{"code": source}] if code_mode == "full" else events):
        prefix += event["code"]
        blocks.append(f'{fence}{{.python .numberLines code-copy="false"}}\n{prefix}\n{fence}')
    return Markdown("\n\n".join([markup, "::: {.fb-source-steps}", *blocks, ":::"]))


def flipbook(path, *, code_mode="cumulative", steps=None, ratio=(50, 50),
             table_max_rows=6, table_max_cols=6, code_title=None, output_title="Console",
             codewindow=True, code_size=None, number_lines=False, fig_size=None, output_wrap=False):
    figure_settings = contextlib.nullcontext()
    if fig_size is not None:
        if not isinstance(fig_size, (list, tuple)) or len(fig_size) != 2 or not all(
            isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(n) and n > 0
            for n in fig_size
        ):
            raise ValueError("fig_size must contain a positive width and height in inches.")
        import matplotlib
        figure_settings = matplotlib.rc_context({"figure.figsize": fig_size})
    # Jupyter's inline backend otherwise displays the last figure a second time.
    plt = sys.modules.get("matplotlib.pyplot")
    existing = set(plt.get_fignums()) if plt else set()
    try:
        with figure_settings:
            return _render(path, code_title, output_title, codewindow, ratio, steps, code_size, number_lines,
                           code_mode, table_max_rows, table_max_cols, output_wrap)
    finally:
        plt = sys.modules.get("matplotlib.pyplot")
        if plt:
            for number in set(plt.get_fignums()) - existing:
                plt.close(number)
